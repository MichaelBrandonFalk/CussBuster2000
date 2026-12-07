# Cuss Buster 2000

Portable rebuild of the original `Cuss Buster 2000` app so the repo can ship in six ways:

- A downloadable macOS app for Apple Silicon
- A downloadable macOS app for Intel Macs
- A downloadable Windows executable
- A Linux Mint `.deb` installer
- A portable Linux Mint archive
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
- `.github/workflows/`: Pages deployment and cross-platform release automation
- `scripts/`: local packaging helpers for macOS, Windows, and Linux Mint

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
- `cussbuster2000_1.0.3_amd64.deb`
- `CussBuster2000-linux-x64.tar.gz`

The macOS downloads are unsigned and not notarized, so some users will need to allow the app manually on first launch.

On Linux Mint, install the `.deb` with Software Manager or:

```bash
sudo apt install ./cussbuster2000_1.0.3_amd64.deb
```

The portable archive can run without administrator access. Extract it, open the
folder, and run `./cussbuster2000`. Run `./install.sh` to add it to the Mint
application menu for the current user.

To publish a new release:

1. Update the version in `pyproject.toml` and push the change.
2. Push a matching tag, for example `v1.0.4` for version `1.0.4`.
3. The release workflow verifies the packages and attaches them to the GitHub release. It hashes the public downloads and attaches the verified Sweet Suite manifest. GitHub Pages publishes the latest verified record for each desktop build.

The Sweet Suite app ID is `cussbuster2000`. The manifest is published at
[sweet-suite-release.json](https://michaelbrandonfalk.github.io/CussBuster2000/sweet-suite-release.json).

- macOS ships as `Cuss Buster 2000.app` with bundle ID `org.brandonfalk.SrtProfanityChecker`. Older PyInstaller releases used `Cuss Buster 2000` as the bundle ID. The original bundle used the display name `Srt Profanity Checker`.
- Windows ships `Cuss Buster 2000.exe` and `app-version.json` at the ZIP root. Detect it through the executable's product metadata or the sidecar. The portable package has no uninstall registry entry.
- Linux retains the DEB package name `cussbuster2000` and the menu name `Cuss Buster 2000`. The portable archive includes `app/app-version.json` beside the binary. The optional per-user install copies both into `~/.local/opt/cussbuster2000/app/`. The DEB exposes its version through dpkg.

