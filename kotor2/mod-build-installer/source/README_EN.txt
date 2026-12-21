KOTOR 2 MOD BUILD INSTALLER - NEOCITIES BUILD - VERSION 1.0.7

READ THE GUIDE FIRST
Reading the Neocities guide is strongly recommended:
https://kotor.neocities.org/modding/mod_builds/k2/full
It explains each mod of the build and tells you which file to download
when a page offers several. The installer shows this too (click a mod in
the list), but the guide is the reference: if in doubt, trust the guide.
One difference: do not follow the guide's installation steps. Just
download the archives, without opening them: the installer applies those
steps for you. A wrong file is the most common reason why a mod stays
"not found".

BEFORE YOU START
- KOTOR 2 for Windows, Steam or GOG version, on a clean install (no
  mods). Keep a copy of your current game if you care about it.
  The GOG version is recognised but has not been tested on a real GOG
  game yet: feedback is welcome.
- The installer only works on a clean game: it refuses a game it has
  already modified. If a mod was missing, reinstall the game and run
  the installer again (your archives are kept, the installation takes a
  few minutes).
- Steam: unsubscribe from every Workshop item for KOTOR 2 (TSLRCM
  included). The build installs its own TSLRCM; the two must not be
  mixed. The installer warns you if any is left.
- Steam: keep the normal version of the game. The installer refuses the
  old version ("legacypc" branch) and tells you how to leave it.
- 7-Zip installed, preferably a recent version (free:
  https://www.7-zip.org): it opens the mods' .7z and .rar archives.
- Free space: with Pops Maellard's optional cutscenes at 2560x1440,
  about 35 GB for the archives, 35 GB more for the game and 30 GB of
  temporary space on the Windows drive during the installation, so about
  100 GB if everything is on the same drive. Without cutscenes: about 8
  GB for the archives and 15 GB for the game, plus a little temporary
  space. The installer shows your free space and warns you if it may run
  short. Once the installation is finished, you can delete the archives.
- A new game is recommended: a save made before the build can keep old
  items and areas.

GAME LANGUAGE
The installer reads your game's language from dialog.tlk:
- French game: the French pack is added (translated mods, typos of the
  game text fixed, French opening crawl, optional French lip sync);
- German, Italian or Spanish game: the pack for your language is added
  (translated mods, opening crawl in your language). The Spanish pack
  (v1.0) has been reviewed by plampa, a Spanish speaker. The
  German and Italian packs are PREVIEWS (v0.9): translated with the help
  of AI, they have not been reviewed by native speakers yet;
- English game: the mods are installed as their authors made them.
TSLRCM is installed in your game's language, with no question to answer.
The installer window is available in English, French, German, Spanish
and Italian (choice on the first page).

LANGUAGE PACKS (French, German, Italian or Spanish game)
The packs are not bundled with the installer: like the other mods, you
download the one for your language (TradFR_KOTOR2_v….zip, TradDE_…,
TradES_…, TradIT_…) from its page:
https://deadlystream.com/files/file/3175-french-translation-patch-for-the-neocities-k2-mod-build/
One page for all languages: take only yours and leave the .zip as it is
in your downloads folder. The installer lists it at the top of the "Mods"
page ("Transl." line) and opens its page if it is missing.
With a female character, mod dialogue shows up normally: the packs also
fill the feminine version of every line, with the feminine form where
the language needs one. On a French game, 717 texts of the original game
also use the feminine form.

OPTIONAL MODS
The "Choices" page describes each of them; untick those you don't want:
- Honest Merchant;
- HD PC Portraits, or Stylized Portraits TSL instead (one or the other);
- K2 Cutscenes Rescaled (Pops Maellard): rescaled cutscenes, about 24 GB
  to download. Take the two files for the resolution closest to your
  screen;
- KOTOR 2 HD Cutscenes (Alcias01200), instead of the previous one: about
  10 GB to download. You can also choose neither;
- K2 Loading Screen Rescaled (Pops Maellard);
- French lip sync (French game only);
- German lip sync (German game only);
- HD opening crawl, ticked by default: if the file you downloaded is not
  in your game's language, the installer asks you to confirm;
- Invisible Headgear, unticked by default: masks, visors and goggles
  stay equipped but are no longer shown;
- New Exile (Alcias01200), unticked by default: an extra female face and
  its portrait, at the end of the list on the character creation screen.
  No face is replaced. The "Choices" page shows the portrait; click it to
  enlarge it.
An optional mod you have not downloaded is simply left out.

STEPS
1. Unzip this file and run Installateur_K2.exe.
2. Choose the game folder and a folder only for the mod archives, for
   example "KOTOR 2 Mods". Avoid your Downloads folder, which holds other
   files.
3. "Mods" page: the button at the bottom left opens the download pages
   10 at a time. Click a mod to read which file to take. Save the
   archives without opening them. If your browser put them in Downloads,
   click "Collect my downloads": the installer looks there for the
   archives of the build and, if you agree, moves them to the mod folder.
4. Click "Scan again", then move on to the next 10, until every mod is
   "found". You can close the installer and resume later: the archives
   already downloaded will be recognised.
5. "Choices" page: the build's settings are marked with a star; change
   them if you wish. Then start the installation (a few minutes).
6. 3C-FD Patcher (J): the installer opens the tool at the start of the
   installation and reminds you what to do. "Patches" tab: click
   "Load exe" (the tool finds swkotor2.exe on its own), tick every patch
   EXCEPT "Borderless Window", then click "Apply". "Save ini" only saves
   your game settings: it does not replace "Apply". Close the tool: the
   installer checks that the patches are in place and offers the tool
   again if one is missing.

GOOD TO KNOW
- Deadly Stream sometimes shows "Something went wrong" when you click
  Download: go back to the previous page (back arrow) and click again.
  F5 is not enough.
- Some antivirus programs flag the installer (generic detection of
  Python programs). It is a false positive: see the VirusTotal report on
  the mod page. Add an exception if needed.
- Windows may show "Windows protected your PC" on first run: this is
  normal for a free program that isn't code-signed. Click "More info",
  then "Run anyway".
- AMD graphics cards: one player with a Radeon RX 6800 XT could not play
  KOTOR 2 with the build (black screen, driver timeouts). The cause is
  not known. If you have an AMD card, start the game without mods first:
  if it does not run properly, the build will not fix it. Feedback is
  welcome, with your card model and driver version.
- Graphics: anti-aliasing and anisotropic filtering are set in the game's
  options. If you change nothing in 3C-FD's ini settings, those of your
  graphics card apply (seen with an Nvidia card).
- A file downloaded twice ("(1)" in its name) is harmless: the installer
  keeps only one.
- The installer adds a few fixes of its own, applied at the end and
  listed one by one in the log (typos of the original game text, items
  made stackable, Atton's dialogue on arrival on Dxun).
- Everything the installer replaces in your game is backed up in the
  game's "sauvegarde_installateur" folder.
- The log installateur_k2.log and Credits.txt are written in the game
  folder. If something goes wrong, attach the log to your message.

CREDITS
Every mod remains the work of its author: name and link are shown at
each step and gathered in Credits.txt. Any author can ask for their mod
to be removed from this installer.
The build and its order come from the Neocities guide (KOTOR Community
Portal), maintained by Snigaroo and JCarter426.
3C-FD Patcher: J. TSLRCM: zbyl2, DarthStoney, Hassat Hunter and
VarsityPuppet.
Opening crawl: Alcias01200; Italian correction by Salk.
KOTOR 2 HD Cutscenes (optional): Alcias01200; TSLRCM videos by zbyl2,
DarthStoney, Hassat Hunter and VarsityPuppet; Extended Enclave video by
danil-ch and Darth Hayze.
Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0), TSLPatcher (stoffe,
Fair Strides).
Installer and French, German, Italian and Spanish language packs:
Alcias01200, made with the help of Claude (Anthropic AI).
Background image: designed by Alcias01200, generated with Microsoft
Designer and Google Gemini (AI), upscaled with Real-ESRGAN.
Spanish pack review: plampa.
Installer testing and review: The_Chaser_One and PoopaPapaPalpatine.
