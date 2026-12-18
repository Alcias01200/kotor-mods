"""Mise a jour d'un mod dans le manifeste a partir de sa nouvelle archive (outil de Alcias01200, brique 2).

Usage :  py maj_mod.py <numero du mod> <archive ou dossier> [--version X.Y] [--paquet NOM] [--oui]

1. lit la nouvelle archive (.zip, .7z, .rar ou dossier) ;
2. retrouve le paquet du mod qu'elle remplace et compare avec l'ancienne empreinte ;
3. signale les options de l'installateur (namespaces) ajoutees ou disparues ;
4. propose la nouvelle empreinte, puis verifie que l'archive est bien reconnue pour CE mod, sans confusion ;
5. apres confirmation : sauvegarde l'ancien manifeste, ecrit le nouveau (racine, donnees, Installateur_K2\\donnees)
   et augmente le numero de version du manifeste.
Rien n'est ecrit si la verification echoue.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import shutil
import sys
from collections import Counter
from pathlib import Path, PurePosixPath

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import reconnaissance as R  # noqa: E402

MAXI = 40   # fichiers retenus dans une empreinte (comme a la construction du manifeste)


def charger(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def conteneur(chemin: Path) -> R.Conteneur:
    if chemin.is_dir():
        fs = [f for f in chemin.rglob("*") if f.is_file()]
        c = R.Conteneur(chemin, "dossier", [f.relative_to(chemin).as_posix() for f in fs])
        c.tailles = {f.relative_to(chemin).as_posix().lower(): f.stat().st_size for f in fs}
        return c
    return R.lister_archive(chemin)


def frequences(m: dict, sauf: float) -> Counter:
    """Noms de fichiers deja presents dans les empreintes des AUTRES mods (fichiers communs = peu distinctifs)."""
    f: Counter = Counter()
    for mod in m["mods"]:
        if mod["ordre"] == sauf:
            continue
        for p in mod.get("paquets", []):
            for i in p.get("empreinte", []):
                f[PurePosixPath(i if isinstance(i, str) else i[0]).name.lower()] += 1
    return f


def nouvelle_empreinte(c: R.Conteneur, racine: str, ajout: str, ancienne: list, freq: Counter) -> tuple[list, int]:
    """Fichiers utiles sous la racine, chemins au format de l'ancienne empreinte (avec ses dossiers de tete)."""
    libres = {(i if isinstance(i, str) else i[0]).lower() for i in ancienne
              if isinstance(i, str) or i[1] is None}   # tailles laissees libres expres (fichiers traduits, versions)
    fichiers = []
    for e in c.entrees:
        el = e.lower()
        if not el.startswith(racine):
            continue
        rel = e[len(racine):]
        if not rel or not R.utile_pour_empreinte(rel):
            continue
        chemin = ajout + rel
        taille = None if chemin.lower() in libres else c.tailles.get(el)
        fichiers.append((chemin, taille))
    fichiers = sorted(set(fichiers), key=lambda x: (freq[PurePosixPath(x[0]).name.lower()], x[1] is None, x[0].lower()))
    return [list(x) for x in fichiers[:MAXI]], len(fichiers)


def options_archive(c: R.Conteneur, racine: str) -> list[str]:
    from installateur_k2 import lire_namespaces_texte, decoder_ini
    chemin = R.chercher_namespaces(c, racine)
    if not chemin:
        return []
    b = R.lire_fichier(c, chemin)
    return [e.name for e in lire_namespaces_texte(decoder_ini(b))] if b else []


def main():
    a = argparse.ArgumentParser(description="Met a jour un mod du manifeste depuis sa nouvelle archive.")
    a.add_argument("ordre", help="numero du mod dans la build (ex. 130)")
    a.add_argument("archive", help="nouvelle archive du mod (.zip/.7z/.rar) ou dossier decompresse")
    a.add_argument("--version", help="nouveau numero de version du mod (ex. 1.2)")
    a.add_argument("--paquet", help="nom du paquet a remplacer, si le mod en a plusieurs")
    a.add_argument("--manifeste", default=str(ICI / "manifeste_k2.json"))
    a.add_argument("--oui", action="store_true", help="appliquer sans demander confirmation")
    o = a.parse_args()
    if o.version and (o.version.strip() == o.ordre.strip() or not any(ch.isdigit() for ch in o.version)):
        rep = input(f"La version « {o.version} » ressemble au numero du mod, pas a une version. La garder quand meme ? (o/n) ")
        if rep.strip().lower() not in ("o", "oui", "y"):
            o.version = None
            print("Version ignoree.")

    mpath = Path(o.manifeste)
    m = charger(mpath)
    ordre = float(o.ordre) if "." in o.ordre else int(o.ordre)
    mod = next((x for x in m["mods"] if x["ordre"] == ordre), None)
    if not mod:
        sys.exit(f"Mod {o.ordre} introuvable dans le manifeste.")
    paquets = [p for p in mod.get("paquets", []) if p.get("empreinte")]
    if not paquets:
        sys.exit(f"Le mod {o.ordre} n'a pas d'empreinte a mettre a jour.")
    c = conteneur(Path(o.archive))
    if c.erreur:
        sys.exit(f"Archive illisible : {c.erreur}")
    print(f"Mod {o.ordre} : {mod['nom']} - {mod['auteur']}")
    print(f"Archive : {c.chemin.name} ({len(c.entrees)} fichiers)")

    # paquet remplace : celui que la nouvelle archive explique le mieux (ou celui demande)
    notes = []
    for p in paquets:
        s, racine, n, ajout = R.evaluer_souple(p["empreinte"], c)
        notes.append((s, p, racine, ajout))
    if o.paquet:
        notes = [x for x in notes if x[1]["nom"].lower() == o.paquet.lower()]
        if not notes:
            sys.exit(f"Paquet « {o.paquet} » introuvable. Paquets du mod : " + ", ".join(p["nom"] for p in paquets))
    s, paq, racine, ajout = max(notes, key=lambda x: x[0])
    print(f"Paquet remplace : « {paq['nom'] or '(fichiers isoles)'} » - ressemblance avec l'ancienne version : {s:.0%}")
    if s < 0.3:
        print("  ATTENTION : la structure de l'archive a beaucoup change. Verifiez que c'est bien le bon mod "
              "et le bon paquet (--paquet), et relisez ses consignes et options sur la page de l'auteur.")

    # differences de fichiers
    anc = {(i if isinstance(i, str) else i[0]).lower(): (None if isinstance(i, str) else i[1]) for i in paq["empreinte"]}
    present = {(ajout + e[len(racine):]).lower(): c.tailles.get(e.lower()) for e in c.entrees if e.lower().startswith(racine)}
    disparus = [f for f in anc if f not in present]
    modifies = [f for f, t in anc.items() if f in present and t is not None and present[f] != t]
    nouvelle, total = nouvelle_empreinte(c, racine, ajout, paq["empreinte"], frequences(m, ordre))
    ajoutes = [f for f, _ in nouvelle if f.lower() not in anc]
    print(f"Fichiers de l'ancienne empreinte : {len(anc) - len(disparus)} retrouves, {len(modifies)} modifies, "
          f"{len(disparus)} disparus ; {len(ajoutes)} nouveaux dans la nouvelle empreinte.")
    for titre, lst in (("  modifies", modifies), ("  disparus", disparus), ("  nouveaux", ajoutes)):
        if lst:
            print(f"{titre} : " + ", ".join(lst[:8]) + (" ..." if len(lst) > 8 else ""))

    # options de l'installateur
    if mod.get("type") == "patcher" or mod.get("etapes"):
        try:
            opts = options_archive(c, racine)
        except Exception as e:  # lecture facultative
            opts, _ = [], print(f"  (options non lues : {e})")
        if opts:
            connues = " ".join(mod.get("options", [])).lower()
            nouv = [x for x in opts if x.lower() not in connues]
            print(f"Options de l'installateur : {len(opts)}" + (f" - a verifier dans le manifeste : {', '.join(nouv)}" if nouv else ""))

    # verification : la nouvelle empreinte doit designer CE mod, sans confusion
    m2 = copy.deepcopy(m)
    mod2 = next(x for x in m2["mods"] if x["ordre"] == ordre)
    p2 = next(p for p in mod2["paquets"] if p["nom"] == paq["nom"])
    p2["empreinte"], p2["total"] = nouvelle, total
    if o.version:
        mod2["version"] = o.version
    res, _ = R.reconnaitre(m2, [c])
    pris = [(k, x.paquet, x.score) for k, v in res.items() for x in v]
    ok = any(k == ordre and nom == paq["nom"] for k, nom, _ in pris) and all(k == ordre for k, _, _ in pris)
    print("Verification : " + ("OK - l'archive est reconnue comme ce mod, et seulement lui." if ok else
                               f"ECHEC - l'archive est attribuee a : {pris or 'aucun mod'}. Rien n'a ete ecrit."))
    if not ok:
        sys.exit(1)

    if not o.oui and input("Appliquer cette mise a jour au manifeste ? (o/n) ").strip().lower() not in ("o", "oui", "y"):
        print("Rien n'a ete ecrit.")
        return
    jour = dt.date.today().isoformat()
    m2["version_manifeste"] = int(m.get("version_manifeste", 0)) + 1
    m2["date_manifeste"] = jour
    sauve = ICI / "sauvegardes_manifeste"
    sauve.mkdir(exist_ok=True)
    shutil.copy2(mpath, sauve / f"manifeste_k2_{jour}_avant_mod_{o.ordre}.json")
    texte = json.dumps(m2, ensure_ascii=False, indent=1)
    ecrits = []
    for cible in (mpath, ICI / "donnees" / "manifeste_k2.json", ICI / "Installateur_K2" / "donnees" / "manifeste_k2.json"):
        if cible == mpath or cible.parent.is_dir():
            cible.write_text(texte, encoding="utf-8")
            ecrits.append(str(cible.relative_to(ICI)) if cible.is_relative_to(ICI) else str(cible))
    print(f"Manifeste mis a jour (version {m2['version_manifeste']}) : " + ", ".join(ecrits))
    print(f"Ancien manifeste sauvegarde dans {sauve.name}.")


if __name__ == "__main__":
    main()
