"""Derive native build metadata from pyproject.toml (Python 3.11+)."""

import argparse
import json
from pathlib import Path
import re
import tomllib


ROOT = Path(__file__).resolve().parents[1]
APP_ID = "cussbuster2000"
NAME = "Cuss Buster 2000"
MAC_ID = "org.brandonfalk.SrtProfanityChecker"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", VERSION):
    raise ValueError(f"Expected a MAJOR.MINOR.PATCH version, got {VERSION}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("version", "portable", "windows"))
    parser.add_argument("path", nargs="?", type=Path)
    args = parser.parse_args()
    if args.kind == "version":
        print(VERSION)
    elif args.kind == "portable":
        args.path.write_text(json.dumps({"appId": APP_ID, "version": VERSION}) + "\n", encoding="utf-8")
    elif args.kind == "windows":
        parts = tuple(map(int, VERSION.split("."))) + (0,)
        args.path.write_text(
            f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={parts}, prodvers={parts}, mask=0x3f,
                    flags=0, OS=0x40004, fileType=1, subtype=0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('FileDescription', '{NAME}'),
      StringStruct('FileVersion', '{VERSION}'),
      StringStruct('InternalName', '{APP_ID}'),
      StringStruct('OriginalFilename', '{NAME}.exe'),
      StringStruct('ProductName', '{NAME}'),
      StringStruct('ProductVersion', '{VERSION}')
    ])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
""",
            encoding="utf-8",
        )
if __name__ == "__main__":
    main()
