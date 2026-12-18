@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title Construction de l'installateur KOTOR 1 multilingue

echo ============================================================
echo  Construction de Installateur_K1.exe
echo ============================================================
echo.

where py >nul 2>nul
if errorlevel 1 (
    echo ERREUR : Python est introuvable. Redemarre le PC puis relance ce fichier.
    goto :echec
)

echo [0/3] Python 3.13 pour la compilation (sans toucher a la 3.15)...
py install 3.13
del /q _test313.txt 2>nul
py -V:3.13 -c "open('_test313.txt','w').write('ok')"
if not exist _test313.txt (
    echo ERREUR : Python 3.13 ne repond pas.
    goto :echec
)
del /q _test313.txt

echo.
echo [1/3] Installation des outils (PyKotor ; PyInstaller deja installe avec le chargeur perso)...
rem PyInstaller n'est plus mis a jour ici : une mise a jour remettrait le chargeur standard,
rem que les antivirus soupconnent. Pour le changer : installer_chargeur_perso.bat.
py -V:3.13 -m pip install --upgrade pip pykotor py7zr pillow
del /q _testoutils.txt 2>nul
py -V:3.13 -c "import PyInstaller, pykotor, py7zr, PIL.ImageTk; open('_testoutils.txt','w').write('ok')"
if not exist _testoutils.txt (
    echo ERREUR : les outils ne se sont pas installes.
    goto :echec
)
del /q _testoutils.txt
py -V:3.13 verif_chargeur.py verifier
if errorlevel 1 (
    echo ERREUR : lance d'abord installer_chargeur_perso.bat ^(chargeur PyInstaller personnel^).
    goto :echec
)

echo.
echo [2/3] Compilation de installateur_k1.py...
rmdir /s /q "dist\Installateur_K1" 2>nul
del /q "dist\Installateur_K1.exe" 2>nul
py -V:3.13 -m PyInstaller --onedir --windowed --name Installateur_K1 ^
   --collect-all pykotor --paths . --hidden-import gui_k1 --hidden-import assistant --hidden-import reconnaissance --hidden-import langue --hidden-import langue_textes --hidden-import PIL._tkinter_finder --noconfirm installateur_k1.py
if not exist "dist\Installateur_K1\Installateur_K1.exe" (
    echo ERREUR pendant la compilation.
    goto :echec
)

echo.
echo [3/3] Rangement...
rmdir /s /q "Installateur_K1" 2>nul
if exist "Installateur_K1" (
    echo ERREUR : l'ancien dossier Installateur_K1 n'a pas pu etre supprime.
    echo Fermez l'installateur et toute fenetre ouverte sur ce dossier, puis relancez.
    goto :echec
)
move "dist\Installateur_K1" "Installateur_K1" >nul
rmdir /s /q dist 2>nul
mkdir "Installateur_K1\donnees" 2>nul
copy /y "manifeste_k1.json" "Installateur_K1\donnees\" >nul
copy /y "LISEZMOI.txt" "Installateur_K1\" >nul
copy /y "README_EN.txt" "Installateur_K1\" >nul
copy /y "LIESMICH.txt" "Installateur_K1\" >nul
rem depuis la v1.4, les packs de traduction des mods (TradFR, TradDE...) ne sont plus integres :
rem le joueur les telecharge sur leur page Deadly Stream, comme les autres mods
copy /y "donnees\fond_installateur.jpg" "Installateur_K1\donnees\" >nul
if not exist "Installateur_K1\donnees\manifeste_k1.json" (
    echo ERREUR : manifeste non copie a cote de l'installateur.
    goto :echec
)
rmdir /s /q build 2>nul
del /q Installateur_K1.spec 2>nul

echo.
echo ============================================================
echo  Termine : dossier Installateur_K1 cree (Installateur_K1.exe dedans).
echo ============================================================
pause
popd
exit /b 0

:echec
echo.
echo ============================================================
echo  ECHEC : rien n'a ete construit. Envoie une capture a Claude.
echo ============================================================
pause
popd
exit /b 1
