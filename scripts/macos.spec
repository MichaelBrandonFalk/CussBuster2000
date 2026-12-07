from pathlib import Path
import runpy

metadata = runpy.run_path(str(Path(SPECPATH) / "package_metadata.py"))
root = metadata["ROOT"]
name = metadata["NAME"]
version = metadata["VERSION"]
analysis = Analysis(
    [str(root / "app.py")],
    pathex=[str(root / "src")],
    datas=[(str(root / "src/cussbuster2000/assets/*.png"), "cussbuster2000/assets")],
)
exe = EXE(PYZ(analysis.pure), analysis.scripts, [], exclude_binaries=True, name=name, console=False)
coll = COLLECT(exe, analysis.binaries, analysis.datas, name=name)
app = BUNDLE(
    coll, name=f"{name}.app", icon=str(root / "assets/CussBuster2000.icns"),
    bundle_identifier=metadata["MAC_ID"], version=version,
    info_plist={"CFBundleVersion": version},
)
