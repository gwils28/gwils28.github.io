#!/usr/bin/env python3
"""Récupère le nombre de visites par page sur GoatCounter et l'écrit dans data/vues.json.

    GOATCOUNTER_TOKEN=... python3 scripts/goatcounter-vues.py

Lancé par le workflow de déploiement juste avant `hugo` : les compteurs des
cartes (partials/meta/vues.html) sont donc figés au moment du build, et le
navigateur du visiteur n'interroge jamais GoatCounter pour les afficher.

- le code du site GoatCounter et la date de départ du comptage viennent de
  config/_default/params.toml ([goatcounter] code, debut) ;
- le jeton d'API vient de la variable d'environnement GOATCOUNTER_TOKEN
  (secret GitHub du même nom) ;
- seules les pages des sections posts/ et projects/ sont interrogées, en
  français comme en anglais (préfixe /en/) ; l'addition FR + EN se fait dans
  le gabarit, qui connaît les traductions de chaque page.

Le script n'échoue jamais : sans jeton, sans code ou si l'API répond mal, il
le signale et n'écrit rien. Le site se construit alors sans compteurs, comme
en local (data/vues.json est ignoré par git).

Format écrit : {"genere": "<date ISO>", "pages": {"/posts/slug/": 123, ...}}
"""

import json
import os
import re
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PARAMS = RACINE / "config" / "_default" / "params.toml"
SORTIE = RACINE / "data" / "vues.json"

# Pages dont on veut le compteur : /posts/x/, /projects/x/ et leurs versions /en/.
PAGES_SUIVIES = re.compile(r"^(/en)?/(posts|projects)/[^/]+/$")

PAUSE = 0.3  # l'API accepte 4 requêtes par seconde


class ErreurAPI(RuntimeError):
    """Réponse HTTP en erreur, avec son code pour pouvoir distinguer un 404."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def avertir(message):
    """Message visible dans les journaux du workflow, sans faire échouer le build."""
    print(f"goatcounter-vues : {message}", file=sys.stderr)


def normaliser(chemin):
    """Ramène un chemin enregistré par GoatCounter à la forme des RelPermalink Hugo."""
    chemin = chemin.split("?", 1)[0].split("#", 1)[0]
    if not chemin.endswith("/"):
        chemin += "/"
    return chemin


def appeler(base, jeton, route, params):
    """GET sur l'API, avec une nouvelle tentative si la limite de débit est atteinte."""
    url = f"{base}/api/v0/{route}?{urllib.parse.urlencode(params)}"
    requete = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {jeton}",
        "Content-Type": "application/json",
    })
    for _ in range(3):
        try:
            with urllib.request.urlopen(requete, timeout=30) as reponse:
                time.sleep(PAUSE)
                return json.load(reponse)
        except urllib.error.HTTPError as erreur:
            if erreur.code != 429:
                # Le corps dit pourquoi (jeton refusé, paramètre invalide...).
                corps = erreur.read().decode("utf-8", "replace")
                corps = re.sub(r"<[^>]+>", " ", corps)
                corps = " ".join(corps.split())[-200:]
                raise ErreurAPI(erreur.code, f"{route} : HTTP {erreur.code}, {corps}") from None
            attente = int(erreur.headers.get("X-Rate-Limit-Reset", "1") or 1)
            time.sleep(attente + 0.5)
    raise RuntimeError(f"limite de débit toujours atteinte sur {route}")


def lister_chemins(base, jeton):
    """Tous les chemins connus de GoatCounter, page par page (curseur `after`)."""
    chemins, apres, vus = [], None, set()
    while True:
        params = {"limit": 200}
        if apres is not None:
            params["after"] = apres
        try:
            lot = appeler(base, jeton, "paths", params)
        except ErreurAPI as erreur:
            # Site sans aucune visite encore enregistrée : l'API répond 404.
            if erreur.code == 404 and not chemins:
                avertir(f"aucun chemin enregistré pour l'instant ({erreur})")
                return []
            raise
        nouveaux = [p for p in lot.get("paths", []) if p["id"] not in vus]
        if not nouveaux:
            break
        chemins += nouveaux
        vus.update(p["id"] for p in nouveaux)
        if not lot.get("more"):
            break
        apres = nouveaux[-1]["id"]
    return chemins


def main():
    jeton = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
    reglages = tomllib.loads(PARAMS.read_text(encoding="utf-8")).get("goatcounter", {})
    code = str(reglages.get("code", "")).strip()
    if not code or not jeton:
        avertir("code du site ou jeton absent, compteurs non mis à jour")
        return

    base = f"https://{code}.goatcounter.com"
    # L'API demande des bornes arrondies à l'heure.
    debut = str(reglages.get("debut", "2026-01-01"))
    debut = f"{debut}T00:00:00Z"
    fin = (datetime.now(timezone.utc) + timedelta(hours=1)).strftime("%Y-%m-%dT%H:00:00Z")

    try:
        pages = {}
        for chemin in lister_chemins(base, jeton):
            if chemin.get("event"):
                continue
            nom = normaliser(chemin["path"])
            if not PAGES_SUIVIES.match(nom):
                continue
            total = appeler(base, jeton, "stats/total", {
                "start": debut, "end": fin, "include_paths": chemin["id"],
            })
            # Un même chemin peut apparaître deux fois (avec et sans « / » final).
            pages[nom] = pages.get(nom, 0) + int(total.get("total", 0))
    except (urllib.error.URLError, RuntimeError, KeyError, ValueError) as erreur:
        avertir(f"API indisponible ou réponse inattendue ({erreur}), compteurs non mis à jour")
        return

    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(json.dumps({
        "genere": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pages": dict(sorted(pages.items())),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"goatcounter-vues : {len(pages)} pages écrites dans {SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
