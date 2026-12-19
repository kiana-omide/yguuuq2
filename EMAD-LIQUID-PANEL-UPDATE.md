# EMAD Glass UI update

This update aligns the EMAD dashboard's glass treatment more closely with the subscription page and adds a Liqui-inspired Liquid Glass selection pill to native panel tab lists.

## Visual changes

- Sidebar uses a layered translucent gradient, stronger saturation, soft refraction blur and an inset highlight.
- Dashboard cards, dialogs and the EMAD utility cards use a similar translucent glass recipe to the subscription page.
- Active sidebar entries have a subtle glass highlight that follows the active theme color.
- Native tab lists (`role="tablist"`) receive a moving glass pill with a soft specular highlight and spring-like transition.
- The tab pill supports pointer input from mouse, pen and touch. Dragging across tabs moves the pill and activates the tab under the release point. Click and keyboard activation continue to work through the original tab controls.
- Horizontal and vertical tab lists are supported.
- The existing glass preferences remain available in the panel theme menu: enable/disable, blur, opacity and corner radius.

## Scope and safety

This is a presentation-layer update in `jinx-ui.js`. It does not alter PasarGuard API calls, authentication, database models, user records, subscription generation, traffic limits or billing logic.

The Liquid Glass enhancement is applied to native tablists in the dashboard, the EMAD utility page and dialogs. The script watches for React-rendered tabs and repositions the pill when the active tab changes or the layout resizes.

## Verification

- `node --check jinx-ui.js` passed.
- Static inspection confirms the update is limited to the dashboard UI script plus this documentation file.
- This package has not been deployed to the live Railway service. Confirm the tab interaction in the actual EMAD dashboard after deploying, especially on mobile Safari and Chrome.

## Rollback

Restore the previous `jinx-ui.js` from your Git commit or backup and redeploy the existing EMAD service. No database rollback is required.
