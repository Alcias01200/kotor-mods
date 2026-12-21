"""Textes de l'interface en allemand, espagnol et italien.
Cle = texte anglais du code. Traductions preparees par Claude, A FAIRE RELIRE par des locuteurs natifs."""

TEXTES = {
 "de": {
  "This game has already been modified by the installer (its log installateur_k2.log or its folder sauvegarde_installateur is present).\n\nRunning the installer again on a modded game damages the build: mods cannot be applied twice.\n\nTo start again from a clean game:\n1. Put your saves aside if you want to keep them (the game's \"saves\" and \"cloudsaves\" folders).\n2. Uninstall the game (Steam or GOG), then delete what is left of its folder.\n3. Reinstall the game, then run the installer again.\n\nYour archives stay in the downloads folder: they will be recognised straight away, nothing needs to be downloaded again.": "Dieses Spiel wurde bereits vom Installationsprogramm verändert (sein Protokoll installateur_k2.log oder sein Ordner sauvegarde_installateur ist vorhanden).\n\nEin erneuter Durchlauf auf einem bereits gemoddeten Spiel beschädigt den Build: Mods können nicht zweimal angewendet werden.\n\nSo beginnen Sie mit einem sauberen Spiel neu:\n1. Sichern Sie Ihre Spielstände, wenn Sie sie behalten möchten (Ordner „saves“ und „cloudsaves“ des Spiels).\n2. Deinstallieren Sie das Spiel (Steam oder GOG) und löschen Sie dann die Reste seines Ordners.\n3. Installieren Sie das Spiel neu und starten Sie dann das Installationsprogramm erneut.\n\nIhre Archive bleiben im Download-Ordner: Sie werden sofort erkannt, nichts muss erneut heruntergeladen werden.",
  "{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nNote: you will not be able to add them later. The installer refuses a game it has already modified, and you would have to start again from a clean game. The simplest is to download all the mods first.\n\nContinue anyway?": "{v0} fehlende(r) Mod(s) und {v1} unvollständige(r) werden übersprungen. Einige spätere Mods können davon abhängen.\n\nAchtung: Sie können sie später nicht hinzufügen. Das Installationsprogramm lehnt ein Spiel ab, das es bereits verändert hat, und Sie müssten mit einem sauberen Spiel neu beginnen. Am einfachsten laden Sie zuerst alle Mods herunter.\n\nTrotzdem fortfahren?",
  "The button at the bottom left opens the download pages 10 at a time. Save the archives in the chosen folder without opening them, click \"Scan again\", then move on to the next 10. You can close the installer and resume later: the archives already downloaded will be recognised.": "Die Schaltfläche unten links öffnet die Download-Seiten in Zehnergruppen. Speichern Sie die Archive im gewählten Ordner, ohne sie zu öffnen, klicken Sie auf „Erneut analysieren“ und fahren Sie dann mit den nächsten 10 fort. Sie können das Installationsprogramm schließen und später weitermachen: Die bereits heruntergeladenen Archive werden erkannt.",
  "Open {v1} download pages ({v0} left)": "{v1} Download-Seiten öffnen ({v0} übrig)",
  "Open the last download page": "Letzte Download-Seite öffnen",
  "Open the download pages ({v1} of {v0})": "Download-Seiten öffnen ({v1} von {v0})",
  "The mod translation pack ({v0}) was not found in the downloads folder: the mods will stay in English.\n\nYou download it from its page, like the other mods (\"Transl.\" line of the list).\n\nContinue anyway?": "Das Übersetzungspaket der Mods ({v0}) wurde im Download-Ordner nicht gefunden: Die Mods bleiben auf Englisch.\n\nSie laden es wie die anderen Mods von seiner Seite herunter (Zeile \"Übers.\" der Liste).\n\nTrotzdem fortfahren?",
  "Transl.": "Übers.",
  "Mod translation ({v0})": "Übersetzung der Mods ({v0})",
  "The {v0} file for your language, without unzipping it.": "Die Datei {v0} für Ihre Sprache, ohne sie zu entpacken.",
  "Mod translation: ": "Übersetzung der Mods: ",
  "Start the game": "Spiel starten",
  "swkotor2.exe was not found in {v0}.": "swkotor2.exe wurde in {v0} nicht gefunden.",
  "The installer will close and start the game.": "Das Installationsprogramm wird geschlossen und startet das Spiel.",
  "The game could not be started: {v0}": "Das Spiel konnte nicht gestartet werden: {v0}",
  "7-Zip was not found: these archives cannot be read ({v0}). Install 7-Zip (https://www.7-zip.org), then click \"Scan again\".": "7-Zip wurde nicht gefunden: Diese Archive können nicht gelesen werden ({v0}). Installieren Sie 7-Zip (https://www.7-zip.org) und klicken Sie dann auf \"Erneut analysieren\".",
  "Unreadable archives ({v0}). Your 7-Zip may be too old: install the latest version (https://www.7-zip.org), then click \"Scan again\". Otherwise, download these archives again.": "Nicht lesbare Archive ({v0}). Ihr 7-Zip ist vielleicht zu alt: Installieren Sie die neueste Version (https://www.7-zip.org) und klicken Sie dann auf \"Erneut analysieren\". Andernfalls laden Sie diese Archive erneut herunter.",
  "Installer: Alcias01200, with the help of Claude (Anthropic AI).": "Installer: Alcias01200, mit Hilfe von Claude (KI von Anthropic).",
  "Installer testing and review: The_Chaser_One and PoopaPapaPalpatine.": "Tests und Prüfung des Installationsprogramms: The_Chaser_One und PoopaPapaPalpatine.",
  "archive recognised, nothing to download ({v0}).": "Archiv erkannt, nichts herunterzuladen ({v0}).",
  "Interface translations reviewed by: ": "Übersetzungen der Oberfläche geprüft von: ",
  "Installation": "Installation",
  "KOTOR 2 installer - Neocities mod build": "KOTOR-2-Installer – Neocities-Mod-Build",
  "Open the download pages (10 of {v0})": "Download-Seiten öffnen (10 von {v0})",
  "✓ found": "✓ gefunden",
  "◐ incomplete": "◐ unvollständig",
  "✗ to download": "✗ herunterzuladen",
  "– not installed": "– nicht installiert",
  "… pending": "… ausstehend",
  "✋ manual": "✋ manuell",
  "○ optional": "○ optional",
  "Folders": "Ordner",
  "Choices": "Auswahl",
  "Done": "Fertig",
  "Install the KOTOR 2 mod build": "Den KOTOR-2-Mod-Build installieren",
  "This assistant installs the mods you have downloaded, in the order of the Neocities guide, with the build's options (when a language pack exists for your game, the mods are also translated). Every mod remains its author's work: their name and link are shown at each step and gathered in Credits.txt. Any author can ask for their mod to be removed.": "Dieser Assistent installiert die von Ihnen heruntergeladenen Mods in der Reihenfolge des Neocities-Guides, mit den Optionen des Builds (wenn ein Sprachpaket für Ihr Spiel existiert, werden die Mods außerdem übersetzt). Jeder Mod bleibt das Werk seines Autors: Name und Link werden bei jedem Schritt angezeigt und in Credits.txt gesammelt. Jeder Autor kann die Entfernung seines Mods verlangen.",
  "Game folder": "Spielordner",
  "The folder that contains swkotor2.exe. Tip: start from a clean install of the game, with no other mod.": "Der Ordner, der swkotor2.exe enthält. Tipp: Beginnen Sie mit einer sauberen Installation des Spiels, ohne andere Mods.",
  "Downloaded mods folder": "Ordner der heruntergeladenen Mods",
  "A folder only for the mod archives (.zip, .7z, .rar), for example \"KOTOR 2 Mods\": create it, then save your downloads there without unzipping them. Their names do not matter: each mod is recognised from its content.": "Ein Ordner nur für die Mod-Archive (.zip, .7z, .rar), zum Beispiel „KOTOR 2 Mods“: Erstellen Sie ihn und speichern Sie Ihre Downloads dort, ohne sie zu entpacken. Die Namen spielen keine Rolle: Jeder Mod wird an seinem Inhalt erkannt.",
  "First choose the folder reserved for the mod archives.": "Geben Sie zuerst den Ordner an, der nur für die Mod-Archive bestimmt ist.",
  "Scanning the downloads…": "Downloads werden analysiert…",
  "Opening each archive to recognise the mods. This can take a minute.": "Jedes Archiv wird geöffnet, um die Mods zu erkennen. Das kann eine Minute dauern.",
  "Double-click a mod to open its download page. Put the archives in the chosen folder, then click \"Scan again\". You can also go on without the missing mods. If Deadly Stream shows \"Something went wrong\", go back to the previous page (← arrow) and click Download again.": "Doppelklicken Sie auf einen Mod, um seine Download-Seite zu öffnen. Legen Sie die Archive in den gewählten Ordner und klicken Sie dann auf „Erneut analysieren“. Sie können auch ohne die fehlenden Mods fortfahren. Wenn Deadly Stream „Something went wrong“ anzeigt, gehen Sie zur vorherigen Seite zurück (Pfeil ←) und klicken Sie erneut auf Download.",
  "Your choices": "Ihre Auswahl",
  "Everything is ticked as the Neocities guide recommends (★). Where the guide leaves the choice open, ★ marks the build's setting. You can change any choice; the ticked installer options will be installed in the order shown.": "Alles ist so angekreuzt, wie es der Neocities-Guide empfiehlt (★). Wo der Guide die Wahl lässt, markiert ★ die Einstellung des Builds. Sie können jede Auswahl ändern; die angekreuzten Installer-Optionen werden in der angezeigten Reihenfolge installiert.",
  "Do not close this window. Each step shows the mod and its author.": "Schließen Sie dieses Fenster nicht. Jeder Schritt zeigt den Mod und seinen Autor.",
  "The installation was interrupted": "Die Installation wurde unterbrochen",
  "{v0} mod(s) installed, {v1} error(s), {v2} warning(s). Details are in installateur_k2.log, in the game folder.": "{v0} Mod(s) installiert, {v1} Fehler, {v2} Warnung(en). Details in installateur_k2.log im Spielordner.",
  "The downloaded mods folder does not exist.": "Der Ordner der heruntergeladenen Mods existiert nicht.",
  "Author": "Autor",
  "Status": "Status",
  "Which file to take": "Welche Datei nehmen",
  "Recognised archive / detail": "Erkanntes Archiv / Detail",
  "Continue": "Weiter",
  "Scan again": "Erneut analysieren",
  "Back": "Zurück",
  "Preparing…": "Vorbereitung…",
  "Installation stopped": "Installation gestoppt",
  "Installation complete": "Installation abgeschlossen",
  "Mod page": "Mod-Seite",
  "The download links of each mod are shown at the next step. The full guide: ": "Die Download-Links jedes Mods werden im nächsten Schritt angezeigt. Der vollständige Guide: ",
  "Scan the downloads": "Downloads analysieren",
  "Quit": "Beenden",
  "Game folder: ": "Spielordner: ",
  "The scan failed:\n": "Die Analyse ist fehlgeschlagen:\n",
  "{n} mod(s) ready, {m} to download": "{n} Mod(s) bereit, {m} herunterzuladen",
  ", {f} optional": ", {f} optional",
  "Click a mod to read in full which file to take.": "Klicken Sie auf einen Mod, um vollständig zu lesen, welche Datei zu nehmen ist.",
  "{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nContinue anyway?": "{v0} fehlende(r) Mod(s) und {v1} unvollständige(r) werden übersprungen. Einige spätere Mods können davon abhängen.\n\nTrotzdem fortfahren?",
  "Install": "Installieren",
  "The game's Override folder already contains {v0} file(s).\nThe build is meant for a game without mods: conflicts are possible.\n\nInstall anyway?": "Der Override-Ordner des Spiels enthält bereits {v0} Datei(en).\nDer Build ist für ein Spiel ohne Mods gedacht: Konflikte sind möglich.\n\nTrotzdem installieren?",
  "Tick at least one option for mod(s): ": "Kreuzen Sie mindestens eine Option an für Mod(s): ",
  "Stop after the current mod": "Nach dem aktuellen Mod anhalten",
  "Stop requested: finishing the current mod…": "Anhalten angefordert: der aktuelle Mod wird beendet…",
  "Close": "Schließen",
  "Open Credits.txt": "Credits.txt öffnen",
  "Open the log": "Protokoll öffnen",
  "Browse…": "Durchsuchen…",
  "Game language: {v0}. The mods will be translated and the game text corrected.": "Spielsprache: {v0}. Die Mods werden übersetzt und der Spieltext korrigiert.",
  "Game language: {v0}. The mods will be translated.": "Spielsprache: {v0}. Die Mods werden übersetzt.",
  "Game language: {v0}. The mods will be installed as they are (in English), without the French-version steps.": "Spielsprache: {v0}. Die Mods werden unverändert (auf Englisch) installiert, ohne die Schritte der französischen Version.",
  ", {p} incomplete": ", {p} unvollständig",
  "Open the next 10 ({v0} left)": "Die nächsten 10 öffnen ({v0} übrig)",
  "All pages have been opened": "Alle Seiten wurden geöffnet",
  "Translation patch not found: the mods will stay in English.": "Übersetzungspaket nicht gefunden: Die Mods bleiben auf Englisch.",
  "Last steps, to do yourself:": "Letzte Schritte, selbst auszuführen:",
  "Thanks to the mod authors: their names and links are in Credits.txt. Any author can ask for their mod to be removed from this installer.": "Danke an die Mod-Autoren: Ihre Namen und Links stehen in Credits.txt. Jeder Autor kann die Entfernung seines Mods aus diesem Installer verlangen.",
  "No special instruction for this mod: take the main file.": "Keine besondere Anweisung für diesen Mod: Nehmen Sie die Hauptdatei.",
  "No choices for the mods found.": "Keine Auswahl für die gefundenen Mods.",
  "Installed mods": "Installierte Mods",
  "by ": "von ",
  "Not recognised, ignored ({v0}, newest first): ": "Nicht erkannt, ignoriert ({v0}, neueste zuerst): ",
  "Install this optional mod ★  (untick to keep the original files or those of another mod)": "Diesen optionalen Mod installieren ★  (abwählen, um die Originaldateien oder die eines anderen Mods zu behalten)",
  "Style (only one):": "Stil (nur einer möglich):",
  "Installer options:": "Installer-Optionen:",
  "Mod {v0} of {v1}: ": "Mod {v0} von {v1}: ",
  "  (to match mod {v0})": "  (passend zu Mod {v0})",
  "(mod {v0} will follow this choice automatically)": "(Mod {v0} folgt dieser Auswahl automatisch)",
  "This folder does not exist.": "Dieser Ordner existiert nicht.",
  "This is not the KOTOR folder: chitin.key was not found.": "Das ist nicht der KOTOR-Ordner: chitin.key wurde nicht gefunden.",
  "This is the KOTOR 1 folder, not KOTOR 2.": "Das ist der Ordner von KOTOR 1, nicht von KOTOR 2.",
  "swkotor2.exe was not found in this folder.": "swkotor2.exe wurde in diesem Ordner nicht gefunden.",
  "{v0} version only": "nur {v0}e Version",
  "automatic step": "automatischer Schritt",
  "missing: ": "fehlt: ",
  "Credits - KOTOR 2 build (Neocities guide)": "Credits – KOTOR-2-Build (Neocities-Guide)",
  "Installed mods, in order:": "Installierte Mods, in Reihenfolge:",
  "Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);": "Werkzeuge: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);",
  "3C-FD Patcher (J); Neocities guide (KOTOR Community Portal).": "3C-FD Patcher (J); Neocities-Guide (KOTOR Community Portal).",
  "Any author can ask for their mod to be removed from this installer.": "Jeder Autor kann die Entfernung seines Mods aus diesem Installer verlangen.",
  "KMRP will open. Check that it points to the game you have just installed:\n{v0}\nIf not, choose this folder in its window. Keep the default options.": "KMRP wird geöffnet. Prüfen Sie, ob es auf das soeben installierte Spiel zeigt:\n{v0}\nFalls nicht, wählen Sie diesen Ordner in seinem Fenster. Behalten Sie die Standardoptionen bei.",
  "Run KMRP": "KMRP starten",
  "KMRP was not found in the downloads folder ({v0}): download it (link above) and run it yourself.": "KMRP wurde im Download-Ordner nicht gefunden ({v0}): Laden Sie es herunter (Link oben) und starten Sie es selbst.",
  "The KMRP-Windows-….exe file; the installer will run it at the end.": "Die Datei KMRP-Windows-….exe; der Installer startet sie am Ende.",
  "Continue?": "Fortfahren?",
  "Mod links at the next step · Guide: ": "Mod-Links im nächsten Schritt · Guide: ",
  "Do not follow the guide's installation instructions: the installer applies them for you. Just download the archives shown in the list, without opening them; the list also tells you which file to take when a page offers several.": "Folgen Sie nicht den Installationsanweisungen des Guides: Der Installer wendet sie für Sie an. Laden Sie nur die in der Liste angegebenen Archive herunter, ohne sie zu öffnen; die Liste sagt Ihnen auch, welche Datei Sie nehmen sollen, wenn eine Seite mehrere anbietet.",
  "TSLRCM will open. Choose the « {v0} » installation type (your game's language), keep the suggested folder:\n{v1}\nthen click Install. The installation will resume once TSLRCM is closed.": "TSLRCM wird geöffnet. Wählen Sie den Installationstyp « {v0} » (die Sprache Ihres Spiels), behalten Sie den vorgeschlagenen Ordner bei:\n{v1}\nund klicken Sie dann auf Install. Die Installation wird fortgesetzt, sobald TSLRCM geschlossen ist.",
  "automatic check (patch applied by 3C-FD)": "automatische Prüfung (von 3C-FD angewendeter Patch)",
 },
 "es": {
  "This game has already been modified by the installer (its log installateur_k2.log or its folder sauvegarde_installateur is present).\n\nRunning the installer again on a modded game damages the build: mods cannot be applied twice.\n\nTo start again from a clean game:\n1. Put your saves aside if you want to keep them (the game's \"saves\" and \"cloudsaves\" folders).\n2. Uninstall the game (Steam or GOG), then delete what is left of its folder.\n3. Reinstall the game, then run the installer again.\n\nYour archives stay in the downloads folder: they will be recognised straight away, nothing needs to be downloaded again.": "Este juego ya ha sido modificado por el instalador (su registro installateur_k2.log o su carpeta sauvegarde_installateur está presente).\n\nVolver a pasar el instalador por un juego ya modificado estropea la build: los mods no se pueden aplicar dos veces.\n\nPara volver a empezar con un juego limpio:\n1. Aparta tus partidas guardadas si quieres conservarlas (carpetas «saves» y «cloudsaves» del juego).\n2. Desinstala el juego (Steam o GOG) y borra lo que quede de su carpeta.\n3. Vuelve a instalar el juego y ejecuta de nuevo el instalador.\n\nTus archivos siguen en la carpeta de descargas: se reconocerán al instante, no hay que volver a descargar nada.",
  "{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nNote: you will not be able to add them later. The installer refuses a game it has already modified, and you would have to start again from a clean game. The simplest is to download all the mods first.\n\nContinue anyway?": "Se omitirán {v0} mod(s) que faltan y {v1} incompleto(s). Algunos mods posteriores pueden depender de ellos.\n\nAtención: no podrás añadirlos más tarde. El instalador rechaza un juego que ya ha modificado y habría que empezar de nuevo con un juego limpio. Lo más sencillo es descargar primero todos los mods.\n\n¿Continuar de todos modos?",
  "The button at the bottom left opens the download pages 10 at a time. Save the archives in the chosen folder without opening them, click \"Scan again\", then move on to the next 10. You can close the installer and resume later: the archives already downloaded will be recognised.": "El botón de abajo a la izquierda abre las páginas de descarga de 10 en 10. Guarde los archivos en la carpeta elegida sin abrirlos, pulse «Volver a analizar» y pase a las 10 siguientes. Puede cerrar el instalador y continuar más tarde: los archivos ya descargados se reconocerán.",
  "Open {v1} download pages ({v0} left)": "Abrir {v1} páginas de descarga (quedan {v0})",
  "Open the last download page": "Abrir la última página de descarga",
  "Open the download pages ({v1} of {v0})": "Abrir las páginas de descarga ({v1} de {v0})",
  "The mod translation pack ({v0}) was not found in the downloads folder: the mods will stay in English.\n\nYou download it from its page, like the other mods (\"Transl.\" line of the list).\n\nContinue anyway?": "No se ha encontrado el paquete de traducción de los mods ({v0}) en la carpeta de descargas: los mods quedarán en inglés.\n\nSe descarga desde su página, como los demás mods (línea \"Trad.\" de la lista).\n\n¿Continuar de todos modos?",
  "Transl.": "Trad.",
  "Mod translation ({v0})": "Traducción de los mods ({v0})",
  "The {v0} file for your language, without unzipping it.": "El archivo {v0} de su idioma, sin descomprimirlo.",
  "Mod translation: ": "Traducción de los mods: ",
  "Start the game": "Iniciar el juego",
  "swkotor2.exe was not found in {v0}.": "No se ha encontrado swkotor2.exe en {v0}.",
  "The installer will close and start the game.": "El instalador se cerrará e iniciará el juego.",
  "The game could not be started: {v0}": "No se ha podido iniciar el juego: {v0}",
  "7-Zip was not found: these archives cannot be read ({v0}). Install 7-Zip (https://www.7-zip.org), then click \"Scan again\".": "No se ha encontrado 7-Zip: estos archivos no se pueden leer ({v0}). Instale 7-Zip (https://www.7-zip.org) y haga clic en \"Volver a analizar\".",
  "Unreadable archives ({v0}). Your 7-Zip may be too old: install the latest version (https://www.7-zip.org), then click \"Scan again\". Otherwise, download these archives again.": "Archivos ilegibles ({v0}). Puede que su 7-Zip sea demasiado antiguo: instale la última versión (https://www.7-zip.org) y haga clic en \"Volver a analizar\". Si no, vuelva a descargar estos archivos.",
  "Installer: Alcias01200, with the help of Claude (Anthropic AI).": "Instalador: Alcias01200, con la ayuda de Claude (IA de Anthropic).",
  "Installer testing and review: The_Chaser_One and PoopaPapaPalpatine.": "Pruebas y revisión del instalador: The_Chaser_One y PoopaPapaPalpatine.",
  "archive recognised, nothing to download ({v0}).": "archivo reconocido, nada que descargar ({v0}).",
  "Interface translations reviewed by: ": "Traducciones de la interfaz revisadas por: ",
  "Installation": "Instalación",
  "KOTOR 2 installer - Neocities mod build": "Instalador de KOTOR 2 – build de mods de Neocities",
  "Open the download pages (10 of {v0})": "Abrir las páginas de descarga (10 de {v0})",
  "✓ found": "✓ encontrado",
  "◐ incomplete": "◐ incompleto",
  "✗ to download": "✗ por descargar",
  "– not installed": "– no instalado",
  "… pending": "… pendiente",
  "✋ manual": "✋ manual",
  "○ optional": "○ opcional",
  "Folders": "Carpetas",
  "Choices": "Opciones",
  "Done": "Fin",
  "Install the KOTOR 2 mod build": "Instalar la build de mods de KOTOR 2",
  "This assistant installs the mods you have downloaded, in the order of the Neocities guide, with the build's options (when a language pack exists for your game, the mods are also translated). Every mod remains its author's work: their name and link are shown at each step and gathered in Credits.txt. Any author can ask for their mod to be removed.": "Este asistente instala los mods que ha descargado, en el orden de la guía de Neocities, con las opciones de la build (si existe un paquete para el idioma de su juego, los mods también se traducen). Cada mod sigue siendo obra de su autor: su nombre y su enlace se muestran en cada paso y se recogen en Credits.txt. Cualquier autor puede pedir que se retire su mod.",
  "Game folder": "Carpeta del juego",
  "The folder that contains swkotor2.exe. Tip: start from a clean install of the game, with no other mod.": "La carpeta que contiene swkotor2.exe. Consejo: parta de una instalación limpia del juego, sin otros mods.",
  "Downloaded mods folder": "Carpeta de mods descargados",
  "A folder only for the mod archives (.zip, .7z, .rar), for example \"KOTOR 2 Mods\": create it, then save your downloads there without unzipping them. Their names do not matter: each mod is recognised from its content.": "Una carpeta solo para los archivos de los mods (.zip, .7z, .rar), por ejemplo «Mods KOTOR 2»: créala y guarda en ella tus descargas sin descomprimirlas. Su nombre no importa: cada mod se reconoce por su contenido.",
  "First choose the folder reserved for the mod archives.": "Indica primero la carpeta reservada para los archivos de los mods.",
  "Scanning the downloads…": "Analizando las descargas…",
  "Opening each archive to recognise the mods. This can take a minute.": "Se abre cada archivo para reconocer los mods. Puede tardar un minuto.",
  "Double-click a mod to open its download page. Put the archives in the chosen folder, then click \"Scan again\". You can also go on without the missing mods. If Deadly Stream shows \"Something went wrong\", go back to the previous page (← arrow) and click Download again.": "Haga doble clic en un mod para abrir su página de descarga. Coloque los archivos en la carpeta elegida y pulse «Volver a analizar». También puede continuar sin los mods que faltan. Si Deadly Stream muestra «Something went wrong», vuelva a la página anterior (flecha ←) y pulse Download de nuevo.",
  "Your choices": "Sus opciones",
  "Everything is ticked as the Neocities guide recommends (★). Where the guide leaves the choice open, ★ marks the build's setting. You can change any choice; the ticked installer options will be installed in the order shown.": "Todo viene marcado como recomienda la guía de Neocities (★). Cuando la guía deja la elección abierta, ★ indica el ajuste de la build. Puede cambiar cualquier opción; las opciones de los instaladores marcadas se instalarán en el orden mostrado.",
  "Do not close this window. Each step shows the mod and its author.": "No cierre esta ventana. Cada paso indica el mod y su autor.",
  "The installation was interrupted": "La instalación se ha interrumpido",
  "{v0} mod(s) installed, {v1} error(s), {v2} warning(s). Details are in installateur_k2.log, in the game folder.": "{v0} mod(s) instalado(s), {v1} error(es), {v2} aviso(s). El detalle está en installateur_k2.log, en la carpeta del juego.",
  "The downloaded mods folder does not exist.": "La carpeta de mods descargados no existe.",
  "Author": "Autor",
  "Status": "Estado",
  "Which file to take": "Qué archivo descargar",
  "Recognised archive / detail": "Archivo reconocido / detalle",
  "Continue": "Continuar",
  "Scan again": "Volver a analizar",
  "Back": "Atrás",
  "Preparing…": "Preparando…",
  "Installation stopped": "Instalación detenida",
  "Installation complete": "Instalación terminada",
  "Mod page": "Página del mod",
  "The download links of each mod are shown at the next step. The full guide: ": "Los enlaces de descarga de cada mod se muestran en el paso siguiente. La guía completa: ",
  "Scan the downloads": "Analizar las descargas",
  "Quit": "Salir",
  "Game folder: ": "Carpeta del juego: ",
  "The scan failed:\n": "El análisis ha fallado:\n",
  "{n} mod(s) ready, {m} to download": "{n} mod(s) listo(s), {m} por descargar",
  ", {f} optional": ", {f} opcional(es)",
  "Click a mod to read in full which file to take.": "Haga clic en un mod para leer completo qué archivo descargar.",
  "{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nContinue anyway?": "Se omitirán {v0} mod(s) que faltan y {v1} incompleto(s). Algunos mods posteriores pueden depender de ellos.\n\n¿Continuar de todos modos?",
  "Install": "Instalar",
  "The game's Override folder already contains {v0} file(s).\nThe build is meant for a game without mods: conflicts are possible.\n\nInstall anyway?": "La carpeta Override del juego ya contiene {v0} archivo(s).\nLa build está pensada para un juego sin mods: puede haber conflictos.\n\n¿Instalar de todos modos?",
  "Tick at least one option for mod(s): ": "Marque al menos una opción para el/los mod(s): ",
  "Stop after the current mod": "Detener tras el mod actual",
  "Stop requested: finishing the current mod…": "Detención solicitada: terminando el mod actual…",
  "Close": "Cerrar",
  "Open Credits.txt": "Abrir Credits.txt",
  "Open the log": "Abrir el registro",
  "Browse…": "Examinar…",
  "Game language: {v0}. The mods will be translated and the game text corrected.": "Idioma del juego: {v0}. Los mods se traducirán y se corregirá el texto del juego.",
  "Game language: {v0}. The mods will be translated.": "Idioma del juego: {v0}. Los mods se traducirán.",
  "Game language: {v0}. The mods will be installed as they are (in English), without the French-version steps.": "Idioma del juego: {v0}. Los mods se instalarán tal cual (en inglés), sin los pasos propios de la versión francesa.",
  ", {p} incomplete": ", {p} incompleto(s)",
  "Open the next 10 ({v0} left)": "Abrir las 10 siguientes (quedan {v0})",
  "All pages have been opened": "Se han abierto todas las páginas",
  "Translation patch not found: the mods will stay in English.": "No se encuentra el paquete de traducción: los mods quedarán en inglés.",
  "Last steps, to do yourself:": "Últimos pasos, que debe hacer usted:",
  "Thanks to the mod authors: their names and links are in Credits.txt. Any author can ask for their mod to be removed from this installer.": "Gracias a los autores de los mods: sus nombres y enlaces están en Credits.txt. Cualquier autor puede pedir que se retire su mod de este instalador.",
  "No special instruction for this mod: take the main file.": "Sin indicación especial para este mod: descargue el archivo principal.",
  "No choices for the mods found.": "No hay opciones para los mods encontrados.",
  "Installed mods": "Mods instalados",
  "by ": "por ",
  "Not recognised, ignored ({v0}, newest first): ": "No reconocidos, ignorados ({v0}, los más recientes primero): ",
  "Install this optional mod ★  (untick to keep the original files or those of another mod)": "Instalar este mod opcional ★  (desmarque para conservar los archivos originales o los de otro mod)",
  "Style (only one):": "Estilo (solo uno):",
  "Installer options:": "Opciones del instalador:",
  "Mod {v0} of {v1}: ": "Mod {v0} de {v1}: ",
  "  (to match mod {v0})": "  (a juego con el mod {v0})",
  "(mod {v0} will follow this choice automatically)": "(el mod {v0} seguirá automáticamente esta opción)",
  "This folder does not exist.": "Esta carpeta no existe.",
  "This is not the KOTOR folder: chitin.key was not found.": "No es la carpeta de KOTOR: no se encuentra chitin.key.",
  "This is the KOTOR 1 folder, not KOTOR 2.": "Es la carpeta de KOTOR 1, no de KOTOR 2.",
  "swkotor2.exe was not found in this folder.": "No se encuentra swkotor2.exe en esta carpeta.",
  "{v0} version only": "solo versión en {v0}",
  "automatic step": "paso automático",
  "missing: ": "falta: ",
  "Credits - KOTOR 2 build (Neocities guide)": "Créditos – build de KOTOR 2 (guía de Neocities)",
  "Installed mods, in order:": "Mods instalados, en orden:",
  "Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);": "Herramientas: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);",
  "3C-FD Patcher (J); Neocities guide (KOTOR Community Portal).": "3C-FD Patcher (J); guía de Neocities (KOTOR Community Portal).",
  "Any author can ask for their mod to be removed from this installer.": "Cualquier autor puede pedir que se retire su mod de este instalador.",
  "KMRP will open. Check that it points to the game you have just installed:\n{v0}\nIf not, choose this folder in its window. Keep the default options.": "Se abrirá KMRP. Compruebe que apunta al juego que acaba de instalar:\n{v0}\nSi no es así, elija esta carpeta en su ventana. Mantenga las opciones predeterminadas.",
  "Run KMRP": "Ejecutar KMRP",
  "KMRP was not found in the downloads folder ({v0}): download it (link above) and run it yourself.": "No se ha encontrado KMRP en la carpeta de descargas ({v0}): descárguelo (enlace de arriba) y ejecútelo usted mismo.",
  "The KMRP-Windows-….exe file; the installer will run it at the end.": "El archivo KMRP-Windows-….exe; el instalador lo ejecutará al final.",
  "Continue?": "¿Continuar?",
  "Mod links at the next step · Guide: ": "Enlaces de los mods en el paso siguiente · Guía: ",
  "Do not follow the guide's installation instructions: the installer applies them for you. Just download the archives shown in the list, without opening them; the list also tells you which file to take when a page offers several.": "No siga las instrucciones de instalación de la guía: el instalador las aplica por usted. Descargue solo los archivos indicados en la lista, sin abrirlos; la lista también le dice qué archivo tomar cuando una página ofrece varios.",
  "TSLRCM will open. Choose the « {v0} » installation type (your game's language), keep the suggested folder:\n{v1}\nthen click Install. The installation will resume once TSLRCM is closed.": "Se abrirá TSLRCM. Elija el tipo de instalación « {v0} » (el idioma de su juego), conserve la carpeta propuesta:\n{v1}\ny haga clic en Install. La instalación continuará cuando se cierre TSLRCM.",
  "automatic check (patch applied by 3C-FD)": "comprobación automática (parche aplicado por 3C-FD)",
 },
 "it": {
  "This game has already been modified by the installer (its log installateur_k2.log or its folder sauvegarde_installateur is present).\n\nRunning the installer again on a modded game damages the build: mods cannot be applied twice.\n\nTo start again from a clean game:\n1. Put your saves aside if you want to keep them (the game's \"saves\" and \"cloudsaves\" folders).\n2. Uninstall the game (Steam or GOG), then delete what is left of its folder.\n3. Reinstall the game, then run the installer again.\n\nYour archives stay in the downloads folder: they will be recognised straight away, nothing needs to be downloaded again.": "Questo gioco è già stato modificato dall'installer (è presente il suo registro installateur_k2.log o la sua cartella sauvegarde_installateur).\n\nRipassare l'installer su un gioco già moddato danneggia la build: i mod non possono essere applicati due volte.\n\nPer ripartire da un gioco pulito:\n1. Metti da parte i tuoi salvataggi se vuoi conservarli (cartelle «saves» e «cloudsaves» del gioco).\n2. Disinstalla il gioco (Steam o GOG), poi elimina ciò che resta della sua cartella.\n3. Reinstalla il gioco, poi avvia di nuovo l'installer.\n\nI tuoi archivi restano nella cartella dei download: verranno riconosciuti subito, non c'è nulla da riscaricare.",
  "{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nNote: you will not be able to add them later. The installer refuses a game it has already modified, and you would have to start again from a clean game. The simplest is to download all the mods first.\n\nContinue anyway?": "{v0} mod mancante/i e {v1} incompleto/i verranno saltati. Alcuni mod successivi possono dipenderne.\n\nAttenzione: non potrai aggiungerli in seguito. L'installer rifiuta un gioco che ha già modificato e bisognerebbe ripartire da un gioco pulito. La cosa più semplice è scaricare prima tutti i mod.\n\nContinuare comunque?",
  "The button at the bottom left opens the download pages 10 at a time. Save the archives in the chosen folder without opening them, click \"Scan again\", then move on to the next 10. You can close the installer and resume later: the archives already downloaded will be recognised.": "Il pulsante in basso a sinistra apre le pagine di download 10 alla volta. Salva gli archivi nella cartella scelta senza aprirli, clicca su «Analizza di nuovo», poi passa alle 10 successive. Puoi chiudere l'installatore e riprendere più tardi: gli archivi già scaricati verranno riconosciuti.",
  "Open {v1} download pages ({v0} left)": "Apri {v1} pagine di download ({v0} rimanenti)",
  "Open the last download page": "Apri l'ultima pagina di download",
  "Open the download pages ({v1} of {v0})": "Apri le pagine di download ({v1} su {v0})",
  "The mod translation pack ({v0}) was not found in the downloads folder: the mods will stay in English.\n\nYou download it from its page, like the other mods (\"Transl.\" line of the list).\n\nContinue anyway?": "Il pacchetto di traduzione delle mod ({v0}) non è stato trovato nella cartella dei download: le mod resteranno in inglese.\n\nSi scarica dalla sua pagina, come le altre mod (riga \"Trad.\" dell'elenco).\n\nContinuare comunque?",
  "Transl.": "Trad.",
  "Mod translation ({v0})": "Traduzione delle mod ({v0})",
  "The {v0} file for your language, without unzipping it.": "Il file {v0} della tua lingua, senza estrarlo.",
  "Mod translation: ": "Traduzione delle mod: ",
  "Start the game": "Avvia il gioco",
  "swkotor2.exe was not found in {v0}.": "swkotor2.exe non è stato trovato in {v0}.",
  "The installer will close and start the game.": "L'installer si chiuderà e avvierà il gioco.",
  "The game could not be started: {v0}": "Impossibile avviare il gioco: {v0}",
  "7-Zip was not found: these archives cannot be read ({v0}). Install 7-Zip (https://www.7-zip.org), then click \"Scan again\".": "7-Zip non trovato: questi archivi non possono essere letti ({v0}). Installa 7-Zip (https://www.7-zip.org), poi clicca su \"Analizza di nuovo\".",
  "Unreadable archives ({v0}). Your 7-Zip may be too old: install the latest version (https://www.7-zip.org), then click \"Scan again\". Otherwise, download these archives again.": "Archivi illeggibili ({v0}). Il tuo 7-Zip potrebbe essere troppo vecchio: installa l'ultima versione (https://www.7-zip.org), poi clicca su \"Analizza di nuovo\". Altrimenti, scarica di nuovo questi archivi.",
  "Installer: Alcias01200, with the help of Claude (Anthropic AI).": "Installer: Alcias01200, con l'aiuto di Claude (IA di Anthropic).",
  "Installer testing and review: The_Chaser_One and PoopaPapaPalpatine.": "Test e revisione dell'installatore: The_Chaser_One e PoopaPapaPalpatine.",
  "archive recognised, nothing to download ({v0}).": "archivio riconosciuto, niente da scaricare ({v0}).",
  "Interface translations reviewed by: ": "Traduzioni dell'interfaccia riviste da: ",
  "Installation": "Installazione",
  "KOTOR 2 installer - Neocities mod build": "Installer di KOTOR 2 – build di mod Neocities",
  "Open the download pages (10 of {v0})": "Apri le pagine di download (10 su {v0})",
  "✓ found": "✓ trovato",
  "◐ incomplete": "◐ incompleto",
  "✗ to download": "✗ da scaricare",
  "– not installed": "– non installato",
  "… pending": "… in attesa",
  "✋ manual": "✋ manuale",
  "○ optional": "○ facoltativo",
  "Folders": "Cartelle",
  "Choices": "Scelte",
  "Done": "Fine",
  "Install the KOTOR 2 mod build": "Installa la build di mod di KOTOR 2",
  "This assistant installs the mods you have downloaded, in the order of the Neocities guide, with the build's options (when a language pack exists for your game, the mods are also translated). Every mod remains its author's work: their name and link are shown at each step and gathered in Credits.txt. Any author can ask for their mod to be removed.": "Questo assistente installa le mod che hai scaricato, nell'ordine della guida Neocities, con le opzioni della build (se esiste un pacchetto per la lingua del tuo gioco, le mod vengono anche tradotte). Ogni mod resta opera del suo autore: nome e link sono mostrati a ogni passaggio e raccolti in Credits.txt. Ogni autore può chiedere la rimozione della propria mod.",
  "Game folder": "Cartella del gioco",
  "The folder that contains swkotor2.exe. Tip: start from a clean install of the game, with no other mod.": "La cartella che contiene swkotor2.exe. Consiglio: parti da un'installazione pulita del gioco, senza altre mod.",
  "Downloaded mods folder": "Cartella delle mod scaricate",
  "A folder only for the mod archives (.zip, .7z, .rar), for example \"KOTOR 2 Mods\": create it, then save your downloads there without unzipping them. Their names do not matter: each mod is recognised from its content.": "Una cartella riservata agli archivi delle mod (.zip, .7z, .rar), per esempio «Mod KOTOR 2»: creala e salva lì i tuoi download senza estrarli. Il nome non conta: ogni mod viene riconosciuta dal suo contenuto.",
  "First choose the folder reserved for the mod archives.": "Indica prima la cartella riservata agli archivi delle mod.",
  "Scanning the downloads…": "Analisi dei download…",
  "Opening each archive to recognise the mods. This can take a minute.": "Apertura di ogni archivio per riconoscere le mod. Può richiedere un minuto.",
  "Double-click a mod to open its download page. Put the archives in the chosen folder, then click \"Scan again\". You can also go on without the missing mods. If Deadly Stream shows \"Something went wrong\", go back to the previous page (← arrow) and click Download again.": "Fai doppio clic su una mod per aprirne la pagina di download. Metti gli archivi nella cartella scelta, poi clicca su «Analizza di nuovo». Puoi anche proseguire senza le mod mancanti. Se Deadly Stream mostra «Something went wrong», torna alla pagina precedente (freccia ←) e clicca di nuovo su Download.",
  "Your choices": "Le tue scelte",
  "Everything is ticked as the Neocities guide recommends (★). Where the guide leaves the choice open, ★ marks the build's setting. You can change any choice; the ticked installer options will be installed in the order shown.": "Tutto è spuntato come consiglia la guida Neocities (★). Dove la guida lascia la scelta, ★ indica l'impostazione della build. Puoi modificare ogni scelta; le opzioni degli installer spuntate verranno installate nell'ordine mostrato.",
  "Do not close this window. Each step shows the mod and its author.": "Non chiudere questa finestra. Ogni passaggio indica la mod e il suo autore.",
  "The installation was interrupted": "L'installazione si è interrotta",
  "{v0} mod(s) installed, {v1} error(s), {v2} warning(s). Details are in installateur_k2.log, in the game folder.": "{v0} mod installate, {v1} errore/i, {v2} avviso/i. Il dettaglio è in installateur_k2.log, nella cartella del gioco.",
  "The downloaded mods folder does not exist.": "La cartella delle mod scaricate non esiste.",
  "Author": "Autore",
  "Status": "Stato",
  "Which file to take": "Quale file prendere",
  "Recognised archive / detail": "Archivio riconosciuto / dettaglio",
  "Continue": "Continua",
  "Scan again": "Analizza di nuovo",
  "Back": "Indietro",
  "Preparing…": "Preparazione…",
  "Installation stopped": "Installazione interrotta",
  "Installation complete": "Installazione completata",
  "Mod page": "Pagina della mod",
  "The download links of each mod are shown at the next step. The full guide: ": "I link di download di ogni mod sono mostrati al passaggio successivo. La guida completa: ",
  "Scan the downloads": "Analizza i download",
  "Quit": "Esci",
  "Game folder: ": "Cartella del gioco: ",
  "The scan failed:\n": "L'analisi non è riuscita:\n",
  "{n} mod(s) ready, {m} to download": "{n} mod pronte, {m} da scaricare",
  ", {f} optional": ", {f} facoltative",
  "Click a mod to read in full which file to take.": "Clicca su una mod per leggere per intero quale file prendere.",
  "{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nContinue anyway?": "{v0} mod mancanti e {v1} incomplete verranno saltate. Alcune mod successive potrebbero dipenderne.\n\nContinuare comunque?",
  "Install": "Installa",
  "The game's Override folder already contains {v0} file(s).\nThe build is meant for a game without mods: conflicts are possible.\n\nInstall anyway?": "La cartella Override del gioco contiene già {v0} file.\nLa build è pensata per un gioco senza mod: sono possibili conflitti.\n\nInstallare comunque?",
  "Tick at least one option for mod(s): ": "Spunta almeno un'opzione per le mod: ",
  "Stop after the current mod": "Fermati dopo la mod in corso",
  "Stop requested: finishing the current mod…": "Arresto richiesto: completamento della mod in corso…",
  "Close": "Chiudi",
  "Open Credits.txt": "Apri Credits.txt",
  "Open the log": "Apri il registro",
  "Browse…": "Sfoglia…",
  "Game language: {v0}. The mods will be translated and the game text corrected.": "Lingua del gioco: {v0}. Le mod verranno tradotte e il testo del gioco corretto.",
  "Game language: {v0}. The mods will be translated.": "Lingua del gioco: {v0}. Le mod verranno tradotte.",
  "Game language: {v0}. The mods will be installed as they are (in English), without the French-version steps.": "Lingua del gioco: {v0}. Le mod verranno installate così come sono (in inglese), senza i passaggi della versione francese.",
  ", {p} incomplete": ", {p} incomplete",
  "Open the next 10 ({v0} left)": "Apri le 10 successive ({v0} rimanenti)",
  "All pages have been opened": "Tutte le pagine sono state aperte",
  "Translation patch not found: the mods will stay in English.": "Pacchetto di traduzione non trovato: le mod resteranno in inglese.",
  "Last steps, to do yourself:": "Ultimi passaggi, da fare da te:",
  "Thanks to the mod authors: their names and links are in Credits.txt. Any author can ask for their mod to be removed from this installer.": "Grazie agli autori delle mod: i loro nomi e link sono in Credits.txt. Ogni autore può chiedere la rimozione della propria mod da questo installer.",
  "No special instruction for this mod: take the main file.": "Nessuna indicazione particolare per questa mod: prendi il file principale.",
  "No choices for the mods found.": "Nessuna scelta per le mod trovate.",
  "Installed mods": "Mod installate",
  "by ": "di ",
  "Not recognised, ignored ({v0}, newest first): ": "Non riconosciuti, ignorati ({v0}, i più recenti per primi): ",
  "Install this optional mod ★  (untick to keep the original files or those of another mod)": "Installa questa mod facoltativa ★  (deseleziona per mantenere i file originali o quelli di un'altra mod)",
  "Style (only one):": "Stile (uno solo):",
  "Installer options:": "Opzioni dell'installer:",
  "Mod {v0} of {v1}: ": "Mod {v0} di {v1}: ",
  "  (to match mod {v0})": "  (da abbinare alla mod {v0})",
  "(mod {v0} will follow this choice automatically)": "(la mod {v0} seguirà automaticamente questa scelta)",
  "This folder does not exist.": "Questa cartella non esiste.",
  "This is not the KOTOR folder: chitin.key was not found.": "Non è la cartella di KOTOR: chitin.key non trovato.",
  "This is the KOTOR 1 folder, not KOTOR 2.": "È la cartella di KOTOR 1, non di KOTOR 2.",
  "swkotor2.exe was not found in this folder.": "swkotor2.exe non trovato in questa cartella.",
  "{v0} version only": "solo versione in {v0}",
  "automatic step": "passaggio automatico",
  "missing: ": "manca: ",
  "Credits - KOTOR 2 build (Neocities guide)": "Crediti – build di KOTOR 2 (guida Neocities)",
  "Installed mods, in order:": "Mod installate, in ordine:",
  "Tools: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);": "Strumenti: HoloPatcher / PyKotor (th3w1zard1, LGPL-3.0); TSLPatcher (stoffe, Fair Strides);",
  "3C-FD Patcher (J); Neocities guide (KOTOR Community Portal).": "3C-FD Patcher (J); guida Neocities (KOTOR Community Portal).",
  "Any author can ask for their mod to be removed from this installer.": "Ogni autore può chiedere la rimozione della propria mod da questo installer.",
  "KMRP will open. Check that it points to the game you have just installed:\n{v0}\nIf not, choose this folder in its window. Keep the default options.": "KMRP si aprirà. Verifica che punti al gioco che hai appena installato:\n{v0}\nIn caso contrario, scegli questa cartella nella sua finestra. Mantieni le opzioni predefinite.",
  "Run KMRP": "Avvia KMRP",
  "KMRP was not found in the downloads folder ({v0}): download it (link above) and run it yourself.": "KMRP non è stato trovato nella cartella dei download ({v0}): scaricalo (link qui sopra) e avvialo tu stesso.",
  "The KMRP-Windows-….exe file; the installer will run it at the end.": "Il file KMRP-Windows-….exe; l'installer lo avvierà alla fine.",
  "Continue?": "Continuare?",
  "Mod links at the next step · Guide: ": "Link delle mod nel passaggio successivo · Guida: ",
  "Do not follow the guide's installation instructions: the installer applies them for you. Just download the archives shown in the list, without opening them; the list also tells you which file to take when a page offers several.": "Non seguire le istruzioni di installazione della guida: l'installatore le applica al posto tuo. Scarica soltanto gli archivi indicati nell'elenco, senza aprirli; l'elenco ti dice anche quale file prendere quando una pagina ne offre diversi.",
  "TSLRCM will open. Choose the « {v0} » installation type (your game's language), keep the suggested folder:\n{v1}\nthen click Install. The installation will resume once TSLRCM is closed.": "Si aprirà TSLRCM. Scegli il tipo di installazione « {v0} » (la lingua del tuo gioco), mantieni la cartella proposta:\n{v1}\npoi clicca su Install. L'installazione riprenderà quando TSLRCM sarà chiuso.",
  "automatic check (patch applied by 3C-FD)": "controllo automatico (patch applicata da 3C-FD)",
 }
}

# textes ajoutes pour K2
TEXTES['de'].update({"  (your game's language)": "  (Sprache Ihres Spiels)", "  (your screen format)": "  (Format Ihres Bildschirms)"})
TEXTES['es'].update({"  (your game's language)": "  (idioma de su juego)", "  (your screen format)": "  (formato de su pantalla)"})
TEXTES['it'].update({"  (your game's language)": "  (lingua del tuo gioco)", "  (your screen format)": "  (formato del tuo schermo)"})
# alerte Override K2
TEXTES['de']["The game's Override folder contains {v0} file(s) that do not come from the original game, for example: {v1}.\n\n(The files Aspyr installs with the Steam version are recognised: they cause no problem.)\n\nThe build is meant for a game without mods: these files may conflict with it. The safest option is a clean reinstall of the game.\n\nInstall anyway?"] = "Der Override-Ordner des Spiels enthält {v0} Datei(en), die nicht aus dem Originalspiel stammen, zum Beispiel: {v1}.\n\n(Die Dateien, die Aspyr mit der Steam-Version installiert, werden erkannt: Sie verursachen keine Probleme.)\n\nDer Build ist für ein Spiel ohne Mods gedacht: Diese Dateien können mit ihm in Konflikt geraten. Am sichersten ist eine saubere Neuinstallation des Spiels.\n\nTrotzdem installieren?"
TEXTES['es']["The game's Override folder contains {v0} file(s) that do not come from the original game, for example: {v1}.\n\n(The files Aspyr installs with the Steam version are recognised: they cause no problem.)\n\nThe build is meant for a game without mods: these files may conflict with it. The safest option is a clean reinstall of the game.\n\nInstall anyway?"] = "La carpeta Override del juego contiene {v0} archivo(s) que no proceden del juego original, por ejemplo: {v1}.\n\n(Los archivos que Aspyr instala con la versión de Steam se reconocen: no causan ningún problema.)\n\nLa build está pensada para un juego sin mods: estos archivos pueden entrar en conflicto con ella. Lo más seguro es reinstalar el juego desde cero.\n\n¿Instalar de todos modos?"
TEXTES['it']["The game's Override folder contains {v0} file(s) that do not come from the original game, for example: {v1}.\n\n(The files Aspyr installs with the Steam version are recognised: they cause no problem.)\n\nThe build is meant for a game without mods: these files may conflict with it. The safest option is a clean reinstall of the game.\n\nInstall anyway?"] = "La cartella Override del gioco contiene {v0} file che non provengono dal gioco originale, per esempio: {v1}.\n\n(I file che Aspyr installa con la versione Steam vengono riconosciuti: non causano alcun problema.)\n\nLa build è pensata per un gioco senza mod: questi file possono entrare in conflitto con essa. La cosa più sicura è reinstallare il gioco da zero.\n\nInstallare comunque?"
# 3C-FD K2
TEXTES['de'].update({"3C-FD will open.\n\n1. « Patches » tab: click « Load exe » (the tool finds swkotor2.exe on its own).\n2. Tick every patch EXCEPT « Borderless Window ».\n3. Click « Apply » (not « Save INI », which only saves the settings).\n4. Close 3C-FD: the installation will resume on its own.": "3C-FD wird geöffnet.\n\n1. Reiter « Patches »: Klicken Sie auf « Load exe » (das Werkzeug findet swkotor2.exe selbst).\n2. Alle Patches ankreuzen AUSSER « Borderless Window ».\n3. Auf « Apply » klicken (nicht auf « Save INI », das nur die Einstellungen speichert).\n4. 3C-FD schließen: Die Installation läuft von selbst weiter.", "swkotor2.exe is not (fully) patched by 3C-FD (missing: {v0}).\n\nDid you click « Apply »? « Save INI » only saves the settings.\n\nRun 3C-FD again?": "swkotor2.exe ist nicht (vollständig) von 3C-FD gepatcht (fehlt: {v0}).\n\nHaben Sie auf « Apply » geklickt? « Save INI » speichert nur die Einstellungen.\n\n3C-FD erneut starten?"})
TEXTES['es'].update({"3C-FD will open.\n\n1. « Patches » tab: click « Load exe » (the tool finds swkotor2.exe on its own).\n2. Tick every patch EXCEPT « Borderless Window ».\n3. Click « Apply » (not « Save INI », which only saves the settings).\n4. Close 3C-FD: the installation will resume on its own.": "Se abrirá 3C-FD.\n\n1. Pestaña « Patches »: pulse « Load exe » (la herramienta encuentra swkotor2.exe sola).\n2. Marque todos los parches EXCEPTO « Borderless Window ».\n3. Haga clic en « Apply » (no en « Save INI », que solo guarda los ajustes).\n4. Cierre 3C-FD: la instalación continuará sola.", "swkotor2.exe is not (fully) patched by 3C-FD (missing: {v0}).\n\nDid you click « Apply »? « Save INI » only saves the settings.\n\nRun 3C-FD again?": "swkotor2.exe no está (completamente) parcheado por 3C-FD (falta: {v0}).\n\n¿Hizo clic en « Apply »? « Save INI » solo guarda los ajustes.\n\n¿Volver a abrir 3C-FD?"})
TEXTES['it'].update({"3C-FD will open.\n\n1. « Patches » tab: click « Load exe » (the tool finds swkotor2.exe on its own).\n2. Tick every patch EXCEPT « Borderless Window ».\n3. Click « Apply » (not « Save INI », which only saves the settings).\n4. Close 3C-FD: the installation will resume on its own.": "Si aprirà 3C-FD.\n\n1. Scheda « Patches »: clicca su « Load exe » (lo strumento trova swkotor2.exe da solo).\n2. Spunta tutte le patch TRANNE « Borderless Window ».\n3. Clicca su « Apply » (non su « Save INI », che salva solo le impostazioni).\n4. Chiudi 3C-FD: l'installazione riprenderà da sola.", "swkotor2.exe is not (fully) patched by 3C-FD (missing: {v0}).\n\nDid you click « Apply »? « Save INI » only saves the settings.\n\nRun 3C-FD again?": "swkotor2.exe non è (completamente) patchato da 3C-FD (manca: {v0}).\n\nHai cliccato su « Apply »? « Save INI » salva solo le impostazioni.\n\nRiavviare 3C-FD?"})
# facultatifs K2
TEXTES['de'].update({"Install this optional mod": "Diesen optionalen Mod installieren", "  (untick to keep the original files or those of another mod)": "  (abwählen, um die Originaldateien oder die eines anderen Mods zu behalten)"})
TEXTES['es'].update({"Install this optional mod": "Instalar este mod opcional", "  (untick to keep the original files or those of another mod)": "  (desmarque para conservar los archivos originales o los de otro mod)"})
TEXTES['it'].update({"Install this optional mod": "Installa questa mod facoltativa", "  (untick to keep the original files or those of another mod)": "  (deseleziona per mantenere i file originali o quelli di un'altra mod)"})

# langue et dossier du jeu en tete de la page des mods (07/12/2026)
TEXTES['de']["Game in {v0}: {v1}"] = "Spiel auf {v0}: {v1}"
TEXTES['es']["Game in {v0}: {v1}"] = "Juego en {v0}: {v1}"
TEXTES['it']["Game in {v0}: {v1}"] = "Gioco in {v0}: {v1}"

# ancienne version du jeu, branche Steam « legacypc » (18/12/2026) ; noms des menus relevés dans Steam
_ANCIENNE = ('This is an old version of KOTOR 2: the mods of the build need the version updated by Aspyr.\n\n'
             'On Steam: right-click the game > Properties > Game Versions & Betas, choose "Default Public Version" instead of "legacypc", then wait for the update to finish.\n\n'
             'On GOG: install the latest version of the game.\n\n'
             'Then run the analysis again. Nothing has been changed in your game.')
TEXTES['de'][_ANCIENNE] = ('Dies ist eine alte Version von KOTOR 2: Die Mods der Build benötigen die von Aspyr aktualisierte Version.\n\n'
                          'Auf Steam: Rechtsklick auf das Spiel > Eigenschaften > Spielversionen und Betas, wählen Sie „Öffentliche Standardversion“ statt „legacypc“ und warten Sie, bis das Update abgeschlossen ist.\n\n'
                          'Auf GOG: Installieren Sie die neueste Version des Spiels.\n\n'
                          'Starten Sie danach die Analyse erneut. An Ihrem Spiel wurde nichts geändert.')
TEXTES['es'][_ANCIENNE] = ('Esta versión de KOTOR 2 es antigua: los mods de la build necesitan la versión actualizada por Aspyr.\n\n'
                          'En Steam: clic derecho en el juego > Propiedades > Versiones y betas del juego, elija «Versión pública predeterminada» en lugar de «legacypc» y espere a que termine la actualización.\n\n'
                          'En GOG: instale la última versión del juego.\n\n'
                          'Después, vuelva a iniciar el análisis. No se ha modificado nada en su juego.')
TEXTES['it'][_ANCIENNE] = ('Questa versione di KOTOR 2 è vecchia: le mod della build richiedono la versione aggiornata da Aspyr.\n\n'
                          "Su Steam: clic destro sul gioco > Proprietà > Versioni e beta del gioco, scegli «Versione pubblica predefinita» al posto di «legacypc», poi attendi la fine dell'aggiornamento.\n\n"
                          "Su GOG: installa l'ultima versione del gioco.\n\n"
                          "Poi riavvia l'analisi. Nel tuo gioco non è stato modificato nulla.")

# interface et jeu dans deux langues differentes (18/12/2026)
_AUTRE_LANGUE = ('Your game is in {v0}, but you chose the installer in {v1}.\n\n'
                 'The build is always installed in the language of the game: here, {v0}.\n\n'
                 'To play in {v1}, change the language of the game first (on Steam: right-click the game > Properties > General > Language), wait for the update to finish, then run the analysis again.\n\n'
                 'Continue with the game in {v0}?')
TEXTES['de'][_AUTRE_LANGUE] = ('Ihr Spiel ist auf {v0}, aber Sie haben den Installer auf {v1} gewählt.\n\n'
                              'Die Build wird immer in der Sprache des Spiels installiert: hier auf {v0}.\n\n'
                              'Um auf {v1} zu spielen, ändern Sie zuerst die Sprache des Spiels (auf Steam: Rechtsklick auf das Spiel > Eigenschaften > Allgemein > Sprache), warten Sie, bis das Update abgeschlossen ist, und starten Sie die Analyse dann erneut.\n\n'
                              'Mit dem Spiel auf {v0} fortfahren?')
TEXTES['es'][_AUTRE_LANGUE] = ('Su juego está en {v0}, pero ha elegido el instalador en {v1}.\n\n'
                              'La build se instala siempre en el idioma del juego: aquí, en {v0}.\n\n'
                              'Para jugar en {v1}, cambie primero el idioma del juego (en Steam: clic derecho en el juego > Propiedades > General > Idioma), espere a que termine la actualización y vuelva a iniciar el análisis.\n\n'
                              '¿Continuar con el juego en {v0}?')
TEXTES['it'][_AUTRE_LANGUE] = ("Il tuo gioco è in {v0}, ma hai scelto l'installer in {v1}.\n\n"
                              'La build viene sempre installata nella lingua del gioco: qui, in {v0}.\n\n'
                              "Per giocare in {v1}, cambia prima la lingua del gioco (su Steam: clic destro sul gioco > Proprietà > Generali > Lingua), attendi la fine dell'aggiornamento, poi riavvia l'analisi.\n\n"
                              'Continuare con il gioco in {v0}?')

# v1.0.3 : texte defilant d'ouverture telecharge dans une autre langue (confirmation, 18/12)
_CRAWL = ("Your game is in {v0}, but the opening crawl you downloaded is in {v1}.\n\n"
          "Do you want to install it in {v1} anyway?\n\n"
          "Yes: the opening crawl will be in {v1}, the rest of the game does not change.\n"
          "No: back to the list, to download the version in {v0}.")
TEXTES['de'][_CRAWL] = ("Ihr Spiel ist auf {v0}, aber der Eröffnungstext, den Sie heruntergeladen haben, ist auf {v1}.\n\n"
                        "Möchten Sie ihn trotzdem auf {v1} installieren?\n\n"
                        "Ja: Der Eröffnungstext ist dann auf {v1}, der Rest des Spiels ändert sich nicht.\n"
                        "Nein: zurück zur Liste, um die Version auf {v0} herunterzuladen.")
TEXTES['es'][_CRAWL] = ("Su juego está en {v0}, pero el texto inicial deslizante que ha descargado está en {v1}.\n\n"
                        "¿Quiere instalarlo en {v1} de todos modos?\n\n"
                        "Sí: el texto inicial estará en {v1}; el resto del juego no cambia.\n"
                        "No: volver a la lista para descargar la versión en {v0}.")
TEXTES['it'][_CRAWL] = ("Il tuo gioco è in {v0}, ma il testo di apertura a scorrimento che hai scaricato è in {v1}.\n\n"
                        "Vuoi installarlo comunque in {v1}?\n\n"
                        "Sì: il testo di apertura sarà in {v1}, il resto del gioco non cambia.\n"
                        "No: torna all'elenco per scaricare la versione in {v0}.")

# v1.0.3 : temps et place a prevoir (accueil), place insuffisante (avant l'installation), 18/12
_PREVOIR = ("Allow several hours to download the mods (about 180 archives), then 5 to 30 minutes to install, depending on the computer.\n"
            "Disk space with Pops Maellard's cutscenes in 2560x1440: about 35 GB for the archives and 35 GB more for the game. Without cutscenes: about 8 GB and 15 GB.")
_PLACE = ("There may not be enough space on drive {v0}: about {v1} GB are needed during the installation, and {v2} GB are free.\n\n"
          "If the drive fills up, the installation will be incomplete and you will have to start again from a clean game. Free some space, then click \"Install\" again.\n\n"
          "Continue anyway?")
TEXTES['de'][_PREVOIR] = ("Planen Sie mehrere Stunden für das Herunterladen der Mods ein (etwa 180 Archive), danach je nach Computer 5 bis 30 Minuten für die Installation.\n"
                          "Speicherplatz mit den Zwischensequenzen von Pops Maellard in 2560x1440: etwa 35 GB für die Archive und weitere 35 GB für das Spiel. Ohne Zwischensequenzen: etwa 8 GB und 15 GB.")
TEXTES['de'][_PLACE] = ("Auf dem Laufwerk {v0}: ist möglicherweise nicht genug Platz: Während der Installation werden etwa {v1} GB benötigt, {v2} GB sind frei.\n\n"
                        "Wenn das Laufwerk voll wird, bleibt die Installation unvollständig und Sie müssen mit einem sauberen Spiel neu beginnen. Schaffen Sie Platz und klicken Sie dann erneut auf „Installieren“.\n\n"
                        "Trotzdem fortfahren?")
TEXTES['de']["Read before you start"] = "Vor dem Start lesen"
TEXTES['es']["Read before you start"] = "Leer antes de empezar"
TEXTES['it']["Read before you start"] = "Da leggere prima di iniziare"
TEXTES['de'].update({"Free space: ": "Freier Speicherplatz: ", "{v0} GB on {v1}": "{v0} GB auf {v1}"})
TEXTES['es'][_PREVOIR] = ("Prevea varias horas para descargar los mods (unos 180 archivos) y después de 5 a 30 minutos de instalación, según el ordenador.\n"
                          "Espacio en disco con las cinemáticas de Pops Maellard en 2560x1440: unos 35 GB para los archivos descargados y otros 35 GB para el juego. Sin cinemáticas: unos 8 GB y 15 GB.")
TEXTES['es'][_PLACE] = ("Puede que no haya espacio suficiente en el disco {v0}: se necesitan unos {v1} GB durante la instalación y hay {v2} GB libres.\n\n"
                        "Si el disco se llena, la instalación quedará incompleta y habrá que empezar de nuevo con un juego limpio. Libere espacio y vuelva a hacer clic en «Instalar».\n\n"
                        "¿Continuar de todos modos?")
TEXTES['es'].update({"Free space: ": "Espacio libre: ", "{v0} GB on {v1}": "{v0} GB en {v1}"})
TEXTES['it'][_PREVOIR] = ("Prevedi diverse ore per scaricare le mod (circa 180 archivi), poi da 5 a 30 minuti di installazione, a seconda del computer.\n"
                          "Spazio su disco con i filmati di Pops Maellard in 2560x1440: circa 35 GB per gli archivi e altri 35 GB per il gioco. Senza filmati: circa 8 GB e 15 GB.")
TEXTES['it'][_PLACE] = ("Potrebbe non esserci abbastanza spazio sul disco {v0}: servono circa {v1} GB durante l'installazione e {v2} GB sono liberi.\n\n"
                        "Se il disco si riempie, l'installazione resterà incompleta e dovrai ripartire da un gioco pulito. Libera spazio, poi fai di nuovo clic su «Installa».\n\n"
                        "Continuare comunque?")
TEXTES['it'].update({"Free space: ": "Spazio libero: ", "{v0} GB on {v1}": "{v0} GB su {v1}"})
for _l, _t in (("de", "Zum Vergrößern klicken"), ("es", "Haga clic para ampliar"), ("it", "Fai clic per ingrandire")):
    TEXTES[_l]["Click to enlarge"] = _t

# v1.0.7 : versions des mods
_VERSIONS = ("⚠ old version", "Version {v0} is available.",
             "version {v0} found, version {v1} is available. Double-click to open its page.",
             "Newer versions to download: {v0}. Put them in the folder, then click \"Scan again\". "
             "You can also go on with the versions you have.",
             "Older versions, ignored ({v0}): ")
TEXTES["de"].update(zip(_VERSIONS, (
    "⚠ alte Version", "Version {v0} ist verfügbar.",
    "Version {v0} gefunden, Version {v1} ist verfügbar. Doppelklicken Sie, um die Seite zu öffnen.",
    "Neuere Versionen zum Herunterladen: {v0}. Legen Sie sie in den Ordner und klicken Sie dann auf „Erneut analysieren“. "
    "Sie können auch mit Ihren Versionen fortfahren.",
    "Ältere Versionen, ignoriert ({v0}): ")))
TEXTES["es"].update(zip(_VERSIONS, (
    "⚠ versión antigua", "La versión {v0} está disponible.",
    "se ha encontrado la versión {v0}; la {v1} está disponible. Haga doble clic para abrir su página.",
    "Versiones más recientes por descargar: {v0}. Colóquelas en la carpeta y haga clic en «Volver a analizar». "
    "También puede continuar con sus versiones.",
    "Versiones más antiguas, ignoradas ({v0}): ")))
TEXTES["it"].update(zip(_VERSIONS, (
    "⚠ versione vecchia", "La versione {v0} è disponibile.",
    "trovata la versione {v0}, è disponibile la {v1}. Fai doppio clic per aprire la sua pagina.",
    "Versioni più recenti da scaricare: {v0}. Mettile nella cartella, poi fai clic su «Analizza di nuovo». "
    "Puoi anche continuare con le tue versioni.",
    "Versioni più vecchie, ignorate ({v0}): ")))

# v1.0.7 : recuperer les archives du dossier Telechargements
_RECUP = ("not enough space on drive {v0}", "incomplete copy", "The search failed:\n",
          "No new archive of the build in {v0}.", "… and {v0} more",
          "Archives of the build found in your downloads: {v0}\n\n{v1}\n\nMove them to {v2}?\n\nYour other files will not be touched.",
          "Moving the archives…",
          "Do not close the installer. From one drive to another, large archives take a few minutes.",
          "These archives could not be moved (they are still in your downloads):",
          "Searching your downloads…",
          "Only the archives of the build's mods are searched for. Nothing is moved without your agreement.",
          "Collect my downloads")
TEXTES["de"].update(zip(_RECUP, (
    "nicht genug Speicherplatz auf Laufwerk {v0}", "unvollständige Kopie", "Die Suche ist fehlgeschlagen:\n",
    "Kein neues Archiv des Builds in {v0}.", "… und {v0} weitere",
    "Archive des Builds in Ihren Downloads gefunden: {v0}\n\n{v1}\n\nNach {v2} verschieben?\n\nIhre anderen Dateien werden nicht angerührt.",
    "Archive werden verschoben…",
    "Schließen Sie das Installationsprogramm nicht. Von einem Laufwerk zum anderen dauern große Archive einige Minuten.",
    "Diese Archive konnten nicht verschoben werden (sie sind noch in Ihren Downloads):",
    "Ihre Downloads werden durchsucht…",
    "Es wird nur nach den Archiven der Mods des Builds gesucht. Ohne Ihre Zustimmung wird nichts verschoben.",
    "Meine Downloads übernehmen")))
TEXTES["es"].update(zip(_RECUP, (
    "no hay espacio suficiente en el disco {v0}", "copia incompleta", "La búsqueda ha fallado:\n",
    "No hay ningún archivo nuevo de la build en {v0}.", "… y {v0} más",
    "Archivos de la build encontrados en sus descargas: {v0}\n\n{v1}\n\n¿Moverlos a {v2}?\n\nSus demás archivos no se tocarán.",
    "Moviendo los archivos…",
    "No cierre el instalador. De un disco a otro, los archivos grandes tardan unos minutos.",
    "Estos archivos no se han podido mover (siguen en sus descargas):",
    "Buscando en sus descargas…",
    "Solo se buscan los archivos de los mods de la build. No se mueve nada sin su consentimiento.",
    "Recuperar mis descargas")))
TEXTES["it"].update(zip(_RECUP, (
    "spazio insufficiente sul disco {v0}", "copia incompleta", "La ricerca non è riuscita:\n",
    "Nessun nuovo archivio della build in {v0}.", "… e altri {v0}",
    "Archivi della build trovati nei tuoi download: {v0}\n\n{v1}\n\nSpostarli in {v2}?\n\nGli altri tuoi file non verranno toccati.",
    "Spostamento degli archivi…",
    "Non chiudere l'installer. Da un disco all'altro, gli archivi grandi richiedono qualche minuto.",
    "Questi archivi non sono stati spostati (sono ancora nei tuoi download):",
    "Ricerca nei tuoi download…",
    "Vengono cercati solo gli archivi dei mod della build. Nulla viene spostato senza il tuo consenso.",
    "Recupera i miei download")))
