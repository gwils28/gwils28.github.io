#!/usr/bin/env python3
"""Recompte les chiffres de la page By the book (data/livres_chiffres.json).

Pour chaque « depot » de data/livres.yaml, clone le dépôt GitHub (public) et
compte ses chapitres, notebooks, exercices et fonctions de test.

    python3 scripts/livres-chiffres.py                 # clone dans un dossier temporaire
    python3 scripts/livres-chiffres.py --depots DIR    # réutilise des clones locaux
"""
import argparse
import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def compter(depot: Path) -> dict:
    # Dépôt bilingue : notebooks dans fr/ et en/, dont une seule langue est comptée.
    bilingue = not (depot / "notebooks").is_dir()
    racine = depot / ("fr" if bilingue else "notebooks")
    motif_chapitre = r"\d\d_" if bilingue else "ch"
    # Exercices originaux d'un dépôt bilingue : « Exercice B1 » ou « B1. ». Les questions
    # du livre (partie A) ne sont pas comptées.
    motif_exercice = (r"^#{2,4} +(?:Exercice +)?(B\d+)\b" if bilingue
                      else r"^#{2,4} +Exercice +(\S*\d\S*)")
    notebooks = list(racine.rglob("*.ipynb"))
    # Un exercice = un titre « Exercice N » distinct dans un chapitre.
    exercices = set()
    for nb in notebooks:
        if "exercices" not in nb.name and "exercises" not in nb.name:
            continue
        for cellule in json.loads(nb.read_text(encoding="utf-8"))["cells"]:
            if cellule["cell_type"] == "markdown":
                for num in re.findall(motif_exercice, "".join(cellule["source"]), re.M):
                    exercices.add((nb.parent.name, num.strip(":")))
    return {
        # Les annexes ne sont pas comptées comme des chapitres.
        "chapitres": sum(d.is_dir() and bool(re.match(motif_chapitre, d.name)) for d in racine.iterdir()),
        "notebooks": len(notebooks),
        "exercices": len(exercices),
        "tests": sum(len(re.findall(r"^\s*(?:async )?def test_", p.read_text(encoding="utf-8"), re.M))
                     for p in (depot / "tests").rglob("*.py")),
    }


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--depots", type=Path, help="dossier contenant déjà les clones")
    options = args.parse_args()
    source = (RACINE / "data/livres.yaml").read_text(encoding="utf-8")
    urls = re.findall(r'^  depot: "(https://github\.com/[\w.-]+/[\w.-]+)"', source, re.M)

    with tempfile.TemporaryDirectory() as tmp:
        base = options.depots or Path(tmp)

        def traiter(url: str) -> tuple[str, dict]:
            dossier = base / url.rsplit("/", 1)[1]
            if not dossier.exists():
                subprocess.run(["git", "clone", "-q", "--depth", "1", url, str(dossier)], check=True)
            return dossier.name, compter(dossier)

        with ThreadPoolExecutor() as pool:
            chiffres = dict(pool.map(traiter, urls))

    sortie = RACINE / "data/livres_chiffres.json"
    sortie.write_text(json.dumps(chiffres, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(sortie.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
