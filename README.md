<div align="center">

<h1>SaveGarage JB-PS5</h1>
<h3>Edit Jailbroken PS5 GTA VI Story Saves Directly Over Wi-Fi / LAN</h3>
<p><strong>No PS5 Data Transfer · No Cloud Queues · No Manual FTP · No <code>elfldr</code> Required</strong></p>

<p>
  <a href="https://github.com/chewlord76/save-garage-jb-ps5/releases/latest"><img alt="Download Latest Release" src="https://img.shields.io/badge/⬇_DOWNLOAD_LATEST_RELEASE-Windows_%2B_Android_%2B_ELF-fa2889?style=for-the-badge&labelColor=302b50"></a>
  <a href="https://github.com/chewlord76/save-garage-jb-ps5/releases/latest/download/savegarage-jb-ps5.elf"><img alt="Download PS5 ELF" src="https://img.shields.io/badge/⬇_PS5_PAYLOAD-savegarage--jb--ps5.elf-ff943c?style=for-the-badge&labelColor=302b50"></a>
  <a href="https://github.com/chewlord76/save-garage-jb-ps5/releases/latest/download/SaveGarage-JB-PS5-android-arm64.apk"><img alt="Download Android APK" src="https://img.shields.io/badge/⬇_ANDROID_APK-arm64--v8a-35c26d?style=for-the-badge&labelColor=302b50"></a>
</p>

<p>
  <a href="#donations"><img alt="Donate Bitcoin Taproot" src="https://img.shields.io/badge/₿_DONATE_BITCOIN_(TAPROOT)-bc1pheq3...cyeyz-f7931a?style=for-the-badge&labelColor=1e1b33"></a>
  <a href="#donations"><img alt="Donate Bitcoin SegWit" src="https://img.shields.io/badge/₿_DONATE_BITCOIN_(SEGWIT)-bc1qfpx0...yz3q-f7931a?style=for-the-badge&labelColor=1e1b33"></a>
  <a href="#donations"><img alt="Donate Solana" src="https://img.shields.io/badge/◎_DONATE_SOLANA_(SOL)-hR1Et7i2...Vqk6-14f195?style=for-the-badge&labelColor=1e1b33"></a>
</p>

<p>
  <a href="https://github.com/chewlord76/save-garage-jb-ps5/releases/latest/download/SaveGarage-JB-PS5-windows-x64.zip"><img alt="Windows ZIP" src="https://img.shields.io/badge/Windows_10%2F11-x64_ZIP-35c26d?style=flat-square&labelColor=302b50"></a>
  <a href="LICENSE"><img alt="License: GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-7d2569?style=flat-square&labelColor=302b50"></a>
  <img alt="100% Local LAN" src="https://img.shields.io/badge/Network-100%25_Local_LAN-35c26d?style=flat-square&labelColor=302b50">
  <img alt="PS5 Firmware" src="https://img.shields.io/badge/PS5_FW-%E2%89%A413.60_%2B_14.00%E2%80%9314.42-ff943c?style=flat-square&labelColor=302b50">
  <a href="#donations"><img alt="Support chewlord76" src="https://img.shields.io/badge/Support_JB--PS5_Maintainer-Crypto_Donations-f7931a?style=flat-square&labelColor=302b50"></a>
</p>

<p>
  <a href="#3-step-setup"><b>Setup</b></a> &nbsp;·&nbsp;
  <a href="#what-you-can-edit"><b>Features</b></a> &nbsp;·&nbsp;
  <a href="#screenshots"><b>Screenshots</b></a> &nbsp;·&nbsp;
  <a href="#pc-port-exports"><b>PC Ports</b></a> &nbsp;·&nbsp;
  <a href="#safety"><b>Safety</b></a> &nbsp;·&nbsp;
  <a href="#build-from-source"><b>Build</b></a> &nbsp;·&nbsp;
  <a href="#donations"><b>Donate</b></a>
</p>

</div>

<p align="center"><img src="assets/screens/editor-overview.png" alt="SaveGarage JB-PS5 editor overview" width="88%"></p>

> **Downloads:** Grab **`SaveGarage-JB-PS5-windows-x64.zip`**, **`SaveGarage-JB-PS5-android-arm64.apk`**, and **`savegarage-jb-ps5.elf`** from **[Releases](https://github.com/chewlord76/save-garage-jb-ps5/releases/latest)**.  
> **♥ Support the Fork (`chewlord76/save-garage-jb-ps5`):** Every feature is 100% free with zero paywalls. If this project saved you hours of FTP/transfer setup, consider tipping via **BTC** or **Solana** in **[#donations](#donations)**!

<details open>
<summary><b>♥ Quick Crypto Donations (BTC Taproot · BTC SegWit · Solana SOL)</b></summary>

```text
Bitcoin (Taproot):       bc1pheq3zy87g4lygwwmesyzc7muzk9wtrd3fne6u80sd94g4pr3kfgs9cyeyz
Bitcoin (Native SegWit): bc1qfpx0ufs4tkq5nlkcc9map69ytmtzztl96fyz3q
Solana (SOL):            hR1Et7i2ta7NTZpDMuxKwswFMvK6iqvmdPqNm3VVqk6
```

</details>

---

## 3-Step Setup

### 1. Start Payload Manager (or `elfldr`) on Your PS5
- **Auto-starts the ELF for you:** Just start **Payload Manager** (`:8084`) or **`elfldr`** (`:9021`) on your jailbroken PS5 — when you click **`Connect & Scan Saves`** in **Windows (`SaveGarage.exe`)** or **Android (`SaveGarage-JB-PS5-android-arm64.apk`)**, the app **automatically uploads and starts `savegarage-jb-ps5.elf`** if port `:9024` isn't running yet. *(You can still launch `savegarage-jb-ps5.elf` manually if you prefer.)*
- **One universal ELF** supports **FW `≤ 13.60` and `14.00–14.42`** *(built with official `ps5-payload-dev/sdk` `dfcd88c5` + `clang-18`; `13.60` & earlier paths unchanged; `14.23–14.42` not yet console-tested by the maintainer — works with [ElNino](https://github.com/BreadJS/elnino) on `14.00–14.42` with no `kstuff` or ShadowMount needed)*.

### 2. Connect & Open a Save
- **Windows:** Unzip **`SaveGarage-JB-PS5-windows-x64.zip`** and open **`SaveGarage.exe`**. **Android:** Install **`SaveGarage-JB-PS5-android-arm64.apk`** *(ported from [Billyym1/savegarage-apk.](https://github.com/Billyym1/savegarage-apk.) — full credit to Billyym1!)*.
- Enter your **PS5 IP** *(PS5 → Settings → Network → Connection Status)* and click **`Connect & Scan Saves`**.
- Click **`Load mission names`** *(load your GTA VI `keys.json` once if prompted)*, then click any slot. Your original save is **backed up automatically** before opening.

### 3. Edit & Send Back (or Export for PC)
- Edit money, cars, outfits, weapons, stats, cheats, missions, or teleport location.
- **Close GTA VI on your PS5** first so the game doesn't overwrite your slot from RAM.
- Pick your **Target PS5 slot**, tick the confirmation box, and click **`Send Save to PS5`** — or use the **PC Download** card to export for PC ports.

**Edited the save somewhere else?** Use **`Send a different save to PS5`** (on **1. Get Save** and **3. Send Back**): choose any GTA VI story save from your PC or Android phone (a decrypted `SARC####` / `memory.dat` under any file name, or a `.zip`), pick the PS5 slot, and send. The save goes in unmodified, without opening the editor, and the slot is backed up on your device and the PS5 first. To get a file for another editor, open your save and use **`Download Raw Save`** on **3. Send Back**.

*Tip: Want a new slot instead of overwriting an existing one? Save into an empty slot in GTA VI, close the game, click **`Refresh slots & mission names`**, and pick the new slot.*

---

## What's New in `v1.70.1`

- **Send a different save to PS5 (PR #2 by [CazymirTM](https://github.com/CazymirTM)):** Send any decrypted GTA VI story save (`SARC####`, `memory.dat`, or `.zip`, including Save Garage backups) straight into a PS5 slot from **1. Get Save** or **3. Send Back** without opening the editor. Both your PC/phone and PS5 slot are backed up first, and the save goes in unmodified.
- **Hardening & polish:** Bounded `decrypted_bundle.zip` extraction against oversized archives, empty-saves and invalid-index request guards, lock-protected send status state, Android progress-bar tracking for `jb-send-file`, and PC/Android device-aware wording.

## What's New in `v1.70.0`

- **Synced Step 2 features from upstream Save Garage `v1.70.0`** (while keeping Retail PS5 / Discord / VIP / Safety bloat out):
  - **Map builder (Experimental):** 3D stunt/race studio (`1,132` objects, `13` ready stunt maps, test drive, street-race ramps, share codes).
  - **New Wardrobe Studio:** `43` Police uniforms (`360+` pieces), `449` NPC hairstyles, `74` make-ups, `82` nail sets, `44` skin tones, `1,184` crowd NPC bodies, `My outfits`, and multi-outfit drawing-data fixes.
  - **Car Editor Studio & Homes:** Underglow, window/light tints & `176` model bulbs without imported 3D files, body paint & rim colours, `6` corrected Standout Vehicles + `84` liveries, police-spec customization, Jason's restored house + remove-homes option, and duplicate car.
  - **Completion, World & Story fixes:** Race trials, track races, magazine/poster scans, Season switcher, Days later (`+1–30`), no hunger/tiredness/fitness loss, stronger vest armour, Moses/Wyman/VCIA/Skunk Apeology/Buddy/Cellerica/Growler/Dumpster Lawyer fixes, **Hungarian** (17th language), and responsive folding Step 2 section bar.
- **Direct-LAN PS5 hardening:** Default-route NIC priority + virtual-adapter deprioritization in Wi-Fi radar, faster parallel TCP port sweep, and `12 s` startup health wait for Payload Manager cold starts (plus `v1.69.6` pure `clang-18` ELF & `8084`/`9021` auto port recovery).

---

## Why JB-PS5?

- **Direct LAN (`:9024`):** Your saves and `keys.json` never leave your home network.
- **No `elfldr` Required:** Runs straight from **Payload Manager** *(with optional `:9021` LAN deploy)*.
- **Native On-Console PFS Engine:** Mounts temporary copies only, rebuilds containers cleanly, and verifies by remounting before swapping.
- **Mission-Labeled Slots:** Shows `Manual save 1 (SARC0000) — Company Cars · <date>` instead of cryptic folder IDs.
- **Exclusively for Jailbroken PS5:** Built strictly for jailbroken PS5 consoles over direct LAN (`:9024`), with Retail PS5 Data Transfer mode removed.
- **Simple 3-Step UI:** `1. Get Save` → `2. Modify Save` → `3. Send Back` — no cluttered cloud steps in your way.

---

## Donations — Support the JB-PS5 Fork (`chewlord76`)

**SaveGarage JB-PS5 is 100% free, open-source, ad-free, and has zero paywalls.** Every feature — Windows Desktop App, Android APK, PS5 Payload ELF, 3D Studio, Wardrobe, and PC-Port Converters — is unlocked for everyone.

If this fork saved you time, helped rescue a save, or keeps your jailbroken PS5 workflow effortless, **tips directly support ongoing maintenance** (PS5 SDK updates across new jailbreak firmwares, Android APK builds, Payload Manager fixes, and release packaging). Scannable QR codes and 1-click copy buttons are also built into the app's **Support · Donate** panel!

### Direct Wallet Addresses (Copy-Ready)

| Coin / Network | Network Rule | Wallet Address |
|---|---|---|
| **Bitcoin (Taproot · `bc1p...`)** | Send **BTC only** on Bitcoin network | `bc1pheq3zy87g4lygwwmesyzc7muzk9wtrd3fne6u80sd94g4pr3kfgs9cyeyz` |
| **Bitcoin (Native SegWit · `bc1q...`)** | Send **BTC only** on Bitcoin network | `bc1qfpx0ufs4tkq5nlkcc9map69ytmtzztl96fyz3q` |
| **Solana (`SOL`)** | Send **SOL / SPL** on Solana network | `hR1Et7i2ta7NTZpDMuxKwswFMvK6iqvmdPqNm3VVqk6` |

**One-click plain text copy block:**

```text
Bitcoin (Taproot):       bc1pheq3zy87g4lygwwmesyzc7muzk9wtrd3fne6u80sd94g4pr3kfgs9cyeyz
Bitcoin (Native SegWit): bc1qfpx0ufs4tkq5nlkcc9map69ytmtzztl96fyz3q
Solana (SOL):            hR1Et7i2ta7NTZpDMuxKwswFMvK6iqvmdPqNm3VVqk6
```

> **Note:** Donations listed above go solely to **`chewlord76`** for maintaining `chewlord76/save-garage-jb-ps5` — not to NotHGM or upstream Save Garage.

<p align="center"><a href="#donations"><b>♥ Bookmark Donations</b></a> &nbsp;·&nbsp; <a href="https://github.com/chewlord76/save-garage-jb-ps5/releases/latest"><b>⬇ Download Latest Release</b></a></p>

---

## What You Can Edit

Story mode only. Every edit is clearly labeled **Tested on PS5**, **Experimental**, or **Can break your save**.

| Category | Highlights |
|---|---|
| **Money** | Bank (up to `$2,000,000` spendable tier), Family Savings, and cash (`$20,000`) for Lucia & Jason, plus BuckMe bank repair & experimental higher BuckMe tiers (`#774`). |
| **Garage & Car Editor Studio** | Add up to **40 vehicles** (163 cars/bikes, 328 with Experimental), parked-car **drive sets** (FWD/AWD/RWD, experimental), **Wyman's cars**, post-story safehouses (**Key Lento / Starlet Motel / Bayside / Y Hotel**, experimental), **Charred Toros** & **Rosebud's Speedo**, **94 plate designs** (bulk plate editor), trunks & loot bags, tracker removal, paint finishes, and full-screen 3D **Car Editor Studio** with parts merging, presets (`SGP3-`), and Undo/Redo. |
| **Police, Standout & Special** | **67 police/emergency/slicktop looks**, **55 standout builds**, **3 edition cars**, plus military/service vehicles like the **Rhino Tank**, **Brigade**, **'20 Marshall**, and **'92 Patriot**. |
| **3D Wardrobe & Outfits** | Full **3D Wardrobe** (up to HD+ textures), **Unlock all clothing for both**, **4,328+ buildable NPC clothes/chains**, hats/neckwear/watches/jewellery, body sliders, eye colours, tattoos, experimental fursuit colours, outfit editor, and `SG2-` share codes. |
| **Character Looks (Experimental)** | Mix hair, face & body across NPC looks (Mandy, Vicki, Sexyy Red, Valentina & more), whole looks with body & piercings (`#788`), body-code + look fixes, and one-click restore to their original look. |
| **Guns, Ammo & Consumables** | Refill every carried ammo type, add guns & weapon kits, preview **55 guns in 3D** with attachments, unlock finishes, and max consumables (Adrenaline, Zombix, Cigarettes, Cigars, Vapes, Manifesticks). |
| **Completion & Cheats** | Complete the full **100% checklist** (stunts, collectibles, gyms, robberies, hoops, shooting ranges, races, Bret's Target Decks, compendium), unlock all **62 story cheats**, re-offer missed events, and fix softlocks. |
| **Stats, World & Map** | 90 named stats, trophy counters, health/armour/vest, strength/cardio/focus levels & capacity bars, time of day, relationship, full **889-region map reveal**, and **2D/3D Teleport map** of Leonida. |
| **Languages & Themes** | **16 languages** (including RTL Arabic), Dark/Light/System themes, colour-vision accessibility modes, and scalable text. |

---

## Screenshots

<table>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/wardrobe-3d-outfit-editor.gif" alt="3D Wardrobe editor" width="100%"><br><b>3D Wardrobe:</b> try clothes on Lucia or Jason in real time.</td>
    <td width="50%" valign="top"><img src="assets/screens/garage-car-editor-studio.gif" alt="Car Editor Studio" width="100%"><br><b>Car Editor Studio:</b> paint, rims, parts, liveries & plates in 3D.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/garage-police-light-bar.gif" alt="Police 19 Buffalo preview" width="100%"><br><b>Police & Emergency:</b> patrol, slicktop & service looks with light bars.</td>
    <td width="50%" valign="top"><img src="assets/screens/editor-completion.gif" alt="Completion editor" width="100%"><br><b>100% Completion:</b> checklist, stunts, collectibles & cheats.</td>
  </tr>
</table>

<table>
  <tr>
    <td width="33%" valign="top"><img src="docs/media/100pct-completion.jpg" alt="100% completion on PS5" width="100%"><br><b>100.0% completion</b> on PS5</td>
    <td width="33%" valign="top"><img src="docs/media/money-2million.jpg" alt="$2M bank balance on PS5" width="100%"><br><b>$2,000,000</b> in the bank</td>
    <td width="33%" valign="top"><img src="docs/media/rhino-tank-ocean-drive.jpg" alt="Rhino Tank on Ocean Drive" width="100%"><br><b>Rhino Tank</b> on Ocean Drive</td>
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

## PC Port Exports

Step 3 includes **"DO YOU WANT TO DOWNLOAD THIS SAVE ON YOUR PC?"**, letting you export your edited PS5 save straight to PC builds:

| Button | Output | Best For |
|---|---|---|
| **Download for PC Ports (.zip)** | `ASAV v2` slot folder (`7952987A/saves/...`) | **VODKA**, **Whiplash**, and other Xbox-build GTA VI PC ports |
| **Download VIctory Import (.zip)** | Standalone import archive | **VIctory** (`F1 → IMPORT SAVE`) |
| **Download Raw Save** | Decrypted inner `JSAV` file | Backups & inspection (no `keys.json` needed) |

*Note: PC exports convert the save from PS5 (`ASAV v1`) to Xbox-build (`ASAV v2`) format once `keys.json` is loaded.*

---

## Safety

- **Read-only scanning & pulling:** Listing slots, peeking mission names, and opening saves **never touch** `/user/home/.../savedata_prospero/`. Mounting uses temporary copies under `/data/savegarage/tmp` only.
- **Automatic PC backups:** Every opened save writes an immutable timestamped ZIP (raw `sdimg_*` + decrypted bundle + SHA-256) on your PC first.
- **Guarded writes & PS5 backup:** Pushing requires explicit confirmation (`confirm_overwrite=1`), backs up the target slot to `/data/savegarage/backups/` on the PS5, rebuilds the PFS container, **remount-verifies** it, and swaps atomically via `rename()`.
- **Offline-safe update prompts:** Auto-download stays **off** by default. On startup the app performs a single read-only release check against `chewlord76/save-garage-jb-ps5` (plain `vX.Y.Z` tags so older EXEs detect updates too), and Step 1 flags outdated `savegarage-jb-ps5.elf` payloads running on the PS5.

<details>
<summary><b>Architecture & PS5 Payload HTTP API (port 9024)</b></summary>

```mermaid
flowchart LR
    PC["PC: SaveGarage JB-PS5\n(:7283)"] <-->|"LAN HTTP :9024"| ELF["PS5: savegarage-jb-ps5.elf\n(Payload Manager / opt. elfldr :9021)"]
    ELF -.->|"Read-only scan/copy"| SAVE["/user/home/<uid>/savedata_prospero/"]
    ELF -->|"Temp mount only"| TMP["/data/savegarage/tmp"]
    PC -->|"Immutable ZIP"| PCBAK["PC Backups"]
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
# Run PC app from source
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python engine/main.py --open

# Package standalone builds (requires PyInstaller)
scripts\build_windows.bat          # Windows → build_out/dist/SaveGarage/SaveGarage.exe
./scripts/build_linux.sh           # Linux

# Build PS5 payload (build ps5-payload-dev/sdk >= dfcd88c5 with clang-18 / lld-18)
git clone https://github.com/ps5-payload-dev/sdk.git /tmp/ps5-sdk-src
git -C /tmp/ps5-sdk-src checkout --detach dfcd88c5b30c6afd60a8ee771e46fef23e6a6aa0
make -C /tmp/ps5-sdk-src LLVM_CONFIG=llvm-config-18 DESTDIR=/tmp/ps5-payload-sdk install
cd ps5-payload && make PS5_PAYLOAD_SDK=/tmp/ps5-payload-sdk && python3 patch_fw_1423.py savegarage-jb-ps5.elf && cp savegarage-jb-ps5.elf ../assets/ps5/

# Build Android APK (credit: Billyym1/savegarage-apk.; requires JDK 17, Android SDK 34, Gradle 8.7)
python android/prepare_assets.py && cd android && gradle --no-daemon assembleDebug

# Quick tests & static check
python -m unittest tests.test_jb_ps5 -v
```

---

## Support the JB-PS5 Fork (`chewlord76`)

Found this useful? **[Grab the latest release](https://github.com/chewlord76/save-garage-jb-ps5/releases/latest)** or send a tip in **[#donations](#donations)** to fund ongoing PS5 firmware & Android updates:
- **Bitcoin (Taproot):** `bc1pheq3zy87g4lygwwmesyzc7muzk9wtrd3fne6u80sd94g4pr3kfgs9cyeyz`
- **Bitcoin (Native SegWit):** `bc1qfpx0ufs4tkq5nlkcc9map69ytmtzztl96fyz3q`
- **Solana (SOL):** `hR1Et7i2ta7NTZpDMuxKwswFMvK6iqvmdPqNm3VVqk6`

---

## Licence & Attribution

Licensed under **GNU GPL v3.0** — see [LICENSE](LICENSE), [NOTICE](NOTICE), and [CREDITS.md](CREDITS.md). Game artwork and data are `(c) Rockstar Games / Take-Two Interactive` (fan-made tool, not endorsed).

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage). This is an unofficial modified version built for direct-LAN jailbroken PS5 consoles and is not made, checked, or supported by NotHGM.
