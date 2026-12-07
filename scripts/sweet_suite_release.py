"""Publish only desktop artifacts verified by the release workflow."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen


REPO = "MichaelBrandonFalk/CussBuster2000"
APP_ID = "cussbuster2000"
NAME = "Cuss Buster 2000"
MANIFEST = "sweet-suite-release.json"
VERSION_PATTERN = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"


def assets(version):
    return {
        ("macos", "arm64", "zip"): "CussBuster2000-macos-arm64.zip",
        ("macos", "x64", "zip"): "CussBuster2000-macos-intel.zip",
        ("windows", "x64", "zip"): "CussBuster2000-windows-x64.zip",
        ("linux", "x64", "deb"): f"cussbuster2000_{version}_amd64.deb",
        ("linux", "x64", "tar.gz"): "CussBuster2000-linux-x64.tar.gz",
    }


def url(tag, filename):
    return f"https://github.com/{REPO}/releases/download/{tag}/{filename}"


def public_download(address, method="GET"):
    response = urlopen(Request(address, method=method), timeout=90)
    if response.status != 200 or not response.url.startswith("https://"):
        response.close()
        raise ValueError(f"Expected a public HTTPS download for {address}")
    return response


def gh_json(*args):
    return json.loads(subprocess.check_output(["gh", "api", *args]))


def envelope(records):
    return {"schemaVersion": 1, "appId": APP_ID, "name": NAME, "downloads": records}


def validate(manifest):
    if set(manifest) != set(envelope([])) or manifest != envelope(manifest["downloads"]):
        raise ValueError("Invalid Sweet Suite manifest header")
    seen = set()
    for row in manifest["downloads"]:
        if set(row) != {"version", "os", "arch", "format", "url", "sha256"}:
            raise ValueError(f"Invalid download fields: {row}")
        version = row["version"]
        key = (row["os"], row["arch"], row["format"])
        if not re.fullmatch(VERSION_PATTERN, version) or version == "0.0.0" or key in seen:
            raise ValueError(f"Invalid version or duplicate download: {row}")
        if row["url"] != url(f"v{version}", assets(version)[key]) or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]):
            raise ValueError(f"Invalid download URL or digest: {row}")
        seen.add(key)
    return manifest


def write_manifest(path, records):
    payload = json.dumps(envelope(records), indent=2) + "\n"
    validate(json.loads(payload))
    path.write_text(payload, encoding="utf-8")


def build_release_manifest():
    from package_metadata import VERSION

    tag = f"v{VERSION}"
    if os.environ["GITHUB_REF_NAME"] != tag:
        raise ValueError(f"Release tag must be {tag}")
    records = []
    for (os_name, arch, fmt), filename in assets(VERSION).items():
        address = url(tag, filename)
        with public_download(address) as download, (Path("verified") / filename).open("rb") as verified:
            digest = hashlib.file_digest(download, "sha256").hexdigest()
            if digest != hashlib.file_digest(verified, "sha256").hexdigest():
                raise ValueError(f"Published bytes differ from the verified build: {filename}")
        records.append(dict(version=VERSION, os=os_name, arch=arch, format=fmt, url=address, sha256=digest))
    write_manifest(Path(MANIFEST), records)


def stage_pages_manifest():
    latest = {}
    release_assets = {}
    for page in gh_json(f"repos/{REPO}/releases?per_page=100", "--paginate", "--slurp"):
        for release in page:
            if release["draft"] or release["prerelease"]:
                continue
            tag = release["tag_name"]
            if not re.fullmatch(f"v{VERSION_PATTERN}", tag):
                continue
            published = {asset["browser_download_url"]: asset for asset in release["assets"]}
            release_assets.update(published)
            address = url(tag, MANIFEST)
            if address not in published:
                continue
            with public_download(address) as download:
                manifest = validate(json.load(download))
            for row in manifest["downloads"]:
                key = (row["os"], row["arch"], row["format"])
                version = tuple(map(int, row["version"].split(".")))
                if key not in latest or version > latest[key][0]:
                    latest[key] = (version, row)

    records = [row for _, row in latest.values()]
    for row in records:
        asset = release_assets[row["url"]]
        if asset["state"] != "uploaded" or asset.get("digest") != f"sha256:{row['sha256']}":
            raise ValueError(f"Release asset digest mismatch: {row['url']}")
        with public_download(row["url"], method="HEAD"):
            pass
    if records:
        write_manifest(Path("site") / MANIFEST, records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("release", "pages"))
    args = parser.parse_args()
    if args.mode == "release":
        build_release_manifest()
    else:
        stage_pages_manifest()
