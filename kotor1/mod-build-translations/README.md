# KOTOR 1 Mod Build Translations

Translations of the build's mods into French, German, Spanish and Italian.

**Download:** [Deadly Stream page](https://deadlystream.com/files/file/3188-kotor-1-mod-build-translations-french-german-spanish-italian/)

Take only the file for your game's language, and leave the .zip as it is if you use the [installer](../mod-build-installer).

| Language | File | Status |
|---|---|---|
| French | `TradFR_KOTOR1_v1.1.4.zip` | Complete, reviewed and tested in game |
| German | `TradDE_KOTOR1_v0.9.1.zip` | Preview, native readers wanted |
| Spanish | `TradES_KOTOR1_v0.9.2.zip` | Preview, native readers wanted |
| Italian | `TradIT_KOTOR1_v0.9.1.zip` | Preview, native readers wanted |

## Source code and build instructions

There is no application to compile. The French pack contains translated game files and one small tool, published here in full:

- [`source/Appliquer la traduction.bat`](source/Appliquer%20la%20traduction.bat): plain text, four lines at most. It only starts the script below.
- [`source/outil/Appliquer_la_traduction.ps1`](source/outil/Appliquer_la_traduction.ps1): plain-text PowerShell. The player picks the folder of their extracted mods. The script copies the French files over the English ones, keeps the originals in `_originaux_anglais` and writes a report. It needs no administrator rights and does not use the Internet.

To rebuild the pack: put the `.bat` file, the `outil` folder and the `mods` folder (translated files, one numbered folder per mod) at the root of a folder, then zip it. The two script files are identical to the ones in the pack.

`Corrections_VF_KOTOR1` is a small HoloPatcher mod: `changes.ini` and `replace.tlk` fix typos in the original French text. `HoloPatcher.exe` is the unmodified release by NickHugi / th3w1zard1 (LGPL-3.0, [source code](https://github.com/OpenKotOR/PyKotor)), sha256 `2a108d0ba866867da4726dedf6b17efdb23db4cbf3809856adbadf4a366cecb6`.

## Credits

- Every mod remains its author's work: the list is in `Credits_auteurs_des_mods.txt`.
- Translations: Alcias01200, with the help of Claude (Anthropic AI).

## En français

Traductions des mods de la build en français, allemand, espagnol et italien. Le pack français est complet, relu et testé en jeu.

*[Back to the list](../../README.md)*
