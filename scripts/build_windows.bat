@echo off
setlocal

python -m pip install --upgrade pip
pip install pyinstaller
pyinstaller --noconfirm --windowed --onefile --name "Cuss Buster 2000" --paths src app.py

powershell -Command "Compress-Archive -Path 'dist/Cuss Buster 2000.exe' -DestinationPath 'dist/CussBuster2000-windows-x64.zip' -Force"
echo Windows build created in dist\CussBuster2000-windows-x64.zip
