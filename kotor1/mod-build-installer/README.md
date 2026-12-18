# KOTOR 1 Mod Build Installer

Installs the 180+ mods of the Neocities guide in order.

**Download:** [Deadly Stream page](https://deadlystream.com/files/file/3204-kotor-1-mod-build-installer-neocities-guide/)

The installer sets up the mod build of the [Neocities guide](https://kotor.neocities.org/modding/mod_builds/k1/full) in the guide's order. It contains no mod: it opens the download pages, recognises the archives by their content, and installs everything in order with HoloPatcher.

- Choices preselected as in the guide, and every option can be changed.
- Translation packs, HD cutscenes and KMRP handled for you.
- Interface in English, French, German, Spanish and Italian.

## Source code

The program is written in Python 3.13 with a Tkinter interface. It relies on [PyKotor](https://github.com/th3w1zard1/PyKotor) (LGPL-3.0) and is packed with PyInstaller. The comments in the code are in French. This is the working copy: it can be slightly ahead of the published version 1.5.2. `installer_chargeur_perso.bat` prepares PyInstaller once, then `construire_exe.bat` builds the program.

## Credits

- Guide and build order: KOTOR Community Portal.
- Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0). KMRP: KOTOR Modern Restoration Patch.
- Every mod is credited by the installer, at each step and in Credits.txt.
- Installer by Alcias01200, made with the help of Claude (Anthropic AI).

## En français

Installe dans l'ordre les plus de 180 mods du guide Neocities. Notice complète : [LISEZMOI.txt](source/LISEZMOI.txt).

*[Back to the list](../../README.md)*
