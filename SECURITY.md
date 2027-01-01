# Security Policy

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security or privacy vulnerabilities.

Instead, report them privately using GitHub Private Vulnerability Reporting on this repository:
**[Report a security vulnerability](https://github.com/chewlord76/save-garage-jb-ps5/security/advisories/new)**

*(If private reporting is not enabled yet on this repository, open a short issue saying only "Private security contact
needed" with **no** exploit details, save data, or logs.)*

Include:
- the version of **SaveGarage JB-PS5** (Windows, Android APK, and/or `savegarage-jb-ps5.elf`);
- the PS5 firmware and jailbreak/loader setup;
- clear steps to reproduce.

## What Counts as a Security Issue

**SaveGarage JB-PS5** runs locally on your PC or Android phone and communicates directly with `savegarage-jb-ps5.elf`
on your jailbroken PS5 over LAN (port `:9024`, optional loader deploy via `:8084` / `:9021`). Examples include:

- unintended exposure of the local web UI, API, save backups, or `keys.json` to other devices;
- path traversal or archive-handling bugs (e.g. crafted `.zip` or save files writing outside app/backup folders);
- bypassing overwrite confirmation or pre-overwrite backups in `savegarage-jb-ps5.elf` or `/api/jb-ps5/*`;
- sending saves, `keys.json`, or account IDs off your local network;
- update-check or payload-deploy vulnerabilities.

## Supported Versions

Only the **latest release** (`chewlord76/save-garage-jb-ps5/releases/latest`) receives security and bug fixes.
Auto-download is **off by default** — the app performs a single read-only release check on startup and prompts before
updating.

## Official Downloads & Verification

Download **SaveGarage JB-PS5** **only** from
**[github.com/chewlord76/save-garage-jb-ps5/releases](https://github.com/chewlord76/save-garage-jb-ps5/releases)**
and verify downloads against the release's **`SHA256SUMS.txt`**.

*Note: This repository (`chewlord76/save-garage-jb-ps5`) is an unofficial modified fork of Save Garage by NotHGM
(https://github.com/NotHGM/save-garage) and is maintained independently — do not send JB-PS5 fork security reports to
upstream.*
