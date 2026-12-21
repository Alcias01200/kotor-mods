# KOTOR 2 Mod Build Installer

Installs the 150+ mods of the Neocities guide in order, on an English, French, German, Italian or Spanish game.

**Download:** [Deadly Stream page](https://deadlystream.com/files/file/3232-kotor-2-mod-build-installer-en-fr-de-it-es/)

![The list of mods](images/mods.jpg)

The installer sets up the mod build of the [Neocities guide](https://kotor.neocities.org/modding/mod_builds/k2/full) in the guide's order. It contains no mod: it opens the download pages, recognises the archives in the folder you choose by their content, and installs everything in order with HoloPatcher.

- Choices preselected as in the guide, and every option can be changed.
- Mod dialogue that also works for a female Exile, in every language.
- Optional extras, such as [New Exile](../new-exile), an extra female face for the Exile.
- Interface in English, French, German, Italian and Spanish.
- Every replaced file is backed up, and a full log is written in the game folder.

![The choices page](images/choices.jpg)

## Source code

The program is written in Python 3.13 with a Tkinter interface. It relies on [PyKotor](https://github.com/OpenKotOR/PyKotor) (LGPL-3.0) and is packed with PyInstaller. The comments in the code are in French. `source/construire_exe_k2.bat` builds the program. It expects a locally compiled PyInstaller loader, prepared with `installer_chargeur_perso.bat` from the [KOTOR 1 installer](../../kotor1/mod-build-installer/source).

## Credits

- Guide and build order: Snigaroo and JCarter426 (KOTOR Community Portal).
- TSLRCM: zbyl2, DarthStoney, Hassat Hunter and VarsityPuppet. 3C-FD Patcher: J.
- Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0), TSLPatcher (stoffe, Fair Strides).
- Spanish translation pack review: plampa.
- Testing and review: The_Chaser_One and PoopaPapaPalpatine.
- Installer by Alcias01200, made with the help of Claude (Anthropic AI). Background image designed by Alcias01200, generated with Microsoft Designer and Google Gemini (AI), upscaled with Real-ESRGAN.

## En français

Installe dans l'ordre les plus de 150 mods du guide Neocities, sur un jeu anglais, français, allemand, italien ou espagnol. L'installateur ne contient aucun mod. Notice complète : [LISEZMOI.txt](source/LISEZMOI.txt).

*[Back to the list](../../README.md)*
