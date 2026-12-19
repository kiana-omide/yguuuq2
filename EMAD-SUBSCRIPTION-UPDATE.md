# EMAD Subscription UI & profile naming update

## Changes
- The mobile subscription dock is centered using a fixed viewport anchor and safe-area-aware bottom offset.
- The desktop tab bar remains in the top bar.
- The main Liquid Glass selection pill has faster, shorter transitions.
- Mobile dock uses a viewport-centered fixed anchor, equal-width tabs, and safe-area spacing; desktop navigation stays in the header.
- Platform selectors, IP mode/quantity controls and protocol filters use the same draggable glass pill interaction for mouse, pen and touch. Protocol filters retain horizontal overflow for narrow screens; pill placement uses offset coordinates to remain stable in RTL.
- Platform segmented controls and protocol filters use matching frosted surfaces and animated selection pills.
- Subscription surfaces use stronger, consistent glass treatment.
- A non-connectable service information card appears at the top of the server/configuration list with real remaining traffic, time and status values. It is not a protocol URI, is excluded from copy-all and QR actions, and is not included in config counts.
- The imported subscription profile title defaults to PasarGuard's `{username}` variable. The existing `CONFIG_TITLE` remains the global suffix for shared node remarks; it is not incorrectly set to a per-user value.
- Browser subscription config labels replace the legacy trailing `| Viva` with the current subscriber username when available.

## Deployment notes
- Existing Railway variables and the persistent volume are preserved.
- If `SUBSCRIPTION_PROFILE_TITLE` is defined on Railway, set it to `{username}` or remove it to use the new default.
- Keep `CONFIG_TITLE` as `Viva` if you want to preserve the existing global node label suffix.
- Test with a non-production user before changing real customer templates or settings.

## Important behavior
PasarGuard's `profile_title` is the per-subscription profile name. The shared host/inbound remark remains global because it belongs to a server endpoint shared by multiple users. The custom browser page personalizes visible link remarks, but changing shared host remarks per subscriber would require a server-side subscription-response transformation and is not done by this cosmetic page update.
