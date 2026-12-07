@echo off
setlocal

python -m pip install pyinstaller || exit /b 1
if not exist build mkdir build
python scripts\package_metadata.py windows build\windows-version.txt || exit /b 1
python -m PyInstaller --noconfirm --windowed --onefile --name "Cuss Buster 2000" --icon assets\CussBuster2000.ico --version-file build\windows-version.txt --add-data "src\cussbuster2000\assets\cussbuster-2000-icon-256.png:cussbuster2000/assets" --paths src app.py || exit /b 1
python scripts\package_metadata.py portable dist\app-version.json || exit /b 1

powershell -Command "$ErrorActionPreference = 'Stop'; Compress-Archive -Path 'dist/Cuss Buster 2000.exe','dist/app-version.json' -DestinationPath 'dist/CussBuster2000-windows-x64.zip' -Force" || exit /b 1
echo Windows build created in dist\CussBuster2000-windows-x64.zip
