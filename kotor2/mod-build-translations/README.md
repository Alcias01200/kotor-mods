# KOTOR 2 Mod Build Translations

Translations of the build's mods into French, German, Spanish and Italian.

**Download:** [Deadly Stream page](https://deadlystream.com/files/file/3175-kotor-2-mod-build-translations-fr-de-es-it/)

Take only the file for your game's language, and leave the .zip as it is if you use the [installer](../mod-build-installer).

| Language | File | Status |
|---|---|---|
| French | `TradFR_KOTOR2_v1.0.5.zip` | Played and checked in game |
| German | `TradDE_KOTOR2_v0.9.zip` | Preview, native readers wanted |
| Spanish | `TradES_KOTOR2_v1.0.zip` | Proofread by plampa, a Spanish-speaking player |
| Italian | `TradIT_KOTOR2_v0.9.zip` | Preview, native readers wanted |

The packs do not replace any mod: you still download every mod from its author's page. If a line sounds wrong, quote it in an issue and say what you would write instead.

## Source code and build instructions

There is no application to compile. The French pack contains translated game files and one small tool, published here in full:

- [`source/Appliquer la traduction.bat`](source/Appliquer%20la%20traduction.bat): plain text, four lines at most. It only starts the script below.
- [`source/outil/Appliquer_la_traduction.ps1`](source/outil/Appliquer_la_traduction.ps1): plain-text PowerShell. The player picks the folder of their extracted mods. The script copies the French files over the English ones, keeps the originals in `_originaux_anglais` and writes a report. It needs no administrator rights and does not use the Internet.

To rebuild the pack: put the `.bat` file, the `outil` folder and the `mods` folder (translated files, one numbered folder per mod) at the root of a folder, then zip it. The two script files are identical to the ones in the pack. The Nexus edition stores one translation in `mods/11.5` instead of a nested archive; the translated game texts are the same.

## Credits

- All the mods belong to their authors, as listed on the Neocities guide.
- Special thanks to Leilukin for the Remote Tells Influence patch, and to the TSLRCM team.
- Translations: Alcias01200, with the help of Claude (Anthropic AI). Spanish proofreading: plampa.

## En français

Traductions des mods de la build en français, allemand, espagnol et italien. Le pack français a été joué et vérifié en jeu ; le pack espagnol a été relu par plampa, un joueur hispanophone ; l'allemand et l'italien attendent des relecteurs dont c'est la langue maternelle.

*[Back to the list](../../README.md)*
