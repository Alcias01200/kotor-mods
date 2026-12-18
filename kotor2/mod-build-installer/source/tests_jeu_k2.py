"""Tests de jeu_k2.py.  Lancer :  python tests_jeu_k2.py
Variable K2_EXE_TEST (facultative) : dossier contenant swkotor2.exe (patche par 3C-FD)
et swkotor2.exe.bak (original) pour tester la detection sur de vrais fichiers."""
import os
import tempfile
import unittest
from pathlib import Path

import jeu_k2 as J

ICI = Path(__file__).parent


def creer(p: Path, contenu: bytes = b"x"):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(contenu)


class TestDossierJeu(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.jeu = self.t / "steamapps" / "common" / "Knights of the Old Republic II"

    def test_dossier_valide(self):
        creer(self.jeu / "chitin.key"); creer(self.jeu / "swkotor2.exe")
        self.assertIsNone(J.verifier_dossier_jeu(self.jeu))

    def test_dossier_k1(self):
        creer(self.jeu / "chitin.key"); creer(self.jeu / "swkotor.exe")
        self.assertIn("KOTOR 1", J.verifier_dossier_jeu(self.jeu))

    def test_sans_chitin(self):
        creer(self.jeu / "swkotor2.exe")
        self.assertIn("chitin.key", J.verifier_dossier_jeu(self.jeu))

    def test_workshop(self):
        creer(self.jeu / "chitin.key")
        self.assertEqual(J.contenu_workshop(self.jeu), [])
        creer(self.t / "steamapps" / "workshop" / "content" / "208580" / "485537937" / "a.txt")
        self.assertEqual(J.contenu_workshop(self.jeu), ["485537937"])

    def test_override(self):
        creer(self.jeu / "chitin.key")
        self.assertEqual(J.fichiers_override(self.jeu), 0)
        creer(self.jeu / "override" / "a.tga"); creer(self.jeu / "override" / "sous" / "b.tpc")
        self.assertEqual(J.fichiers_override(self.jeu), 2)

    def test_override_aspyr(self):
        """Les fichiers livres par Aspyr ne comptent pas ; un fichier d'Aspyr remplace par un mod, si."""
        creer(self.jeu / "chitin.key")
        o = self.jeu / "override"; o.mkdir()
        (o / "keymap.2da").write_bytes(b"x" * 6892)          # d'origine (nom et taille)
        (o / "Legal.tpc").write_bytes(b"x" * 524427)         # d'origine, casse differente
        self.assertEqual(J.fichiers_override_ajoutes(self.jeu), [])
        (o / "handmaiden.DLG").write_bytes(b"x" * 10)        # meme nom, autre taille : remplace par un mod
        creer(o / "a.tga")
        self.assertEqual(J.fichiers_override_ajoutes(self.jeu), ["a.tga", "handmaiden.DLG"])


class TestAttente(unittest.TestCase):
    def test_programme_qui_se_relance(self):
        """3C-FD : le processus lance (100) se ferme, son successeur (200) puis le petit-fils (300) tournent encore."""
        etats = iter([{200: 100, 300: 200, 1: 0}, {200: 100, 300: 200}, {300: 200}, {300: 200}, {}, {}, {}, {}, {}])
        vus = []
        def lire():
            e = next(etats); vus.append(e); return e
        J.attendre_descendants(100, lire=lire, pause=0, calme=3)
        self.assertEqual(len(vus), 7)          # 4 releves avec un descendant vivant, puis 3 releves vides

    def test_sans_descendant(self):
        n = []
        J.attendre_descendants(100, lire=lambda: n.append(1) or {1: 0}, pause=0, calme=3)
        self.assertEqual(len(n), 3)


    def test_vieux_processus_au_parent_homonyme(self):
        # 500 tourne depuis longtemps ; son parent mort portait le numero 100, reutilise par
        # le programme lance : il ne doit pas etre pris pour un descendant (blocage TSLRCM du 08/12)
        n = []
        J.attendre_descendants(100, lire=lambda: n.append(1) or {500: 100}, pause=0, calme=3,
                               depuis=1000.0, naissance=lambda p: 10.0)
        self.assertEqual(len(n), 3)

    def test_vrai_descendant_ne_apres_le_lancement(self):
        etats = iter([{200: 100}, {200: 100}, {}, {}, {}])
        vus = []
        def lire():
            e = next(etats); vus.append(e); return e
        J.attendre_descendants(100, lire=lire, pause=0, calme=3, depuis=1000.0, naissance=lambda p: 1001.0)
        self.assertEqual(len(vus), 5)

    def test_naissance_illisible_on_attend(self):
        etats = iter([{200: 100}, {}, {}, {}])
        vus = []
        def lire():
            e = next(etats); vus.append(e); return e
        J.attendre_descendants(100, lire=lire, pause=0, calme=3, depuis=1000.0, naissance=lambda p: None)
        self.assertEqual(len(vus), 4)


class TestDedoublonnage(unittest.TestCase):
    def test_tpc_avec_tga_ou_dds(self):
        jeu = Path(tempfile.mkdtemp())
        o = jeu / "Override"
        for n in ["A.tpc", "a.TGA",            # meme nom, casse differente : doublon
                  "B.tpc", "b.dds",            # doublon avec .dds
                  "C.tpc",                     # seul : garde
                  "D.tga",                     # seul : garde
                  "sous/E.tpc", "sous/E.tga",  # doublon dans un sous-dossier
                  "sous/F.tpc", "G.tga"]:      # F seul dans son dossier (G ailleurs) : garde
            creer(o / n)
        deplaces = J.dedoublonner_tpc(jeu)
        self.assertEqual(sorted(deplaces), sorted(["A.tpc", "B.tpc", str(Path("sous/E.tpc"))]))
        self.assertTrue((o / "C.tpc").exists() and (o / "sous" / "F.tpc").exists())
        self.assertTrue((jeu / "sauvegarde_installateur" / "tpc_doublons" / "A.tpc").exists())
        self.assertEqual(J.dedoublonner_tpc(jeu), [])          # deuxieme passage : plus rien


class TestRedrob(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()) / "Copy contents to TSL's Override folder"
        for n in ["P_BastilaH04.tpc", "C_HK50.tpc", "C_HK51.tpc", "C_DrdWar.mdl", "c_drdwar.MDX",
                  "N_Repsold.mdl", "P_MiraH.tpc", "Autre.tpc"]:
            creer(self.d / n)
        self.sauv = self.d.parent / "retires"
        self.cl = ICI / "donnees" / "cleanlist_k2.txt"

    def test_selection(self):
        # UCO (16) et Droid Animations Fix (122) installes ; K2CP (12) et Mira Unpoofed (61) non
        retires, inconnues = J.nettoyer_redrob(self.d, {16, 122}, self.cl, self.sauv)
        noms = sorted(r.split("  ")[0] for r in retires)
        self.assertEqual(noms, ["C_DrdWar.mdl", "C_HK50.tpc", "C_HK51.tpc", "P_BastilaH04.tpc", "c_drdwar.MDX"])
        self.assertEqual(inconnues, [])
        for n in ["N_Repsold.mdl", "P_MiraH.tpc", "Autre.tpc"]:
            self.assertTrue((self.d / n).exists(), n)

    def test_toutes_les_lignes_ont_une_correspondance(self):
        lignes = [m for m, _ in J.lire_cleanlist(self.cl)]
        self.assertEqual(len(lignes), 25)
        self.assertEqual([m for m in lignes if m not in J.CORRESPONDANCE_CLEANLIST], [])


class Test3CFD(unittest.TestCase):
    def test_exe_fictif(self):
        """Exe minimal : en-tete PE + reperes. Verifie aussi qu'un mode sans bordure applique empeche « complet »."""
        import struct
        def exe(laa, contenu):
            d = bytearray(5000)
            d[0:2] = b"MZ"; struct.pack_into("<I", d, 0x3C, 0x80); d[0x80:0x84] = b"PE\0\0"
            struct.pack_into("<H", d, 0x80 + 22, 0x0103 | (0x20 if laa else 0))
            d[4096:4112] = J.SIGNATURES_K2["Steam (patch Aspyr)"]
            f = Path(tempfile.mkdtemp()) / "swkotor2.exe"; f.write_bytes(bytes(d) + contenu); return f
        o = {n: m for n, (m, _) in J._REPERES.items() if m}
        p = {n: m for n, (_, m) in J._REPERES.items()}
        vierge = J.etat_3cfd(exe(False, b"".join(o.values())))
        self.assertTrue(vierge.vierge and not vierge.complet)
        bon = J.etat_3cfd(exe(True, p["volume de la musique"] + p["couleurs"] + p["brouillard et reflets"]
                              + o["fenetre sans bordure"]))
        self.assertTrue(bon.complet, bon.patchs)
        trop = J.etat_3cfd(exe(True, p["volume de la musique"] + p["couleurs"] + p["brouillard et reflets"]
                               + p["fenetre sans bordure"]))
        self.assertFalse(trop.complet)

    @unittest.skipUnless(os.environ.get("K2_EXE_TEST"), "K2_EXE_TEST non defini")
    def test_vrais_exe(self):
        d = Path(os.environ["K2_EXE_TEST"])
        avant, apres = J.etat_3cfd(d / "swkotor2.exe.bak"), J.etat_3cfd(d / "swkotor2.exe")
        self.assertEqual(avant.version, "Steam (patch Aspyr)")
        self.assertTrue(avant.vierge)
        self.assertTrue(apres.complet, apres.patchs)


if __name__ == "__main__":
    unittest.main(verbosity=2)
