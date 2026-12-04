# Dragon Drift — Capacitor files, in order

Fresh export + sync: 2026-12-03. Capacitor 8.5.3. App ID: com.ralphgames.dragondrift. App name: Dragon Drift.

## Download this one file if you only download one
`dragon-drift-capacitor.zip` — the complete project below, without node_modules.
Unzip, then: `npm install` → `npx cap sync` → open android/ in Android Studio or ios/ in Xcode.

## Files in order

### 1. The game (web layer — goes in www/)
- `www/index.html` — the full game, fresh export of the live Dragon Drift build (283,191 bytes with the bridge tag; 283,150 bytes as exported). Only change from the artifact export: the native-bridge script tag in <head>.
- `www/native-bridge.js` — haptics + hidden status bar in the native app; no-op in a browser.

### 2. Capacitor config (project root)
- `capacitor.config.json` — appId com.ralphgames.dragondrift, appName Dragon Drift, webDir www
- `package.json` — @capacitor/core/android/ios 8.5.3, @capacitor/haptics 8.0.2, @capacitor/status-bar 8.0.4
- `package-lock.json` — exact dependency lock; keep it with package.json

### 3. Android (open android/ in Android Studio)
- `android/` — full Gradle project: app/build.gradle (namespace + applicationId = com.ralphgames.dragondrift, compile/target SDK 36, min SDK 24), AndroidManifest.xml, MainActivity.java, launcher icons in all densities, splash, and the synced game in android/app/src/main/assets/public/

### 4. iOS (open ios/App/App.xcodeproj on a Mac)
- `ios/` — full Xcode project: bundle ID com.ralphgames.dragondrift in Debug + Release, AppIcon already set from your master, splash, CapApp-SPM Package.swift, and the synced game in ios/App/App/public/

### 5. Store icons (also already wired into both projects above)
- `store-assets/dragon-drift-icon-1024.png` — your finalized master, 1024×1024 (App Store / source)
- `store-assets/dragon-drift-icon-512.png` — 512×512 (Google Play listing icon)

### 6. Guides in the project root
- `README.md` — Mac / Xcode build + TestFlight steps
- `android-build-notes.md` — Android toolchain + debug APK build commands
- `CAPACITOR-FILES.md` — this list

## Not included, on purpose
- `node_modules/` — recreated by `npm install` (that's why the zip stays small)
- Signing keys / keystore — you create those in Play Console / Xcode; never ship them in a zip
- The AI icon drafts that were in store-assets — only your finalized master + 512 are included

## Still blocked on you (from the publishing checklist)
- Play Console account ($25) for Android release; flipping other_tcp to Ask in Muse settings if you want me to build the debug APK here
- Mac with Xcode + Apple Developer account ($99/yr) for iOS / TestFlight
