# Cuss Buster 2000

Portable rebuild of the original `Cuss Buster 2000` app so the repo can ship in four ways:

- A downloadable macOS app for Apple Silicon
- A downloadable macOS app for Intel Macs
- A downloadable Windows executable
- A browser-based checker on GitHub Pages

## What It Does

- Reads `.srt` and `.vtt` subtitle files
- Scans lines against the built-in flagged phrase list from the original app
- Shows each match with timecode and masked context
- Generates a text report

## Project Layout

- `Contents/`: legacy packaged macOS app bundle kept for historical reference
- `src/cussbuster2000/`: shared Python source
- `site/`: static browser-based checker for GitHub Pages
- `.github/workflows/`: Pages deployment and three-platform release automation
- `scripts/`: local packaging helpers for macOS and Windows

## Local Python Usage

Run a scan and print the report:

```bash
PYTHONPATH=src python -m cussbuster2000 path/to/file.srt
```

Launch the desktop GUI:

```bash
PYTHONPATH=src python -m cussbuster2000 --gui
```

## GitHub Pages

The browser version runs fully client-side. Subtitle files stay in the browser.

Pushes to `main` deploy the `site/` directory through `.github/workflows/pages.yml`.

## Downloadable Releases

The release workflow builds:

- `CussBuster2000-macos-arm64.zip`
- `CussBuster2000-macos-intel.zip`
- `CussBuster2000-windows-x64.zip`

The macOS downloads are unsigned and not notarized, so some users will need to allow the app manually on first launch.

To publish a new release:

1. Push the repo to GitHub.
2. Create a tag like `v1.0.0` and push it.
3. The release workflow will attach zipped macOS Apple Silicon, macOS Intel, and Windows builds to the GitHub release.

