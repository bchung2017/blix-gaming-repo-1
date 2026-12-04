# Dragon Drift — Android debug build notes

**Status: BLOCKED at the Gradle daemon step — no APK produced yet.**
Everything up to the build itself is installed and verified. The blocker is a
sandbox network permission, not the toolchain (see "Blocker" below).

## Project facts (read from the project, not assumed)

- Project: `~/workspace/goals/dragon-flight-game/files/dragon-flight-ios/`
- `android/variables.gradle`: `compileSdkVersion = 36`, `targetSdkVersion = 36`,
  `minSdkVersion = 24`
- `android/build.gradle`: Android Gradle Plugin `8.13.0`
- `android/gradle/wrapper/gradle-wrapper.properties`: Gradle `8.14.3`
- `capacitor.config.json`: `appName = "Dragon Drift"`
- `android/app/build.gradle`: `namespace` and `applicationId` are both
  `com.ralphgames.dragondrift` — unchanged, as required.

## Toolchain installed

- **JDK**: OpenJDK `17.0.20.1` via apt (`openjdk-17-jdk-headless`).
  `JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64`.
- **Android SDK**: `~/android-sdk`
  - Command-line tools `13114758` ("latest") from Google's official download
    (`dl.google.com`), at `~/android-sdk/cmdline-tools/latest/`.
  - `platform-tools` 37.0.1, `platforms;android-36` (rev 2),
    `build-tools;36.0.0` — installed by downloading the official archives with
    curl and unzipping them into the SDK tree (see note below). SHA-1 of each
    archive verified against `repository2-1.xml`. A `package.xml` was written
    for each package and the SDK license accepted
    (`~/android-sdk/licenses/android-sdk-license`).
  - Verified working: `aapt2 version` → 2.20, `adb --version` → 1.0.41,
    `platforms/android-36/android.jar` present.
- **Gradle**: `8.14.3` (same version the wrapper pins), downloaded from
  `services.gradle.org`, unpacked at `~/gradle-8.14.3`. Used directly because
  the `gradlew` wrapper download uses Java's HTTP client (see below).

## Why sdkmanager was not used for packages

`sdkmanager` fails in this sandbox even with proxy properties set: Java's
`HttpURLConnection` throws `NoSuchElementException` in `doTunneling0` when
tunneling through the sandbox egress proxy. `curl` handles the same proxy
fine, so the official archives were fetched with curl instead. This is a
tooling limitation only; all packages are Google's official artifacts.

## Blocker: Gradle daemon loopback TCP is intercepted by the sandbox

Every build attempt fails the same way, within seconds, before any
compilation starts:

```
FAILURE: Build failed with an exception.
* What went wrong:
Could not receive a message from the daemon.
org.gradle.launcher.daemon.client.DaemonConnectionException
```

Evidence gathered:

1. The daemon starts, binds, and advertises correctly (daemon log:
   "Listening on [... port:NNNNN, addresses:[localhost/127.0.0.1]]",
   "Daemon server started").
2. The client log shows it connects to the daemon and dispatches the build,
   then fails ~40 ms later ("Problem receiving message to the daemon").
3. The daemon log for the same run shows **no connection ever arriving** —
   no accept, no message handling — only the idle-expiry shutdown ~10 s later.
4. A raw socket probe to a live daemon **works**: the daemon accepts it and
   logs the (expected, garbage-payload) error. So the daemon side is healthy.
5. A minimal Java client → Java server loopback test reproduces the
   interception exactly, with the sandbox's own message:

   > muse: Other TCP connections is turned off for this assistant. To allow
   > it, ask the user to open Muse settings -> Permissions -> Direct network
   > protocols and switch other_tcp from Deny to Ask.

6. Control tests: Python loopback clients (to Python servers, Java servers,
   and the live Gradle daemon) all work. Only Java-originated loopback TCP
   connects are intercepted. Since the Gradle client is Java, every Gradle
   build — debug or release, daemon or single-use daemon — hits this.

**Unblock step (needs the user):** in Muse settings → Permissions → Direct
network protocols, switch `other_tcp` from Deny to Ask (and approve the
prompt when the build runs). There is no in-sandbox workaround that stays
within scope: the Gradle client cannot avoid its daemon TCP connection, and
reimplementing the AGP build by hand is out of scope for this task.

## Rebuild commands (after the permission change)

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export ANDROID_HOME=~/android-sdk ANDROID_SDK_ROOT=~/android-sdk

# Transient proxy config for Gradle's dependency downloads only.
# Derive the values from the shell's https_proxy env var (never paste
# credentials literally); delete the file when the build finishes.
cred="${https_proxy#*://}"; cred="${cred%%@*}"
{
echo "systemProp.http.proxyHost=hatch-egress-proxy"
echo "systemProp.http.proxyPort=3128"
echo "systemProp.http.proxyUser=${cred%%:*}"
echo "systemProp.http.proxyPassword=${cred#*:}"
echo "systemProp.https.proxyHost=hatch-egress-proxy"
echo "systemProp.https.proxyPort=3128"
echo "systemProp.https.proxyUser=${cred%%:*}"
echo "systemProp.https.proxyPassword=${cred#*:}"
echo "systemProp.http.nonProxyHosts=localhost|127.0.0.1"
echo "systemProp.https.nonProxyHosts=localhost|127.0.0.1"
} > ~/.gradle/gradle.properties
chmod 600 ~/.gradle/gradle.properties
unset cred

cd ~/workspace/goals/dragon-flight-game/files/dragon-flight-ios/android
./gradlew assembleDebug
# (If the wrapper download still fails, use ~/gradle-8.14.3/bin/gradle
#  assembleDebug --no-daemon instead — same Gradle version.)

rm -f ~/.gradle/gradle.properties
```

Expected output on success:
`android/app/build/outputs/apk/debug/app-debug.apk`
(verify with `~/android-sdk/build-tools/36.0.0/aapt2 dump badging` or
`~/android-sdk/cmdline-tools/latest/bin/apkanalyzer` for package id
`com.ralphgames.dragondrift` and label `Dragon Drift`).

## Scope compliance

Debug build only. No signing key created, no release/AAB build, no Play
Console account, nothing uploaded anywhere, no changes to game code, app
name, or applicationId, and `ios/` untouched. The project directory contains
no build output and no stray files from these attempts.
