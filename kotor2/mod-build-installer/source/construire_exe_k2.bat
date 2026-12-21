@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title Construction de l'installateur KOTOR 2 multilingue

echo ============================================================
echo  Construction de Installateur_K2.exe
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
rem que les antivirus soupconnent. Pour le changer : installer_chargeur_perso.bat (dossier K1).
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
    echo ERREUR : lance d'abord installer_chargeur_perso.bat ^(dossier de l'installateur K1^).
    goto :echec
)

echo.
echo [2/3] Compilation de installateur_k2.py...
rmdir /s /q "dist\Installateur_K2" 2>nul
del /q "dist\Installateur_K2.exe" 2>nul
py -V:3.13 -m PyInstaller --onedir --windowed --name Installateur_K2 ^
   --collect-all pykotor --paths . --hidden-import gui_k2 --hidden-import jeu_k2 --hidden-import assistant --hidden-import reconnaissance --hidden-import langue --hidden-import langue_textes --hidden-import gff_brut --hidden-import PIL._tkinter_finder --noconfirm installateur_k2.py
if not exist "dist\Installateur_K2\Installateur_K2.exe" (
    echo ERREUR pendant la compilation.
    goto :echec
)

echo.
echo [3/3] Rangement...
rmdir /s /q "Installateur_K2" 2>nul
if exist "Installateur_K2" (
    echo ERREUR : l'ancien dossier Installateur_K2 n'a pas pu etre supprime.
    echo Fermez l'installateur et toute fenetre ouverte sur ce dossier, puis relancez.
    goto :echec
)
move "dist\Installateur_K2" "Installateur_K2" >nul
rmdir /s /q dist 2>nul
mkdir "Installateur_K2\donnees" 2>nul
copy /y "donnees\manifeste_k2.json" "Installateur_K2\donnees\" >nul
copy /y "donnees\tslrcm_k2.json" "Installateur_K2\donnees\" >nul
copy /y "donnees\cleanlist_k2.txt" "Installateur_K2\donnees\" >nul
copy /y "donnees\fond_installateur_k2.jpg" "Installateur_K2\donnees\" >nul
copy /y "donnees\vignette_nouvelle_exilee.jpg" "Installateur_K2\donnees\" >nul
rem comme pour K1 depuis la v1.4, les packs de traduction des mods (TradFR, TradDE...) ne sont plus
rem integres : le joueur les telecharge sur leur page Deadly Stream, comme les autres mods
rem notices (a ecrire)
if exist "LISEZMOI.txt" copy /y "LISEZMOI.txt" "Installateur_K2\" >nul
if exist "README_EN.txt" copy /y "README_EN.txt" "Installateur_K2\" >nul
if exist "LIESMICH.txt" copy /y "LIESMICH.txt" "Installateur_K2\" >nul
if exist "LEGGIMI.txt" copy /y "LEGGIMI.txt" "Installateur_K2\" >nul
if exist "LEEME.txt" copy /y "LEEME.txt" "Installateur_K2\" >nul
for %%F in (manifeste_k2.json tslrcm_k2.json cleanlist_k2.txt fond_installateur_k2.jpg vignette_nouvelle_exilee.jpg) do (
    if not exist "Installateur_K2\donnees\%%F" (
        echo ERREUR : %%F non copie a cote de l'installateur.
        goto :echec
    )
)
rmdir /s /q build 2>nul
del /q Installateur_K2.spec 2>nul

echo.
echo ============================================================
echo  Termine : dossier Installateur_K2 cree (Installateur_K2.exe dedans).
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
