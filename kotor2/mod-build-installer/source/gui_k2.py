"""Fenetre de l'installateur KOTOR 2 (build Neocities multilingue).

Etapes : 1. Accueil (dossiers)  2. Mods trouves  3. Choix  4. Installation  5. Fin
Chaque mod est presente avec son auteur ; les credits sont ecrits a la fin (Credits.txt).
"""
from __future__ import annotations

import os
import subprocess
import queue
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
    return T("Installateur KOTOR 2 - build Neocities", "KOTOR 2 installer - Neocities mod build")
GUIDE = "https://kotor.neocities.org/modding/mod_builds/k2/full"
# v1.0.1 : pages de reference (scripts du guide sur GitHub, apercus imgur, videos) : ouvertes au double-clic,
# jamais par le bouton « Ouvrir les pages de telechargement » (retour de PoopaPapaPalpatine, 09/12/2026)
HOTES_REFERENCE = ("github.com", "kotor.neocities.org", "imgur.com", "youtube.com", "youtu.be")


def liens_telechargement(liens):
    """Les liens d'un mod qui menent a un fichier a telecharger (repli sur le premier si aucun)."""
    from urllib.parse import urlparse
    garde = [u for u in liens
             if not any(urlparse(u).netloc.lower().endswith(h) for h in HOTES_REFERENCE)]
    return garde or liens[:1]

# palette accordee a l'image de fond (nuit etoilee, cadre dore)
FOND, PANNEAU, TEXTE, DISCRET = "#04090e", "#0e151e", "#e6e9ef", "#9aa3b2"
BORDURE = "#5c4a26"     # or sombre des panneaux et boutons

# image de fond et zone interieure de son cadre dore (en pixels de l'image d'origine)
# (modele de l'installateur K1, charte commune aux deux installateurs, 07/12/2026)
IMAGE_FOND = "fond_installateur_k2.jpg"   # illustration 3240x2160 de Alcias01200, bords prolonges en flou -> 16/9
TAILLE_IMAGE = (3840, 2160)             # 16/9 : l'illustration (3240 de large) et ses bords prolonges en flou
ZONE_CADRE = (1060, 713, 2780, 1747)    # interieur du cadre dore, sous l'embleme Jedi et au-dessus du Sith
ZONE_VISIBLE = (3160, 2080)             # partie de l'image a ne jamais rogner (titre, accroches, signature)
# petit ecran (1080p et moins) : les pages debordent sur le cadre dore, entre Kreia et l'Exile,
# sous « Mod Build Installer », avec un liseré doré
ZONE_LARGE = (1000, 506, 2831, 1991)
LARGEUR_MINI_CADRE = 850                # en dessous (en pixels a l'ecran), on passe a la zone large
LISERE = "#b8893a"
VIGNETTE = 120                          # cote de la vignette d'un mod, page des choix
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
        self.ajuster_accueil()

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
        # cases a cocher et boutons radio lisibles (point 5, 01/12) : case vide sombre a bord dore,
        # case cochee pleine couleur or avec coche sombre ; texte discret quand la case est decochee
        for w in ("TCheckbutton", "TRadiobutton"):
            s.configure(w, background=PANNEAU, foreground=DISCRET, indicatorsize=15, indicatormargin=(0, 0, 8, 0),
                        indicatorbackground="#121a24", indicatorforeground="#1a1406",
                        upperbordercolor=ACCENT, lowerbordercolor=ACCENT)
            s.map(w, indicatorbackground=[("selected", ACCENT), ("active", "#22303e")],
                  foreground=[("selected", TEXTE), ("disabled", "#5d6470")],
                  background=[("active", PANNEAU)])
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
        h.pack(fill="x", pady=(0, 4))
        noms = [T("Dossiers", "Folders"), "Mods", T("Choix", "Choices"), T("Installation", "Installation"), T("Fin", "Done")]
        fil = "   ›   ".join(f"{'●' if i == etape else '○'} {n}" for i, n in enumerate(noms))
        tk.Label(h, text=fil, bg=FOND, fg=DISCRET, font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(h, text=titre, bg=FOND, fg=TEXTE, font=("Segoe UI Semibold", 16)).pack(anchor="w", pady=(2, 0))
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
        f = tk.Frame(parent, bg=PANNEAU, padx=12, pady=6, highlightthickness=1, highlightbackground=BORDURE)
        f.pack(fill="x", pady=3)
        tk.Label(f, text=libelle, bg=PANNEAU, fg=TEXTE, font=("Segoe UI Semibold", 11)).pack(anchor="w")
        tk.Label(f, text=aide, bg=PANNEAU, fg=DISCRET, wraplength=self.larg - 60, justify="left").pack(anchor="w", pady=(0, 4))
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
    def page_accueil(self, court: bool = False):
        """« court » (petite fenetre, demande de Alcias01200, 18/12) : les textes a lire quittent la page et
        s'ouvrent par le bouton « A lire avant de commencer »."""
        self.vider()
        self.title(titre())
        self.entete(0, T("Installer la build KOTOR 2", "Install the KOTOR 2 mod build"),
                    "" if court else self.texte_presentation())
        # langue de l'interface (Langue / Language)
        lf = tk.Frame(self.cadre, bg=FOND)
        lf.pack(fill="x", pady=(0, 4))
        tk.Label(lf, text=" · ".join(L.MOT_LANGUE[c] for c in ["fr"] + [c for c in L.LANGUES_UI if c != "fr"]) + " :", bg=FOND, fg=TEXTE).pack(side="left")
        cb = ttk.Combobox(lf, textvariable=self.var_langue, values=[L.NOMS[c] for c in L.LANGUES_UI],
                          state="readonly", width=12)
        cb.pack(side="left", padx=(8, 0))
        cb.bind("<<ComboboxSelected>>", lambda e: self.changer_langue())
        if court:
            ttk.Button(lf, text=T("À lire avant de commencer", "Read before you start"), command=self.ouvrir_lecture,
                       style="Accent.TButton").pack(side="right")
        self.champ_dossier(self.cadre, T("Dossier du jeu", "Game folder"), self.var_jeu,
                           T("Le dossier qui contient swkotor2.exe. Conseil : partez d'une installation propre du jeu, "
                             "sans autre mod.",
                             "The folder that contains swkotor2.exe. Tip: start from a clean install of the game, "
                             "with no other mod."))
        self.lbl_langue_jeu = tk.Label(self.cadre, bg=FOND, fg=DISCRET, justify="left", anchor="w", wraplength=self.larg - 24)
        self.lbl_langue_jeu.avant = self.cadre.winfo_children()[-2]   # le cadre « Dossier du jeu »
        self.maj_langue_jeu()
        self.champ_dossier(self.cadre, T("Dossier des mods téléchargés", "Downloaded mods folder"), self.var_sources,
                           T("Un dossier réservé aux archives des mods (.zip, .7z, .rar), par exemple « Mods KOTOR 2 » : "
                             "créez-le, puis enregistrez-y vos téléchargements sans les décompresser. "
                             "Leur nom n'a pas d'importance : chaque mod est reconnu d'après son contenu.",
                             "A folder only for the mod archives (.zip, .7z, .rar), for example \"KOTOR 2 Mods\": "
                             "create it, then save your downloads there without unzipping them. "
                             "Their names do not matter: each mod is recognised from its content."))
        if not court:
            info = tk.Label(self.cadre, bg=FOND, fg=DISCRET, justify="left", wraplength=self.larg - 24,
                            text=T("Liens des mods à l'étape suivante · Guide : ", "Mod links at the next step · Guide: ") + GUIDE)
            info.pack(anchor="w", pady=(4, 0))
            info.bind("<Button-1>", lambda e: webbrowser.open(GUIDE))
            tk.Label(self.cadre, bg=FOND, fg=DISCRET, justify="left", wraplength=self.larg - 24,
                     text=self.texte_consignes()).pack(anchor="w")
            # v1.0.3 : temps et place a prevoir, avant de commencer a telecharger
            tk.Label(self.cadre, bg=FOND, fg=DISCRET, justify="left", wraplength=self.larg - 24,
                     text=self.texte_prevoir()).pack(anchor="w", pady=(4, 0))
        self.lbl_place = tk.Label(self.cadre, bg=FOND, fg=TEXTE, justify="left", wraplength=self.larg - 24)
        self.lbl_place.pack(anchor="w")
        if not getattr(self, "_traces_accueil", False):      # une seule fois : la page peut etre reconstruite
            self._traces_accueil = True
            self.var_jeu.trace_add("write", lambda *a: self.maj_langue_jeu())
            for v in (self.var_jeu, self.var_sources):
                v.trace_add("write", lambda *a: self.maj_place())
        self.maj_place()
        self.pied([(T("Analyser les téléchargements", "Scan the downloads"), self.lancer_analyse, "Accent.TButton", "right"),
                   (T("Quitter", "Quit"), self.destroy, "TButton", "left")])
        self._accueil_taille = (self.cadre.winfo_width(), self.cadre.winfo_height())
        self.update_idletasks()
        if not court and self.cadre.winfo_height() > 1 and self.cadre.winfo_reqheight() > self.cadre.winfo_height():
            self.page_accueil(court=True)

    @staticmethod
    def texte_presentation() -> str:
        return T("Cet assistant installe, dans l'ordre du guide Neocities, les mods que vous avez téléchargés, "
                      "avec les options de la build (si un pack existe pour la langue de votre jeu, les mods sont en plus traduits). "
                      "Chaque mod reste l'œuvre de son auteur : son nom et son lien sont affichés à chaque étape et "
                      "réunis dans Credits.txt. Tout auteur peut demander le retrait de son mod.",
                      "This assistant installs the mods you have downloaded, in the order of the Neocities guide, "
                      "with the build's options (when a language pack exists for your game, the mods are also translated). "
                      "Every mod remains its author's work: their name and link are shown at each step "
                      "and gathered in Credits.txt. Any author can ask for their mod to be removed.")

    @staticmethod
    def texte_consignes() -> str:
        return T("Ne suivez pas les consignes d'installation du guide : l'installateur les applique pour vous. "
                        "Téléchargez seulement les archives indiquées dans la liste, sans les ouvrir ; la liste dit aussi "
                        "quel fichier prendre quand une page en propose plusieurs.",
                        "Do not follow the guide's installation instructions: the installer applies them for you. "
                        "Just download the archives shown in the list, without opening them; the list also tells you "
                        "which file to take when a page offers several.")

    def ouvrir_lecture(self):
        """Pop-up des petites fenetres : presentation, consignes, temps et place a prevoir."""
        f = tk.Toplevel(self, bg=FOND, padx=18, pady=14, highlightthickness=2, highlightbackground=LISERE)
        f.title(T("À lire avant de commencer", "Read before you start"))
        f.transient(self)
        f.resizable(False, False)
        for texte in (self.texte_presentation(), self.texte_consignes(), self.texte_prevoir()):
            tk.Label(f, text=texte, bg=FOND, fg=TEXTE, justify="left", wraplength=680).pack(anchor="w", pady=(0, 10))
        lien = tk.Label(f, text="Guide : " + GUIDE, bg=FOND, fg=ACCENT, cursor="hand2")
        lien.pack(anchor="w", pady=(0, 10))
        lien.bind("<Button-1>", lambda e: webbrowser.open(GUIDE))
        b = ttk.Button(f, text=T("Fermer", "Close"), command=f.destroy, style="Accent.TButton")
        b.pack(anchor="e")
        f.bind("<Escape>", lambda e: f.destroy())
        f.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - f.winfo_reqwidth()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - f.winfo_reqheight()) // 2
        f.geometry(f"+{max(0, x)}+{max(0, y)}")
        f.grab_set()
        b.focus_set()

    def texte_prevoir(self) -> str:
        return T(
            "À prévoir : plusieurs heures pour télécharger les mods (environ 180 archives), puis 5 à 30 minutes d'installation selon l'ordinateur.\n"
            "Espace disque avec les cinématiques de Pops Maellard en 2560x1440 : environ 35 Go pour les archives et 35 Go de plus pour le jeu. Sans cinématiques : environ 8 Go et 15 Go.",
            "Allow several hours to download the mods (about 180 archives), then 5 to 30 minutes to install, depending on the computer.\n"
            "Disk space with Pops Maellard's cutscenes in 2560x1440: about 35 GB for the archives and 35 GB more for the game. Without cutscenes: about 8 GB and 15 GB.")

    def ajuster_accueil(self):
        """Fenetre redimensionnee : la page d'accueil passe en version courte ou complete selon la place."""
        l = getattr(self, "lbl_place", None)
        if not l or not l.winfo_exists():
            return
        self.update_idletasks()
        if (self.cadre.winfo_width(), self.cadre.winfo_height()) != getattr(self, "_accueil_taille", None):
            self.page_accueil()

    def maj_place(self):
        """Place libre, lue sur le PC du joueur : disques de Windows (dossier temporaire), du jeu et des archives."""
        if not getattr(self, "lbl_place", None) or not self.lbl_place.winfo_exists():
            return
        import tempfile
        libres = {}
        for d in (tempfile.gettempdir(), self.var_jeu.get(), self.var_sources.get()):
            d = d.strip().strip('"')
            if d and A.disque(Path(d)).upper() not in libres:
                n = A.place_libre(Path(d))
                if n is not None:
                    libres[A.disque(Path(d)).upper()] = int(n / A.GO)
        self.lbl_place.configure(text=T("Place libre : ", "Free space: ") + ", ".join(
            T("{v0} Go sur {v1}", "{v0} GB on {v1}", v0=n, v1=d) for d, n in libres.items()) if libres else "")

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
            self.lbl_langue_jeu.pack_forget()
            return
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
        # interface et jeu dans deux langues differentes : la ligne passe en couleur d'alerte (18/12)
        autre = self.langue_differente(lg)
        if autre:
            self.lbl_langue_jeu.configure(text="⚠ " + self.lbl_langue_jeu.cget("text"))
        self.lbl_langue_jeu.configure(fg=ALERTE if autre else DISCRET)
        self.lbl_langue_jeu.pack(anchor="w", fill="x", after=self.lbl_langue_jeu.avant)

    @staticmethod
    def langue_differente(lg) -> bool:
        """Le joueur a choisi une autre langue que celle de son jeu. Un jeu dans une langue absente de
        l'installateur (polonais) ne compte pas : le joueur n'a pas le choix."""
        return lg in L.LANGUES_UI and lg != L.LANGUE

    def lancer_analyse(self):
        jeu = Path(self.var_jeu.get().strip().strip('"'))
        err = A.verifier_jeu(jeu)
        if err:
            messagebox.showerror(titre(), T("Dossier du jeu : ", "Game folder: ") + err)
            return
        # jeu deja passe par l'installateur : un second passage abime la build (patchers rejoues,
        # objets empilables pointant vers l'ancien dialog.tlk ; constate le 09/12 sur le jeu italien)
        if (jeu / "installateur_k2.log").is_file() or (jeu / "sauvegarde_installateur").is_dir():
            messagebox.showerror(titre(), T("Ce jeu a déjà été modifié par l'installateur (son journal installateur_k2.log ou son dossier sauvegarde_installateur est présent).\n\nRepasser l'installateur sur un jeu déjà moddé abîme la build : les mods ne peuvent pas être appliqués deux fois.\n\nPour repartir d'un jeu propre :\n1. Mettez de côté vos sauvegardes si vous y tenez (dossiers « saves » et « cloudsaves » du jeu).\n2. Désinstallez le jeu (Steam ou GOG), puis supprimez ce qui reste de son dossier.\n3. Réinstallez le jeu, puis relancez l'installateur.\n\nVos archives restent dans le dossier des téléchargements : elles seront reconnues aussitôt, rien n'est à retélécharger.",
                                            "This game has already been modified by the installer (its log installateur_k2.log or its folder sauvegarde_installateur is present).\n\nRunning the installer again on a modded game damages the build: mods cannot be applied twice.\n\nTo start again from a clean game:\n1. Put your saves aside if you want to keep them (the game's \"saves\" and \"cloudsaves\" folders).\n2. Uninstall the game (Steam or GOG), then delete what is left of its folder.\n3. Reinstall the game, then run the installer again.\n\nYour archives stay in the downloads folder: they will be recognised straight away, nothing needs to be downloaded again."))
            return
        # la build suit la langue du jeu, pas celle de l'interface : le dire avant l'analyse (demande de Alcias01200, 18/12)
        lg = L.langue_jeu(jeu)
        if self.langue_differente(lg) and not messagebox.askyesno(titre(), T(
                "Votre jeu est en {v0}, mais vous avez choisi l'installateur en {v1}.\n\n"
                "La build s'installe toujours dans la langue du jeu : ici, en {v0}.\n\n"
                "Pour jouer en {v1}, changez d'abord la langue du jeu (sur Steam : clic droit sur le jeu > Propriétés > Général > Langue), attendez la fin de la mise à jour, puis relancez l'analyse.\n\n"
                'Continuer avec le jeu en {v0} ?',
                'Your game is in {v0}, but you chose the installer in {v1}.\n\n'
                'The build is always installed in the language of the game: here, {v0}.\n\n'
                'To play in {v1}, change the language of the game first (on Steam: right-click the game > Properties > General > Language), wait for the update to finish, then run the analysis again.\n\n'
                'Continue with the game in {v0}?',
                v0=L.nom_langue(lg), v1=L.nom_langue(L.LANGUE)), icon="warning", default="no"):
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
        Comme pour K1 v1.4 : le pack de traduction se telecharge sur sa page, comme les autres mods,
        et il est cherche dans le dossier des telechargements. En mode build aussi (le patch publie
        est la source unique des traductions, decision du 28/11)."""
        pack = self.m.get("pack_langue", {}).get(getattr(self, "langue_jeu", None) or "", {})
        if not isinstance(pack, dict) or not pack.get("traduction"):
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
        # langue et dossier du jeu en tete de page : on voit tout de suite sur quel jeu on travaille (test du 07/12)
        jeu_txt = T("Jeu en {v0} : {v1}", "Game in {v0}: {v1}", v0=L.nom_langue(getattr(self, "langue_jeu", None)),
                    v1=self.var_jeu.get().strip().strip('"'))
        self.entete(1, titre_p,
                    jeu_txt + "\n" +
                    ((T("Le bouton en bas à gauche ouvre les pages de téléchargement 10 par 10. Enregistrez les archives "
                        "dans le dossier choisi, sans les ouvrir, cliquez sur « Réanalyser », puis passez aux 10 suivantes. "
                        "Vous pouvez fermer l'installateur et reprendre plus tard : les archives déjà téléchargées seront reconnues.",
                        "The button at the bottom left opens the download pages 10 at a time. Save the archives in the "
                        "chosen folder without opening them, click \"Scan again\", then move on to the next 10. You can "
                        "close the installer and resume later: the archives already downloaded will be recognised.") + "\n")
                     if (n_man or n_part) else "") +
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
        conseils_guide = {}
        recentes, nouvelles = [], []      # versions plus recentes a telecharger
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
                # v1.0.1 : l'explication d'un mod non installe etait seulement dans la colonne des liens (tronquee)
                consignes[iid] = f"N° {str(e.ordre).replace('.0', '')} - {e.nom} : {e.detail}"
            elif e.etat == "trouve" and src:
                # v1.0.1 : mod deja trouve : rappeler l'archive reconnue (et non « prenez le fichier principal »)
                consignes[iid] = f"N° {str(e.ordre).replace('.0', '')} - {e.nom} : " + T("archive reconnue, rien à télécharger ({v0}).", "archive recognised, nothing to download ({v0}).", v0=src)
            if e.perimee and e.etat in ("trouve", "partiel"):    # v1.0.7 : signaler une version depassee
                self.signaler_version(t, iid, e.nom, e.perimee, consignes, recentes)
                nouvelles.append(SimpleNamespace(ordre=e.ordre, etat="manquant", liens=e.liens))
            conseil = next((champ(x, "conseil_guide") for x in self.m["mods"] if x["ordre"] == e.ordre), "")
            if conseil:
                conseils_guide[iid] = "⚠ " + conseil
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
            vieux = A.version_perimee(zip_t.name, pack_t.get("derniere_version")) if zip_t else None
            if vieux:
                self.signaler_version(t, iid, t.item(iid, "values")[1], vieux, consignes, recentes)
                nouvelles.append(SimpleNamespace(ordre="TRAD", etat="manquant", liens=self.liens[iid]))
            if not zip_t and pack_t.get("page"):
                trad_ligne = SimpleNamespace(ordre="TRAD", etat="manquant", liens=[pack_t["page"]])
        sb = ttk.Scrollbar(f, orient="vertical", command=t.yview)
        t.configure(yscrollcommand=sb.set)
        t.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        # toutes les pages du mod (ex. 131 : Part 1, 2 et 3 ; le [:2] d'avant n'ouvrait jamais la Part 3)
        t.bind("<Double-1>", lambda ev: [webbrowser.open_new_tab(u) for u in self.liens.get(t.focus(), [])])
        # consigne complete du mod selectionne (la colonne est trop etroite pour les longues)
        info = tk.Label(self.cadre, bg=FOND, fg=ALERTE, wraplength=self.larg - 24, justify="left", anchor="w",
                        text=T("Cliquez sur un mod pour lire en entier quel fichier prendre.",
                               "Click a mod to read in full which file to take.") if consignes else "")
        info.pack(anchor="w", fill="x", pady=(6, 0))
        t.bind("<<TreeviewSelect>>", lambda ev: info.configure(
            text=consignes.get(t.focus(), T("Pas de consigne particulière pour ce mod : prenez le fichier principal.",
                                            "No special instruction for this mod: take the main file."))
            + ("\n" + conseils_guide[t.focus()] if t.focus() in conseils_guide else "")))
        if recentes:
            tk.Label(self.cadre, bg=FOND, fg=ALERTE, wraplength=self.larg - 24, justify="left",
                     text=T("Versions plus récentes à télécharger : {v0}. Placez-les dans le dossier puis cliquez sur "
                            "« Réanalyser ». Vous pouvez aussi continuer avec vos versions.",
                            "Newer versions to download: {v0}. Put them in the folder, then click \"Scan again\". "
                            "You can also go on with the versions you have.", v0=", ".join(recentes))).pack(anchor="w", pady=(6, 0))
        if a.anciennes:
            tk.Label(self.cadre, bg=FOND, fg=DISCRET, wraplength=self.larg - 24, justify="left",
                     text=T("Versions plus anciennes, ignorées ({v0}) : ", "Older versions, ignored ({v0}): ",
                            v0=len(a.anciennes)) + ", ".join(a.anciennes[:6])
                     + (" …" if len(a.anciennes) > 6 else "")).pack(anchor="w", pady=(6, 0))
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
        a_ouvrir += [e for e in nouvelles if e.liens and e.ordre not in self._deja_ouverts]
        boutons = [(T("Continuer", "Continue"), self.page_choix, "Accent.TButton", "right"),
                   (T("Réanalyser", "Scan again"), self.lancer_analyse, "TButton", "right"),
                   (T("Retour", "Back"), self.page_accueil, "TButton", "left")]
        if self.dossier_dl():
            boutons.insert(2, (T("Récupérer mes téléchargements", "Collect my downloads"),
                               self.recuperer_telechargements, "TButton", "right"))
        if len(a_ouvrir) == 1:
            texte_lot = T("Ouvrir la dernière page de téléchargement", "Open the last download page")
        else:
            texte_lot = T('Ouvrir {v1} pages de téléchargement (reste {v0})', 'Open {v1} download pages ({v0} left)',
                          v0=len(a_ouvrir), v1=min(10, len(a_ouvrir)))
        if a_ouvrir:
            self._lot = 0
            self._a_ouvrir = a_ouvrir
            boutons.insert(len(boutons) - 1, (texte_lot, self.ouvrir_lot, "TButton", "left"))
        p = self.pied(boutons)
        self._btn_lot = next((b for b in p.winfo_children()
                             if isinstance(b, ttk.Button) and str(b.cget("text")) == texte_lot), None)

    # -------------------------------------------- recuperer les archives du dossier Telechargements (v1.0.7)
    def dossier_dl(self) -> Path | None:
        """Dossier Telechargements, sauf si c'est deja le dossier des mods."""
        dl, src = A.dossier_telechargements(), Path(self.var_sources.get().strip().strip('"'))
        try:
            return dl if dl and src.is_dir() and not os.path.samefile(dl, src) else None
        except OSError:
            return None

    def en_arriere_plan(self, titre_page, texte, fonction, suite):
        """Page d'attente pendant « fonction » (hors de la fenetre), puis suite(resultat, erreur)."""
        self.vider()
        self.entete(1, titre_page, texte)
        barre = ttk.Progressbar(self.cadre, mode="indeterminate")
        barre.pack(fill="x", pady=20)
        barre.start(12)
        fin: queue.Queue = queue.Queue()

        def travail():
            try:
                fin.put((fonction(), None))
            except Exception as e:
                fin.put((None, f"{type(e).__name__}: {e}"))

        def attendre():
            try:
                r = fin.get_nowait()
            except queue.Empty:
                self.after(150, attendre)
                return
            suite(*r)
        threading.Thread(target=travail, daemon=True).start()
        self.after(150, attendre)

    def recuperer_telechargements(self):
        """Cherche les archives de la build dans Telechargements ; elles ne sont deplacees qu'avec l'accord du joueur."""
        dl, src = self.dossier_dl(), Path(self.var_sources.get().strip().strip('"'))
        if not dl:
            return

        def trouve(liste, erreur):
            if erreur:
                messagebox.showerror(titre(), T("La recherche a échoué :\n", "The search failed:\n") + erreur)
            elif not liste:
                messagebox.showinfo(titre(), T("Aucune nouvelle archive de la build dans {v0}.",
                                               "No new archive of the build in {v0}.", v0=dl))
            else:
                noms = "\n".join("• " + p.name for p in liste[:15])
                if len(liste) > 15:
                    noms += "\n" + T("… et {v0} de plus", "… and {v0} more", v0=len(liste) - 15)
                if messagebox.askyesno(titre(), T(
                        "Archives de la build trouvées dans vos téléchargements : {v0}\n\n{v1}\n\n"
                        "Les déplacer dans {v2} ?\n\nVos autres fichiers ne seront pas touchés.",
                        "Archives of the build found in your downloads: {v0}\n\n{v1}\n\n"
                        "Move them to {v2}?\n\nYour other files will not be touched.", v0=len(liste), v1=noms, v2=src)):
                    self.en_arriere_plan(
                        T("Déplacement des archives…", "Moving the archives…"),
                        T("Ne fermez pas l'installateur. D'un disque à l'autre, les grosses archives prennent quelques minutes.",
                          "Do not close the installer. From one drive to another, large archives take a few minutes."),
                        lambda: A.recuperer(liste, src), deplace)
                    return
            self.page_mods()

        def deplace(resultat, erreur):
            echecs = resultat[1] if resultat else [("", erreur)]
            if echecs:
                messagebox.showwarning(titre(), T(
                    "Ces archives n'ont pas pu être déplacées (elles sont toujours dans vos téléchargements) :",
                    "These archives could not be moved (they are still in your downloads):")
                    + "\n\n" + "\n".join(f"• {n} : {e}" for n, e in echecs[:10]))
            self.lancer_analyse()
        self.en_arriere_plan(T("Recherche dans vos téléchargements…", "Searching your downloads…"),
                             T("Seules les archives des mods de la build sont recherchées. Rien n'est déplacé sans votre accord.",
                               "Only the archives of the build's mods are searched for. Nothing is moved without your agreement."),
                             lambda: A.chercher_telechargements(self.m, src, self.langue_jeu, dl), trouve)

    def signaler_version(self, t, iid, nom, versions, consignes, recentes):
        """Ligne d'un mod dont l'archive est plus ancienne que la version connue de l'installateur."""
        vue, neuve = versions
        t.set(iid, "etat", T("⚠ ancienne version", "⚠ old version"))
        t.set(iid, "fichier", T("La version {v0} est disponible.", "Version {v0} is available.", v0=neuve))
        t.item(iid, tags=("alerte",))
        consignes[iid] = f"{nom} : " + T(
            "version {v0} trouvée, la {v1} est disponible. Double-cliquez pour ouvrir sa page.",
            "version {v0} found, version {v1} is available. Double-click to open its page.", v0=vue, v1=neuve)
        recentes.append(f"{nom} ({neuve})")

    def ouvrir_lot(self):
        """Ouvre les pages des mods a telecharger par lots de 10 (les liens de telechargement d'un mod :
        page principale et correctif eventuel ; pas les pages de reference)."""
        lot = self._a_ouvrir[self._lot:self._lot + 10]
        for e in lot:
            self._deja_ouverts.add(e.ordre)
            for u in liens_telechargement(e.liens):
                webbrowser.open_new_tab(u)
        self._lot += len(lot)
        reste = len(self._a_ouvrir) - self._lot
        if self._btn_lot is not None:
            if reste > 0:
                self._btn_lot.configure(text=T('Ouvrir les 10 suivantes ({v0} restantes)', 'Open the next 10 ({v0} left)', v0=reste))
            else:
                self._btn_lot.configure(text=T("Toutes les pages ont été ouvertes", "All pages have been opened"),
                                        state="disabled")

    # ------------------------------------------------------------- 3. choix
    def confirmer_autre_langue(self) -> bool:
        """Texte defilant d'ouverture telecharge dans une autre langue que celle du jeu : ce peut etre un
        choix du joueur, on lui demande (demande de Alcias01200, 18/12). False : il revient a la liste."""
        a = self.analyse
        for ordre, versions in list(a.autre_langue.items()):
            # plusieurs versions : celle de la langue de l'interface d'abord
            code, corr = next((v for v in versions if v[0] == L.LANGUE), versions[0])
            if not messagebox.askyesno(titre(), T(
                    "Votre jeu est en {v0}, mais le texte défilant d'ouverture que vous avez téléchargé est en {v1}.\n\n"
                    "Voulez-vous l'installer quand même en {v1} ?\n\n"
                    "Oui : le texte défilant sera en {v1}, le reste du jeu ne change pas.\n"
                    "Non : retour à la liste, pour télécharger la version en {v0}.",
                    "Your game is in {v0}, but the opening crawl you downloaded is in {v1}.\n\n"
                    "Do you want to install it in {v1} anyway?\n\n"
                    "Yes: the opening crawl will be in {v1}, the rest of the game does not change.\n"
                    "No: back to the list, to download the version in {v0}.",
                    v0=L.nom_langue(self.langue_jeu), v1=L.nom_langue(code)), icon="question"):
                return False
            a.accepter_langue(ordre, code, corr)
        return True

    def page_choix(self):
        a = self.analyse
        if not self.confirmer_autre_langue():
            return
        if a.compte("manquant") or a.compte("partiel"):
            if not messagebox.askyesno(titre(), T("{v0} mod(s) manquant(s) et {v1} incomplet(s) seront ignorés. Certains mods suivants peuvent en dépendre.\n\nAttention : vous ne pourrez pas les ajouter plus tard. L'installateur refuse un jeu qu'il a déjà modifié, et il faudrait repartir d'un jeu propre. Le plus simple est de télécharger d'abord tous les mods.\n\nContinuer quand même ?", "{v0} missing mod(s) and {v1} incomplete one(s) will be skipped. Some later mods may depend on them.\n\nNote: you will not be able to add them later. The installer refuses a game it has already modified, and you would have to start again from a clean game. The simplest is to download all the mods first.\n\nContinue anyway?", v0=a.compte('manquant'), v1=a.compte('partiel'))):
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
                    T("Tout est coché comme le recommande le guide Neocities (★). Quand le guide laisse le choix, ★ indique "
                      "le réglage de la build. Vous pouvez modifier chaque choix ; les options des installateurs cochées "
                      "seront installées dans l'ordre affiché.",
                      "Everything is ticked as the Neocities guide recommends (★). Where the guide leaves the choice open, ★ marks the build's setting. You can change any choice; the ticked installer options will be installed in the order shown."))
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
        for x in sorted(self.m["mods"], key=lambda y: y["ordre"]):
            if x["ordre"] not in prets:
                continue
            blocs = []
            if x.get("facultatif"):
                blocs.append(("facultatif", None))
            for c in x.get("choix", []):
                if c.get("suit_options") is None and not c.get("fixe") and not c.get("suit_choix"):
                    blocs.append(("choix", c))
            if x["ordre"] in a.espaces:
                blocs.append(("options", a.espaces[x["ordre"]]))
            if not blocs:
                continue
            nb += 1
            f = tk.Frame(zone, bg=PANNEAU, padx=12, pady=10)
            f.pack(fill="x", pady=4)
            if x.get("vignette"):
                f = self.cadre_vignette(f, x)
            tk.Label(f, text=f"{str(x['ordre']).replace('.0', '')}. {champ(x, 'nom').replace('**', '')}", bg=PANNEAU, fg=TEXTE,
                     font=("Segoe UI Semibold", 11)).pack(anchor="w")
            tk.Label(f, text=T("par ", "by ") + L.auteur(x, self.langue_jeu), bg=PANNEAU, fg=DISCRET).pack(anchor="w")
            if champ(x, "conseil_guide"):
                tk.Label(f, text="⚠ " + champ(x, "conseil_guide"), bg=PANNEAU, fg=ALERTE, justify="left",
                         wraplength=self.larg - 80 - (VIGNETTE + 20 if x.get("vignette") else 0)).pack(anchor="w", pady=(4, 0))
            for genre, c in blocs:
                if genre == "facultatif":
                    # alternative a un autre mod trouve (ex. cinematiques) : decochee par defaut
                    autre = any(o in prets for o in x.get("exclut", []))
                    # v1.0.1 : « decoche_defaut » (ex. masques invisibles, 995) : propose mais decoche, sans etoile
                    # v1.0.3 : « decoche » : un mod retenu qui fournit deja la meme chose (ex. ecran Legal)
                    fourni = any(x["ordre"] in y.get("decoche", []) and y["ordre"] in prets
                                 and self.facultatifs_vars.get(y["ordre"]) is not None
                                 and self.facultatifs_vars[y["ordre"]].get() for y in self.m["mods"])
                    coche = not autre and not fourni and not x.get("decoche_defaut")
                    var = self.facultatifs_vars.get(x["ordre"]) or tk.BooleanVar(value=coche)
                    self.facultatifs_vars[x["ordre"]] = var
                    # alternatives : cocher l'un decoche l'autre (le joueur ne peut pas avoir les deux)
                    for o in x.get("exclut", []):
                        v2 = self.facultatifs_vars.get(o)
                        if v2 is not None and not getattr(var, "_lie", False):
                            var.trace_add("write", lambda *a, v=var, w=v2: v.get() and w.set(False))
                            v2.trace_add("write", lambda *a, v=var, w=v2: w.get() and v.set(False))
                            var._lie = True
                    # « decoche » : cocher ce mod decoche l'autre, que le joueur peut recocher ensuite
                    for y in self.m["mods"]:
                        v1 = self.facultatifs_vars.get(y["ordre"])
                        if x["ordre"] in y.get("decoche", []) and v1 is not None and not getattr(var, "_suit", False):
                            v1.trace_add("write", lambda *a, v=v1, w=var: v.get() and w.set(False))
                            var._suit = True
                    ttk.Checkbutton(f, text=T("Installer ce mod facultatif", "Install this optional mod") + (" ★" if coche else "")
                                    + ("" if x.get("decoche_defaut") else
                                       T("  (décochez pour garder les fichiers d'origine ou ceux d'un autre mod)",
                                         "  (untick to keep the original files or those of another mod)")),
                                    variable=var).pack(anchor="w", pady=(6, 0))
                    if champ(x, "note_exclut"):
                        tk.Label(f, text=champ(x, "note_exclut"), bg=PANNEAU, fg=DISCRET, justify="left",
                                 wraplength=self.larg - 140).pack(anchor="w", padx=(22, 0))
                elif genre == "choix":
                    cle = f"{x['ordre']}.{c['id']}"
                    lg_jeu = L.langue_jeu(Path(self.var_jeu.get().strip().strip('"'))) if self.var_jeu.get().strip() else None
                    defaut_c = c.get("defaut_langue", {}).get(lg_jeu or "", c["defaut"])
                    # mode public : seulement les variantes telechargees ; si celle par defaut manque,
                    # la premiere variante presente est preselectionnee
                    dispo = a.variantes.get((x["ordre"], c["id"]))
                    variantes = [v for v in c["variantes"] if dispo is None or v["id"] in dispo] or c["variantes"]
                    choisie = defaut_c if any(v["id"] == defaut_c for v in variantes) else variantes[0]["id"]
                    libs = {v["id"]: champ(v, "label") + (" ★" if v["id"] == defaut_c else "") for v in variantes}
                    var = self.choix_vars.get(cle)
                    if var is None or var.get() not in libs.values():
                        var = tk.StringVar(value=libs[choisie])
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
                    defaut = next((e.namespace_id for e in c if A.option_cochee(e, defauts)), c[0].namespace_id)
                    var = self.exclusifs_vars.get(x["ordre"]) or tk.StringVar(value=defaut)
                    self.exclusifs_vars[x["ordre"]] = var
                    for esp in c:
                        etoile = " ★" if esp.namespace_id == defaut else ""
                        ttk.Radiobutton(f, text=(esp.name or esp.namespace_id) + etoile, variable=var,
                                        value=esp.namespace_id).pack(anchor="w", padx=16)
                    lies = [m for m in self.m["mods"] if any(ch.get("suit_options") == x["ordre"] for ch in m.get("choix", []))]
                    if lies:
                        n_lies = ", ".join(str(m["ordre"]) for m in lies)
                        tk.Label(f, text=T('(le mod {v0} suivra automatiquement ce choix)', '(mod {v0} will follow this choice automatically)', v0=n_lies),
                                 bg=PANNEAU, fg=DISCRET).pack(anchor="w", padx=16)
                else:
                    import jeu_k2 as J
                    ecran = J.format_ecran()
                    defauts = A.options_defaut(self.m, x["ordre"], self.langue_jeu, ecran)
                    auto = A.options_auto(self.m, x["ordre"], self.langue_jeu, ecran)
                    tk.Label(f, text=T("Options de l'installateur :", "Installer options:"), bg=PANNEAU, fg=TEXTE).pack(anchor="w", pady=(6, 0))
                    for esp in c:
                        cle = (x["ordre"], esp.namespace_id)
                        var = self.options_vars.get(cle) or tk.BooleanVar(value=A.option_cochee(esp, defauts))
                        self.options_vars[cle] = var
                        raison = next((r for o, r in auto.items() if A.option_cochee(esp, [o])), None)
                        if raison == "langue":
                            etoile = T("  (langue de votre jeu)", "  (your game's language)")
                        elif raison == "ecran":
                            etoile = T("  (format de votre écran)", "  (your screen format)")
                        else:
                            etoile = " ★" if A.option_cochee(esp, defauts) else ""
                        ttk.Checkbutton(f, text=(esp.name or esp.namespace_id) + etoile, variable=var).pack(anchor="w", padx=16)
        if not nb:
            tk.Label(zone, text=T("Aucun choix pour les mods trouvés.", "No choices for the mods found."),
                     bg=FOND, fg=DISCRET).pack(anchor="w")
        self.pied([(T("Installer", "Install"), self.page_installation, "Accent.TButton", "right"),
                   (T("Retour", "Back"), self.page_mods, "TButton", "left")])

    def cadre_vignette(self, f, x):
        """Vignette du mod a droite (clic : image agrandie) ; renvoie le cadre de gauche pour les textes.
        Demande de Alcias01200, 20/12 : montrer le visage de la nouvelle Exilee avant de le choisir."""
        try:
            from PIL import Image, ImageTk
            source = Image.open(A.chemin_donnees(x["vignette"])).convert("RGB")
            petite = ImageTk.PhotoImage(source.resize((VIGNETTE, VIGNETTE), Image.LANCZOS))
        except Exception:
            return f        # image absente : le choix reste utilisable
        droite = tk.Frame(f, bg=PANNEAU)
        droite.pack(side="right", anchor="n", padx=(12, 0))
        img = tk.Label(droite, image=petite, bg=PANNEAU, cursor="hand2", highlightthickness=1, highlightbackground=LISERE)
        img.image = petite      # reference gardee, sinon Tk efface l'image
        img.pack()
        tk.Label(droite, text=T("Cliquez pour agrandir", "Click to enlarge"), bg=PANNEAU, fg=DISCRET,
                 font=("Segoe UI", 8)).pack()
        img.bind("<Button-1>", lambda e: self.agrandir_vignette(source, champ(x, "nom")))
        gauche = tk.Frame(f, bg=PANNEAU)
        gauche.pack(side="left", fill="both", expand=True)
        return gauche

    def agrandir_vignette(self, source, nom):
        from PIL import Image, ImageTk
        cote = min(source.width, self.winfo_height() - 160)
        grande = ImageTk.PhotoImage(source.resize((cote, cote), Image.LANCZOS))
        f = tk.Toplevel(self, bg=FOND, padx=12, pady=12, highlightthickness=2, highlightbackground=LISERE)
        f.title(nom)
        f.transient(self)
        f.resizable(False, False)
        l = tk.Label(f, image=grande, bg=FOND, cursor="hand2")
        l.image = grande
        l.pack()
        l.bind("<Button-1>", lambda e: f.destroy())
        f.bind("<Escape>", lambda e: f.destroy())
        f.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - f.winfo_reqwidth()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - f.winfo_reqheight()) // 2
        f.geometry(f"+{max(0, x)}+{max(0, y)}")
        f.grab_set()
        f.focus_set()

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
        import jeu_k2 as J
        ajoutes = J.fichiers_override_ajoutes(jeu)     # les fichiers livres par Aspyr ne comptent pas
        n = len(ajoutes)
        if n and not messagebox.askyesno(titre(), T("Le dossier Override du jeu contient {v0} fichier(s) qui ne viennent pas du jeu d'origine, "
                                                     "par exemple : {v1}.\n\n(Les fichiers qu'Aspyr installe avec la version Steam sont reconnus : "
                                                     "ils ne posent aucun problème.)\n\nLa build est prévue pour un jeu sans mod : ces fichiers "
                                                     "peuvent entrer en conflit avec elle. Le plus sûr est de réinstaller le jeu proprement.\n\n"
                                                     "Installer quand même ?",
                                                     "The game's Override folder contains {v0} file(s) that do not come from the original game, for example: {v1}.\n\n(The files Aspyr installs with the Steam version are recognised: they cause no problem.)\n\nThe build is meant for a game without mods: these files may conflict with it. The safest option is a clean reinstall of the game.\n\nInstall anyway?",
                                                     v0=n, v1=", ".join(ajoutes[:3]) + (" …" if n > 3 else ""))):
            return
        choix, options = self.choix_retenus()
        vides = [o for o, l in options.items() if not l]
        if vides:
            messagebox.showerror(titre(), T("Cochez au moins une option pour le(s) mod(s) : ",
                                            "Tick at least one option for mod(s): ") +
                                 ", ".join(str(o).replace(".0", "") for o in vides))
            return
        ignores = {o for o, v in self.facultatifs_vars.items() if not v.get()}
        for d, besoin, libre in A.disques_trop_pleins(self.analyse, self.m, jeu, ignores):
            if not messagebox.askyesno(titre(), T(
                    "Il n'y a peut-être pas assez de place sur le disque {v0}: : environ {v1} Go sont nécessaires pendant l'installation, et {v2} Go sont libres.\n\n"
                    "Si le disque se remplit, l'installation sera incomplète et il faudra repartir d'un jeu propre. Libérez de la place, puis cliquez à nouveau sur « Installer ».\n\n"
                    "Continuer quand même ?",
                    "There may not be enough space on drive {v0}: about {v1} GB are needed during the installation, and {v2} GB are free.\n\n"
                    "If the drive fills up, the installation will be incomplete and you will have to start again from a clean game. Free some space, then click \"Install\" again.\n\n"
                    "Continue anyway?",
                    v0=d.rstrip(":"), v1=besoin, v2=libre), icon="warning", default="no"):
                return
        succes = [m for m in self.m["mods"] if m.get("note_succes") and m["ordre"] in
                  {e.ordre for e in self.analyse.etats if e.etat in ("trouve", "partiel")}
                  and not (self.facultatifs_vars.get(m["ordre"]) and not self.facultatifs_vars[m["ordre"]].get())]
        for m in succes:
            if not messagebox.askyesno(titre(), champ(m, "note_succes") + "\n\n" + T("Continuer ?", "Continue?")):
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

        from installateur_k2 import Installateur
        src = Path(self.var_sources.get().strip().strip('"'))
        pack = self.m.get("pack_langue", {}).get(L.langue_jeu(jeu) or "", {})
        trad = A.patch_traduction(pack["traduction"], src) if pack.get("traduction") else None
        inst = Installateur(A.chemin_donnees("manifeste_k2.json"), jeu, src, choix, None, trad)
        inst.options_joueur = options
        inst.ignores = {o for o, v in self.facultatifs_vars.items() if not v.get()}
        if not self.analyse.mode_build:
            inst.reconnus = self.analyse.reconnus          # deja calcule a l'analyse
            inst.langues_mod = dict(self.analyse.langues_acceptees)
        inst.log.rappel = lambda niv, msg: self.file.put(("log", (niv, msg)))
        inst.progression = lambda i, n, mod: self.file.put(("prog", (i, n, mod)))
        inst.lanceur = self.lanceur_programme
        inst.demander = self.demander_oui_non
        self.installateur = inst
        if trad is None and pack.get("traduction"):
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

    def lanceur_programme(self, mod, exe, parametres, consigne):
        """Appele par le moteur (fil d'installation) : consigne affichee dans la fenetre, puis lancement
        du programme (3C-FD, TSLRCM) et attente de sa fermeture."""
        import jeu_k2
        ev = threading.Event()
        self.file.put(("programme", (consigne, ev)))
        ev.wait()
        return jeu_k2.lancer_et_attendre(exe, parametres, exe.parent)

    def demander_oui_non(self, question) -> bool:
        """Appele par le moteur (fil d'installation) : question oui/non posee dans la fenetre."""
        ev, rep = threading.Event(), []
        self.file.put(("question", (question, ev, rep)))
        ev.wait()
        return bool(rep and rep[0])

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
                elif genre == "programme":
                    consigne, evenement = v
                    messagebox.showinfo(titre(), consigne)
                    evenement.set()
                elif genre == "question":
                    question, evenement, reponse = v
                    reponse.append(messagebox.askyesno(titre(), question))
                    evenement.set()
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
        self.entete(4, titre_f, T('{v0} mod(s) installé(s), {v1} erreur(s), {v2} avertissement(s). Le détail est dans installateur_k2.log, dans le dossier du jeu.', '{v0} mod(s) installed, {v1} error(s), {v2} warning(s). Details are in installateur_k2.log, in the game folder.', v0=len(inst.installes), v1=inst.log.erreurs, v2=inst.log.avertissements))
        f = tk.Frame(self.cadre, bg=PANNEAU, padx=14, pady=12, highlightthickness=1, highlightbackground=BORDURE)
        f.pack(fill="x", pady=6)
        if plantage:
            tk.Label(f, text=plantage, bg=PANNEAU, fg=ERREUR, wraplength=self.larg - 24, justify="left").pack(anchor="w")
        tk.Label(f, text=T("Dernières étapes, à faire vous-même :", "Last steps, to do yourself:"), bg=PANNEAU, fg=TEXTE,
                 font=("Segoe UI Semibold", 11)).pack(anchor="w")
        for e in self.m.get("etapes_finales", []):
            if e.get("action") == "manuel" and L.pour_langue(e, inst.langue_jeu):
                txt = (f"• {champ(e, 'etape')} {e.get('version', '')} — " + T("par ", "by ") + e.get("auteur", "")
                       + " : " + champ(e, "consigne"))
                l = tk.Label(f, text=txt, bg=PANNEAU, fg=TEXTE, wraplength=self.larg - 24, justify="left", cursor="hand2")
                l.pack(anchor="w", pady=(4, 0))
                if e.get("lien"):
                    l.bind("<Button-1>", lambda ev, u=e["lien"]: webbrowser.open(u))
        tk.Label(f, text=T("Merci aux auteurs des mods : leurs noms et liens sont dans Credits.txt. "
                           "Tout auteur peut demander le retrait de son mod de cet installateur.",
                           "Thanks to the mod authors: their names and links are in Credits.txt. "
                           "Any author can ask for their mod to be removed from this installer."),
                 bg=PANNEAU, fg=DISCRET, wraplength=self.larg - 24, justify="left").pack(anchor="w", pady=(10, 0))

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
            """Ferme l'installateur puis demarre le jeu dans un contexte propre (modele K1, decide le 02/12)."""
            exe = jeu / "swkotor2.exe"
            if not exe.exists():
                messagebox.showerror(titre(), T("swkotor2.exe est introuvable dans {v0}.", "swkotor2.exe was not found in {v0}.", v0=jeu))
                return
            if not messagebox.askokcancel(titre(), T("L'installateur va se fermer et lancer le jeu.",
                                                     "The installer will close and start the game.")):
                return
            try:
                if "steamapps" in str(jeu).lower():
                    # version Steam : lancement par Steam (l'exe lance seul peut etre refuse)
                    inst.log.info("Lancement du jeu par Steam")
                    os.startfile("steam://rungameid/208580")
                else:
                    inst.log.info("Lancement du jeu : swkotor2.exe")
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
                     wraplength=self.larg - 24, justify="left").pack(anchor="w", pady=(6, 0))
        self.pied(boutons + [
                   (T("Ouvrir Credits.txt", "Open Credits.txt"), lambda: ouvrir(jeu / "Credits.txt"), "TButton", "left"),
                   (T("Ouvrir le journal", "Open the log"), lambda: ouvrir(jeu / "installateur_k2.log"), "TButton", "left")])


def main():
    Fenetre().mainloop()


if __name__ == "__main__":
    main()
