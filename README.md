# Dragon Drift — Capacitor project (Android + iOS)

Packages the Dragon Drift web game (live artifact, fresh export 2026-11-09)
as native Android + iOS apps with [Capacitor](https://capacitorjs.com) 8.5.3.

**Status:** web layer verified (loads bundled, zero console errors, scripted
tap + hold flight clean). The native build itself must happen on a Mac —
Xcode does not exist on Linux, and `npx cap doctor` here confirms everything
except Xcode is in place.

## What's in here

| Path | What it is |
|---|---|
| `www/index.html` | The game itself — the current artifact build, unmodified except one added `<script>` tag for the bridge below. |
| `www/native-bridge.js` | Native-only enhancements. No-op in a browser. Translates the game's `navigator.vibrate()` calls (ignored by iOS) into real Capacitor haptics — light tap on coin pickup, warning buzz on crash — and hides the status bar for full-screen play. The game's Settings > Haptics toggle still controls it. |
| `capacitor.config.json` | App config. Bundle ID `com.ralphgames.dragondrift`, name "Dragon Drift". |
| `ios/` | Generated Xcode project (`npx cap add ios`), plugins wired via Swift Package Manager (no CocoaPods step). Re-sync after any `www/` change with `npx cap sync`. |
| `package.json` | `@capacitor/core`, `@capacitor/ios`, `@capacitor/haptics`, `@capacitor/status-bar` — all 8.x, versions aligned. |

## Decisions already baked in

- **Bundle ID stays `com.ralphgames.dragondrift` even after the rename.**
  A bundle ID can't be reused or moved once an app exists; the display name
  is separate and free to change. Don't "fix" the ID to match the new name.
- **No network, by design.** Verified against this exact build: zero
  `fetch`/XHR/beacon/WebSocket calls in `www/` (the only URL present is the
  SVG XML namespace string). The two plugins are local-only. This keeps the
  App Store privacy label honestly "Data Not Collected" — re-check after any
  future plugin addition, since plugins are the usual way network creeps in.
- **Storage stays localStorage** (best score, coin bank, unlocks, settings).
  In a Capacitor WKWebView this persists like app data. It can be wiped if
  iOS purges webview storage under disk pressure — acceptable for v1; a
  Preferences-plugin migration is a v1.1 item if it ever bites.

## Rename — DONE 2026-10-25 (Dragon Drift)

Name is final. Do not change the bundle ID. Historical steps were:

1. `capacitor.config.json`: change `appName`.
2. Xcode: change the target's **Display Name**.
3. Replace the working title in `app-store-privacy-policy.md` and
   `app-store-support-page.md` (in the goal's files) and publish both as
   static URLs for the App Store listing.
4. Do **not** change the bundle ID.

## On the Mac — build & TestFlight

Prereqs: macOS with current Xcode, an Apple Developer account ($99/yr),
Node 20+.

```bash
cd dragon-flight-ios
npm install
npx cap sync
npx cap open ios        # opens the Xcode project
```

In Xcode:

1. Select the **App** target → Signing & Capabilities → check
   "Automatically manage signing" and pick your team. The bundle ID above
   registers itself on first build.
2. **App icon:** DONE — Ralph's finalized 1024×1024 master is in `store-assets/dragon-drift-icon-1024.png`, already set as the iOS AppIcon (byte-identical) and generated into all Android launcher densities. Play Store icon is `store-assets/dragon-drift-icon-512.png`.
3. Set deployment target to iOS 15+ if it isn't already, and confirm
   orientations: iPhone is portrait-only; iPad keeps all four (landscape
   pillarboxes the stage at 3:4). Android's manifest locks portrait, which
   Android 16+ ignores on large screens: same pillarbox there.
4. Plug in an iPhone, pick it as the run destination, Run. First real-device
   checks: haptics fire on coin/crash, music respects the silent switch,
   game survives a phone call / backgrounding, safe-area insets on a notched
   phone.
5. Soak before submitting: long scripted + hand-played runs past 100 points,
   every dragon type, both looks — the web version's two shipped bugs both
   hid past single-digit scores.
6. Product → Archive → Distribute App → App Store Connect → TestFlight.
   Put it on a couple of older iPhones (XS/XR era) via TestFlight before
   review.
7. App Store Connect listing: privacy policy + support URLs (the drafts),
   age rating 4+, privacy label "Data Not Collected", screenshots from the
   real build.

## Known template cruft to eyeball at archive time

- `Info.plist` carries a legacy `armv7` entry under
  `UIRequiredDeviceCapabilities` from the Capacitor template. Modern builds
  are arm64; if archive validation complains, remove that entry.
- Splash screens are Capacitor placeholders — replace or keep minimal; the
  game loads near-instantly, so a plain dark splash (#0b1020) is fine.
