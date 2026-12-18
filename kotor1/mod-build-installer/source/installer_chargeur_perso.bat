@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title Chargeur PyInstaller personnel (installation unique)

echo ============================================================
echo  Chargeur PyInstaller personnel - a lancer UNE fois
echo ============================================================
echo  1. Installe les outils de compilation gratuits de Microsoft
echo     (Visual Studio 2022 Build Tools, C++) : plusieurs Go,
echo     Windows demandera une autorisation administrateur.
echo  2. Reinstalle PyInstaller en compilant son chargeur sur ce PC.
echo  3. Note l'empreinte du nouveau chargeur (chargeur_perso.txt).
echo.
pause

echo.
echo [1/3] Outils de compilation Microsoft (C++)...
winget install --id Microsoft.VisualStudio.2022.BuildTools -e --accept-package-agreements --accept-source-agreements --override "--passive --wait --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
echo (Si winget indique que le produit est deja installe, c'est normal.)

echo.
echo [2/3] Recompilation de PyInstaller et de son chargeur (plusieurs minutes)...
py -V:3.13 -m pip uninstall -y pyinstaller
py -V:3.13 -m pip cache remove pyinstaller
set PYINSTALLER_COMPILE_BOOTLOADER=1
py -V:3.13 -m pip install --verbose --no-binary=PyInstaller PyInstaller > chargeur_perso_log.txt 2>&1
py -V:3.13 -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo ERREUR : PyInstaller ne s'est pas installe. Envoie chargeur_perso_log.txt a Claude.
    goto :echec
)

echo.
echo [3/3] Empreinte du chargeur...
py -V:3.13 verif_chargeur.py noter
if errorlevel 1 goto :echec

echo.
echo ============================================================
echo  Termine. Relance maintenant construire_exe.bat.
echo ============================================================
pause
popd
exit /b 0

:echec
echo.
echo ============================================================
echo  ECHEC. Envoie une capture et chargeur_perso_log.txt a Claude.
echo ============================================================
pause
popd
exit /b 1
