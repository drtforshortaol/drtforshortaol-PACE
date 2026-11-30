# EATERY-T01 · Share Basket test plan

MBA Nearby Dining v3.0.27 · November 29, 2026

Baseline [b74082f](https://github.com/drtforshortaol/MBA-nearby-dining/tree/b74082f654dd866bedfafe1c6301b150f25515b2) · Owner-facing label **Share Basket**

## Setup

Serve the exact baseline on a test origin in a disposable guide browser profile. Use a separate clean guest profile. Confirm the footer shows v3.0.27. Load the guide online first and wait for service-worker control before the offline check. Prepare 11 distinct eateries from unfiltered Explore. Two pinned examples are A Taste of Monterey Wine Market & Bistro (`MBA-DINE-0001`) and Abalonetti Bar & Grill (`MBA-DINE-0101`).

## Manual checks

| Case | Steps | Expected outcome |
| --- | --- | --- |
| Empty and toggle | Open **Share Basket** in the fresh guide profile. Return to Explore. Tap **＋ Share** on the first example, tap **✓ Added** to toggle it off, then add both examples. | Empty basket shows **0/10** and disables **Clear** and **Share with Guest**. Each tap adds or removes a single entry. The top badge and basket heading then show 2, with the selected names and addresses in add order. |
| Persistence and removal | Reload the guide's ordinary URL in the same profile. Open the basket, remove one entry, then reload once more. | Both entries survive the first reload. The removed entry stays out after the second, and the retained entry remains marked **✓ Added** in Explore. |
| Limit | Fill the basket to ten, then attempt to add an eleventh distinct eatery. Open **Share with Guest**. | The eleventh attempt displays the ten-eatery limit alert. The count stays at ten and the share screen displays one QR code and one link for those ten IDs. |
| Copy and native share | Tap **Copy Link** and paste into a disposable text field. Observe the fallback prompt if clipboard access fails. Open **iPhone Share Sheet** and cancel it. | The link points to the test origin, carries the ten IDs in order in `share`, and has no fragment. Canceling the sheet returns control without changing the basket. Where native share is unavailable, the app attempts to copy the link. |
| Guest isolation and QR | Open the copied link in the fresh guest profile. Scan the displayed QR using the test phone's camera, then refresh the guest page. Repeat with `?share=invalid,MBA-DINE-9999` on the test origin. | The copied link and QR open the same ten suggestions in add order. Guide Back, Return to Hub, and Share Basket are hidden on initial load and refresh. No install is needed. Guest cards offer **Copy Address**, **Directions**, and **Call** when the restaurant has a number. The invalid link shows zero suggestions and the unavailable notice. |
| Cached guide | Disconnect only the guide after the cache is ready. Reload, remove a selection, then open **Share with Guest** again. Leave the fresh guest online and scan the new QR. | Guide reloads with **Offline · cached content**, retains the prior basket, and generates a QR for the nine remaining selections. The online guest opens nine suggestions. |
| Reset | Restore guide connectivity. Go back to the basket, tap **Clear**, and reload. Close both disposable profiles and remove the private preview if it was created for this run. | Guide remains at zero with sharing disabled after reload. A previously copied URL still carries its original selections. |

Keep test links and pasted addresses in the disposable profiles. Leave phone, directions, and sharing destinations unopened. Record the case result, browser, device, and footer version.

## Hosted browser results

The [GitHub Chromium run](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46353496042)
passed empty and toggle states, the ten-item limit, clipboard link matching,
ordered guest links, hidden guide navigation, malformed links, offline basket
retention and QR rendering, removal, and reset. Camera decoding and native
iPhone sharing are device checks.

## iPhone acceptance

Use the [published Dining app v3.0.27](https://drtforshortaol.github.io/MBA-nearby-dining/),
which PACE verified against the pinned app source.

1. On a second screen, add two eateries, then open **Share Basket** and
   **Share with Guest**. Scan the QR with the iPhone Camera. Confirm that the
   guest page shows the same two eateries in the same order.
2. In iPhone Safari, open the regular Dining link, add an eatery, then tap
   **Share Basket**, **Share with Guest**, and **iPhone Share Sheet**. Confirm
   that the iOS sheet opens. Dismiss it and confirm the basket still has the
   selection. Record each result and the footer version.

## Baseline checks completed

- `node --check` passed for the pinned `app.js` and `sw.js` on Node v24.22.3. The pinned data contains 209 records and excludes the unknown-ID fixture `MBA-DINE-9999`.
- The existing `guest-offline-contract.mjs` exited at its record-count assertion with **209 actual vs 208 expected**. Its later guest isolation and offline asset assertions did not run. The script also checks for a photo-cache expression from an earlier service worker, while the pinned worker uses a different expression to include secondary photos. Keep these baseline issues separate from basket behavior.
- The existing Playwright smoke script covers mobile search, pagination, map zoom/reset, and offline list and map reload. It leaves basket interactions, copied-link and QR equivalence, clipboard and native sharing, and cached basket persistence to separate checks. It was reviewed for coverage. The historical iPhone checklist documents older-build behavior and device evidence.

## Pinned references

- [Basket, share, and guest implementation](https://github.com/drtforshortaol/MBA-nearby-dining/blob/b74082f654dd866bedfafe1c6301b150f25515b2/app.js#L118-L137)
- [Offline cache implementation](https://github.com/drtforshortaol/MBA-nearby-dining/blob/b74082f654dd866bedfafe1c6301b150f25515b2/sw.js)
- [Guest and offline contract](https://github.com/drtforshortaol/MBA-nearby-dining/blob/b74082f654dd866bedfafe1c6301b150f25515b2/tests/guest-offline-contract.mjs)
- [Playwright smoke](https://github.com/drtforshortaol/MBA-nearby-dining/blob/b74082f654dd866bedfafe1c6301b150f25515b2/scripts/browser-smoke.cjs) · [Historical iPhone checklist](https://github.com/drtforshortaol/MBA-nearby-dining/blob/b74082f654dd866bedfafe1c6301b150f25515b2/docs/qa/iphone-acceptance-v3.0.14.md)
