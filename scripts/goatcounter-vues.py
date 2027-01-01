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

Chaque requête est retentée en cas de panne passagère (connexion coupée, 404,
429, erreur 5xx). Si l'API reste indisponible, le script n'écrit rien et laisse
en place le data/vues.json du déploiement précédent, restauré par le cache du
workflow : le site garde ses derniers chiffres connus.

Le script n'échoue jamais. Sans jeton, sans code ou sans chiffres précédents,
le site se construit sans compteurs, comme en local (data/vues.json est ignoré
par git).

Format écrit : {"genere": "<date ISO>", "pages": {"/posts/slug/": 123, ...}}
"""

import http.client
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
TENTATIVES = 8  # par requête
ATTENTE_MAX = 10  # secondes entre deux tentatives
DUREE_MAX = 240  # secondes, toutes requêtes confondues

# 404 compris : GoatCounter en renvoie par moments sur des routes valides (un
# site sans visite répond, lui, par une liste vide).
CODES_PASSAGERS = {404, 408, 429, 500, 502, 503, 504}


class ErreurAPI(RuntimeError):
    """L'API a refusé la requête, ou est restée indisponible."""


def avertir(message):
    """Message visible dans les journaux du workflow, sans faire échouer le build."""
    print(f"goatcounter-vues : {message}", file=sys.stderr)
    if os.environ.get("GITHUB_ACTIONS"):
        # Annotation affichée sur la page du déploiement.
        print(f"::warning title=Compteurs de visites::{message}")


def normaliser(chemin):
    """Ramène un chemin enregistré par GoatCounter à la forme des RelPermalink Hugo."""
    chemin = chemin.split("?", 1)[0].split("#", 1)[0]
    if not chemin.endswith("/"):
        chemin += "/"
    return chemin


def resumer(erreur):
    """Code et corps d'une erreur HTTP : le corps dit pourquoi (jeton refusé...)."""
    try:
        corps = erreur.read().decode("utf-8", "replace")
    except (OSError, http.client.HTTPException):
        corps = ""
    corps = " ".join(re.sub(r"<[^>]+>", " ", corps).split())[-200:]
    return f"HTTP {erreur.code}, {corps}"


def appeler(base, jeton, route, params, limite):
    """GET sur l'API, retenté tant que la panne semble passagère.

    `limite` est l'instant (time.monotonic) après lequel on n'attend plus.
    """
    url = f"{base}/api/v0/{route}?{urllib.parse.urlencode(params)}"
    requete = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {jeton}",
        "Content-Type": "application/json",
    })
    for essai in range(1, TENTATIVES + 1):
        attente = min(2 ** (essai - 1), ATTENTE_MAX)
        try:
            with urllib.request.urlopen(requete, timeout=30) as reponse:
                donnees = json.load(reponse)
            time.sleep(PAUSE)
            return donnees
        except urllib.error.HTTPError as erreur:
            cause = resumer(erreur)
            if erreur.code not in CODES_PASSAGERS:
                raise ErreurAPI(f"{route} : {cause}") from None
            if erreur.code == 429:
                delai = erreur.headers.get("X-Rate-Limit-Reset", "")
                attente = max(attente, int(delai) + 0.5 if delai.isdigit() else 0)
        except (OSError, http.client.HTTPException, ValueError) as erreur:
            # Connexion coupée, délai dépassé ou réponse tronquée.
            cause = str(erreur) or type(erreur).__name__
        if essai == TENTATIVES or time.monotonic() + attente > limite:
            break
        print(f"goatcounter-vues : {route}, essai {essai} échoué ({cause}), "
              f"nouvel essai dans {attente} s", file=sys.stderr)
        time.sleep(attente)
    raise ErreurAPI(f"{route} : abandon après {essai} essais ({cause})")


def lister_chemins(base, jeton, limite):
    """Tous les chemins connus de GoatCounter, page par page (curseur `after`)."""
    chemins, apres, vus = [], None, set()
    while True:
        params = {"limit": 200}
        if apres is not None:
            params["after"] = apres
        lot = appeler(base, jeton, "paths", params, limite)
        nouveaux = [p for p in lot.get("paths", []) if p["id"] not in vus]
        if not nouveaux:
            break
        chemins += nouveaux
        vus.update(p["id"] for p in nouveaux)
        if not lot.get("more"):
            break
        apres = nouveaux[-1]["id"]
    return chemins


def pages_connues():
    """Nombre de pages du data/vues.json déjà présent (déploiement précédent)."""
    try:
        return len(json.loads(SORTIE.read_text(encoding="utf-8"))["pages"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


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

    limite = time.monotonic() + DUREE_MAX
    connues = pages_connues()
    try:
        pages = {}
        for chemin in lister_chemins(base, jeton, limite):
            if chemin.get("event"):
                continue
            nom = normaliser(chemin["path"])
            if not PAGES_SUIVIES.match(nom):
                continue
            total = appeler(base, jeton, "stats/total", {
                "start": debut, "end": fin, "include_paths": chemin["id"],
            }, limite)
            # Un même chemin peut apparaître deux fois (avec et sans « / » final).
            pages[nom] = pages.get(nom, 0) + int(total["total"])
        if connues and not pages:
            raise ErreurAPI("liste de pages vide alors que des visites étaient connues")
    except (ErreurAPI, KeyError, TypeError, ValueError) as erreur:
        suite = (f"derniers chiffres connus conservés ({connues} pages)" if connues
                 else "aucun chiffre précédent, site publié sans compteurs")
        avertir(f"API indisponible ou réponse inattendue ({erreur}) : {suite}")
        return

    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(json.dumps({
        "genere": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pages": dict(sorted(pages.items())),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"goatcounter-vues : {len(pages)} pages écrites dans {SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
