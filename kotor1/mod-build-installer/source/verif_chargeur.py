"""Empreinte du chargeur PyInstaller (runw.exe, utilise pour les fenetres sans console).
  python verif_chargeur.py noter    -> compare le chargeur installe a celui de la version officielle
                                       (telechargee par pip), puis ecrit chargeur_perso.txt
  python verif_chargeur.py verifier -> code 0 si le chargeur installe est bien le chargeur perso note"""
import hashlib, pathlib, subprocess, sys, tempfile, zipfile
import PyInstaller
dossier = pathlib.Path(PyInstaller.__file__).parent / "bootloader" / "Windows-64bit-intel"
runw = dossier / "runw.exe"
note = pathlib.Path(__file__).parent / "chargeur_perso.txt"
if not runw.is_file():
    print("ERREUR : chargeur introuvable :", runw); sys.exit(2)
h = hashlib.sha256(runw.read_bytes()).hexdigest()

if sys.argv[1:] == ["noter"]:
    # chargeur de la version officielle (wheel PyPI) pour s'assurer qu'on ne note pas celui-la
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, "-m", "pip", "download", f"pyinstaller=={PyInstaller.__version__}",
                            "--only-binary=:all:", "--no-deps", "--platform", "win_amd64", "-d", tmp],
                           capture_output=True, text=True)
        officiel = None
        for whl in pathlib.Path(tmp).glob("*.whl"):
            with zipfile.ZipFile(whl) as z:
                for n in z.namelist():
                    if n.endswith("bootloader/Windows-64bit-intel/runw.exe"):
                        officiel = hashlib.sha256(z.read(n)).hexdigest()
    if officiel is None:
        print("ATTENTION : chargeur officiel non telecharge, comparaison impossible.")
    elif officiel == h:
        print("ERREUR : le chargeur installe est le chargeur STANDARD (pas recompile)."); sys.exit(1)
    else:
        print("OK : chargeur different du chargeur standard", officiel)
    note.write_text(f"PyInstaller {PyInstaller.__version__}\nrunw.exe sha256 {h}\n", encoding="utf-8")
    print("Chargeur perso note :", h); sys.exit(0)

attendu = note.read_text(encoding="utf-8").split()[-1] if note.is_file() else ""
if h == attendu:
    print("OK : chargeur perso", h); sys.exit(0)
print("ATTENTION : le chargeur installe n'est pas le chargeur perso (", h, ")"); sys.exit(1)
