#!/usr/bin/env python3
"""Garde anti-régression CU : 0 marque de matériel non confirmée dans les pages servies.
Usage :
  check_marcas_cu.py <repo>            scan des pages servies (exit 1 si une marque reste)
  check_marcas_cu.py <repo> --regen    copie le dépôt dans un dossier temporaire, lance 2 fois
                                       les générateurs qui écrivent des pages servies, puis scanne
  check_marcas_cu.py --witness         témoin positif : le motif doit détecter une marque connue
Options de --regen :
  --facts CHEMIN     20-BUSINESS-FACTS.json copié dans <tmp>/_governance/ (gen_concelhos_refonte en a besoin) ;
                     défaut : ~/work/Sites/_governance/20-BUSINESS-FACTS.json s'il existe
  --only services    ne rejoue que gen_services_refonte.py (CI : _governance n'est pas sur GitHub)
Pages servies = *.html hors dossiers exclus du déploiement (.vercelignore : public/ archive, _audit/...).
Copie CI dans .github/scripts (/.github est exclu du déploiement par .vercelignore). Source : ~/agents/norte-guards/check_marcas_cu.py."""
import os, re, shutil, subprocess, sys, tempfile

BRANDS = re.compile(r"Sanitana|Grohe|Hansgrohe|Vaillant|Junkers|Saunier|\bRoca\b|\bBosch\b|Geberit|Sanindusa|"
                    r"Vulcano|Ariston|Wirquin|Bristan|[Tt]odas as marcas", re.S)
# Toponyme réel, pas une marque.
ALLOW = re.compile(r"Quinta da Roca", re.I)
SKIP_DIRS = {".git", "node_modules", "public", "archive", "_audit", "dist", "scripts", "data"}
GENERATORS = [["python3", "-I", "scripts/gen_services_refonte.py"], ["python3", "-I", "scripts/gen_concelhos_refonte.py"]]
DEFAULT_FACTS = os.path.expanduser("~/work/Sites/_governance/20-BUSINESS-FACTS.json")


def opt(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def scan(repo):
    hits = {}
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith((".", "_archive"))]
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(root, f)
            t = ALLOW.sub("", open(p, encoding="utf-8", errors="ignore").read())
            n = len(BRANDS.findall(t))
            if n:
                hits[os.path.relpath(p, repo)] = n
    return hits


def main():
    if "--witness" in sys.argv:
        ok = bool(BRANDS.search("Reparação de esquentadores. Todas as marcas.")) and \
             bool(BRANDS.search("Junkers, Vaillant")) and not BRANDS.search(ALLOW.sub("", "Quinta da Roca"))
        print("TEMOIN détecté" if ok else "TEMOIN RATÉ"); sys.exit(0 if ok else 1)
    repo = os.path.abspath(sys.argv[1])
    if "--regen" in sys.argv:
        tmp = tempfile.mkdtemp(prefix="marcas-regen-")
        work = os.path.join(tmp, "repo")
        shutil.copytree(repo, work, ignore=shutil.ignore_patterns(".git", "node_modules"))
        facts = opt("--facts") or (DEFAULT_FACTS if os.path.exists(DEFAULT_FACTS) else None)
        if facts:
            os.makedirs(os.path.join(tmp, "_governance"))
            shutil.copy(facts, os.path.join(tmp, "_governance", "20-BUSINESS-FACTS.json"))
        gens = [g for g in GENERATORS if opt("--only") in (None, g[-1].split("gen_")[1].split("_")[0])]
        print("générateurs :", [g[-1] for g in gens], "| faits :", facts or "aucun")
        for _ in range(2):
            for g in gens:
                if os.path.exists(os.path.join(work, g[-1])):
                    subprocess.run(g, cwd=work, check=True, capture_output=True)
        repo = work
        print("régénération 2 passes :", tmp)
    hits = scan(repo)
    for f, n in sorted(hits.items()):
        print(f"  MARQUE {n} {f}")
    print(f"MARCAS_OK 0 marque dans les pages servies" if not hits else f"MARCAS_FAIL {sum(hits.values())} mentions, {len(hits)} fichiers")
    sys.exit(0 if not hits else 1)


if __name__ == "__main__":
    main()
