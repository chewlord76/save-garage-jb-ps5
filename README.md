<div align="center">

<h1>SaveGarage JB-PS5</h1>
<p>Edit jailbroken PS5 GTA VI story saves directly over Wi-Fi / LAN — no Data Transfer, no cloud queues, no manual FTP.</p>

<p>
  <a href="https://github.com/chewlord76/save-garage-jb-ps5/releases/latest"><img alt="Download Latest Release" src="https://img.shields.io/badge/⬇_DOWNLOAD_LATEST_RELEASE-Windows_%2B_Android_%2B_ELF-fa2889?style=for-the-badge&labelColor=1e1b33" height="36"></a>
</p>

<p>
  <a href="#donations"><img alt="Donate Bitcoin Taproot" src="https://img.shields.io/badge/₿_DONATE_BITCOIN_(TAPROOT)-f7931a?style=for-the-badge&labelColor=1e1b33" height="34"></a>
  <a href="#donations"><img alt="Donate Bitcoin SegWit" src="https://img.shields.io/badge/₿_DONATE_BITCOIN_(SEGWIT)-ff943c?style=for-the-badge&labelColor=1e1b33" height="34"></a>
  <a href="#donations"><img alt="Donate Solana" src="https://img.shields.io/badge/◎_DONATE_SOLANA_(SOL)-14f195?style=for-the-badge&labelColor=1e1b33" height="34"></a>
</p>

<p>
  <img alt="PS5 Firmware" src="https://img.shields.io/badge/PS5_FW-%E2%89%A413.60_%2B_14.00%E2%80%9314.42-ff943c?style=flat-square&labelColor=1e1b33">
  <img alt="100% Local LAN" src="https://img.shields.io/badge/LAN-Port_9024-35c26d?style=flat-square&labelColor=1e1b33">
  <img alt="AI-Written Code Only" src="https://img.shields.io/badge/Code_Policy-AI--Written_Only-fa2889?style=flat-square&labelColor=1e1b33">
  <a href="LICENSE"><img alt="License: GPL-3.0" src="https://img.shields.io/badge/License-GPL--3.0-7d2569?style=flat-square&labelColor=1e1b33"></a>
</p>

<p>
  <a href="#quick-start">Setup</a> ·
  <a href="#screenshots">Screenshots</a> ·
  <a href="#features">Features</a> ·
  <a href="#pc-port-exports">PC Ports</a> ·
  <a href="#safety">Safety</a> ·
  <a href="#build-from-source">Build</a> ·
  <a href="#contributing--ai-only-code-policy">Contributing</a> ·
  <a href="#donations">Donate</a>
</p>

</div>

<p align="center"><img src="assets/screens/jb-connect.png" alt="SaveGarage JB-PS5 v1.70.1 — Step 1: Direct LAN Connect & Send a Different Save" width="92%"></p>

> **Downloads:** Grab **`SaveGarage-JB-PS5-windows-x64.zip`**, **`SaveGarage-JB-PS5-android-arm64.apk`**, or **`savegarage-jb-ps5.elf`** from **[Releases](https://github.com/chewlord76/save-garage-jb-ps5/releases/latest)**.  
> **100% free & open source** — jailbroken PS5 only (Retail Data Transfer mode removed).

---

## Quick Start

1. **Start Payload Manager (`:8084`) or `elfldr` (`:9021`) on your PS5.**  
   You don't need to send `savegarage-jb-ps5.elf` manually — both the Windows app and Android APK upload, start, and auto-upgrade it over LAN. One universal ELF covers **FW `≤ 13.60` and `14.00–14.42`** *(built with `ps5-payload-dev/sdk` `dfcd88c5` + `clang-18`; `14.23–14.42` not yet console-tested by the maintainer — ElNino compatible, no `kstuff` or ShadowMount needed)*.
2. **Open SaveGarage JB-PS5 & scan your saves.**  
   - **Windows:** Unzip `SaveGarage-JB-PS5-windows-x64.zip` and run `SaveGarage.exe`.  
   - **Android (`arm64-v8a`):** Install `SaveGarage-JB-PS5-android-arm64.apk` *(ported from [Billyym1/savegarage-apk.](https://github.com/Billyym1/savegarage-apk.))*.  
   - Click **`Find PS5 on Wi-Fi`** or enter your PS5 IP, then click **`Connect & Scan Saves`**. Load `keys.json` once if prompted, and pick any story slot (auto-backed up before opening).
3. **Edit & send back (with GTA VI closed on PS5).**  
   Make your edits, pick the target slot, tick the confirmation checkbox, and click **`Send Save to PS5`**.

**Edited a save somewhere else?** Use **`Send a different save to PS5`** on **1. Get Save** or **3. Send Back** to push any decrypted `SARC####` / `memory.dat` / `.zip` (including Save Garage backups) straight into a PS5 slot unmodified, with device and PS5 backups saved first.

<p align="center">
  <a href="#donations"><img alt="Support JB-PS5 with Crypto" src="https://img.shields.io/badge/♥_SUPPORT_JB--PS5-DONATE_BTC_%2F_SOL-f7931a?style=for-the-badge&labelColor=1e1b33" height="36"></a>
</p>

---

## Screenshots

<table>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/jb-editor.png" alt="SaveGarage JB-PS5 Step 2 Editor" width="100%"><br><b>Step 2 — Modify Save:</b> streamlined JB-PS5 3-step UI, real balances, NPC Swap, Money, Wardrobe, Body sliders, and Guns.</td>
    <td width="50%" valign="top"><img src="assets/screens/jb-send-file-pc.png" alt="Send a different save to PS5 and PC Port exports" width="100%"><br><b>Step 3 — Direct File Push & PC Ports:</b> send any decrypted save file straight to a PS5 slot, or export for VODKA / VIctory / Whiplash / raw <code>JSAV</code>.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/map-builder-track.jpg" alt="Map builder race track editor" width="100%"><br><b>Map Builder (Experimental):</b> place objects, build tracks with checkpoints, and generate share codes.</td>
    <td width="50%" valign="top"><img src="assets/screens/map-builder-race.jpg" alt="Map builder 3D test drive" width="100%"><br><b>3D Test Drive:</b> race your custom tracks right inside the editor before saving.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/garage-car-editor-studio.gif" alt="3D Car Editor Studio" width="100%"><br><b>Car Editor Studio:</b> paints, rims, liveries, parts merging, underglow, tints, and plates in 3D.</td>
    <td width="50%" valign="top"><img src="assets/screens/wardrobe-3d-outfit-editor.gif" alt="3D Wardrobe editor" width="100%"><br><b>3D Wardrobe:</b> preview outfits, hair, make-up, nails, and NPC clothes on Lucia or Jason.</td>
  </tr>
</table>

<table>
  <tr>
    <td width="33%" valign="top"><img src="assets/screens/teleport-map-2d.png" alt="Teleport Map 2D" width="100%"><br><b>Teleport Map (2D)</b></td>
    <td width="33%" valign="top"><img src="assets/screens/teleport-satellite-3d.png" alt="Teleport Satellite 3D" width="100%"><br><b>Satellite (3D)</b></td>
    <td width="33%" valign="top"><img src="assets/screens/teleport-night-3d.png" alt="Teleport Night 3D" width="100%"><br><b>Night (3D)</b></td>
  </tr>
</table>

---

## What's New in `v1.70.1`

- **Send a different save to PS5 ([PR #2](https://github.com/chewlord76/save-garage-jb-ps5/pull/2) by [CazymirTM](https://github.com/CazymirTM)):** Push any decrypted GTA VI story save (`SARC####`, `memory.dat`, or `.zip`, including Save Garage backups) straight into a PS5 slot from **1. Get Save** or **3. Send Back** without opening the editor. Both your PC/phone and PS5 slot are backed up first.
- **Hardening & polish:** Bounded `decrypted_bundle.zip` extraction, empty-saves & invalid-index guards, lock-protected send status state, Android progress-bar tracking for `jb-send-file`, and PC/Android device-aware wording.

<details>
<summary><b>Earlier highlights (<code>v1.70.0</code>)</b></summary>

- **Synced Step 2 features from upstream Save Garage `v1.70.0`** (Retail PS5 / Discord / VIP / Safety bloat excluded): 3D **Map builder**, new **Wardrobe Studio** (`43` police uniforms, `449` NPC hairstyles, `74` make-ups, `82` nail sets, `44` skin tones, `1,184` crowd NPC bodies), **Car Editor Studio** (underglow, tints, `176` model bulbs, paint/rim layers, duplicate car), **Homes** (Jason's restored house + remove-homes), **Completion & Story fixes** (race trials, track races, magazine/poster scans, Season switcher, Days later `+1–30`), **Hungarian** (17th language), and folding Step 2 section bar.
- **Direct-LAN hardening:** Default-route NIC priority in Wi-Fi radar, faster parallel TCP port sweep, `12 s` Payload Manager cold-start wait, pure `clang-18` ELF, and `8084`/`9021` auto port recovery.

</details>

---

## Features

Story mode only. Every edit is labeled **Tested on PS5**, **Experimental**, or **Can break your save**.

| Category | Highlights |
|---|---|
| **Direct LAN (`:9024`)** | Saves & `keys.json` stay on your home network; auto-deploys & zero-reboot upgrades `savegarage-jb-ps5.elf`; mission-labeled slot picker; direct file-to-slot push without opening the editor. |
| **Money & BuckMe** | Bank (up to `$2M` spendable tier), Family Savings, cash (`$20,000`) for Lucia & Jason, BuckMe repair, and experimental higher tiers. |
| **Garage & Car Studio** | Up to **40 vehicles** (`163` base / `328` experimental), **67 police/emergency looks**, **55 standout builds**, **3 edition cars**, military/service vehicles (**Rhino Tank**, **Brigade**, **'20 Marshall**, **'92 Patriot**), **94 plate designs**, drive sets, trunks, underglow, tints, lights, homes, and 3D Car Editor Studio with `SGP3-` codes. |
| **3D Wardrobe & NPCs** | 3D Wardrobe (up to HD+), unlock all clothes, `4,328+` NPC items, `43` police uniforms, `449` NPC hairstyles, `74` make-ups, `82` nail sets, body sliders, tattoos, `My outfits`, NPC looks/swap, and `SG2-` share codes. |
| **Guns, Stats & World** | Refill ammo, preview **55 guns in 3D** with finishes/parts, max consumables, 90 named stats, stamina/health/armour/vest, **100% completion** checklist, **62 story cheats**, season/time, **889-region map reveal**, **2D/3D Teleport map**, and 3D **Map builder**. |
| **Languages & Themes** | **17 languages** (including RTL Arabic and Hungarian), Dark/Light/System themes, accessibility modes, and scalable text. |

<p align="center">
  <a href="#donations"><img alt="Donate BTC or SOL" src="https://img.shields.io/badge/♥_LIKE_THIS_TOOL%3F-DONATE_BTC_%2F_SOL-fa2889?style=for-the-badge&labelColor=1e1b33" height="36"></a>
  <a href="https://github.com/chewlord76/save-garage-jb-ps5/releases/latest"><img alt="Download Latest Release" src="https://img.shields.io/badge/⬇_DOWNLOAD-v1.70.1-35c26d?style=for-the-badge&labelColor=1e1b33" height="36"></a>
</p>

---

## PC Port Exports

Step 3 exports your edited PS5 save directly for PC builds *(converts `ASAV v1` → `ASAV v2` once `keys.json` is loaded)*:

| Button | Output | Best For |
|---|---|---|
| **Download for PC Ports (.zip)** | `ASAV v2` slot folder (`7952987A/saves/...`) | **VODKA**, **Whiplash**, and other Xbox-build PC ports |
| **Download VIctory Import (.zip)** | Standalone import archive | **VIctory** (`F1 → IMPORT SAVE`) |
| **Download Raw Save** | Decrypted inner `JSAV` file | Backups & external editors (no `keys.json` needed) |

---

## Safety

- **Read-only scanning & pulling:** Listing slots, peeking mission names, and opening saves never modify `/user/home/.../savedata_prospero/`. Mounting uses temporary copies under `/data/savegarage/tmp` only.
- **Double backups & verified writes:** Every pull saves an immutable timestamped ZIP locally first. Writes require explicit confirmation (`confirm_overwrite=1`), back up the target slot to `/data/savegarage/backups/` on PS5, rebuild the PFS container, remount-verify it, and swap atomically via `rename()`.
- **Offline-safe update prompts:** Auto-download stays **off** by default. Startup performs a single read-only check against `chewlord76/save-garage-jb-ps5` (plain `vX.Y.Z` tags), and Step 1 flags outdated `savegarage-jb-ps5.elf` payloads running on the console.

<details>
<summary><b>Architecture & PS5 Payload HTTP API (port 9024)</b></summary>

```mermaid
flowchart LR
    APP["Windows / Android App\n(:7283)"] <-->|"LAN HTTP :9024"| ELF["PS5: savegarage-jb-ps5.elf\n(Payload Manager / opt. elfldr :9021)"]
    ELF -.->|"Read-only scan/copy"| SAVE["/user/home/<uid>/savedata_prospero/"]
    ELF -->|"Temp mount only"| TMP["/data/savegarage/tmp"]
    APP -->|"Immutable ZIP"| BAK["Local Backups"]
    ELF -->|"Pre-overwrite backup"| PS5BAK["/data/savegarage/backups/"]
    ELF -->|"Rebuild + remount verify + rename()"| SAVE
```

| Endpoint | Purpose | Writes PS5? |
|---|---|---|
| `GET /api/jb/health` | Service check & `pprCreate` status | Never |
| `GET /api/jb/saves` | List console save slots | Never |
| `GET /api/jb/raw?path=...` | Stream raw `sdimg_*` bytes for backup | Never |
| `POST /api/jb/pull?path=...` | Mount temp copy & return bundle ZIP | Never |
| `POST /api/jb/push?path=...&confirm_overwrite=1` | Backup, rebuild, verify & swap slot | Guarded |

</details>

---

## Build from Source

```bash
# Run from source
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python engine/main.py --open

# Standalone packages
scripts\build_windows.bat          # Windows → build_out/dist/SaveGarage/SaveGarage.exe
./scripts/build_linux.sh           # Linux

# PS5 payload (official ps5-payload-dev/sdk >= dfcd88c5, clang-18 / lld-18)
git clone https://github.com/ps5-payload-dev/sdk.git /tmp/ps5-sdk-src
git -C /tmp/ps5-sdk-src checkout --detach dfcd88c5b30c6afd60a8ee771e46fef23e6a6aa0
make -C /tmp/ps5-sdk-src LLVM_CONFIG=llvm-config-18 DESTDIR=/tmp/ps5-payload-sdk install
cd ps5-payload && make PS5_PAYLOAD_SDK=/tmp/ps5-payload-sdk && python3 patch_fw_1423.py savegarage-jb-ps5.elf && cp savegarage-jb-ps5.elf ../assets/ps5/

# Android APK (credit: Billyym1/savegarage-apk.; JDK 17, Android SDK 34, Gradle 8.7)
python android/prepare_assets.py && cd android && gradle --no-daemon assembleDebug

# Tests
python -m unittest tests.test_jb_send_file tests.test_jb_ps5 tests.test_update_prompt
```

---

## Donations

<p align="center">
  <a href="#donations"><img alt="Donate Bitcoin Taproot" src="https://img.shields.io/badge/₿_BITCOIN_(TAPROOT)-bc1pheq3...cyeyz-f7931a?style=for-the-badge&labelColor=1e1b33" height="38"></a>
  <a href="#donations"><img alt="Donate Bitcoin SegWit" src="https://img.shields.io/badge/₿_BITCOIN_(SEGWIT)-bc1qfpx0...yz3q-ff943c?style=for-the-badge&labelColor=1e1b33" height="38"></a>
  <a href="#donations"><img alt="Donate Solana" src="https://img.shields.io/badge/◎_SOLANA_(SOL)-hR1Et7i2...Vqk6-14f195?style=for-the-badge&labelColor=1e1b33" height="38"></a>
</p>

SaveGarage JB-PS5 is **100% free with zero paywalls or ads**. Optional tips support **`chewlord76`** maintaining `chewlord76/save-garage-jb-ps5` (PS5 firmware SDK rebuilds, Payload Manager compatibility, Windows EXE & Android APK releases). Scannable QR codes are built into the app's **Support · Donate** panel.

| Coin / Network | Network Rule | Address |
|---|---|---|
| **Bitcoin (Taproot)** | **BTC only** (Bitcoin network) | `bc1pheq3zy87g4lygwwmesyzc7muzk9wtrd3fne6u80sd94g4pr3kfgs9cyeyz` |
| **Bitcoin (Native SegWit)** | **BTC only** (Bitcoin network) | `bc1qfpx0ufs4tkq5nlkcc9map69ytmtzztl96fyz3q` |
| **Solana (`SOL`)** | **SOL / SPL** (Solana network) | `hR1Et7i2ta7NTZpDMuxKwswFMvK6iqvmdPqNm3VVqk6` |

```text
Bitcoin (Taproot):       bc1pheq3zy87g4lygwwmesyzc7muzk9wtrd3fne6u80sd94g4pr3kfgs9cyeyz
Bitcoin (Native SegWit): bc1qfpx0ufs4tkq5nlkcc9map69ytmtzztl96fyz3q
Solana (SOL):            hR1Et7i2ta7NTZpDMuxKwswFMvK6iqvmdPqNm3VVqk6
```

> *Donations above go solely to `chewlord76` — not to NotHGM or upstream Save Garage.*

---

## Contributing & AI-Only Code Policy

> **AI-written code only:** All code in this repository must be **100% AI-written**. **Human-written code is unacceptable** — whether in pull requests, patches, tests, code snippets in issues, or any other code contribution — and will be rejected and closed.

Every pull request must disclose the exact AI tool(s) and model(s) used, list which files/parts they wrote, confirm zero human-written code is included, and include test results. Read **[CONTRIBUTING.md](CONTRIBUTING.md)** and fill out **[.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)**.

---

## Licence & Attribution

Licensed under **GNU GPL v3.0** — see [LICENSE](LICENSE), [NOTICE](NOTICE), and [CREDITS.md](CREDITS.md). Game artwork and data are `(c) Rockstar Games / Take-Two Interactive` (fan-made tool, not endorsed).

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage). This is an unofficial modified version built for direct-LAN jailbroken PS5 consoles and is not made, checked, or supported by NotHGM.
