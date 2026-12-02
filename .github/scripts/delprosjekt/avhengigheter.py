#!/usr/bin/env python3
"""Tegner avhengighetsgrafen for nytt delprosjekt: hvilke steg som må komme før hvilke, og hvem som gjør dem.

  py -I avhengigheter.py          # skriver content/teknisk-dokumentasjon/delprosjekt-avhengigheter-nb.svg og -en.svg

Stegene og pilene under er en beskrivelse av opprett.py og rettigheter.py, ikke lest ut av koden. Endres rekkefølgen
eller kravene i programmene, endres dataene her også, og figurene lages på nytt. Vises med inline-svg på siden
Teknisk dokumentasjon → Nytt delprosjekt: programmene. Uten JavaScript viser verktøytipsene forklaringene; med JavaScript
framhever et klikk på et steg det det venter på og det det gjør mulig. Laget 2026-12-02 (s133).
"""
import os
import sys
from xml.sax.saxutils import escape

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
UT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "content", "teknisk-dokumentasjon"))

# Hvem gjør steget: farge på kant og fyll
HVEM = {
    "member": ("#0969da", "#ddf4ff", "Medlem (programmene)", "Member (the programs)"),
    "owner": ("#9a6700", "#fff8c5", "Eier, ellers forespørsel til eier", "Owner, otherwise a request to an owner"),
    "gui": ("#8250df", "#fbefff", "For hånd i nettleseren", "By hand in the browser"),
    "auto": ("#1a7f37", "#dafbe1", "Automatikk i GitHub", "Automation in GitHub"),
}
KOLONNER = [("Start", "Start"), ("Først", "First"), ("Grunnlag", "Foundation"), ("Bygging", "Building"),
            ("Publisering", "Publishing"), ("Samtidig i docs", "In docs, together"), ("Resultat", "Result")]

# id, kolonne, y, hvem, (tittel nb, en), undertekst, (forklaring nb, en)
STEG = [
    ("spek", 0, 250, "member", ("Spesifikasjon", "Specification"), "pilot-N.toml",
     ("Ønsket tilstand for piloten: nummer, navn, titler, ingress, eier og medlemmer. Skrives for hånd.",
      "The desired state of the pilot: number, names, titles, lead text, owner and members. Written by hand.")),
    ("repo", 1, 120, "member", ("Repo og topics", "Repository and topics"), "opprett: repo",
     ("Et vanlig medlem kan opprette repoet og blir admin på det. Må finnes før alt som handler om repoet.",
      "An ordinary member can create the repository and becomes admin on it. Must exist before everything that concerns it.")),
    ("team", 1, 390, "owner", ("Pilotteamet", "The pilot team"), "rettigheter: team",
     ("Bare eier kan opprette team. Ellers havner steget i forespørselen til eier.",
      "Only an owner can create teams. Otherwise the step goes into the request to an owner.")),
    ("secret", 2, 20, "owner", ("Docs-nøkkelen", "The docs key"), "opprett: secret",
     ("Repoet får tilgang til org-secreten DOCS_REBUILD_TOKEN, så docs bygges på nytt når repoet endres. Bare eier.",
      "The repository gets access to the organisation secret DOCS_REBUILD_TOKEN, so docs is rebuilt when the repository changes. Owner only.")),
    ("brett", 2, 130, "member", ("Brett fra malen", "Board from template"), "opprett: brett",
     ("Kopi av Project 7, koblet til repoet, offentlig, med beskrivelse. Gir brettnummeret.",
      "Copy of Project 7, linked to the repository, public, with a description. Gives the board number.")),
    ("teamrepo", 2, 300, "member", ("Team → repo", "Team → repository"), "rettigheter",
     ("Pilotteamet, kjerneteamet og content-bots får Write. Admin på repoet kan gjøre det når teamet finnes.",
      "The pilot team, the core team and content-bots get Write. An admin on the repository can do it once the team exists.")),
    ("medl", 2, 440, "owner", ("Medlemmer, invitasjoner", "Members, invitations"), "rettigheter",
     ("Medlemmer i orgen legges inn av maintainer i teamet eller eier. Nye personer må inviteres av eier.",
      "Organisation members are added by a team maintainer or an owner. New people must be invited by an owner.")),
    ("innhold", 3, 70, "member", ("Startsider (commit)", "Starting pages (commit)"), "opprett: innhold",
     ("Kloner repoet og skriver go.mod, README, startsidene og .github. Sidene lenker til brettet.",
      "Clones the repository and writes go.mod, README, the starting pages and .github. The pages link to the board.")),
    ("autoadd", 3, 170, "gui", ("Auto-add på brettet", "Auto-add on the board"), "nettleser / browser",
     ("Regelen som legger nye issues på brettet. Finnes ikke i API-et, og malen har feil repo og filter.",
      "The rule that adds new issues to the board. Not in the API, and the template has the wrong repository and filter.")),
    ("kort", 3, 250, "member", ("Porteføljekort", "Portfolio card"), "opprett: kort",
     ("Issue i samt-bu-portfolio på Project 13. Før brettet står det «kommer» der lenken skal være.",
      "Issue in samt-bu-portfolio on Project 13. Before the board exists, the link says «kommer» (coming).")),
    ("teambrett", 3, 360, "member", ("Team → brett", "Team → board"), "rettigheter",
     ("Pilotteamet får Write på brettet. Krever både teamet og brettet.",
      "The pilot team gets Write on the board. Requires both the team and the board.")),
    ("push", 4, 40, "member", ("Push av innholdet", "Push of the content"), "opprett: innhold",
     ("Pushes først når repoet har tilgang til docs-nøkkelen. Ellers feiler første bygg av docs.",
      "Pushed only when the repository has access to the docs key. Otherwise the first docs build fails.")),
    ("reg", 4, 180, "member", ("Registreringer (lokalt)", "Registrations (local)"), "opprett: registrering",
     ("Skriver i klonene av samt-bu-docs og solution-task-management. Trenger brettnummeret. Committes for hånd.",
      "Writes in the clones of samt-bu-docs and solution-task-management. Needs the board number. Committed by hand.")),
    ("docs", 5, 80, "member", ("Modulen i samt-bu-docs", "The module in samt-bu-docs"), "go get + commit",
     ("go get henter modulen, så bygges docs lokalt og registreringene committes.",
      "go get fetches the module, then docs is built locally and the registrations are committed.")),
    ("tl", 5, 200, "auto", ("Tidslinjen", "The timeline"), "timeline.yml",
     ("Lager figuren på Oppgaver og framdrift. Kjøres for hånd første gang, siden hver time.",
      "Draws the chart on Tasks and progress. Run by hand the first time, then every hour.")),
    ("co", 5, 330, "member", ("CODEOWNERS", "CODEOWNERS"), "codeowners.py --apply",
     ("Leser raden i Konvensjoner og skriver CODEOWNERS i repoet.",
      "Reads the row in Conventions and writes CODEOWNERS in the repository.")),
    ("live", 6, 140, "auto", ("Live på docs", "Live on docs"), "hugo.yml",
     ("samt-bu-docs bygger og publiserer pilotens sider under /pilotering/pilot-N/.",
      "samt-bu-docs builds and publishes the pilot's pages under /pilotering/pilot-N/.")),
]
# fra, til, (grunn nb, en), myk (bør, ikke må)
PILER = [
    ("spek", "repo", ("Navn og beskrivelse kommer fra spesifikasjonen", "Names and description come from the specification")),
    ("spek", "team", ("Teamnavn og medlemmer kommer fra spesifikasjonen", "Team name and members come from the specification")),
    ("repo", "secret", ("Repoet må finnes for å få tilgang", "The repository must exist to get access")),
    ("repo", "brett", ("Brettet kobles til repoet", "The board is linked to the repository")),
    ("repo", "innhold", ("Repoet klones", "The repository is cloned")),
    ("repo", "teamrepo", ("Repoet må finnes", "The repository must exist")),
    ("team", "teamrepo", ("Teamet må finnes", "The team must exist")),
    ("team", "medl", ("Teamet må finnes", "The team must exist")),
    ("team", "teambrett", ("Teamet må finnes", "The team must exist")),
    ("brett", "innhold", ("Sidene lenker til brettnummeret", "The pages link to the board number")),
    ("brett", "autoadd", ("Regelen settes på brettet", "The rule is set on the board")),
    ("brett", "kort", ("Lenken til brettet, ellers «kommer»", "The link to the board, otherwise «kommer»"), True),
    ("brett", "teambrett", ("Brettet må finnes", "The board must exist")),
    ("brett", "reg", ("timeline.py og Oppsett trenger brettnummeret", "timeline.py and Set-up need the board number")),
    ("secret", "push", ("Ellers feiler første bygg av docs", "Otherwise the first docs build fails")),
    ("innhold", "push", ("Det må finnes noe å pushe", "There must be something to push")),
    ("push", "docs", ("go get finner ikke modulen før den er pushet", "go get cannot find the module until it is pushed")),
    ("reg", "docs", ("Registreringene committes sammen med go.mod", "The registrations are committed together with go.mod")),
    ("reg", "tl", ("Brettet må stå i PROJECTS", "The board must be in PROJECTS")),
    ("reg", "co", ("codeowners.py leser raden i Konvensjoner", "codeowners.py reads the row in Conventions")),
    ("teamrepo", "co", ("GitHub ignorerer en eier uten Write", "GitHub ignores an owner without Write")),
    ("docs", "live", ("Bygget henter modulen", "The build fetches the module")),
    ("tl", "live", ("Figuren vises på Oppgaver og framdrift", "The chart is shown on Tasks and progress"), True),
]

KX, W, H, TOPP = 172, 150, 50, 56          # kolonneavstand, boks, plass til tegnforklaringen øverst
VB_W, VB_H = 1240, 640


def x(kol):
    return 20 + kol * KX


# Klikk på et steg: framhev det det venter på (bakover) og det det gjør mulig (framover). Ingen < eller & i skriptet,
# siden det står i SVG inne i HTML.
SKRIPT = """
(function () {
  var me = document.currentScript;
  if (!me) return;
  var svg = me.closest('svg');
  if (!svg) return;
  var nodes = [].slice.call(svg.querySelectorAll('.dp-node')), edges = [].slice.call(svg.querySelectorAll('.dp-edge'));
  function reach(id, fwd) {
    var seen = {}, q = [id];
    seen[id] = 1;
    while (q.length) {
      var c = q.shift();
      edges.forEach(function (e) {
        var f = e.getAttribute(fwd ? 'data-from' : 'data-to'), t = e.getAttribute(fwd ? 'data-to' : 'data-from');
        if (f === c) { if (!seen[t]) { seen[t] = 1; q.push(t); } }
      });
    }
    return seen;
  }
  var valgt = null;
  function vis(id) {
    valgt = id === valgt ? null : id;
    var up = valgt ? reach(valgt, false) : {}, down = valgt ? reach(valgt, true) : {};
    nodes.forEach(function (n) {
      var k = n.getAttribute('data-id');
      n.classList.toggle('dp-dim', !!valgt ? !(up[k] || down[k]) : false);
      n.classList.toggle('dp-sel', k === valgt);
    });
    edges.forEach(function (e) {
      var a = e.getAttribute('data-from'), b = e.getAttribute('data-to');
      var on = !!valgt ? ((up[a] ? up[b] : false) || (down[a] ? down[b] : false)) : false;
      e.classList.toggle('dp-on', !!on);
      e.classList.toggle('dp-dim', !!valgt ? !on : false);
    });
  }
  nodes.forEach(function (n) {
    n.addEventListener('click', function () { vis(n.getAttribute('data-id')); });
    n.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); vis(n.getAttribute('data-id')); }
    });
  });
})();
"""


def tegn(sprak):
    i = 0 if sprak == "nb" else 1
    by = {s[0]: s for s in STEG}
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VB_W} {VB_H}" width="{VB_W}" height="{VB_H}" '
         f'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" '
         f'aria-label="{"Avhengighetsgraf for nytt delprosjekt" if i == 0 else "Dependency graph for a new sub-project"}">',
         "<style>"
         ".dp-node{cursor:pointer}.dp-node rect{stroke-width:1.5}.dp-node:focus{outline:none}"
         ".dp-node:focus-visible rect,.dp-sel rect{stroke:#cf222e;stroke-width:3}"
         ".dp-edge path{fill:none;stroke:#6e7781;stroke-width:1.6}.dp-soft path{stroke-dasharray:5 4}"
         ".dp-on path{stroke:#cf222e;stroke-width:2.4;marker-end:url(#dp-pil-on)}.dp-dim{opacity:.2}"
         ".dp-t{font-size:13px;font-weight:600;fill:#1f2328;pointer-events:none}"
         ".dp-s{font-size:10.5px;fill:#57606a;font-family:Consolas,monospace;pointer-events:none}"
         ".dp-h{font-size:10.5px;letter-spacing:.08em;fill:#57606a}.dp-l{font-size:12px;fill:#57606a}"
         "</style>",
         '<defs><marker id="dp-pil" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
         'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#6e7781"/></marker>'
         '<marker id="dp-pil-on" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
         'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#cf222e"/></marker></defs>',
         f'<rect x="0" y="0" width="{VB_W}" height="{VB_H}" fill="#ffffff"/>']
    # Tegnforklaring
    lx = 20
    for hvem in ("member", "owner", "gui", "auto"):
        kant, fyll, nb, en = HVEM[hvem]
        tekst = nb if i == 0 else en
        o.append(f'<rect x="{lx}" y="16" width="16" height="12" rx="3" fill="{fyll}" stroke="{kant}" stroke-width="1.5"/>'
                 f'<text x="{lx + 22}" y="26" class="dp-l">{escape(tekst)}</text>')
        lx += 30 + len(tekst) * 6.6
    for myk, tekst in ((False, ("Må komme før", "Must come before")), (True, ("Bør komme før", "Should come before"))):
        o.append(f'<line x1="{lx}" y1="22" x2="{lx + 26}" y2="22" stroke="#6e7781" stroke-width="2"'
                 f'{" stroke-dasharray=\"5 4\"" if myk else ""}/><text x="{lx + 32}" y="26" class="dp-l">{tekst[i]}</text>')
        lx += 50 + len(tekst[i]) * 6.6
    hint = "Klikk på et steg for å se hva det venter på og gjør mulig" if i == 0 else \
        "Click a step to see what it waits for and enables"
    o.append(f'<text x="20" y="48" class="dp-l" font-style="italic">{hint}</text>')
    # Piler
    for p in PILER:
        a, b, grunn = p[0], p[1], p[2]
        myk = len(p) > 3 and p[3]
        s, t = by[a], by[b]
        x1, y1 = x(s[1]) + W, s[2] + TOPP + H / 2
        x2, y2 = x(t[1]) - 2, t[2] + TOPP + H / 2
        dx = max(30, (x2 - x1) / 2)
        o.append(f'<g class="dp-edge{" dp-soft" if myk else ""}" data-from="{a}" data-to="{b}">'
                 f'<title>{escape(s[4][i])} → {escape(t[4][i])}: {escape(grunn[i])}'
                 f'{(" (bør)" if i == 0 else " (should)") if myk else ""}</title>'
                 f'<path d="M{x1},{y1} C{x1 + dx},{y1} {x2 - dx},{y2} {x2},{y2}" marker-end="url(#dp-pil)"/></g>')
    # Steg
    for sid, kol, y, hvem, tittel, sub, forkl in STEG:
        kant, fyll = HVEM[hvem][:2]
        y += TOPP
        hvem_tekst = HVEM[hvem][2 + i]
        o.append(f'<g class="dp-node" data-id="{sid}" tabindex="0" role="button">'
                 f'<title>{escape(tittel[i])} ({escape(hvem_tekst.lower())})\n{escape(forkl[i])}\n{escape(sub)}</title>'
                 f'<rect x="{x(kol)}" y="{y}" width="{W}" height="{H}" rx="8" fill="{fyll}" stroke="{kant}"/>'
                 f'<text x="{x(kol) + 10}" y="{y + 21}" class="dp-t">{escape(tittel[i])}</text>'
                 f'<text x="{x(kol) + 10}" y="{y + 38}" class="dp-s">{escape(sub)}</text></g>')
    for k, (nb, en) in enumerate(KOLONNER):
        o.append(f'<text x="{x(k) + W / 2}" y="{VB_H - 16}" text-anchor="middle" class="dp-h">{(nb if i == 0 else en).upper()}</text>')
    o.append(f"<script><![CDATA[{SKRIPT}]]></script>")
    o.append("</svg>\n")
    return "\n".join(o)


def main():
    ids = {s[0] for s in STEG}
    feil = [f"{a} → {b}" for a, b, *_ in PILER if a not in ids or b not in ids]
    kol = {s[0]: s[1] for s in STEG}
    feil += [f"{a} → {b} går bakover" for a, b, *_ in PILER if kol[a] >= kol[b]]
    if feil:
        sys.exit("Feil i dataene: " + "; ".join(feil))
    for sprak in ("nb", "en"):
        sti = os.path.join(UT, f"delprosjekt-avhengigheter-{sprak}.svg")
        with open(sti, "w", encoding="utf-8", newline="\n") as f:
            f.write(tegn(sprak))
        print("Skrev", sti)


if __name__ == "__main__":
    main()
