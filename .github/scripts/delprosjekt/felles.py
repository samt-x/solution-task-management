"""Felles kode for programmene som oppretter et nytt delprosjekt (solution-task-management#56).

Reglene programmene følger, står i Oppsett → Nytt delprosjekt (content/oppsett/_index.nb.md).
Bare standardbiblioteket. Alle kall mot GitHub går gjennom gh, så tokenen er den gh er innlogget med
(eller GH_TOKEN). Oppretting av repo og tildeling av rettigheter krever admin-tokenen.
"""
import json
import os
import subprocess
import sys
import tomllib

sys.stdout.reconfigure(encoding="utf-8")   # æøå og – i Windows-konsollen

ORG = "samt-x"
HERE = os.path.dirname(os.path.abspath(__file__))
TASK_REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))   # solution-task-management
WORKSPACE = os.path.dirname(TASK_REPO)                               # samt-x-repos
SPEC_DIR = os.path.join(TASK_REPO, "delprosjekter")

# Rettighetsprofiler per type delprosjekt. {team} byttes med teamnavnet (= reponavnet).
# Rettigheter som i REST-API-et: pull, triage, push, maintain, admin.
PROFILER = {
    "pilot": {
        "repo": "samt-bu-pilot-{nr}",
        "forelder": "samt-bu-alle",
        "topics": ["project-samt-bu", "scope-project", "content", "tasks", "pilot"],
        "repo_tilgang": [("{team}", "push"), ("samt-bu-core-team", "push"), ("content-bots", "push")],
        "brett_mal": 7,
        "brett_tittel": "SAMT-BU Pilot {nr} – {kortnavn}",
        "docs_sti": "pilotering/pilot-{nr}",
        "kategori": "Pilot",
        "forbilde": "samt-bu-pilot-7",   # repoet .github og maler kopieres fra
    },
}
ROLLE_NAVN = {"pull": "read", "triage": "triage", "push": "write", "maintain": "maintain", "admin": "admin"}


# ---------------------------------------------------------------- GitHub

def gh(*args, check=True, input_text=None):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", input=input_text)
    if check and r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:3])}: {r.stderr.strip()}")
    return r


def api(path, *args, check=True):
    """REST-kall. Returnerer (statuskode-ok, json eller None)."""
    r = gh("api", path, *args, check=False)
    if r.returncode != 0:
        if check:
            raise RuntimeError(f"gh api {path}: {r.stderr.strip()}")
        return False, r.stderr.strip()
    out = r.stdout.strip()
    return True, (json.loads(out) if out else None)


def graphql(query, **variables):
    args = ["api", "graphql", "-f", f"query={query}"]
    for k, v in variables.items():
        flag = "-F" if isinstance(v, (int, bool)) else "-f"
        args += [flag, f"{k}={str(v).lower() if isinstance(v, bool) else v}"]
    r = gh(*args, check=False)
    data = json.loads(r.stdout) if r.stdout.strip() else {}
    if r.returncode != 0 or data.get("errors"):
        msg = "; ".join(e.get("message", "") for e in data.get("errors", [])) or r.stderr.strip()
        raise RuntimeError(f"GraphQL: {msg}")
    return data["data"]


# ---------------------------------------------------------------- spesifikasjon

def les_spek(sti):
    if not os.path.isfile(sti):
        kandidat = os.path.join(SPEC_DIR, sti if sti.endswith(".toml") else sti + ".toml")
        if os.path.isfile(kandidat):
            sti = kandidat
        else:
            sys.exit(f"Fant ikke spesifikasjonen {sti}")
    with open(sti, "rb") as f:
        s = tomllib.load(f)
    for felt in ("nr", "type", "kortnavn", "tittel_nb", "tittel_en"):
        if felt not in s:
            sys.exit(f"{sti}: mangler feltet {felt}")
    if s["type"] not in PROFILER:
        sys.exit(f"{sti}: ukjent type {s['type']} (kjente: {', '.join(PROFILER)})")
    p = PROFILER[s["type"]]
    fyll = dict(nr=s["nr"], kortnavn=s["kortnavn"])
    s["repo"] = p["repo"].format(**fyll)
    s["team"] = s["repo"]
    s["brett_tittel"] = p["brett_tittel"].format(**fyll)
    s["docs_sti"] = p["docs_sti"].format(**fyll)
    s["profil"] = p
    s.setdefault("medlemmer", [])
    s.setdefault("tilgang", [])
    s["_sti"] = sti
    return s


def repo_tilgang(s):
    """Liste over (team, rettighet) for repoet: profilen pluss [[tilgang]] i spesifikasjonen."""
    liste = [(t.format(team=s["team"]), r) for t, r in s["profil"]["repo_tilgang"]]
    for t in s["tilgang"]:
        liste = [(a, b) for a, b in liste if a != t["team"]] + [(t["team"], t["rettighet"])]
    return liste


# ---------------------------------------------------------------- rapport

class Rapport:
    """Én linje per steg. FINNES = ingenting å gjøre, LAGES = gjøres med --apply, GUI = gjøres for hånd."""

    def __init__(self, apply):
        self.apply = apply
        self.antall = {}

    def linje(self, status, tekst):
        self.antall[status] = self.antall.get(status, 0) + 1
        print(f"  {status:<7} {tekst}")

    def steg(self, tittel):
        print(f"\n== {tittel}")

    def utfor(self, tekst, fn):
        """Viser LAGES, og kjører fn() bare med --apply. Feil stopper ikke resten."""
        if not self.apply:
            self.linje("LAGES", tekst)
            return None
        try:
            res = fn()
            self.linje("LAGET", tekst)
            return res
        except Exception as e:  # noqa: BLE001 – rapporteres og vises samlet
            self.linje("FEIL", f"{tekst}: {e}")
            return None

    def slutt(self):
        deler = ", ".join(f"{k} {v}" for k, v in sorted(self.antall.items()))
        print(f"\nSum: {deler}")
        if not self.apply and self.antall.get("LAGES"):
            print("Tørrkjøring: ingenting er endret. Kjør med --apply for å utføre.")
        return 1 if self.antall.get("FEIL") else 0
