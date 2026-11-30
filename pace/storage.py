"""Consistent reads and atomic updates for PACE JSON state."""

import json
import os
from contextlib import contextmanager
from pathlib import Path
from stat import S_IMODE
from tempfile import NamedTemporaryFile

if os.name == "nt":
    import msvcrt
else:
    import fcntl


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


@contextmanager
def task_lock(path):
    """Serialize writers through a stable lock file in the snapshot directory."""
    with path.with_name(".tasks.lock").open("a+b") as lock:
        if os.name == "nt":
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        yield


def write_json(path, value):
    """Keep the previous complete snapshot until the new one is on disk."""
    file = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=".pace-", suffix=".tmp", delete=False,
    )
    temporary = Path(file.name)
    try:
        with file:
            try:
                temporary.chmod(S_IMODE(path.stat().st_mode))
            except FileNotFoundError:
                pass
            json.dump(value, file, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)

    if os.name == "posix":
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
