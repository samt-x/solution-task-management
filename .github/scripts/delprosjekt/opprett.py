#!/usr/bin/env python3
"""Oppretter et nytt delprosjekt etter spesifikasjonen: repo, brett, porteføljekort, repoinnhold og registreringer.

  py -I opprett.py pilot-10             # tørrkjøring: vis hva som finnes og hva som ville blitt laget
  py -I opprett.py pilot-10 --apply     # utfør
  py -I opprett.py pilot-10 --apply --bare repo,brett   # bare noen av stegene

Steg: repo, secret, brett, kort, innhold, registrering, gui. Hvert steg sjekker først og hopper over det som finnes,
så programmet kan kjøres på nytt etter en feil. Team og rettigheter: rettigheter.py.
Registreringene i andre repoer skrives til de lokale klonene, men committes ikke: se over med git diff, og følg
utskriften. Et medlem kan kjøre alt; secret-steget krever eier og blir ellers en forespørsel i samt-bu-intern-admin.
Innholdet pushes først når secreten er på plass. --som-medlem: test som vanlig medlem. Regler: Oppsett → Nytt delprosjekt.
Laget 2026-11-29 (s132, solution-task-management#56), eier-forespørsel 2026-12-02 (#57).
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # py -I tar ikke med skriptmappa selv
from felles import ORG, WORKSPACE, Rapport, api, er_eier, gh, graphql, les_spek

STEG = ["repo", "secret", "brett", "kort", "innhold", "registrering", "gui"]
PORTEFOLJE_REPO = "samt-bu-portfolio"
PORTEFOLJE_BRETT = 13
SECRET = "DOCS_REBUILD_TOKEN"   # org-secret: modulrepoet ber samt-bu-docs bygge på nytt etter push


# ---------------------------------------------------------------- 1 repo og topics

def steg_repo(rap, s):
    rap.steg(f"Repo {ORG}/{s['repo']}")
    ok, r = api(f"repos/{ORG}/{s['repo']}", check=False)
    if ok:
        rap.linje("FINNES", f"repoet ({r['visibility']})")
    else:
        beskr = f"Pilot {s['nr']} i SAMT-BU – {s['tittel_nb']}"
        # Medlemmer kan opprette repoer, men en finkornet token uten Administration på orgen får 403 (s118).
        # Da går steget til eier (eller den som har en token som kan), og resten venter til neste kjøring.
        laget = rap.eier(f"opprett offentlig repo {s['repo']} med README",
                         lambda: api(f"orgs/{ORG}/repos", "-X", "POST", "-f", f"name={s['repo']}",
                                     "-f", "visibility=public", "-f", f"description={beskr}", "-F", "auto_init=true"),
                         f"https://github.com/organizations/{ORG}/repositories/new → navn {s['repo']}, Public, "
                         f"Add a README, beskrivelse «{beskr}». Kjør så opprett.py --apply på nytt")
        if not laget:
            return False
    onsket = s["profil"]["topics"]
    ok, t = api(f"repos/{ORG}/{s['repo']}/topics", check=False)
    har = t.get("names", []) if ok and isinstance(t, dict) else []
    mangler = [x for x in onsket if x not in har]
    if ok and not mangler:
        rap.linje("FINNES", "topics " + ", ".join(onsket))
    else:
        args = ["-X", "PUT"] + [a for x in sorted(set(har) | set(onsket)) for a in ("-f", f"names[]={x}")]
        # Topics krever Administration på repoet, som hverdagstokenen ikke har (403, Pilot 8): ellers til eier
        rap.eier(f"topics på {s['repo']}: " + ", ".join(onsket),
                 lambda: api(f"repos/{ORG}/{s['repo']}/topics", *args),
                 f"https://github.com/{ORG}/{s['repo']} → tannhjulet ved About → Topics")
    return True


# ---------------------------------------------------------------- 1b org-secreten (krever eier)

def steg_secret(rap, s):
    """Repoet må ha tilgang til org-secreten før første push, ellers feiler trigger-docs-rebuild (erfaring fra Pilot 10).
    Returnerer True når tilgangen er bekreftet."""
    repo = s["repo"]
    rap.steg(f"Org-secreten {SECRET} (docs bygges på nytt når repoet endres)")
    ok, r = api(f"repos/{ORG}/{repo}/actions/organization-secrets", check=False)
    if ok and isinstance(r, dict):
        if SECRET in {x["name"] for x in r.get("secrets", [])}:
            rap.linje("FINNES", f"{repo} har tilgang")
            return True
    else:
        # Hverdagstokenen kan ikke lese secretene. Har workflowen gått grønt, er tilgangen der.
        ok2, runs = api(f"repos/{ORG}/{repo}/actions/workflows/trigger-docs-rebuild.yml/runs?per_page=1", check=False)
        siste = (runs.get("workflow_runs") or [None])[0] if ok2 and isinstance(runs, dict) else None
        if siste and siste.get("conclusion") == "success":
            rap.linje("FINNES", f"{repo} har tilgang (siste trigger-docs-rebuild gikk grønt)")
            return True

    def gi():
        ok, rr = api(f"repos/{ORG}/{repo}", check=False)
        if not ok:
            raise RuntimeError("repoet finnes ikke ennå")
        api(f"orgs/{ORG}/actions/secrets/{SECRET}/repositories/{rr['id']}", "-X", "PUT")
    return rap.eier(f"gi {repo} tilgang til org-secreten {SECRET}", gi,
                    f"https://github.com/organizations/{ORG}/settings/secrets/actions/{SECRET} → Repository access → "
                    f"huk av {repo}. Så kan innholdet pushes: opprett.py --apply --bare innhold")


# ---------------------------------------------------------------- 2 brett

def finn_brett(tittel):
    d = graphql("query($org:String!,$q:String!){organization(login:$org){id projectsV2(first:20,query:$q)"
                "{nodes{id number title public shortDescription repositories(first:10){nodes{name}}}}}}",
                org=ORG, q=tittel)
    org = d["organization"]
    treff = [p for p in org["projectsV2"]["nodes"] if p["title"] == tittel]
    return org["id"], (treff[0] if treff else None)


def steg_brett(rap, s):
    rap.steg(f"Brett «{s['brett_tittel']}»")
    org_id, p = finn_brett(s["brett_tittel"])
    if p:
        rap.linje("FINNES", f"Project {p['number']}")
    else:
        mal = s["profil"]["brett_mal"]

        def kopier():
            d = graphql("query($org:String!,$n:Int!){organization(login:$org){projectV2(number:$n){id}}}",
                        org=ORG, n=mal)
            graphql("mutation($o:ID!,$p:ID!,$t:String!){copyProjectV2(input:{ownerId:$o,projectId:$p,title:$t,"
                    "includeDraftIssues:false}){projectV2{number}}}",
                    o=org_id, p=d["organization"]["projectV2"]["id"], t=s["brett_tittel"])
        rap.utfor(f"kopier malen Project {mal}", kopier)
        if rap.apply:
            _, p = finn_brett(s["brett_tittel"])
        if not p:
            rap.linje("LAGES", "kobling til repoet, offentlig og beskrivelse (når brettet finnes)")
            return None
    if s["repo"] in {r["name"] for r in p["repositories"]["nodes"]}:
        rap.linje("FINNES", f"koblet til {s['repo']}")
    else:
        def koble():
            d = graphql("query($o:String!,$n:String!){repository(owner:$o,name:$n){id}}", o=ORG, n=s["repo"])
            graphql("mutation($p:ID!,$r:ID!){linkProjectV2ToRepository(input:{projectId:$p,repositoryId:$r})"
                    "{clientMutationId}}", p=p["id"], r=d["repository"]["id"])
        rap.utfor(f"koble til {s['repo']}", koble)
    beskr = f"Pilot {s['nr']}: {s['tittel_en']}. Tasks are issues in {ORG}/{s['repo']}."
    if p["public"] and p.get("shortDescription"):
        rap.linje("FINNES", "offentlig, med beskrivelse")
    else:
        rap.utfor("gjør offentlig og sett beskrivelse",
                  lambda: graphql("mutation($p:ID!,$d:String!){updateProjectV2(input:{projectId:$p,public:true,"
                                  "shortDescription:$d}){clientMutationId}}", p=p["id"], d=beskr))
    return p["number"]


# ---------------------------------------------------------------- 3 porteføljekort

def steg_kort(rap, s, brett_nr):
    tittel = f"Pilot {s['nr']} – {s['tittel_nb']}"
    rap.steg(f"Porteføljekort i {PORTEFOLJE_REPO} (Project {PORTEFOLJE_BRETT})")
    ok, saker = api(f"repos/{ORG}/{PORTEFOLJE_REPO}/issues?state=all&per_page=100", check=False)
    kort = next((i for i in (saker if ok else []) if i["title"].startswith(f"Pilot {s['nr']} ")), None)
    if kort:
        rap.linje("FINNES", f"{PORTEFOLJE_REPO}#{kort['number']} «{kort['title']}»")
    else:
        brett = f"[Project {brett_nr}](https://github.com/orgs/{ORG}/projects/{brett_nr})" if brett_nr else "kommer"
        tekst = (f"## Hypotese\n\n_Hva tror vi dette gir, og for hvem? Fylles ut av eier._\n\n"
                 f"## MVP\n\n_Det minste som kan vise om hypotesen holder. Fylles ut av eier._\n\n"
                 f"## Lenker\n\n- Repo: [{ORG}/{s['repo']}](https://github.com/{ORG}/{s['repo']})\n"
                 f"- Prosjektbrett: {brett}\n"
                 f"- Sider: https://docs.samt-bu.no/{s['docs_sti']}/\n")
        kort = rap.utfor(f"opprett kortet «{tittel}»",
                         lambda: api(f"repos/{ORG}/{PORTEFOLJE_REPO}/issues", "-X", "POST",
                                     "-f", f"title={tittel}", "-f", f"body={tekst}")[1])
        if not kort:
            rap.linje("LAGES", f"kortet på Project {PORTEFOLJE_BRETT} med Category, Status og Owner")
            return
    d = graphql("query($o:String!,$r:String!,$n:Int!,$p:Int!){organization(login:$o){projectV2(number:$p){id "
                "fields(first:50){nodes{... on ProjectV2SingleSelectField{id name options{id name}}}}}}"
                "repository(owner:$o,name:$r){issue(number:$n){id projectItems(first:10){nodes{id project{number} "
                "fieldValues(first:30){nodes{... on ProjectV2ItemFieldSingleSelectValue{name "
                "field{... on ProjectV2SingleSelectField{name}}}}}}}}}}",
                o=ORG, r=PORTEFOLJE_REPO, n=kort["number"], p=PORTEFOLJE_BRETT)
    proj, issue = d["organization"]["projectV2"], d["repository"]["issue"]
    node = next((i for i in issue["projectItems"]["nodes"] if i["project"]["number"] == PORTEFOLJE_BRETT), None)
    item = node["id"] if node else None
    naa = {v["field"]["name"]: v["name"] for v in (node["fieldValues"]["nodes"] if node else []) if v and v.get("field")}
    if item:
        rap.linje("FINNES", f"på Project {PORTEFOLJE_BRETT}")
    else:
        res = rap.utfor(f"legg kortet på Project {PORTEFOLJE_BRETT}",
                        lambda: graphql("mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,"
                                        "contentId:$c}){item{id}}}", p=proj["id"], c=issue["id"]))
        item = res["addProjectV2ItemById"]["item"]["id"] if res else None
    felt = {f["name"]: f for f in proj["fields"]["nodes"] if f}
    for navn, verdi in (("Category", s["profil"]["kategori"]), ("Status", s.get("fase")), ("Owner", s.get("eier"))):
        if not verdi:
            continue
        if naa.get(navn) == verdi:
            rap.linje("FINNES", f"{navn} = {verdi}")
            continue
        valg = next((o for o in felt.get(navn, {}).get("options", []) if o["name"] == verdi), None)
        if not valg:
            rap.linje("GUI", f"{navn} = {verdi}: valget finnes ikke på Project {PORTEFOLJE_BRETT} – legg det inn i GUI "
                             "(nye valg via API gir alle valgene nye id-er)")
            continue
        if not item:
            rap.linje("LAGES", f"{navn} = {verdi}")
            continue
        rap.utfor(f"{navn} = {verdi}",
                  lambda f=felt[navn]["id"], o=valg["id"]: graphql(
                      "mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){updateProjectV2ItemFieldValue(input:{projectId:$p,"
                      "itemId:$i,fieldId:$f,value:{singleSelectOptionId:$o}}){clientMutationId}}",
                      p=proj["id"], i=item, f=f, o=o))


# ---------------------------------------------------------------- 4 repoinnhold

def filer(s, brett_nr):
    nr, repo, forbilde = s["nr"], s["repo"], s["profil"]["forbilde"]
    kilde = os.path.join(WORKSPACE, forbilde)
    go_linje = next((l for l in open(os.path.join(kilde, "go.mod"), encoding="utf-8") if l.startswith("go ")), "go 1.25\n")
    P = brett_nr or "<P>"
    brett = f"[{s['brett_tittel']}](https://github.com/orgs/{ORG}/projects/{P})"
    visninger_nb = [("Board", "Alle oppgaver etter status"), ("By responsible", "Oppgavene gruppert etter hvem som har ansvaret"),
                    ("Open tasks", "Åpne oppgaver i en tabell"), ("My tasks", "Dine oppgaver (krever innlogging)"),
                    ("Timeline", "GitHubs egen tidslinje, uten avhengigheter")]
    visninger_en = [("Board", "All tasks by status"), ("By responsible", "The tasks grouped by who is responsible"),
                    ("Open tasks", "Open tasks in a table"), ("My tasks", "Your tasks (requires login)"),
                    ("Timeline", "GitHub's own timeline, without dependencies")]

    def tabell(rader, hode):
        return hode + "\n" + "\n".join(f"| [{n}](https://github.com/orgs/{ORG}/projects/{P}/views/{i}) | {t} |"
                                       for i, (n, t) in enumerate(rader, 1))
    tl = "/prosjektleveranser/loesninger/samhandlingsplattform/oppgavestyring/tidslinje"
    f = {
        "go.mod": f"module github.com/SAMT-X/{repo}\n\n{go_linje}",
        "README.md": (f"# Pilot {nr} – {s['tittel_nb']}\n\n{s['ingress_nb']}\n\n"
                      f"- **Oppgaver:** [issues i dette repoet](https://github.com/{ORG}/{repo}/issues)\n"
                      f"- **Brett:** {brett}\n"
                      f"- **Sider:** [Pilotering → Pilot {nr}](https://docs.samt-bu.no/{s['docs_sti']}/) på docs.samt-bu.no. "
                      f"Repoet er en Hugo-modul, og `content/` monteres på `{s['docs_sti']}`.\n\n"
                      f"Opprettet med `opprett.py` i solution-task-management (Oppsett → Nytt delprosjekt).\n"),
        "content/_index.nb.md": (f"---\ntitle: \"Pilot {nr} - {s['tittel_nb']}\"\nweight: {nr * 10}\nstatus: Ny\n---\n"
                                 f"{s['ingress_nb']}\n"),
        "content/_index.en.md": (f"---\ntitle: \"Pilot {nr} - {s['tittel_en']}\"\nlinkTitle: \"Pilot {nr} - {s['tittel_en']}\"\n"
                                 f"weight: {nr * 10}\nstatus: \"New\"\n---\n{s['ingress_en']}\n"),
        f"content/om-pilot-{nr}/_index.nb.md": (f"---\ntitle: Om pilot {nr}\nweight: 10\n---\n"
                                                f"*Siden fylles ut fra planen for piloten.*\n"),
        f"content/om-pilot-{nr}/_index.en.md": (f"---\ntitle: About pilot {nr}\nweight: 10\n---\n"
                                                f"*This page will be filled in from the plan for the pilot.*\n"),
        "content/oppgaver-og-framdrift/_index.nb.md": (
            f"---\ntitle: \"Oppgaver og framdrift\"\nlinkTitle: \"Oppgaver og framdrift\"\nweight: 15\n---\n\n"
            f"Oppgavene i pilot {nr} ligger som issues i [{repo}](https://github.com/{ORG}/{repo}/issues) og på brettet "
            f"{brett} (Project {P}). Denne siden viser hvor arbeidet står.\n\n"
            + tabell(visninger_nb, "| Visning | Viser |\n|---|---|") + "\n\n## Tidslinje\n\n"
            "Alle oppgavene på brettet, med pilene for hvilke oppgaver som venter på hverandre. Det som har skjedd, er mørkt. "
            "Datoer som mangler, er beregnet og stiplet. Figuren lages fra brettet hver time. Slik leser du den, og slik får en "
            f"oppgave med: se [Tidslinje]({tl}/) i oppgavestyringen.\n\n"
            f"{{{{< inline-svg \"project-{P}-nb.svg\" \"{tl}\" >}}}}\n"),
        "content/oppgaver-og-framdrift/_index.en.md": (
            f"---\ntitle: \"Tasks and progress\"\nlinkTitle: \"Tasks and progress\"\nweight: 15\n---\n\n"
            f"The tasks of pilot {nr} are issues in [{repo}](https://github.com/{ORG}/{repo}/issues) and on the board "
            f"{brett} (Project {P}). This page shows where the work stands.\n\n"
            + tabell(visninger_en, "| View | Shows |\n|---|---|") + "\n\n## Timeline\n\n"
            "All tasks on the board, with arrows showing which tasks wait for each other. What has happened is dark. Missing "
            "dates are calculated and dashed. The chart is generated from the board every hour. How to read it, and how a task "
            f"gets into it: see [Timeline](/en{tl}/) in task management.\n\n"
            f"{{{{< inline-svg \"project-{P}-en.svg\" \"{tl}\" >}}}}\n"),
    }
    for navn in ("scripts/ensure-uuids.py", "scripts/inject-lastmod.py", "workflows/trigger-docs-rebuild.yml"):
        tekst = open(os.path.join(kilde, ".github", navn), encoding="utf-8").read()
        f[f".github/{navn}"] = tekst.replace(f"'{forbilde}'", f"'{repo}'")
    return f


def git(klone, *args):
    r = subprocess.run(["git", "-C", klone, *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])}: {r.stderr.strip()}")
    return r.stdout


def steg_innhold(rap, s, brett_nr, secret_ok):
    klone = os.path.join(WORKSPACE, s["repo"])
    rap.steg(f"Repoinnhold i {klone}")
    if not brett_nr:
        rap.linje("OBS", "brettnummeret er ikke kjent ennå – sidene får <P> i tørrkjøringen")
    if not os.path.isdir(os.path.join(klone, ".git")):
        ok, _ = api(f"repos/{ORG}/{s['repo']}", check=False)
        if not ok and not rap.apply:
            rap.linje("LAGES", "klon repoet (når det finnes)")
        else:
            rap.utfor("klon repoet", lambda: gh("repo", "clone", f"{ORG}/{s['repo']}", klone))
    nye = []
    for sti, tekst in filer(s, brett_nr).items():
        full = os.path.join(klone, sti)
        if os.path.isfile(full) and sti != "README.md":
            rap.linje("FINNES", sti)
            continue
        if sti == "README.md" and os.path.isfile(full) and open(full, encoding="utf-8").read().count("\n") > 3:
            rap.linje("FINNES", "README.md (utfylt)")
            continue
        if not brett_nr and "<P>" in tekst and rap.apply:
            rap.linje("FEIL", f"{sti}: brettnummeret mangler – kjør steget brett først")
            continue

        def skriv(full=full, tekst=tekst):
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(tekst)
        if rap.utfor(f"skriv {sti}", skriv) is not None or rap.apply:
            nye.append(sti)
    if nye and rap.apply:
        def commit():
            git(klone, "add", "--", *nye)
            git(klone, "commit", "-q", "-m", f"Pilot {s['nr']}: startsider, Hugo-modul og workflow (opprett.py)\n\n"
                "Oppsett → Nytt delprosjekt, solution-task-management#56.")
        rap.utfor(f"commit {len(nye)} filer", commit)
    elif nye:
        rap.linje("LAGES", f"commit {len(nye)} filer")
    # Push først når repoet har tilgang til secreten, ellers feiler første bygg av docs.
    if not os.path.isdir(os.path.join(klone, ".git")):
        return
    r = subprocess.run(["git", "-C", klone, "rev-list", "--count", "@{u}..HEAD"], capture_output=True, text=True)
    foran = int(r.stdout.strip() or 0) if r.returncode == 0 else 0
    if not rap.apply:
        foran += 1 if nye else 0
    if not foran:
        return
    if secret_ok:
        rap.utfor(f"push {foran} commit(er)", lambda: git(klone, "push", "-q"))
    else:
        rap.linje("OBS", f"{foran} commit(er) pushes ikke før {s['repo']} har tilgang til {SECRET} "
                         "(se steget over). Kjør så: opprett.py --apply --bare innhold")


# ---------------------------------------------------------------- 5 registreringer i andre repoer

def sett_inn_etter(sti, finnes, anker_re, ny_tekst, rap, beskrivelse, erstatt=None):
    """Setter inn ny_tekst etter linja som treffer anker_re (siste treff), eller bruker erstatt(tekst)."""
    full = os.path.join(WORKSPACE, sti)
    if not os.path.isfile(full):
        rap.linje("OBS", f"{sti}: fant ikke fila")
        return False
    tekst = open(full, encoding="utf-8").read()
    if finnes in tekst:
        rap.linje("FINNES", f"{sti}: {beskrivelse}")
        return False
    if erstatt:
        ny = erstatt(tekst)
    else:
        linjer = tekst.split("\n")
        treff = [i for i, l in enumerate(linjer) if re.search(anker_re, l)]
        if not treff:
            rap.linje("FEIL", f"{sti}: fant ikke ankeret {anker_re}")
            return False
        linjer.insert(treff[-1] + 1, ny_tekst)
        ny = "\n".join(linjer)
    if ny == tekst:
        rap.linje("FEIL", f"{sti}: ingen endring – ankeret passet ikke")
        return False

    def skriv():
        with open(full, "w", encoding="utf-8", newline="") as fh:
            fh.write(ny)
    rap.utfor(f"{sti}: {beskrivelse}", skriv)
    return True


def forrige_pilot(sti, nr):
    """Høyeste pilotnummer under nr som står i fila – den nye settes inn etter den."""
    tekst = open(os.path.join(WORKSPACE, sti), encoding="utf-8").read()
    tall = sorted({int(n) for n in re.findall(r"samt-bu-pilot-(\d+)", tekst)})
    under = [n for n in tall if n < nr]
    return (under or tall or [0])[-1]


def steg_registrering(rap, s, brett_nr):
    nr, repo = s["nr"], s["repo"]
    rap.steg("Registreringer i andre repoer (skrives lokalt, committes ikke)")
    endret = set()

    sti = "samt-bu-docs/hugo.toml"
    a = forrige_pilot(sti, nr)
    blokk = (f"\n  [[module.imports]]\n    path = \"github.com/SAMT-X/{repo}\"\n    [[module.imports.mounts]]\n"
             f"      source = \"content\"\n      target = \"content/{s['docs_sti']}\"")
    if sett_inn_etter(sti, f"SAMT-X/{repo}\"", rf'target = "content/pilotering/pilot-{a}"', blokk, rap, "modulen"):
        endret.add("samt-bu-docs")

    sti = "samt-bu-docs/.github/workflows/hugo.yml"
    a = forrige_pilot(sti, nr)
    full = open(os.path.join(WORKSPACE, sti), encoding="utf-8").read()
    m = re.search(rf"^(\s*)hent github\.com/SAMT-X/samt-bu-pilot-{a}@latest", full, re.M)
    if sett_inn_etter(sti, f"SAMT-X/{repo}@latest", rf"hent github\.com/SAMT-X/samt-bu-pilot-{a}@latest",
                      f"{m.group(1) if m else '          '}hent github.com/SAMT-X/{repo}@latest", rap, "hent …@latest"):
        endret.add("samt-bu-docs")

    sti = "samt-bu-docs/.github/workflows/translations.yml"
    a = forrige_pilot(sti, nr)
    if sett_inn_etter(sti, f"{repo} ", None, None, rap, "oversettelsessjekken",
                      erstatt=lambda t: t.replace(f"samt-bu-pilot-{a} ", f"samt-bu-pilot-{a} {repo} ", 1)):
        endret.add("samt-bu-docs")

    if brett_nr:
        sti = "solution-task-management/.github/scripts/timeline.py"
        a = forrige_pilot(sti, nr)
        linje = f"            {brett_nr}: 'content/tidslinje/project-{brett_nr}',  # Pilot {nr} ({repo})"
        if sett_inn_etter(sti, f"({repo})", rf"# Pilot {a} \(samt-bu-pilot-{a}\)", linje, rap, f"PROJECTS {brett_nr}"):
            endret.add("solution-task-management")
    else:
        rap.linje("LAGES", "timeline.py PROJECTS (når brettnummeret er kjent)")

    # CODEOWNERS-tabellen: codeowners.py leser bare den norske. Den engelske samler pilotene i én rad (1 … N).
    sti = "solution-task-management/content/konvensjoner/_index.nb.md"
    a = forrige_pilot(sti, nr)
    if sett_inn_etter(sti, f"`{repo}`", rf"^\| `samt-bu-pilot-{a}` \| `samt-bu-pilot-{a}` \|",
                      f"| `{repo}` | `{repo}` |", rap, "CODEOWNERS-raden"):
        endret.add("solution-task-management")
    rap.linje("OBS", "konvensjoner/_index.en.md: raden «samt-bu-pilot-1 … samt-bu-pilot-N» rettes for hånd")
    for sprak in ("nb", "en"):
        sti = f"solution-task-management/content/oppsett/_index.{sprak}.md"
        a = forrige_pilot(sti, nr)
        tittel = s["tittel_nb"] if sprak == "nb" else s["tittel_en"]
        if sett_inn_etter(sti, f"| {repo} |", rf"^\| Pilot {a} .*\| samt-bu-pilot-{a} \|",
                          f"| Pilot {nr} – {tittel} | {repo} | Project {brett_nr or '<P>'} | Standard |", rap,
                          "tabellen Ett repo til ett brett"):
            endret.add("solution-task-management")

    if endret and rap.apply:
        print("\n  Neste, for hånd:")
        if "samt-bu-docs" in endret:
            print(f"    go -C {WORKSPACE}/samt-bu-docs get github.com/SAMT-X/{repo}@latest   (etter at repoet er pushet)")
            print("    bygg lokalt, se over git diff, commit hugo.toml go.mod go.sum hugo.yml translations.yml i samt-bu-docs")
        if "solution-task-management" in endret:
            print("    se over git diff, commit i solution-task-management, så codeowners.py --apply")


# ---------------------------------------------------------------- 6 det som bare kan gjøres i GUI

def steg_gui(rap, s, brett_nr):
    rap.steg("For hånd i nettleseren (kan ikke gjøres med API)")
    P = brett_nr or "<P>"
    rap.linje("GUI", f"Auto-add på brettet: https://github.com/orgs/{ORG}/projects/{P}/workflows → Auto-add to project → "
                     f"repo {s['repo']}, filter is:issue,pr is:open → On")
    rap.linje("GUI", f"Sjekk at «Item added to project» setter Proposed (følger med kopien): samme side")
    rap.linje("GUI", f"Sjekk visningsnumrene på brettet (1 Board … 5 Timeline), som lenkene på Oppgaver og framdrift bruker")
    rap.linje("GUI", f"Tidslinje-siden: legg Pilot {s['nr']} inn i lista «Hvor figuren brukes» (nb og en)")


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("spek", help="spesifikasjonen, f.eks. pilot-10 (fra delprosjekter/)")
    a.add_argument("--apply", action="store_true", help="utfør")
    a.add_argument("--bare", help=f"kommaliste med steg ({','.join(STEG)})")
    a.add_argument("--som-medlem", action="store_true", help="oppfør deg som om den som kjører ikke er eier (test)")
    arg = a.parse_args()
    valgt = arg.bare.split(",") if arg.bare else STEG
    ukjent = [x for x in valgt if x not in STEG]
    if ukjent:
        a.error(f"ukjente steg: {', '.join(ukjent)}")
    s = les_spek(arg.spek)
    rap = Rapport(arg.apply, er_eier(arg.som_medlem))
    rap.les_foresporsel(s["repo"])
    print(f"{s['repo']}: {s['brett_tittel']}  ({'UTFØRER' if arg.apply else 'tørrkjøring'}"
          f"{', som eier' if rap.eier_rolle else ', som medlem'})")

    if "repo" in valgt and not steg_repo(rap, s) and rap.apply:
        rap.linje("OBS", f"{s['repo']} finnes ikke – stegene som trenger repoet, venter til neste kjøring")
        rap.send_foresporsel(s, "opprett.py")
        return rap.slutt()
    secret_ok = steg_secret(rap, s) if ("secret" in valgt or "innhold" in valgt) else None
    brett_nr = steg_brett(rap, s) if "brett" in valgt else (finn_brett(s["brett_tittel"])[1] or {}).get("number")
    if "kort" in valgt:
        steg_kort(rap, s, brett_nr)
    if "innhold" in valgt:
        steg_innhold(rap, s, brett_nr, secret_ok)
    if "registrering" in valgt:
        steg_registrering(rap, s, brett_nr)
    if "gui" in valgt:
        steg_gui(rap, s, brett_nr)
    rap.send_foresporsel(s, "opprett.py")
    print("\nTeam og rettigheter: rettigheter.py " + os.path.basename(s["_sti"]).removesuffix(".toml"))
    return rap.slutt()


if __name__ == "__main__":
    sys.exit(main())
