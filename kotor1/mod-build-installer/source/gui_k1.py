"""Fenetre de l'installateur KOTOR 1 (build Neocities traduite en francais).

Etapes : 1. Accueil (dossiers)  2. Mods trouves  3. Choix  4. Installation  5. Fin
Chaque mod est presente avec son auteur ; les credits sont ecrits a la fin (Credits.txt).
"""
from __future__ import annotations

import os
import queue
import subprocess
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from types import SimpleNamespace
from tkinter import filedialog, messagebox, ttk

import assistant as A
import langue as L
from langue import T, champ


def titre():
    return T("Installateur KOTOR 1 - build Neocities", "KOTOR 1 installer - Neocities mod build")
GUIDE = "https://kotor.neocities.org/modding/mod_builds/k1/full"

# palette accordee a l'image de fond (nuit etoilee, cadre dore)
FOND, PANNEAU, TEXTE, DISCRET = "#04090e", "#0e151e", "#e6e9ef", "#9aa3b2"
BORDURE = "#5c4a26"     # or sombre des panneaux et boutons

# image de fond et zone interieure de son cadre dore (en pixels de l'image d'origine)
IMAGE_FOND = "fond_installateur.jpg"
TAILLE_IMAGE = (3036, 1707)             # 16/9 : l'illustration (2560 de large) et ses bords prolonges en flou
ZONE_CADRE = (950, 500, 2077, 1222)     # interieur du cadre dore, entre les medaillons Jedi et Sith
ZONE_VISIBLE = (2560, 1640)             # partie de l'image a ne jamais rogner (titre, accroches, signature)
# petit ecran (1080p et moins) : les pages debordent sur le cadre dore, entre Bastila et Revan,
# sous « Mod Build Installer » et au-dessus de « Every legend… », avec un liseré doré
ZONE_LARGE = (898, 292, 2138, 1333)
LARGEUR_MINI_CADRE = 850                # en dessous (en pixels a l'ecran), on passe a la zone large
LISERE = "#b8893a"
ACCENT, OK, ALERTE, ERREUR = "#d9a441", "#6cc08f", "#e2b04a", "#e07a7a"

def etats():
    return {"trouve": (T("✓ trouvé", "✓ found"), "ok"), "partiel": (T("◐ incomplet", "◐ incomplete"), "alerte"),
            "manquant": (T("✗ à télécharger", "✗ to download"), "erreur"),
            "saute": (T("– non installé", "– not installed"), "discret"), "attente": (T("… en attente", "… pending"), "discret"),
            "manuel": (T("✋ manuel", "✋ manual"), "alerte"), "facultatif": (T("○ facultatif", "○ optional"), "alerte")}


class Fenetre(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(titre())
        # fenetre agrandie a tout l'ecran (taille de repli si le systeme refuse)
        h = max(700, self.winfo_screenheight() - 100)
        w = max(1050, min(int(h * 16 / 9), self.winfo_screenwidth() - 40))
        self.geometry(f"{w}x{h}")
        self.minsize(1050, 700)
        try:
            self.state("zoomed")
            self.update_idletasks()
            if self.winfo_width() > 1:
                w, h = self.winfo_width(), self.winfo_height()
        except tk.TclError:
            pass
        self.configure(bg=FOND)
        self.m = A.charger_manifeste()
        self.analyse: A.Analyse | None = None
        self.var_jeu = tk.StringVar()
        self.var_sources = tk.StringVar()      # vide : le joueur choisit un dossier reserve aux archives
        self.choix_vars: dict[str, tk.StringVar] = {}
        self.facultatifs_vars: dict = {}
        self.options_vars: dict = {}
        self.exclusifs_vars: dict = {}
        self.file: queue.Queue = queue.Queue()
        self.installateur = None
        self._style()
        jeux = A.chemins_jeu_probables()
        if jeux:
            self.var_jeu.set(str(jeux[0]))
        # langue de l'interface : celle du jeu s'il est en francais, l'anglais sinon (modifiable a l'accueil)
        lg = L.langue_jeu(Path(self.var_jeu.get())) if self.var_jeu.get() else None
        # langue de l'interface : celle du jeu (ou de Windows) si elle est proposee, l'anglais sinon
        L.choisir(lg if lg in L.LANGUES_UI else (A.langue_systeme() if lg is None else "en"))
        self.var_langue = tk.StringVar(value=L.NOMS[L.LANGUE])
        # image de fond sur une toile ; les pages s'affichent dans le cadre dore
        self.toile = tk.Canvas(self, bg=FOND, highlightthickness=0)
        self.toile.pack(fill="both", expand=True)
        self._source_fond, self._image_fond, self._taille_fond = None, None, None
        try:
            from PIL import Image
            self._source_fond = Image.open(A.chemin_donnees(IMAGE_FOND)).convert("RGB")
        except Exception:
            pass        # sans image (ou sans Pillow) : fond uni
        self._id_fond = self.toile.create_image(0, 0, anchor="nw")
        self.cadre = tk.Frame(self.toile, bg=FOND)
        self._id_cadre = self.toile.create_window(0, 0, window=self.cadre, anchor="nw")
        self._attente_redim = None
        self._large = False
        self.placer_fond(w, h)
        self.bind("<Configure>", self._redimension)
        self.page_accueil()

    # ------------------------------------------------------------- fond
    def _zone(self, w: int, h: int):
        """Echelle, origine de l'image (cadrage centre, sans deformation) et zone des pages."""
        if self._source_fond is None:
            return 1, 0, 0, (18, 14, w - 18, h - 14)
        # remplit la fenetre, mais sans jamais rogner l'illustration elle-meme
        e = min(max(w / TAILLE_IMAGE[0], h / TAILLE_IMAGE[1]), w / ZONE_VISIBLE[0], h / ZONE_VISIBLE[1])
        ox, oy = (w - TAILLE_IMAGE[0] * e) / 2, (h - TAILLE_IMAGE[1] * e) / 2
        z = ZONE_CADRE
        self._large = (ZONE_CADRE[2] - ZONE_CADRE[0]) * e < LARGEUR_MINI_CADRE
        if self._large:
            z = ZONE_LARGE
        x0, y0, x1, y1 = (ox + z[0] * e, oy + z[1] * e, ox + z[2] * e, oy + z[3] * e)
        return e, ox, oy, (max(10, x0), max(10, y0), min(w - 10, x1), min(h - 10, y1))

    def placer_fond(self, w: int, h: int):
        e, ox, oy, (x0, y0, x1, y1) = self._zone(w, h)
        if self._source_fond is not None:
            taille = (round(TAILLE_IMAGE[0] * e), round(TAILLE_IMAGE[1] * e))
            if taille != self._taille_fond:
                from PIL import Image, ImageTk
                self._image_fond = ImageTk.PhotoImage(self._source_fond.resize(taille, Image.LANCZOS))
                self._taille_fond = taille
                self.toile.itemconfigure(self._id_fond, image=self._image_fond)
            self.toile.coords(self._id_fond, round(ox), round(oy))
        self.toile.coords(self._id_cadre, round(x0), round(y0))
        self.toile.itemconfigure(self._id_cadre, width=round(x1 - x0), height=round(y1 - y0))
        large = getattr(self, "_large", False)
        bord = 2 if large else 0
        self.cadre.configure(highlightthickness=bord, highlightbackground=LISERE, highlightcolor=LISERE,
                             padx=12 if large else 0, pady=10 if large else 0)
        # largeur utile des pages (retour a la ligne des textes)
        avant = getattr(self, "larg", None)
        self.larg = round(x1 - x0) - (2 * (bord + 12) if large else 0)
        if avant and avant != self.larg:
            self._ajuster_retours(self.cadre, self.larg - avant)

    def _ajuster_retours(self, w, delta: int):
        """Fenetre redimensionnee : les textes de la page affichee suivent la nouvelle largeur
        (sinon ils gardent celle du moment ou la page a ete construite et debordent du cadre)."""
        for x in w.winfo_children():
            if isinstance(x, tk.Label):
                try:
                    r = int(float(str(x.cget("wraplength"))))
                except (ValueError, tk.TclError):
                    r = 0
                if r > 0:
                    x.configure(wraplength=max(120, r + delta))
            self._ajuster_retours(x, delta)

    def _redimension(self, ev):
        if ev.widget is not self:
            return
        if self._attente_redim:
            self.after_cancel(self._attente_redim)
        self._attente_redim = self.after(120, lambda: self.placer_fond(self.winfo_width(), self.winfo_height()))

    def colonnes(self, largeurs: list[int]) -> list[int]:
        """Largeurs de colonnes ramenees a la largeur du cadre."""
        k = (self.larg - 24) / sum(largeurs)
        return [max(40, int(x * k)) for x in largeurs]

    # ------------------------------------------------------------- outils
    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=FOND, foreground=TEXTE, fieldbackground=PANNEAU, font=("Segoe UI", 10))
        s.configure("TButton", background=PANNEAU, foreground=TEXTE, padding=(12, 6), borderwidth=1,
                    bordercolor=BORDURE, lightcolor=PANNEAU, darkcolor=PANNEAU)
        s.map("TButton", background=[("active", "#1c2733"), ("disabled", FOND)], foreground=[("disabled", DISCRET)],
              bordercolor=[("active", ACCENT)])
        s.configure("Accent.TButton", background=ACCENT, foreground="#1a1406")
        s.map("Accent.TButton", background=[("active", "#e8b95a"), ("disabled", "#5a4a26")])
        s.configure("Treeview", background=PANNEAU, fieldbackground=PANNEAU, foreground=TEXTE, rowheight=24, borderwidth=0)
        s.configure("Treeview.Heading", background=FOND, foreground=ACCENT, relief="flat")
        s.map("Treeview", background=[("selected", "#2a2416")], foreground=[("selected", ACCENT)])
        s.configure("TCheckbutton", background=PANNEAU, foreground=TEXTE)
        s.configure("TCombobox", fieldbackground=FOND, background=PANNEAU, foreground=TEXTE, arrowcolor=TEXTE)
        s.map("TCombobox", fieldbackground=[("readonly", FOND)], foreground=[("readonly", TEXTE)],
              selectbackground=[("readonly", FOND)], selectforeground=[("readonly", ACCENT)])
        self.option_add("*TCombobox*Listbox.background", PANNEAU)
        self.option_add("*TCombobox*Listbox.foreground", TEXTE)
        self.option_add("*TCombobox*Listbox.selectBackground", "#2f3a4c")
        self.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))
        s.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=PANNEAU)
        s.configure("Vertical.TScrollbar", background=PANNEAU, troughcolor=FOND, bordercolor=BORDURE,
                    arrowcolor=ACCENT, lightcolor=PANNEAU, darkcolor=PANNEAU)
        s.map("Vertical.TScrollbar", background=[("active", "#1c2733")])

    def vider(self):
        for w in self.cadre.winfo_children():
            w.destroy()

    def entete(self, etape: int, titre: str, sous_titre: str = ""):
        h = tk.Frame(self.cadre, bg=FOND)
        h.pack(fill="x", pady=(0, 10))
        noms = [T("Dossiers", "Folders"), "Mods", T("Choix", "Choices"), T("Installation", "Installation"), T("Fin", "Done")]
        fil = "   ›   ".join(f"{'●' if i == etape else '○'} {n}" for i, n in enumerate(noms))
        tk.Label(h, text=fil, bg=FOND, fg=DISCRET, font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(h, text=titre, bg=FOND, fg=TEXTE, font=("Segoe UI Semibold", 18)).pack(anchor="w", pady=(6, 0))
        if sous_titre:
            tk.Label(h, text=sous_titre, bg=FOND, fg=DISCRET, wraplength=self.larg - 24, justify="left").pack(anchor="w", pady=(4, 0))

    def pied(self, boutons):
        p = tk.Frame(self.cadre, bg=FOND)
        enfants = [w for w in self.cadre.winfo_children() if w is not p]
        # emballe le pied avant le contenu : il garde toujours sa place, meme fenetre reduite
        p.pack(side="bottom", fill="x", pady=(10, 0), **({"before": enfants[0]} if enfants else {}))
        crees = [(ttk.Button(p, text=texte, command=cmd, style=style), cote) for texte, cmd, style, cote in boutons]
        gauche = [x for x, c in crees if c != "right"]
        droite = [x for x, c in crees if c == "right"][::-1]      # « right » : le premier cite est le plus a droite
        self.update_idletasks()
        besoin = sum(x.winfo_reqwidth() + 8 for x, _ in crees)
        # pas assez de place (petit ecran) : boutons de gauche sur une ligne, ceux de droite sur la suivante
        deux_lignes = besoin > self.larg and gauche and droite
        if deux_lignes:
            ligne1, ligne2 = tk.Frame(p, bg=FOND), tk.Frame(p, bg=FOND)
            ligne1.pack(fill="x")
            ligne2.pack(fill="x", pady=(6, 0))
        else:
            ligne1 = ligne2 = p
        for x in gauche:
            x.pack(in_=ligne1, side="left", padx=(0, 8))
            x.lift()        # au-dessus des lignes, creees apres les boutons
        for x in droite[::-1]:
            x.pack(in_=ligne2, side="right", padx=(8, 0))
            x.lift()
        return p

    def champ_dossier(self, parent, libelle, var, aide):
        f = tk.Frame(parent, bg=PANNEAU, padx=14, pady=12, highlightthickness=1, highlightbackground=BORDURE)
        f.pack(fill="x", pady=6)
        tk.Label(f, text=libelle, bg=PANNEAU, fg=TEXTE, font=("Segoe UI Semibold", 11)).pack(anchor="w")
        tk.Label(f, text=aide, bg=PANNEAU, fg=DISCRET, wraplength=self.larg - 60, justify="left").pack(anchor="w", pady=(2, 6))
        l = tk.Frame(f, bg=PANNEAU)
        l.pack(fill="x")
        e = tk.Entry(l, textvariable=var, bg=FOND, fg=TEXTE, insertbackground=TEXTE, relief="flat", font=("Consolas", 10))
        e.pack(side="left", fill="x", expand=True, ipady=5)
        ttk.Button(l, text=T("Parcourir…", "Browse…"), command=lambda: self._choisir(var)).pack(side="left", padx=(8, 0))

    def _choisir(self, var):
        d = filedialog.askdirectory(initialdir=var.get() or str(Path.home()))
        if d:
            var.set(str(Path(d)))

    # ------------------------------------------------------------- 1. accueil
    def page_accueil(self):
        self.vider()
        self.title(titre())
        self.entete(0, T("Installer la build KOTOR 1", "Install the KOTOR 1 mod build"),
                    T("Cet assistant installe, dans l'ordre du guide Neocities, les mods que vous avez téléchargés, "
                      "avec les options de la build (si un pack existe pour la langue de votre jeu, les mods sont en plus traduits). "
                      "Chaque mod reste l'œuvre de son auteur : son nom et son lien sont affichés à chaque étape et "
                      "réunis dans Credits.txt. Tout auteur peut demander le retrait de son mod.",
                      "This assistant installs the mods you have downloaded, in the order of the Neocities guide, "
                      "with the build's options (when a language pack exists for your game, the mods are also translated). "
                      "Every mod remains its author's work: their name and link are shown at each step "
                      "and gathered in Credits.txt. Any author can ask for their mod to be removed."))
        # langue de l'interface (Langue / Language)
        lf = tk.Frame(self.cadre, bg=FOND)
        lf.pack(fill="x", pady=(0, 4))
        tk.Label(lf, text=" · ".join(L.MOT_LANGUE[c] for c in ["fr"] + [c for c in L.LANGUES_UI if c != "fr"]) + " :", bg=FOND, fg=TEXTE).pack(side="left")
        cb = ttk.Combobox(lf, textvariable=self.var_langue, values=[L.NOMS[c] for c in L.LANGUES_UI],
                          state="readonly", width=12)
        cb.pack(side="left", padx=(8, 0))
        cb.bind("<<ComboboxSelected>>", lambda e: self.changer_langue())
        self.champ_dossier(self.cadre, T("Dossier du jeu", "Game folder"), self.var_jeu,
                           T("Le dossier qui contient swkotor.exe. Conseil : partez d'une installation propre du jeu, "
                             "sans autre mod.",
                             "The folder that contains swkotor.exe. Tip: start from a clean install of the game, "
                             "with no other mod."))
        self.lbl_langue_jeu = tk.Label(self.cadre, bg=FOND, fg=DISCRET, justify="left", anchor="w", wraplength=self.larg - 24)
        self.lbl_langue_jeu.pack(anchor="w", fill="x")
        self.var_jeu.trace_add("write", lambda *a: self.maj_langue_jeu())
        self.maj_langue_jeu()
        self.champ_dossier(self.cadre, T("Dossier des mods téléchargés", "Downloaded mods folder"), self.var_sources,
                           T("Un dossier réservé aux archives des mods (.zip, .7z, .rar), par exemple « Mods KOTOR 1 » : "
                             "créez-le, puis enregistrez-y vos téléchargements sans les décompresser. "
                             "Leur nom n'a pas d'importance : chaque mod est reconnu d'après son contenu.",
                             "A folder only for the mod archives (.zip, .7z, .rar), for example \"KOTOR 1 Mods\": "
                             "create it, then save your downloads there without unzipping them. "
                             "Their names do not matter: each mod is recognised from its content."))
        info = tk.Label(self.cadre, bg=FOND, fg=DISCRET, justify="left", wraplength=self.larg - 24,
                        text=T("Les liens de téléchargement de chaque mod sont affichés à l'étape suivante. "
                               "Le guide complet : ", "The download links of each mod are shown at the next step. "
                               "The full guide: ") + GUIDE)
        info.pack(anchor="w", pady=(8, 0))
        info.bind("<Button-1>", lambda e: webbrowser.open(GUIDE))
        self.pied([(T("Analyser les téléchargements", "Scan the downloads"), self.lancer_analyse, "Accent.TButton", "right"),
                   (T("Quitter", "Quit"), self.destroy, "TButton", "left")])

    def changer_langue(self):
        nouvelle = next((c for c in L.LANGUES_UI if L.NOMS[c] == self.var_langue.get()), "en")
        if nouvelle != L.LANGUE:
            L.choisir(nouvelle)
            self.choix_vars.clear()          # libelles des choix : dans l'ancienne langue
            self.page_accueil()

    def maj_langue_jeu(self):
        """Langue du jeu, lue dans dialog.tlk : elle decide des etapes propres a une langue."""
        if not getattr(self, "lbl_langue_jeu", None) or not self.lbl_langue_jeu.winfo_exists():
            return
        lg = L.langue_jeu(Path(self.var_jeu.get().strip().strip('"'))) if self.var_jeu.get().strip() else None
        if lg is None:
            self.lbl_langue_jeu.configure(text="")
        elif self.m.get("pack_langue", {}).get(lg, {}).get("coquilles_tlk"):
            self.lbl_langue_jeu.configure(text=T("Jeu en {v0} : les mods seront traduits et le texte du jeu corrigé.",
                                                 "Game language: {v0}. The mods will be translated and the game text corrected.",
                                                 v0=L.nom_langue(lg)))
        elif self.m.get("pack_langue", {}).get(lg):
            self.lbl_langue_jeu.configure(text=T("Jeu en {v0} : les mods seront traduits.",
                                                 "Game language: {v0}. The mods will be translated.",
                                                 v0=L.nom_langue(lg)))
        else:
            nom = L.nom_langue(lg)
            self.lbl_langue_jeu.configure(text=T('Jeu en {v0} : les mods seront installés tels quels (en anglais), sans les étapes propres à la version française.', 'Game language: {v0}. The mods will be installed as they are (in English), without the French-version steps.', v0=nom))

    def lancer_analyse(self):
        jeu = Path(self.var_jeu.get().strip().strip('"'))
        err = A.verifier_jeu(jeu)
        if err:
            messagebox.showerror(titre(), T("Dossier du jeu : ", "Game folder: ") + err)
            return
        if not self.var_sources.get().strip().strip('"'):      # vide au depart (remarque de Sith Holocron, 19/12/2026)
            messagebox.showinfo(titre(), T("Indiquez d'abord le dossier réservé aux archives des mods.",
                                           "First choose the folder reserved for the mod archives."))
            return
        src = Path(self.var_sources.get().strip().strip('"'))
        if not A.dossier_lisible(src):
            messagebox.showerror(titre(), T("Le dossier des mods téléchargés n'existe pas.",
                                            "The downloaded mods folder does not exist."))
            return
        self.langue_jeu = L.langue_jeu(jeu)
        try:
            self.m = A.charger_manifeste()      # relu a chaque analyse (manifeste mis a jour entre-temps)
        except Exception:
            pass
        self.vider()
        self.entete(1, T("Analyse des téléchargements…", "Scanning the downloads…"),
                    T("Ouverture de chaque archive pour reconnaître les mods. Cela peut prendre une minute.",
                      "Opening each archive to recognise the mods. This can take a minute."))
        barre = ttk.Progressbar(self.cadre, mode="indeterminate")
        barre.pack(fill="x", pady=20)
        barre.start(12)

        def travail():
            try:
                self.file.put(("analyse", A.analyser(self.m, src, self.langue_jeu)))
            except Exception as e:
                self.file.put(("erreur_analyse", f"{type(e).__name__}: {e}"))
        threading.Thread(target=travail, daemon=True).start()
        self.after(150, self.attendre_analyse)

    def attendre_analyse(self):
        try:
            genre, valeur = self.file.get_nowait()
        except queue.Empty:
            self.after(150, self.attendre_analyse)
            return
        if genre == "erreur_analyse":
            messagebox.showerror(titre(), T("L'analyse a échoué :\n", "The scan failed:\n") + valeur)
            self.page_accueil()
            return
        self.analyse = valeur
        self.page_mods()

    def kmrp(self):
        """(etape KMRP du manifeste, exe le plus recent trouve dans le dossier des telechargements ou None)."""
        etape = next((e for e in self.m.get("etapes_finales", []) if e.get("exe")), None)
        if not etape:
            return None, None
        dl = Path(self.var_sources.get().strip().strip('"'))
        try:
            trouves = sorted(dl.glob(etape["exe"]), key=lambda p: p.stat().st_mtime, reverse=True)
        except OSError:
            trouves = []
        return etape, (trouves[0] if trouves else None)

    def pack_trad(self):
        """(pack de langue du manifeste pour la langue du jeu, archive du pack trouvee ou None).
        Depuis la v1.4, le pack de traduction se telecharge sur sa page, comme les autres mods :
        il est cherche dans le dossier des telechargements. Rien a chercher en mode build
        (mods deja traduits) ni pour une langue sans pack."""
        pack = self.m.get("pack_langue", {}).get(getattr(self, "langue_jeu", None) or "", {})
        if not isinstance(pack, dict) or not pack.get("traduction") or self.analyse.mode_build:
            return None, None
        dl = Path(self.var_sources.get().strip().strip('"'))
        return pack, A.patch_traduction(pack["traduction"], dl)

    # ------------------------------------------------------------- 2. mods
    def page_mods(self):
        self.vider()
        a = self.analyse
        n_ok, n_part, n_man = a.compte("trouve"), a.compte("partiel"), a.compte("manquant")
        _pack, _zip = self.pack_trad()
        if _pack:                                   # le pack de traduction compte comme un mod
            n_ok, n_man = (n_ok + 1, n_man) if _zip else (n_ok, n_man + 1)
        n_fac = a.compte("facultatif")
        if L.LANGUE == "fr":
            titre_p = (f"{n_ok} mod prêt" if n_ok < 2 else f"{n_ok} mods prêts") + f", {n_man} à télécharger" \
                + ((f", {n_part} incomplet" if n_part < 2 else f", {n_part} incomplets") if n_part else "") \
                + ((f", {n_fac} facultatif" + ("s" if n_fac > 1 else "")) if n_fac else "")
        else:
            titre_p = T("", "{n} mod(s) ready, {m} to download", n=n_ok, m=n_man) \
                + (T("", ", {p} incomplete", p=n_part) if n_part else "") + (T("", ", {f} optional", f=n_fac) if n_fac else "")
        self.entete(1, titre_p,
                    T("Double-cliquez sur un mod pour ouvrir sa page de téléchargement. Placez les archives dans le "
                      "dossier choisi puis cliquez sur « Réanalyser ». Vous pouvez aussi continuer sans les mods manquants. "
                      "Si Deadly Stream affiche « Something went wrong », revenez à la page précédente (flèche ←) puis "
                      "cliquez à nouveau sur Download.",
                      "Double-click a mod to open its download page. Put the archives in the chosen folder, then click "
                      "\"Scan again\". You can also go on without the missing mods. If Deadly Stream shows \"Something "
                      "went wrong\", go back to the previous page (← arrow) and click Download again."))
        f = tk.Frame(self.cadre, bg=FOND)
        f.pack(fill="both", expand=True)
        cols = ("n", "mod", "auteur", "etat", "fichier", "source")
        t = ttk.Treeview(f, columns=cols, show="headings")
        defs = (("n", "N°", 40), ("mod", "Mod", 300), ("auteur", T("Auteur", "Author"), 200),
                ("etat", T("État", "Status"), 150), ("fichier", T("Quel fichier prendre", "Which file to take"), 330),
                ("source", T("Archive reconnue / détail", "Recognised archive / detail"), 260))
        for (c, txt, _), w in zip(defs, self.colonnes([d[2] for d in defs])):
            t.heading(c, text=txt, anchor="w")
            t.column(c, width=w, anchor="w", stretch=c == "source")
        t.tag_configure("ok", foreground=OK)
        t.tag_configure("alerte", foreground=ALERTE)
        t.tag_configure("erreur", foreground=ERREUR)
        t.tag_configure("discret", foreground=DISCRET)
        self.liens = {}
        consignes = {}
        for e in a.etats:
            lib, tag = etats().get(e.etat, (e.etat, ""))
            src = ", ".join(e.sources) if e.sources else (e.detail or (e.liens[0] if e.liens else ""))
            if e.etat == "partiel":
                src = e.detail
            fichier = next((champ(x, "fichier_a_prendre") for x in self.m["mods"] if x["ordre"] == e.ordre), "")
            if e.etat in ("trouve", "saute", "attente"):
                fichier = ""
            iid = t.insert("", "end", values=(str(e.ordre).replace(".0", ""), e.nom, e.auteur, lib, fichier, src), tags=(tag,))
            self.liens[iid] = e.liens
            if fichier:
                consignes[iid] = f"N° {str(e.ordre).replace('.0', '')} - {e.nom} : {fichier}"
            elif e.etat in ("saute", "attente") and e.detail:
                # v1.5.2 : l'explication d'un mod non installe (comme pour K2 v1.0.1)
                consignes[iid] = f"N° {str(e.ordre).replace('.0', '')} - {e.nom} : {e.detail}"
            elif e.etat == "trouve" and src:
                # v1.5.2 : mod deja trouve : rappeler l'archive reconnue (et non « prenez le fichier principal »)
                consignes[iid] = f"N° {str(e.ordre).replace('.0', '')} - {e.nom} : " + T("archive reconnue, rien à télécharger ({v0}).", "archive recognised, nothing to download ({v0}).", v0=src)
        # KMRP (etape finale) : a telecharger comme les mods, lance automatiquement a la fin
        etape_k, exe_k = self.kmrp()
        kmrp_ligne = None
        if etape_k:
            lib, tag = etats().get("trouve" if exe_k else "manquant", ("", ""))
            fich = "" if exe_k else T("Le fichier KMRP-Windows-….exe ; l'installateur le lancera à la fin.",
                                      "The KMRP-Windows-….exe file; the installer will run it at the end.")
            iid = t.insert("", "end", values=("KMRP", champ(etape_k, "etape"), etape_k.get("auteur", ""), lib, fich,
                                              exe_k.name if exe_k else etape_k.get("lien", "")), tags=(tag,))
            self.liens[iid] = [etape_k["lien"]] if etape_k.get("lien") else []
            if fich:
                consignes[iid] = f"KMRP : {fich}"
            if not exe_k and etape_k.get("lien"):
                kmrp_ligne = SimpleNamespace(ordre="KMRP", etat="manquant", liens=[etape_k["lien"]])
        # pack de traduction des mods (langue du jeu) : a telecharger comme les mods, en tete de liste
        pack_t, zip_t = self.pack_trad()
        trad_ligne = None
        if pack_t:
            lib, tag = etats().get("trouve" if zip_t else "manquant", ("", ""))
            modele = pack_t["traduction"].replace("*", "…")
            fich = "" if zip_t else T("Le fichier {v0} de votre langue, sans le décompresser.",
                                      "The {v0} file for your language, without unzipping it.", v0=modele)
            iid = t.insert("", 0, values=(T("Trad.", "Transl."),
                                          T("Traduction des mods ({v0})", "Mod translation ({v0})", v0=L.nom_langue(self.langue_jeu)),
                                          "Alcias01200", lib, fich,
                                          zip_t.name if zip_t else pack_t.get("page", "")), tags=(tag,))
            self.liens[iid] = [pack_t["page"]] if pack_t.get("page") else []
            if fich:
                consignes[iid] = T("Traduction des mods : ", "Mod translation: ") + fich
            if not zip_t and pack_t.get("page"):
                trad_ligne = SimpleNamespace(ordre="TRAD", etat="manquant", liens=[pack_t["page"]])
        sb = ttk.Scrollbar(f, orient="vertical", command=t.yview)
        t.configure(yscrollcommand=sb.set)
        t.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        t.bind("<Double-1>", lambda ev: [webbrowser.open(u) for u in self.liens.get(t.focus(), [])[:2]])
        # consigne complete du mod selectionne (la colonne est trop etroite pour les longues)
        info = tk.Label(self.cadre, bg=FOND, fg=ALERTE, wraplength=self.larg - 24, justify="left", anchor="w",
                        text=T("Cliquez sur un mod pour lire en entier quel fichier prendre.",
                               "Click a mod to read in full which file to take.") if consignes else "")
        info.pack(anchor="w", fill="x", pady=(6, 0))
        t.bind("<<TreeviewSelect>>", lambda ev: info.configure(
            text=consignes.get(t.focus(), T("Pas de consigne particulière pour ce mod : prenez le fichier principal.",
                                            "No special instruction for this mod: take the main file."))))
        if a.inconnus:
            tk.Label(self.cadre, bg=FOND, fg=DISCRET, wraplength=self.larg - 24, justify="left",
                     text=T("Non reconnus, ignorés ({v0}, les plus récents d'abord) : ", 'Not recognised, ignored ({v0}, newest first): ', v0=len(a.inconnus)) + ", ".join(a.inconnus[:12]) +
                     (" …" if len(a.inconnus) > 12 else "")).pack(anchor="w", pady=(6, 0))
        if getattr(a, "illisibles", None):
            noms = ", ".join(n for n, _ in a.illisibles[:6]) + (" …" if len(a.illisibles) > 6 else "")
            raison = a.illisibles[0][1] or ""
            if "introuvable" in raison or "not found" in raison:
                msg = T("7-Zip est introuvable : ces archives ne peuvent pas être lues ({v0}). Installez 7-Zip (https://www.7-zip.org) puis cliquez sur « Réanalyser ».",
                        "7-Zip was not found: these archives cannot be read ({v0}). Install 7-Zip (https://www.7-zip.org), then click \"Scan again\".", v0=noms)
            else:
                msg = T("Archives illisibles ({v0}). Votre 7-Zip est peut-être trop ancien : installez la dernière version (https://www.7-zip.org) puis cliquez sur « Réanalyser ». Sinon, retéléchargez ces archives.",
                        "Unreadable archives ({v0}). Your 7-Zip may be too old: install the latest version (https://www.7-zip.org), then click \"Scan again\". Otherwise, download these archives again.", v0=noms)
            tk.Label(self.cadre, bg=FOND, fg=ALERTE, wraplength=self.larg - 24, justify="left",
                     text=msg).pack(anchor="w", pady=(4, 0))
        # pages deja ouvertes pendant cette session : pas rouvertes par le bouton (double-clic pour y revenir)
        self._deja_ouverts = getattr(self, "_deja_ouverts", set())
        a_ouvrir = [e for e in a.etats if e.etat in ("manquant", "partiel") and e.liens
                    and e.ordre not in self._deja_ouverts]
        if kmrp_ligne and "KMRP" not in self._deja_ouverts:
            a_ouvrir.append(kmrp_ligne)
        if trad_ligne and "TRAD" not in self._deja_ouverts:
            a_ouvrir.insert(0, trad_ligne)
        boutons = [(T("Continuer", "Continue"), self.page_choix, "Accent.TButton", "right"),
                   (T("Réanalyser", "Scan again"), self.lancer_analyse, "TButton", "right"),
                   (T("Retour", "Back"), self.page_accueil, "TButton", "left")]
        texte_lot = T('Ouvrir les pages des mods à télécharger ({v1} sur {v0})', 'Open the download pages ({v1} of {v0})',
                      v0=len(a_ouvrir), v1=min(10, len(a_ouvrir)))
        if a_ouvrir:
            self._lot = 0
            self._a_ouvrir = a_ouvrir
            boutons.insert(2, (texte_lot, self.ouvrir_lot, "TButton", "left"))
        p = self.pied(boutons)
        self._btn_lot = next((b for b in p.winfo_children()
                             if isinstance(b, ttk.Button) and str(b.cget("text")) == texte_lot), None)

    def ouvrir_lot(self):
        """Ouvre les pages des mods a telecharger par lots de 10 (tous les liens d'un mod :
        page principale et correctif eventuel)."""
        lot = self._a_ouvrir[self._lot:self._lot + 10]
        for e in lot:
            self._deja_ouverts.add(e.ordre)
            for u in e.liens:
                webbrowser.open_new_tab(u)
        self._lot += len(lot)
        reste = len(self._a_ouvrir) - self._lot
        if self._btn_lot is not None:
            if reste > 0:
                self._btn_lot.configure(text=T('Ouvrir les {v1} suivantes ({v0} restantes)', 'Open the next {v1} ({v0} left)',
                                               v0=reste, v1=min(10, reste)))
            else:
                self._btn_lot.configure(text=T("Toutes les pages ont été ouvertes", "All pages have been opened"),
                                        state="disabled")

    # ------------------------------------------------------------- 3. choix
    def page_choix(self):
        a = self.analyse
        if a.compte("manquant") or a.compte("partiel"):
            if not messagebox.askyesno(titre(), T('{v0} mod(s) manquant(s) et {v1} incomplet(s) seront ignorés. Certains mods suivants peuvent en dépendre.\n\nContinuer quand même ?', '{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nContinue anyway?', v0=a.compte('manquant'), v1=a.compte('partiel'))):
                return
        pack_t, zip_t = self.pack_trad()
        if pack_t and not zip_t:
            if not messagebox.askyesno(titre(), T("Le pack de traduction des mods ({v0}) est introuvable dans le dossier des "
                                                  "téléchargements : les mods resteront en anglais.\n\nIl se télécharge sur sa "
                                                  "page, comme les autres mods (ligne « Trad. » de la liste).\n\nContinuer quand même ?",
                                                  "The mod translation pack ({v0}) was not found in the downloads folder: the "
                                                  "mods will stay in English.\n\nYou download it from its page, like the other "
                                                  "mods (\"Transl.\" line of the list).\n\nContinue anyway?",
                                                  v0=L.nom_langue(self.langue_jeu))):
                return
        self.vider()
        self.entete(2, T("Vos choix", "Your choices"),
                    T("Chaque choix est préréglé sur celui de la build (★). Modifiez-les si vous le "
                      "souhaitez. Les options des installateurs cochées seront installées dans l'ordre affiché.",
                      "Each choice is preset to the build's (★). Change them if you wish. The ticked installer "
                      "options will be installed in the order shown."))
        conteneur = tk.Frame(self.cadre, bg=FOND)
        conteneur.pack(fill="both", expand=True)
        cv = tk.Canvas(conteneur, bg=FOND, highlightthickness=0)
        sb = ttk.Scrollbar(conteneur, orient="vertical", command=cv.yview)
        zone = tk.Frame(cv, bg=FOND)
        zone.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.create_window((0, 0), window=zone, anchor="nw", width=self.larg - 30)
        cv.configure(yscrollcommand=sb.set)
        cv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        cv.bind_all("<MouseWheel>", lambda e: cv.yview_scroll(int(-e.delta / 120), "units"))
        prets = {e.ordre for e in a.etats if e.etat in ("trouve", "partiel")}
        nb = 0
        for x in sorted(self.m["mods"], key=lambda y: y.get("rang", y["ordre"])):
            if x["ordre"] not in prets:
                continue
            blocs = []
            if x.get("facultatif"):
                blocs.append(("facultatif", None))
            for c in x.get("choix", []):
                if c.get("suit_options") is None:      # sinon : deduit automatiquement d'un autre mod
                    blocs.append(("choix", c))
            if x["ordre"] in a.espaces:
                blocs.append(("options", a.espaces[x["ordre"]]))
            if not blocs:
                continue
            nb += 1
            f = tk.Frame(zone, bg=PANNEAU, padx=12, pady=10)
            f.pack(fill="x", pady=4)
            tk.Label(f, text=f"{str(x['ordre']).replace('.0', '')}. {champ(x, 'nom').replace('**', '')}", bg=PANNEAU, fg=TEXTE,
                     font=("Segoe UI Semibold", 11)).pack(anchor="w")
            tk.Label(f, text=T("par ", "by ") + L.auteur(x, self.langue_jeu), bg=PANNEAU, fg=DISCRET).pack(anchor="w")
            for genre, c in blocs:
                if genre == "facultatif":
                    # alternative a un autre mod trouve (ex. cinematiques) : decochee par defaut
                    autre = any(o in prets for o in x.get("exclut", []))
                    # « coche_defaut » : false pour un mod absent de la build (ex. Stylized Portraits) : decoche, sans ★
                    defaut = not autre and x.get("coche_defaut", True)
                    var = self.facultatifs_vars.get(x["ordre"]) or tk.BooleanVar(value=defaut)
                    self.facultatifs_vars[x["ordre"]] = var
                    libelle = T("Installer ce mod facultatif ★  (décochez pour garder les fichiers d'origine "
                                "ou ceux d'un autre mod)",
                                "Install this optional mod ★  (untick to keep the original files "
                                "or those of another mod)")
                    if not x.get("coche_defaut", True):
                        libelle = libelle.replace(" ★", "")
                    ttk.Checkbutton(f, text=libelle, variable=var).pack(anchor="w", pady=(6, 0))
                    if champ(x, "description"):     # ce que fait le mod (mods « 4 - Optional » du guide)
                        tk.Label(f, text=champ(x, "description"), bg=PANNEAU, fg=TEXTE, justify="left",
                                 wraplength=self.larg - 140).pack(anchor="w", padx=(22, 0))
                    dependants = [f"{str(m['ordre']).replace('.0', '')}. {champ(m, 'nom').replace('**', '')}"
                                  for m in sorted(self.m["mods"], key=lambda y: y.get("rang", y["ordre"]))
                                  if x["ordre"] in m.get("maitres", [])
                                  or any(e.get("si_mod") == x["ordre"] for e in m.get("etapes") or [])]
                    if dependants:
                        tk.Label(f, text=T("Si vous le décochez, ceci est aussi écarté : {v0}",
                                           "If you untick it, this is left out too: {v0}",
                                           v0=" ; ".join(dependants)) + T(" (correctif ou mod qui en dépend).",
                                                                          " (patch or mod that depends on it)."),
                                 bg=PANNEAU, fg=DISCRET, justify="left",
                                 wraplength=self.larg - 140).pack(anchor="w", padx=(22, 0))
                    if champ(x, "note_exclut"):
                        tk.Label(f, text=champ(x, "note_exclut"), bg=PANNEAU, fg=DISCRET, justify="left",
                                 wraplength=self.larg - 140).pack(anchor="w", padx=(22, 0))
                elif genre == "choix":
                    cle = f"{x['ordre']}.{c['id']}"
                    libs = {v["id"]: champ(v, "label") + (" ★" if v["id"] == c["defaut"] else "") for v in c["variantes"]}
                    var = self.choix_vars.get(cle) or tk.StringVar(value=libs[c["defaut"]])
                    self.choix_vars[cle] = var
                    l = tk.Frame(f, bg=PANNEAU)
                    l.pack(fill="x", pady=(6, 0))
                    tk.Label(l, text=champ(c, "question") + (T('  (à accorder avec le mod {v0})', '  (to match mod {v0})', v0=c['suit']) if c.get("suit") else ""),
                             bg=PANNEAU, fg=TEXTE, anchor="w", justify="left", wraplength=int(self.larg * 0.42)).pack(side="left")
                    cb = ttk.Combobox(l, textvariable=var, values=list(libs.values()), state="readonly", width=40)
                    cb.pack(side="right", padx=(8, 0))
                    cb._libs = libs
                    var._libs = libs
                elif x.get("options_exclusives"):        # un seul style possible (ex. robes du mod 49)
                    defauts = A.options_defaut(self.m, x["ordre"])
                    tk.Label(f, text=T("Style (un seul possible) :", "Style (only one):"), bg=PANNEAU, fg=TEXTE).pack(anchor="w", pady=(6, 0))
                    # options incompatibles avec un autre mod de l'installation (ex. robes sans gants + mod 46)
                    interdits, regles = A.options_interdites(x, lambda o: o in prets)
                    permis = [e for e in c if e.namespace_id.lower() not in interdits]
                    if permis:
                        c = permis
                    else:
                        regles = []
                    defaut = next((e.namespace_id for e in c if A.option_cochee(e, defauts)), c[0].namespace_id)
                    var = self.exclusifs_vars.get(x["ordre"]) or tk.StringVar(value=defaut)
                    if var.get() not in [e.namespace_id for e in c]:
                        var.set(defaut)
                    self.exclusifs_vars[x["ordre"]] = var
                    for esp in c:
                        etoile = " ★" if esp.namespace_id == defaut else ""
                        ttk.Radiobutton(f, text=(esp.name or esp.namespace_id) + etoile, variable=var,
                                        value=esp.namespace_id).pack(anchor="w", padx=16)
                    for r in regles:
                        if champ(r, "note"):
                            tk.Label(f, text=champ(r, "note"), bg=PANNEAU, fg=DISCRET, justify="left",
                                     wraplength=self.larg - 140).pack(anchor="w", padx=16)
                    lies = [m for m in self.m["mods"] if any(ch.get("suit_options") == x["ordre"] for ch in m.get("choix", []))]
                    if lies:
                        n_lies = ", ".join(str(m["ordre"]) for m in lies)
                        tk.Label(f, text=T('(le mod {v0} suivra automatiquement ce choix)', '(mod {v0} will follow this choice automatically)', v0=n_lies),
                                 bg=PANNEAU, fg=DISCRET).pack(anchor="w", padx=16)
                else:
                    defauts = A.options_defaut(self.m, x["ordre"])
                    tk.Label(f, text=T("Options de l'installateur :", "Installer options:"), bg=PANNEAU, fg=TEXTE).pack(anchor="w", pady=(6, 0))
                    for esp in c:
                        cle = (x["ordre"], esp.namespace_id)
                        var = self.options_vars.get(cle) or tk.BooleanVar(value=A.option_cochee(esp, defauts))
                        self.options_vars[cle] = var
                        etoile = " ★" if A.option_cochee(esp, defauts) else ""
                        ttk.Checkbutton(f, text=(esp.name or esp.namespace_id) + etoile, variable=var).pack(anchor="w", padx=16)
        if not nb:
            tk.Label(zone, text=T("Aucun choix pour les mods trouvés.", "No choices for the mods found."),
                     bg=FOND, fg=DISCRET).pack(anchor="w")
        self.pied([(T("Installer", "Install"), self.page_installation, "Accent.TButton", "right"),
                   (T("Retour", "Back"), self.page_mods, "TButton", "left")])

    def choix_retenus(self):
        choix = {}
        for cle, var in self.choix_vars.items():
            libs = getattr(var, "_libs", {})
            vid = next((k for k, v in libs.items() if v == var.get()), None)
            if vid:
                choix[cle] = vid
        options = {}
        for (ordre, nid), var in self.options_vars.items():
            options.setdefault(ordre, [])
            if var.get():
                options[ordre].append(nid)
        for ordre, var in self.exclusifs_vars.items():
            options[ordre] = [var.get()]
        return choix, options

    # ------------------------------------------------------------- 4. installation
    def page_installation(self):
        jeu = Path(self.var_jeu.get().strip().strip('"'))
        n = A.override_non_vide(jeu)
        if n and not messagebox.askyesno(titre(), T('Le dossier Override du jeu contient déjà {v0} fichier(s).\nLa build est prévue pour un jeu sans mod : des conflits sont possibles.\n\nInstaller quand même ?', "The game's Override folder already contains {v0} file(s).\nThe build is meant for a game without mods: conflicts are possible.\n\nInstall anyway?", v0=n)):
            return
        choix, options = self.choix_retenus()
        vides = [o for o, l in options.items() if not l]
        if vides:
            messagebox.showerror(titre(), T("Cochez au moins une option pour le(s) mod(s) : ",
                                            "Tick at least one option for mod(s): ") +
                                 ", ".join(str(o).replace(".0", "") for o in vides))
            return
        self.vider()
        self.entete(3, T("Installation", "Installation"), T("Ne fermez pas cette fenêtre. Chaque étape indique le mod et son auteur.",
                                         "Do not close this window. Each step shows the mod and its author."))
        self.lbl_mod = tk.Label(self.cadre, text=T("Préparation…", "Preparing…"), bg=FOND, fg=ACCENT, font=("Segoe UI Semibold", 12),
                                anchor="w", justify="left", wraplength=self.larg - 24)
        self.lbl_mod.pack(fill="x")
        self.barre = ttk.Progressbar(self.cadre, mode="determinate", maximum=100)
        self.barre.pack(fill="x", pady=(8, 10))
        f = tk.Frame(self.cadre, bg=FOND)
        f.pack(fill="both", expand=True)
        self.journal = tk.Text(f, bg=PANNEAU, fg=TEXTE, relief="flat", font=("Consolas", 9), wrap="word")
        sb = ttk.Scrollbar(f, orient="vertical", command=self.journal.yview)
        self.journal.configure(yscrollcommand=sb.set)
        self.journal.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        for niv, coul in (("OK", OK), ("ATTENTION", ALERTE), ("ERREUR", ERREUR), ("INFO", DISCRET)):
            self.journal.tag_configure(niv, foreground=coul)
        self.journal.tag_configure("TITRE", foreground=TEXTE, font=("Consolas", 9, "bold"))
        self.btn_arret = None
        p = self.pied([(T("Arrêter après le mod en cours", "Stop after the current mod"), self.arreter, "TButton", "left")])
        self.btn_arret = next(b for b in p.winfo_children() if isinstance(b, ttk.Button))

        from installateur_k1 import Installateur
        src = Path(self.var_sources.get().strip().strip('"'))
        pack = self.m.get("pack_langue", {}).get(L.langue_jeu(jeu) or "", {})
        trad = None if (self.analyse.mode_build or not pack.get("traduction")) else A.patch_traduction(pack["traduction"], src)
        inst = Installateur(A.chemin_donnees("manifeste_k1.json"), jeu, src, choix, None, trad)
        inst.options_joueur = options
        inst.ignores = {o for o, v in self.facultatifs_vars.items() if not v.get()}
        if not self.analyse.mode_build:
            inst.reconnus = self.analyse.reconnus          # deja calcule a l'analyse
        inst.log.rappel = lambda niv, msg: self.file.put(("log", (niv, msg)))
        inst.progression = lambda i, n, mod: self.file.put(("prog", (i, n, mod)))
        self.installateur = inst
        if trad is None and pack.get("traduction") and not self.analyse.mode_build:
            self.file.put(("log", ("ATTENTION", T("Patch de traduction introuvable : les mods resteront en anglais.",
                                                  "Translation patch not found: the mods will stay in English."))))

        def travail():
            try:
                inst.lancer()
                self.file.put(("fin", None))
            except Exception as e:
                self.file.put(("fin", f"{type(e).__name__}: {e}"))
        threading.Thread(target=travail, daemon=True).start()
        self.after(100, self.suivre)

    def arreter(self):
        if self.installateur:
            self.installateur.arreter = True
            self.lbl_mod.configure(text=T("Arrêt demandé : fin du mod en cours…", "Stop requested: finishing the current mod…"))

    def suivre(self):
        fin = None
        try:
            for _ in range(400):
                genre, v = self.file.get_nowait()
                if genre == "log":
                    niv, msg = v
                    tag = "TITRE" if msg.startswith("[") else niv
                    self.journal.insert("end", msg + "\n", tag)
                    self.journal.see("end")
                elif genre == "prog":
                    i, n, mod = v
                    self.barre.configure(value=100 * i / max(n, 1))
                    self.lbl_mod.configure(text=T('Mod {v0} sur {v1} : ', 'Mod {v0} of {v1}: ', v0=i + 1, v1=n)
                                           + f"{champ(mod, 'nom').replace('**', '')} — " + T("par ", "by ") + L.auteur(mod, self.langue_jeu))
                elif genre == "fin":
                    fin = ("ok", v)
        except queue.Empty:
            pass
        if fin:
            self.page_fin(fin[1])
        else:
            self.after(100, self.suivre)

    # ------------------------------------------------------------- 5. fin
    def page_fin(self, plantage):
        inst = self.installateur
        jeu = inst.jeu
        self.vider()
        if plantage:
            titre_f = T("L'installation s'est interrompue", "The installation was interrupted")
        elif inst.arreter:
            titre_f = T("Installation arrêtée", "Installation stopped")
        else:
            titre_f = T("Installation terminée", "Installation complete")
        self.entete(4, titre_f, T('{v0} mod(s) installé(s), {v1} erreur(s), {v2} avertissement(s). Le détail est dans installateur_k1.log, dans le dossier du jeu.', '{v0} mod(s) installed, {v1} error(s), {v2} warning(s). Details are in installateur_k1.log, in the game folder.', v0=len(inst.installes), v1=inst.log.erreurs, v2=inst.log.avertissements))
        f = tk.Frame(self.cadre, bg=PANNEAU, padx=14, pady=12, highlightthickness=1, highlightbackground=BORDURE)
        f.pack(fill="x", pady=6)
        if plantage:
            tk.Label(f, text=plantage, bg=PANNEAU, fg=ERREUR, wraplength=self.larg - 40, justify="left").pack(anchor="w")
        tk.Label(f, text=T("Dernières étapes, à faire vous-même :", "Last steps, to do yourself:"), bg=PANNEAU, fg=TEXTE,
                 font=("Segoe UI Semibold", 11)).pack(anchor="w")
        for e in self.m.get("etapes_finales", []):
            if e.get("action") == "manuel" and L.pour_langue(e, inst.langue_jeu):
                txt = (f"• {champ(e, 'etape')} {e.get('version', '')} — " + T("par ", "by ") + e.get("auteur", "")
                       + " : " + champ(e, "consigne"))
                l = tk.Label(f, text=txt, bg=PANNEAU, fg=TEXTE, wraplength=self.larg - 40, justify="left", cursor="hand2")
                l.pack(anchor="w", pady=(4, 0))
                if e.get("lien"):
                    l.bind("<Button-1>", lambda ev, u=e["lien"]: webbrowser.open(u))
        tk.Label(f, text=T("Merci aux auteurs des mods : leurs noms et liens sont dans Credits.txt. "
                           "Tout auteur peut demander le retrait de son mod de cet installateur.",
                           "Thanks to the mod authors: their names and links are in Credits.txt. "
                           "Any author can ask for their mod to be removed from this installer."),
                 bg=PANNEAU, fg=DISCRET, wraplength=self.larg - 40, justify="left").pack(anchor="w", pady=(10, 0))

        # recapitulatif : chaque mod installe, son auteur et son lien (double-clic pour l'ouvrir)
        tk.Label(self.cadre, text=T("Mods installés", "Installed mods") + f" ({len(inst.installes)})", bg=FOND, fg=TEXTE,
                 font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=(8, 4))
        r = tk.Frame(self.cadre, bg=FOND)
        r.pack(fill="both", expand=True)
        t = ttk.Treeview(r, columns=("n", "mod", "auteur", "lien"), show="headings")
        defs = (("n", "N°", 45, False), ("mod", "Mod", 380, False), ("auteur", T("Auteur", "Author"), 300, False),
                ("lien", T("Page du mod", "Mod page"), 420, True))
        for (c, txt, _, st), w in zip(defs, self.colonnes([d[2] for d in defs])):
            t.heading(c, text=txt, anchor="w")
            t.column(c, width=w, anchor="w", stretch=st)
        liens = {}
        for x in inst.installes:
            lien = (x.get("liens") or [""])[0]
            iid = t.insert("", "end", values=(str(x["ordre"]).replace(".0", ""), champ(x, "nom").replace("**", ""), L.auteur(x, inst.langue_jeu), lien))
            liens[iid] = lien
        sb = ttk.Scrollbar(r, orient="vertical", command=t.yview)
        t.configure(yscrollcommand=sb.set)
        t.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        t.bind("<Double-1>", lambda ev: liens.get(t.focus()) and webbrowser.open(liens[t.focus()]))

        def ouvrir(p):
            try:
                os.startfile(p)          # Windows
            except Exception:
                webbrowser.open(Path(p).as_uri())

        # KMRP : lance automatiquement l'exe telecharge par le joueur (il detecte lui-meme le jeu installe)
        etape_k, kmrp = self.kmrp()
        if plantage or inst.arreter:
            kmrp = None

        def lancer_kmrp():
            messagebox.showinfo(titre(), T("KMRP va s'ouvrir. Vérifiez qu'il pointe sur le jeu que vous venez d'installer :\n{v0}\n"
                                           "Sinon, choisissez ce dossier dans sa fenêtre. Gardez les options par défaut.",
                                           "KMRP will open. Check that it points to the game you have just installed:\n{v0}\n"
                                           "If not, choose this folder in its window. Keep the default options.", v0=jeu))
            inst.log.info(f"KMRP : {kmrp.name}")
            ouvrir(kmrp)
        def lancer_jeu():
            """Ferme l'installateur (et tout ce qu'il a lance) puis demarre le jeu dans un contexte propre."""
            exe = jeu / "swkotor.exe"
            if not exe.exists():
                messagebox.showerror(titre(), T("swkotor.exe est introuvable dans {v0}.", "swkotor.exe was not found in {v0}.", v0=jeu))
                return
            if not messagebox.askokcancel(titre(), T("L'installateur va se fermer et lancer le jeu.\n"
                                                     "Si KMRP est encore ouvert, terminez-le d'abord.",
                                                     "The installer will close and start the game.\n"
                                                     "If KMRP is still open, finish it first.")):
                return
            try:
                if "steamapps" in str(jeu).lower():
                    # version Steam : lancement par Steam (l'exe lance seul peut etre refuse)
                    inst.log.info("Lancement du jeu par Steam")
                    os.startfile("steam://rungameid/32370")
                else:
                    inst.log.info("Lancement du jeu : swkotor.exe")
                    drapeaux = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                    subprocess.Popen([str(exe)], cwd=str(jeu), creationflags=drapeaux, close_fds=True)
            except OSError as err:
                messagebox.showerror(titre(), T("Le jeu n'a pas pu être lancé : {v0}", "The game could not be started: {v0}", v0=err))
                return
            self.destroy()

        boutons = [(T("Fermer", "Close"), self.destroy, "TButton", "right")]
        if not plantage and not inst.arreter:
            boutons.insert(0, (T("Lancer le jeu", "Start the game"), lancer_jeu, "Accent.TButton", "right"))
        else:
            boutons[0] = (T("Fermer", "Close"), self.destroy, "Accent.TButton", "right")
        if kmrp:
            boutons.append((T("Lancer KMRP", "Run KMRP"), lancer_kmrp, "TButton", "right"))
            self.after(800, lancer_kmrp)
        elif etape_k and not plantage and not inst.arreter:
            tk.Label(f, text=T("KMRP n'a pas été trouvé dans le dossier des téléchargements ({v0}) : téléchargez-le (lien ci-dessus) puis lancez-le vous-même.",
                               "KMRP was not found in the downloads folder ({v0}): download it (link above) and run it yourself.",
                               v0=etape_k["exe"]), bg=PANNEAU, fg=ALERTE,
                     wraplength=self.larg - 40, justify="left").pack(anchor="w", pady=(6, 0))
        self.pied(boutons + [
                   (T("Ouvrir Credits.txt", "Open Credits.txt"), lambda: ouvrir(jeu / "Credits.txt"), "TButton", "left"),
                   (T("Ouvrir le journal", "Open the log"), lambda: ouvrir(jeu / "installateur_k1.log"), "TButton", "left")])


def main():
    Fenetre().mainloop()


if __name__ == "__main__":
    main()
