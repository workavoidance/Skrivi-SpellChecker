# Skrivi Rett: portable local test

Extract the complete folder to a writable Windows 11 x64 disk or USB drive, then double-click **SkriviRett.exe**. Keep the EXE, portable.flag and all subfolders together. No installer, separate Python setup or first-run model download is required.

Models and preferences live in **data/** beside the executable. Move the whole folder to keep them. Close the app before moving or unplugging it. Existing installed-app settings and personal word lists are not imported. A slow USB drive may increase startup/model loading time. This test package is unsigned; existing signed engine files retain their signatures.

Includes NorBERT3 Small, Nuspell, the existing dictionary indexes and a complete isolated Python 3.12 runtime. Portable read-aloud uses bundled Talesyntese instead of the installed Windows voice. Dictionary redistribution clearance remains unresolved: this is a local evaluation bundle, not a public release.

Automatic Windows startup is disabled in portable speech-app builds. The apps still use normal Windows audio/input services and temporary operating-system facilities; this is not a claim of leaving no OS traces. Use a supported PC with enough RAM; initial validation targets this Windows 11 x64 machine. A separate clean-PC test is still required.

Updates: preserve your data folder and replace only the application files according to a future portable update procedure. Do not overwrite your data with the empty preferences from another copy. No updater or installer is run automatically.

## Build provenance

Task worktree: portable-rett-20261204; parent source commit: 86e6c0a. This isolated worktree exists to package and validate the portable edition while preserving the integration checkout and its local changes. package.json records the exact source commit and every supplied file hash. Build evidence stays under ignored build/portable-evidence. Existing cached model/runtime inputs are copied and hash-checked, never modified or downloaded by the builder.

## Build

Use a dedicated Python 3.14 build environment with PySide6 Essentials 6.11.2 and PyInstaller 6.22.2. Snakk uses requirements-portable.txt; Lytt additionally requires langdetect 1.0.9. Commit all source changes first. The destination must not exist.

```powershell
python tools/build_portable.py --cache C:/path/to/Skrivi --python-base C:/path/to/Python312 --speech-library C:/path/to/SkriviTTS --speech-source C:/path/to/Skrivi-TTS --output dist/Skrivi-Rett-Portable
```

Keep generated bundles, evidence and archives out of Git. Validate the executable after moving the complete folder, with host cache paths redirected to empty directories.

Windows eSpeak data lookup uses an ASCII short path when available. If a drive does not supply one, place the folder in a path using English letters, such as D:/Skrivi. The app reports this requirement instead of silently using another cache.
