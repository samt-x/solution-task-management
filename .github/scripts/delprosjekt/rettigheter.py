#!/usr/bin/env python3
"""Team og rettigheter for et delprosjekt, etter spesifikasjonen og rettighetsprofilen i felles.py.

  py -I rettigheter.py pilot-10            # tørrkjøring: vis hva som mangler og hva som avviker
  py -I rettigheter.py pilot-10 --apply    # opprett team, legg inn medlemmer, gi tilgang
  py -I rettigheter.py pilot-10 --apply --fjern   # fjern også medlemmer og tilganger som ikke står i spesifikasjonen
  py -I rettigheter.py --sjekk samt-bu-pilot-3    # bare kontroll av repotilgangen mot pilotprofilen, uten spesifikasjon

Kan kjøres på nytt når som helst, også senere når noen kommer til eller går ut (endre spesifikasjonen først).
Team og invitasjoner krever eier. Det som ikke lykkes, blir en forespørsel i samt-bu-intern-admin (#57), og en
eier kjører programmet i et admin-vindu. Hverdagstokenen kan lese det meste, men ikke alle team på et repo.
--som-medlem: test som vanlig medlem. Regler: Oppsett → Nytt delprosjekt. Laget 2026-11-29 (s132, #56).
"""
import argparse
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # py -I tar ikke med skriptmappa selv
from felles import ORG, PROFILER, ROLLE_NAVN, WORKSPACE, Rapport, api, er_eier, graphql, les_spek, repo_tilgang

MEDLEMSLISTE = os.path.join(WORKSPACE, "samt-bu-intern-admin", "medlemmer.md")


def team_rolle_paa_repo(team, repo):
    ok, data = api(f"orgs/{ORG}/teams/{team}/repos/{ORG}/{repo}",
                   "-H", "Accept: application/vnd.github.v3.repository+json", check=False)
    return data.get("role_name") if ok and isinstance(data, dict) else None


def sjekk_repotilgang(rap, repo, tilgang, fjern):
    rap.steg(f"Tilgang til repoet {repo}")
    for team, rett in tilgang:
        har = team_rolle_paa_repo(team, repo)
        vil = ROLLE_NAVN[rett]
        if har == vil:
            rap.linje("FINNES", f"{team}: {har}")
        else:
            # Krever Administration på repoet, som hverdagstokenen ikke har (403, Pilot 8 og 9): ellers til eier
            rap.eier(f"{team} får {vil} på {repo}",
                     lambda t=team, r=rett: api(f"orgs/{ORG}/teams/{t}/repos/{ORG}/{repo}", "-X", "PUT",
                                                "-f", f"permission={r}"),
                     f"https://github.com/{ORG}/{repo}/settings/access → Add teams")
    ok, andre = api(f"repos/{ORG}/{repo}/teams", "--paginate", check=False)
    if not ok:
        rap.linje("OBS", "kan ikke liste alle team på repoet med denne tokenen (krever admin) – avvik ikke sjekket")
        return
    kjente = {t for t, _ in tilgang}
    for t in andre:
        if t["slug"] in kjente:
            continue
        tekst = f"{t['slug']} har {t.get('permission')} uten å stå i profilen/spesifikasjonen"
        if fjern:
            rap.utfor(f"fjern {tekst}",
                      lambda s=t["slug"]: api(f"orgs/{ORG}/teams/{s}/repos/{ORG}/{repo}", "-X", "DELETE"))
        else:
            rap.linje("AVVIK", tekst)


def sjekk_team(rap, s):
    team, forelder = s["team"], s["profil"]["forelder"]
    rap.steg(f"Team {team}")
    ok, t = api(f"orgs/{ORG}/teams/{team}", check=False)
    if ok:
        par = (t.get("parent") or {}).get("slug")
        rap.linje("FINNES" if par == forelder else "AVVIK",
                  f"teamet finnes, forelder {par or 'ingen'}, {t.get('privacy')}")
        return True
    ok, f = api(f"orgs/{ORG}/teams/{forelder}", check=False)
    forelder_id = f["id"] if ok else None
    beskrivelse = f"{s.get('navn_nb', s['kortnavn'])} ({s['repo']})"
    args = ["-X", "POST", "-f", f"name={team}", "-f", "privacy=closed", "-f", f"description={beskrivelse}"]
    if forelder_id:
        args += ["-F", f"parent_team_id={forelder_id}"]
    return rap.eier(f"opprett team {team} under {forelder} (lukket)", lambda: api(f"orgs/{ORG}/teams", *args),
                    "den som oppretter, blir maintainer; rettigheter.py legger inn medlemmene etterpå")


VEILEDNING = "https://docs.samt-bu.no/styring/deltakere-og-tilgang/#bli-med-i-arbeidet"


def varsle(rap, login, sendt):
    """GitHub varsler bare på e-post (ofte en privat adresse) og invitasjonen utløper etter 7 dager: si fra selv."""
    frist = ""
    if sendt:
        frist = f", utløper {datetime.date.fromisoformat(sendt) + datetime.timedelta(days=7)}"
    rap.linje("OBS", f"{login}: invitert {sendt or '?'}{frist} – si fra til personen selv, lenk til {VEILEDNING}")


def i_orgen(login):
    ok, _ = api(f"orgs/{ORG}/members/{login}", check=False)
    return ok


def sjekk_medlemmer(rap, s, team_finnes, fjern):
    team = s["team"]
    rap.steg("Medlemmer")
    onsket = {m["login"].lower(): m for m in s["medlemmer"]}
    invitert = {}
    if team_finnes:
        ok, inv = api(f"orgs/{ORG}/teams/{team}/invitations", "--paginate", check=False)
        invitert = {i["login"].lower(): i["created_at"][:10] for i in (inv if ok else []) if i.get("login")}
    for m in s["medlemmer"]:
        login, rolle = m["login"], m.get("rolle", "member")
        har, venter = None, False
        if team_finnes:
            ok, ms = api(f"orgs/{ORG}/teams/{team}/memberships/{login}", check=False)
            if ok:
                har, venter = ms["role"], ms.get("state") == "pending"
        if venter:
            varsle(rap, login, invitert.get(login.lower()))
        if har == rolle:
            rap.linje("FINNES", f"{login}: {har}" + (" (invitert, venter på svar)" if venter else ""))
            continue
        legg_til = (lambda l=login, r=rolle: api(f"orgs/{ORG}/teams/{team}/memberships/{l}", "-X", "PUT",
                                                 "-f", f"role={r}"))
        if venter:
            # Invitasjonen er sendt (f.eks. i GUI, som alltid gir member), men med feil rolle. Ikke inviter på nytt.
            rap.linje("FINNES", f"{login}: invitert som {har}, venter på svar")
            rap.eier(f"{login}: rollen {har} → {rolle} i teamet {team}", legg_til,
                     "eier kan endre rollen nå; ellers i GUI når invitasjonen er godtatt")
        elif not team_finnes and rap.apply:
            rap.eier(f"{login} inn i teamet {team} som {rolle}", None, "når teamet finnes: rettigheter.py --apply")
        elif i_orgen(login):
            # Maintainer i teamet eller eier kan; ellers går det til eier.
            rap.eier(f"{login} inn i teamet {team} som {rolle}", legg_til)
        else:
            if rap.eier(f"inviter {login} til orgen (via teamet {team}, som {rolle})", legg_til,
                        f"invitasjoner krever eier; si fra til personen etterpå, invitasjonen utløper etter 7 dager "
                        f"({VEILEDNING})") and rap.apply:
                varsle(rap, login, datetime.date.today().isoformat())
    if team_finnes:
        ok, alle = api(f"orgs/{ORG}/teams/{team}/members", "--paginate", check=False)
        for u in (alle if ok else []):
            if u["login"].lower() in onsket:
                continue
            if fjern:
                rap.utfor(f"fjern {u['login']} fra teamet",
                          lambda l=u["login"]: api(f"orgs/{ORG}/teams/{team}/memberships/{l}", "-X", "DELETE"))
            else:
                rap.linje("AVVIK", f"{u['login']} er i teamet uten å stå i spesifikasjonen")
    if s.get("venter_paa"):
        for v in s["venter_paa"]:
            rap.linje("GUI", f"{v} – legges til når GitHub-brukeren er kjent (spesifikasjonen: venter_paa)")


def sjekk_medlemsliste(rap, s):
    rap.steg("Medlemslista (samt-bu-intern-admin/medlemmer.md)")
    if not os.path.isfile(MEDLEMSLISTE):
        rap.linje("OBS", "fant ikke den lokale klonen av samt-bu-intern-admin – ikke sjekket")
        return
    tekst = open(MEDLEMSLISTE, encoding="utf-8").read().lower()
    for m in s["medlemmer"]:
        if re.search(rf"^\|\s*{re.escape(m['login'].lower())}\s*\|", tekst, re.M):
            rap.linje("FINNES", m["login"])
        else:
            rap.linje("GUI", f"{m['login']} mangler i medlemslista – føres inn for hånd (navn og e-post er private)")


def sjekk_brett(rap, s):
    rap.steg("Brettet")
    d = graphql("query($org:String!,$q:String!){organization(login:$org){projectsV2(first:20,query:$q)"
                "{nodes{id number title teams(first:20){nodes{slug}}}}}}", org=ORG, q=s["brett_tittel"])
    treff = [p for p in d["organization"]["projectsV2"]["nodes"] if p["title"] == s["brett_tittel"]]
    if not treff:
        rap.linje("OBS", f"brettet «{s['brett_tittel']}» finnes ikke ennå – kjør opprett.py først")
        return
    p = treff[0]
    if s["team"] in {t["slug"] for t in p["teams"]["nodes"]}:
        rap.linje("FINNES", f"{s['team']} på Project {p['number']}")
        return
    ok, t = api(f"orgs/{ORG}/teams/{s['team']}", check=False)
    if not ok and not rap.apply:
        rap.linje("LAGES", f"{s['team']} får Write på Project {p['number']} (når teamet finnes)")
        return

    def gi():
        _, team = api(f"orgs/{ORG}/teams/{s['team']}")
        graphql("mutation($p:ID!,$t:ID!){updateProjectV2Collaborators(input:{projectId:$p,"
                "collaborators:[{teamId:$t,role:WRITER}]}){clientMutationId}}", p=p["id"], t=team["node_id"])
    rap.utfor(f"{s['team']} får Write på Project {p['number']}", gi)


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("spek", nargs="?", help="spesifikasjonen, f.eks. pilot-10 (fra delprosjekter/)")
    a.add_argument("--apply", action="store_true", help="utfør endringene")
    a.add_argument("--fjern", action="store_true", help="fjern også det som ikke står i spesifikasjonen")
    a.add_argument("--sjekk", metavar="REPO", help="bare kontroll av repotilgangen mot pilotprofilen")
    a.add_argument("--som-medlem", action="store_true", help="oppfør deg som om den som kjører ikke er eier (test)")
    arg = a.parse_args()
    rap = Rapport(arg.apply, er_eier(arg.som_medlem))

    if arg.sjekk:
        p = PROFILER["pilot"]
        tilgang = [(t.format(team=arg.sjekk), r) for t, r in p["repo_tilgang"]]
        rap = Rapport(False)          # --sjekk endrer aldri noe
        sjekk_repotilgang(rap, arg.sjekk, tilgang, False)
        return rap.slutt()
    if not arg.spek:
        a.error("oppgi spesifikasjonen, eller --sjekk REPO")
    s = les_spek(arg.spek)
    rap.les_foresporsel(s["repo"])
    print(f"{s['repo']}: {s['brett_tittel']}  ({'UTFØRER' if arg.apply else 'tørrkjøring'}"
          f"{', som eier' if rap.eier_rolle else ', som medlem'})")

    ok, _ = api(f"repos/{ORG}/{s['repo']}", check=False)
    team_finnes = sjekk_team(rap, s)
    sjekk_medlemmer(rap, s, team_finnes, arg.fjern)
    if ok:
        sjekk_repotilgang(rap, s["repo"], repo_tilgang(s), arg.fjern)
    else:
        rap.steg(f"Tilgang til repoet {s['repo']}")
        rap.linje("OBS", "repoet finnes ikke ennå – kjør opprett.py først")
    sjekk_brett(rap, s)
    sjekk_medlemsliste(rap, s)
    rap.send_foresporsel(s, "rettigheter.py")
    return rap.slutt()


if __name__ == "__main__":
    sys.exit(main())
