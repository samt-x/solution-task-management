"""Felles kode for programmene som oppretter et nytt delprosjekt (solution-task-management#56).

Reglene programmene følger, står i Oppsett → Nytt delprosjekt (content/oppsett/_index.nb.md).
Bare standardbiblioteket. Alle kall mot GitHub går gjennom gh, så tokenen er den gh er innlogget med
(eller GH_TOKEN). Steg som krever eier og ikke lykkes, blir en forespørsel i EIER_REPO (Rapport.eier, #57).
"""
import json
import os
import re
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

# Steg som krever eier av orgen og ikke lyktes, samles i ett issue her (alternativ B, solution-task-management#57).
EIER_REPO = "samt-bu-intern-admin"      # privat: bare kjerneteamet og eierne
EIER_MOTTAKERE = ["erikhag1git"]        # tildeles forespørselen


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


# ---------------------------------------------------------------- eier eller medlem

def meg():
    ok, u = api("user", check=False)
    return u["login"] if ok and isinstance(u, dict) else None


def er_eier(som_medlem=False):
    """Om den som kjører, er eier av orgen. Sier ikke om tokenen har eierrettighetene (hverdagstokenen har det ikke),
    så eier-stegene prøves uansett, og det som feiler, blir en forespørsel."""
    if som_medlem:
        return False
    ok, m = api(f"orgs/{ORG}/memberships/{meg()}", check=False)
    return bool(ok and isinstance(m, dict) and m.get("role") == "admin" and m.get("state") == "active")


# ---------------------------------------------------------------- rapport

class Rapport:
    """Én linje per steg. FINNES = ingenting å gjøre, LAGES = gjøres med --apply, GUI = gjøres for hånd,
    EIER = krever eier av orgen og blir en forespørsel i EIER_REPO."""

    def __init__(self, apply, eier=True):
        self.apply = apply
        self.eier_rolle = eier      # er den som kjører eier av orgen?
        self.antall = {}
        self.eier_steg = []         # (tekst, hvordan) som sendes til en eier
        self.avkrysset = set()      # tekster som alt er krysset av i forespørselen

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

    def eier(self, tekst, fn=None, hvordan=""):
        """Steg som kan kreve eier. Med --apply prøves fn(); feiler det (eller finnes ingen fn), blir steget en
        forespørsel til en eier. Er det alt krysset av i forespørselen, regnes det som gjort. Returnerer True når
        steget er gjort."""
        if tekst in self.avkrysset:
            self.linje("FINNES", f"{tekst} (krysset av i forespørselen)")
            return True
        if not self.apply:
            if fn and self.eier_rolle:
                self.linje("LAGES", f"{tekst} (eier)")
            else:
                self.linje("EIER", f"{tekst} – blir forespørsel til eier hvis det ikke går")
                self.eier_steg.append((tekst, hvordan))
            return False
        if fn:
            try:
                fn()
                self.linje("LAGET", tekst)
                return True
            except Exception as e:  # noqa: BLE001 – mangler rettighet: send videre
                self.linje("EIER", f"{tekst} – går til eier ({str(e)[:120]})")
        else:
            self.linje("EIER", f"{tekst} – går til eier")
        self.eier_steg.append((tekst, hvordan))
        return False

    def les_foresporsel(self, repo):
        """Henter forespørselen for repoet, så avkryssede steg regnes som gjort. Kalles før stegene."""
        self._issue = finn_foresporsel(repo)
        if self._issue:
            self.avkrysset = {m.strip() for m in re.findall(r"^- \[[xX]\] (.+?)(?:\s+–\s+.*)?$",
                                                             self._issue.get("body") or "", re.M)}

    def send_foresporsel(self, s, program):
        """Lager eller oppdaterer issuet med eier-stegene som gjenstår (alternativ B, #57)."""
        if not self.eier_steg:
            return
        repo = s["repo"]
        spek = os.path.basename(s["_sti"]).removesuffix(".toml")
        tittel = f"Eier-steg for {repo} (nytt delprosjekt)"
        gamle = {}
        if getattr(self, "_issue", None):
            for m in re.finditer(r"^- \[([ xX])\] (.+?)(?:\s+–\s+(.*))?$", self._issue.get("body") or "", re.M):
                gamle[m.group(2).strip()] = (m.group(1) != " ", m.group(3) or "")
        for tekst, hvordan in self.eier_steg:
            gamle.setdefault(tekst, (False, hvordan))
            if not gamle[tekst][0]:
                gamle[tekst] = (False, hvordan or gamle[tekst][1])
        liste = "\n".join(f"- [{'x' if ferdig else ' '}] {t}" + (f" – {h}" if h else "")
                          for t, (ferdig, h) in gamle.items())
        kropp = (f"### Hva\n\nOppsettet av `{repo}` (spesifikasjonen `delprosjekter/{spek}.toml` i solution-task-management) "
                 f"har steg som krever eier av orgen. `{program}` ble kjørt av `{meg()}`, som ikke fikk gjort dem.\n\n"
                 f"### Steg for en eier\n\nKryss av når et steg er gjort. Programmene leser avkrysningen neste gang de kjøres.\n\n"
                 f"{liste}\n\n"
                 f"### Slik\n\nDe fleste stegene gjøres i ett admin-vindu (`GH_TOKEN` = admin-tokenen), fra `samt-x-repos`:\n\n"
                 f"```\npy -I solution-task-management/.github/scripts/delprosjekt/opprett.py {spek} --apply --bare repo,secret\n"
                 f"py -I solution-task-management/.github/scripts/delprosjekt/rettigheter.py {spek} --apply\n```\n\n"
                 f"Lukk issuet når alt er krysset av. Bakgrunn: samt-x/solution-task-management#57 (alternativ B).\n")
        if not self.apply:
            self.linje("LAGES", f"forespørsel til eier: {ORG}/{EIER_REPO} «{tittel}»")
            return
        try:
            if getattr(self, "_issue", None) and self._issue.get("state") == "open":
                api(f"repos/{ORG}/{EIER_REPO}/issues/{self._issue['number']}", "-X", "PATCH", "-f", f"body={kropp}")
                print(f"\nForespørsel til eier oppdatert: https://github.com/{ORG}/{EIER_REPO}/issues/{self._issue['number']}")
            else:
                args = ["-X", "POST", "-f", f"title={tittel}", "-f", f"body={kropp}"]
                for m in EIER_MOTTAKERE:
                    args += ["-f", f"assignees[]={m}"]
                ok, r = api(f"repos/{ORG}/{EIER_REPO}/issues", *args, "-f", "type=Task", check=False)
                if not ok:
                    _, r = api(f"repos/{ORG}/{EIER_REPO}/issues", *args)
                print(f"\nForespørsel til eier opprettet: {r['html_url']}")
        except Exception as e:  # noqa: BLE001 – f.eks. ingen tilgang til det private repoet
            self.linje("FEIL", f"fikk ikke skrevet forespørselen i {EIER_REPO} ({e}). Send teksten under til en eier:")
            print("\n" + kropp)

    def slutt(self):
        deler = ", ".join(f"{k} {v}" for k, v in sorted(self.antall.items()))
        print(f"\nSum: {deler}")
        if not self.apply and (self.antall.get("LAGES") or self.antall.get("EIER")):
            print("Tørrkjøring: ingenting er endret. Kjør med --apply for å utføre.")
        return 1 if self.antall.get("FEIL") else 0


def finn_foresporsel(repo):
    """Siste forespørsel om eier-steg for repoet (åpen eller lukket), eller None."""
    tittel = f"Eier-steg for {repo} (nytt delprosjekt)"
    ok, saker = api(f"repos/{ORG}/{EIER_REPO}/issues?state=all&per_page=100", check=False)
    treff = [i for i in (saker if ok and isinstance(saker, list) else []) if i.get("title") == tittel]
    return max(treff, key=lambda i: i["number"]) if treff else None
