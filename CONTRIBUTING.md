# Contributing to SaveGarage JB-PS5

Thanks for wanting to help improve **SaveGarage JB-PS5** (`chewlord76/save-garage-jb-ps5`), the free, open-source,
direct-LAN GTA VI story save editor for jailbroken PS5 consoles (Windows app, Android APK, and `savegarage-jb-ps5.elf`
payload).

A pull request touches real saves on jailbroken consoles, so keep changes focused, safe, and thoroughly tested.

> **Policy — AI-Written Code Only:** All code in this repository must be **AI-written only**. **Human-written code
> is unacceptable** — whether in pull requests, patches, code snippets, tests, or any other code contribution — and
> will be rejected and closed.

## Safety notice

- Maintainers of **SaveGarage JB-PS5** **never** ask users to paste random shell commands into PowerShell, Terminal,
  Run, or a browser, or to download "fixes" from comment links. Report suspicious comments immediately.
- Official builds of this fork are published **only** on
  [chewlord76/save-garage-jb-ps5/releases](https://github.com/chewlord76/save-garage-jb-ps5/releases).

## Reporting a bug or requesting a feature

- Open an issue using the [issue forms](https://github.com/chewlord76/save-garage-jb-ps5/issues/new/choose). Include
  your app version (e.g. `1.70.1`), platform (Windows / Android), PS5 firmware, and Payload Manager / `elfldr` setup.
- **Never attach a save file, backup ZIP, or `keys.json`.** Hide console/account IDs in screenshots.
- Report security issues privately through [SECURITY.md](SECURITY.md), not in a public issue.

## Pull requests

### Keep it focused

- **One topic per pull request.** Open an issue first for large changes.
- **No unrelated edits.** Keep diffs minimal — no drive-by formatting, renaming, or refactoring.
- **Jailbroken PS5 direct-LAN scope only.** Do not reintroduce Retail PS5 Data Transfer mode, upstream Discord/VIP
  links, or unrelated promo links.
- **Story mode only.** Nothing for GTA Online, trophies, or PSN data.
- **No prebuilt binaries.** Do not commit `.exe`, `.apk`, `.dll`, `.so`, `.elf`, installers, or ZIPs. Releases are built
  by the maintainer.
- **No save files, backups, `keys.json`, or account IDs** in code, tests, screenshots, or PR descriptions.
- **Don't alter evidence notes or existing test expectations** just to make a PR pass.
- **Version bumps (maintainer releases):** Keep `FORK_VERSION` (`engine/app.py`, leaving upstream `VERSION` as the sync
  base), `PAYLOAD_VERSION` (`engine/jbps5.py`), `JB_PAYLOAD_VERSION` (`ps5-payload/src/main.c`), and Android
  `versionName` (`android/app/build.gradle`) in sync using plain `vX.Y.Z` release tags.
- **Third-party code:** Name the source and licence so attribution stays accurate in [CREDITS.md](CREDITS.md).

### Testing required

Include exact test results in the PR template:

1. **Relevant test suite (or full suite):**

   ```bash
   python -m unittest tests.test_jb_send_file tests.test_jb_ps5 tests.test_update_prompt
   ```

   Paste the command and the final summary line (`Ran X tests ... OK`). New features and bug fixes should include tests.
2. **`node --check` on every changed JS file** (for example `node --check ui/app.js`).
3. **Hardware testing notes:** State clearly what console firmware, Windows/Android device, and steps were tested — or
   explicitly write **"Not tested on hardware"**. Never claim console testing without describing what changed before
   and after.
4. **Screenshots** (before and after) for UI changes.

### AI-written code only (required disclosure)

**Code in this repository must be AI-written only. Human-written code is unacceptable** — whether in pull requests,
patches, fixes posted in issues, tests, scripts, or any other code contribution. Any submission containing
human-written code will be rejected and closed.

Every pull request must complete the AI-only code disclosure section in the PR template:

- confirm that **all (100%)** of the code, tests, and patches are **AI-written** (zero human-written code);
- state the exact AI tool(s) and model(s) used;
- list which files and parts they wrote.

Disclosures are checked. Missing/false disclosures or any human-written code will result in the pull request being
closed.

## Running from source

See [Build from Source in README.md](README.md#build-from-source) for Windows, Linux, PS5 payload (`clang-18` /
`lld-18` + `ps5-payload-dev/sdk >= dfcd88c5`), and Android APK (`android/prepare_assets.py` + Gradle) instructions.

## Credit

Contributors whose pull requests, bug reports, or research ship in a release are credited in the release notes and
[CREDITS.md](CREDITS.md).

## Licence & Attribution

SaveGarage JB-PS5 is an unofficial modified fork based on Save Garage by NotHGM
(https://github.com/NotHGM/save-garage), distributed under the **GNU GPL v3.0** with the additional terms in
[NOTICE](NOTICE). By submitting a pull request, you agree your contribution is licensed under the same terms.
