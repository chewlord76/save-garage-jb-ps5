# SaveGarage JB-PS5 Android APK (`android/`)

Adapted from **[Billyym1/savegarage-apk.](https://github.com/Billyym1/savegarage-apk.)** — full credit to **[Billyym1](https://github.com/Billyym1)** for the original Chaquopy Android port, mobile layout adjustments, `Downloads/SaveGarage/` export bridge, bottom progress bar, back/volume-down handlers, and adaptive launcher icon.

## Additions in this fork
- Bundles the latest **`savegarage-jb-ps5.elf`** (`≤ 13.60` + `14.00–14.42`) inside `sg.zip`.
- **Auto-starts and upgrades the ELF via Payload Manager (`:8084`) or `elfldr` (`:9021`)** when clicking **Connect & Scan Saves** or **Send Updated Payload** (reads `items[].slot` + `slot_slug()` rules and stops any older `savegarage-jb` process via `/processes_list` + `/process_kill`).
- Sets `SAVEGARAGE_HTTP=python` in `boot.py` so `engine/curlshim.py` handles `keys.json` downloads and read-only startup update checks on Android without `curl`.
- Adds a WebView `DownloadListener` so PC-port ZIP exports, raw `JSAV`, and ELF downloads also save to `Downloads/SaveGarage/`.
- Hides the PC-only Step 1 **Local saves & backups / Retail / FTP / VODKA** collapsible section on Android (`window.SG`), while keeping it intact on Windows `SaveGarage.exe`.
- Implements native Android `AlertDialog` handlers for `onJsAlert`, `onJsConfirm`, and `onJsPrompt` (plus `ERROR` console logging) in `MainActivity.java` so Step 3 **Send Save to PS5** and Step 2 confirmations work properly.
- Repacks `charlookscache.py`, `charlookscachex.py` (12.25 MB of string literals), and `npcwearcache.py` (2.28 MB) as binary `.zlib` sidecars inside `sg.zip`, and stamps `sg/.stamp` in `boot.py` so compiled `.pyc` files persist across launches.
- Uses `android/prepare_assets.py` (clean Python build step instead of shell `sed`).

## Build locally
Requires **JDK 17**, **Android SDK 34** (`ANDROID_HOME`), and **Gradle 8.7**:

```bash
python android/prepare_assets.py
cd android
gradle --no-daemon assembleDebug
# Output: android/app/build/outputs/apk/debug/app-debug.apk
```

Note: The maintainer has verified the Gradle build and bundled assets (`sg.zip`, `savegarage-jb-ps5.elf`, manifest), but has not yet tested this APK on a physical Android phone.
