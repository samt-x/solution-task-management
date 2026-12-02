---
id: bb682277-9c1d-46fb-8611-aae1f1f8fced
title: "Repoer og prosjektbrett"
linkTitle: "Oppsett"
weight: 20
lastmod: 2026-12-02T01:55:40+01:00
last_editor: Erik Hagen

---

Denne siden beskriver hvordan oppgavestyringen er satt opp i GitHub-organisasjonen samt-x per oktober 2026.

## Ett repo til ett brett

| Arbeidsområde | Repo | Prosjektbrett | Mal |
|---|---|---|---|
| Pilot 1 – Overgang ungdomsskole–videregående | samt-bu-pilot-1 | Project 1 | Standard |
| Pilot 2 – Valg av utdanningsløp | samt-bu-pilot-2 | Project 2 | Standard |
| Pilot 3 – Flytting av barn og unge i skoleåret | samt-bu-pilot-3 | **Project 4** | Standard |
| Pilot 4 – Vitnemål | samt-bu-pilot-4 | **Project 3** | Standard |
| Pilot 5 – Id-er i utdanning | samt-bu-pilot-5 | Project 9 | Standard |
| Pilot 6 – Foreldres tilgang til data | samt-bu-pilot-6 | Project 10 | Standard |
| Pilot 7 – Digital dialog mellom barnehage/skole og hjemmet | samt-bu-pilot-7 | Project 19 | Standard |
| Pilot 8 – Digital lommebok – skolebevis | samt-bu-pilot-8 | Project 23 | Standard |
| Pilot 9 – Analysedata fra barnehage til voksenopplæring | samt-bu-pilot-9 | Project 24 | Standard |
| Pilot 10 – MVP for dataområde (data space) | samt-bu-pilot-10 | Project 22 | Standard |
| Rammeverk og generisk arkitektur | samt-bu-architecture | Project 5 | Standard |
| Informasjonsmodeller | information-models | Project 6 | Standard |
| Juss på tvers av pilotene | samt-bu-legal | [Project 21](https://github.com/orgs/samt-x/projects/21) | Standard |
| Felles oppgaver på tvers av pilotene | samt-bu-common-tasks | – | – |
| Nettstedet docs.samt-bu.no | solution-samt-bu-docs | [Project 17](https://github.com/orgs/samt-x/projects/17) | Standard |
| Oppgavestyring | solution-task-management | [Project 18](https://github.com/orgs/samt-x/projects/18) | Standard |
| Porteføljen (ett kort per arbeidsområde) | samt-bu-portfolio | [Project 13](https://github.com/orgs/samt-x/projects/13) | Eget oppsett |

**Merk:** Project 3 hører til Pilot 4, og Project 4 til Pilot 3. Numrene ble tildelt i den rekkefølgen brettene ble opprettet, og kan ikke endres.

Project 7 er malen for nye brett, se under. Project 11 er en tidligere mal som er tatt vare på som referanse. [Project 12](https://github.com/orgs/samt-x/projects/12) «SAMT-BU Overview – All tasks» er samlebrettet, se Samlebrettet under. Project 13 er porteføljebrettet, med ett kort per pilot, produkt og arbeidsområde. Feltet Status er fasen der. Feltet Sub-issues progress viser framdriften i oppgavene som er koblet til kortet som sub-issues. Feltet Objective har foreløpig bare et testvalg, til målene er besluttet. Regelen «Auto-add sub-issues to project» er slått av, slik at oppgavene ikke havner på porteføljebrettet. Oversiktsbrettene heter «SAMT-BU Overview – …», slik at de skilles fra delprosjektene i listen over brett. [Project 20](https://github.com/orgs/samt-x/projects/20) «[EXAMPLE] Timeline» har eksemplene som brukes i dokumentasjonen, fra repoet solution-task-management-examples. Repoet holdes utenfor samlebrettet, se [Eksempler i dokumentasjonen](../konvensjoner/#eksempler-i-dokumentasjonen).

Pilotrepoene inneholder også pilotens sider på docs.samt-bu.no. Oppgavene og innholdet ligger dermed i samme repo.

## Navn på brettene

Alle brett heter «SAMT-BU» etterfulgt av arbeidsområdet, for eksempel «SAMT-BU Pilot 3 – Flytting av barn og unge i skoleåret». Prefikset skiller brettene fra andre prosjekter deltakerne har i GitHub.

## Automatikk

Hvert brett har en regel for automatisk innlegging (Auto-add): alle åpne issues i det tilknyttede repoet legges på brettet. Når et issue lukkes, settes statusen til ferdig. Nye kort får statusen Proposed (workflowen «Item added to project»), slik at nye innspill havner der til de er behandlet.

**Statushistorikk:** Feltene på et brett har ingen historikk. Workflowen [Snapshot status](https://github.com/samt-x/solution-task-management/actions/workflows/snapshot-status.yml) skriver derfor statusen på Project 5 til fila [status/project-5.md](https://github.com/samt-x/solution-task-management/blob/main/status/project-5.md) i solution-task-management, hver time og ved manuell kjøring. Fila får en ny commit bare når noe er endret, så [historikken til fila](https://github.com/samt-x/solution-task-management/commits/main/status/project-5.md) viser hvordan status og kommentarer har endret seg over tid. Flere brett kan tas med senere ([M4 Comment-feltet i malene](https://github.com/samt-x/solution-task-management/issues/16)).

**Tidslinje med avhengigheter:** Workflowen [Timeline](https://github.com/samt-x/solution-task-management/actions/workflows/timeline.yml) tegner hver time en tidslinje for hvert oppgavebrett og for eksempelbrettet Project 20, med piler for avhengighetene («Blocked by»). Figurene for de ekte brettene vises på sidene Oppgaver og framdrift, se [Tidslinje](../tidslinje/#hvor-figuren-brukes). Før tegningen flytter den datoene på eksempelbrettet, så eksemplene ligger rundt dagens dato. Første versjon, til utprøving ([solution-task-management#32](https://github.com/samt-x/solution-task-management/issues/32)).

## Malen for nye brett

| Mal | Brett | Statuser |
|---|---|---|
| Standard | Project 7 «[TEMPLATE] Standard board» | Proposed, To do, Ready, In progress, In review, Done |

Malen Enkel (Project 11) ble lagt bort i oktober 2026, og Pilot 3 (Project 4), det eneste brettet som brukte den, fikk statusene Ready og In review uten at noen oppgaver mistet statusen sin. Project 11 heter nå «[REFERENCE] Simple board», er ikke lenger merket som mal og vises derfor ikke i New project. Den er tatt vare på for å kunne teste felles nivå på tvers av brett med ulike steg ([solution-task-management#22](https://github.com/samt-x/solution-task-management/issues/22)).

Malen har feltene Responsible, Priority, Effort, Estimate (person-days), Start date, Due date og Duration (arbeidsdager, fra november 2026), og fem visninger: Board (kanban per status), By responsible (kanban per ansvarlig), Open tasks, My tasks og Timeline. Hva statusene og feltene betyr, står under [Konvensjoner](../konvensjoner/).

**Issue types** er definert for hele organisasjonen (Settings → Planning → Issue types, krever eierrettighet): Task, Solution proposal, Question, Decision, Risk og Problem (het Bug til oktober 2026, samme id). Feltet Type er slått på i alle visningene i malen og i Project 5, unntatt Timeline. Brett som ble laget fra malene før oktober 2026, må få feltet slått på for hånd: View → Fields → Type → Save view, og bekreft i dialogen.

**Issue-skjemaer** ligger i repoet [samt-x/.github](https://github.com/samt-x/.github), under `.github/ISSUE_TEMPLATE/`: ett skjema per type, med engelsk typenavn og norsk tekst. Hvert skjema setter typen med `type:`, og alle har feltene «Gjelder» og «Forslag til hvem som bør se på dette». Skjemaene gjelder alle repoer i organisasjonen som ikke har egne skjemaer. Et repo med egen `.github/ISSUE_TEMPLATE/` bruker bare sine egne, så legg ikke inn skjemaer i enkeltrepoer uten å kopiere de felles. Blank issue er fortsatt på (`config.yml`), og lista har en lenke til Konvensjoner. Skjemaene setter ikke brett (`projects:`). Et felles skjema kan ikke peke på riktig brett for hvert repo, og repoene som har brett, legger nye saker inn automatisk. Repoet må være offentlig for at skjemaene skal virke i de offentlige repoene. Lokalt er det klonet til `samt-x-dotgithub/` i workspace, fordi skriptene for alle repoene hopper over mapper som begynner med punktum.

Malene er synlige for alle medlemmer av organisasjonen, men ikke for andre. Medlemmene har lesetilgang (Base role Read). Det er nok til å lage brett fra malene, men ikke til å endre dem. Malene må ikke lukkes, for da forsvinner de fra New project.

Slik lages et nytt brett:

1. Velg New project i organisasjonen og velg malen Standard.
2. Gi brettet navn etter mønsteret under.
3. Koble brettet til repoet, og sett regelen for automatisk innlegging (se Automatikk).
4. Legg inn personene som valg i feltet Responsible.

Brettene som fantes før malene, ble lagt over på dem i oktober 2026 ([M2 Malene tatt i bruk](https://github.com/samt-x/solution-task-management/issues/6)). Statusene fikk nye navn, og ingen oppgaver mistet statusen sin. Project 5 har i tillegg feltene Contributors og Comment og visningene All tasks og Closed tasks. Statusen Proposed fantes først bare på Project 5. Den ble lagt inn i malene og på alle brettene 27. oktober 2026, uten at noen oppgaver mistet statusen sin ([solution-task-management#20](https://github.com/samt-x/solution-task-management/issues/20)).

## Samlebrettet

[Project 12 «SAMT-BU Overview – All tasks»](https://github.com/orgs/samt-x/projects/12) samler alle issues i de offentlige repoene. Private repoer er ikke med. Statusen oversettes til det felles nivået (se [Konvensjoner](../konvensjoner/)): Not started, In progress eller Done. Lukkede issues blir Done, og åpne issues uten brett blir Not started. Feltet Source status viser brettet og statusen oppgaven har der.

Brettet fylles av workflowen [Sync All tasks](https://github.com/samt-x/solution-task-management/actions/workflows/sync-all-tasks.yml) i repoet solution-task-management, hver time og ved manuell kjøring. Synkingen går bare én vei, og skriver aldri til prosjektbrettene. Alle automatiske regler på samlebrettet er slått av, og skal være det. Tilgangen er beskrevet under [Teknisk dokumentasjon](../teknisk-dokumentasjon/).

Feiler Sync All tasks, Timeline eller Snapshot status, kommer det et issue «Workflow failed: …» på brettet for oppgavestyringen (Project 18). Det lukkes av seg selv når workflowen virker igjen. Se [Planlagte kjøringer](../teknisk-dokumentasjon/#planlagte-kjøringer).

## Tilgang

Tilgang gis gjennom team i organisasjonen. Hver pilot har et team med samme navn som repoet, for eksempel samt-bu-pilot-3, med skrivetilgang til pilotens repo. Kjerneteamet har skrivetilgang til alle repoene. Hele oppsettet for en pilot står under Nytt delprosjekt.

## Nytt delprosjekt

Et nytt delprosjekt settes opp likt de eksisterende, slik at ingenting glemmes og alle finner fram på samme måte. Reglene under gjelder piloter. Andre typer delprosjekter (produkt, arbeidsområde) får egne profiler når de trengs. Programmene opprett.py og rettigheter.py gjør det meste av stegene etter disse reglene, og sier fra om det som må gjøres i nettleseren. Se [Nytt delprosjekt: programmene](../teknisk-dokumentasjon/#nytt-delprosjekt-programmene). De ble brukt første gang for Pilot 10 ([solution-task-management#56](https://github.com/samt-x/solution-task-management/issues/56)).

### Navn

| Hva | Mønster | Eksempel |
|---|---|---|
| Repo | `samt-bu-pilot-N`, offentlig, ett repo til både innhold og oppgaver | samt-bu-pilot-7 |
| Team | Samme navn som repoet | samt-bu-pilot-7 |
| Brett | «SAMT-BU Pilot N – kortnavn», laget fra malen Project 7 | SAMT-BU Pilot 7 – Digital dialog |
| Topics | `project-samt-bu`, `scope-project`, `content`, `tasks`, `pilot` | |
| Sti på docs | `pilotering/pilot-N` | /pilotering/pilot-7/ |
| Porteføljekort | Ett issue i samt-bu-portfolio på Project 13, Category Pilot | samt-bu-portfolio#12 |

Navneregelen og topicene står i [Konvensjoner](../konvensjoner/#navn-og-topics-på-repoer).

### Rettigheter

Standardprofilen for en pilot, slik pilot 1–7 er satt opp:

| Team | Tilgang til pilotens repo | Merknad |
|---|---|---|
| Pilotteamet (samt-bu-pilot-N) | Write | Lukket team under samt-bu-alle, og arver derfor teamets tilganger. Pilotlederen er maintainer og kan legge til medlemmer |
| samt-bu-core-team | Write | Som på alle repoene |
| content-bots | Write | Kontoen samt-x-bot, som trengs for at «Foreslå endring» på docs skal virke for dem uten skrivetilgang |

Pilotteamet har Write på brettet, og brettet er offentlig lesbart. Det samme gjelder de andre delprosjektene: teamet som har Write på repoet, har Write på brettet (for eksempel samt-bu-architecture på Project 5 og samt-bu-information-models på Project 6). Pilot 2–7 og Project 5 og 6 fikk det 29.11.2026 ([solution-task-management#55](https://github.com/samt-x/solution-task-management/issues/55)). Avvik fra profilen, for eksempel at juss-teamet skal inn, avtales og skrives ned for det enkelte delprosjektet. Pilot 7 manglet samt-bu-core-team og content-bots de første dagene, og da virket ikke «Foreslå endring» ([samt-bu-pilot-7#8](https://github.com/samt-x/samt-bu-pilot-7/issues/8)).

Har pilotlederen ingen GitHub-bruker ennå, er en fra kjerneteamet maintainer til lederen er med.

### Startsider på docs

Repoet starter med forsiden, Om pilot N og [Oppgaver og framdrift](../konvensjoner/#oppgaver-og-framdrift), på norsk og engelsk. Hva sidene skal inneholde, står under [Dokumentasjon av piloter](/styring/arbeidsmodell/#dokumentasjon-av-piloter) i arbeidsmodellen.

### Sjekkliste

1. Repo med topics, team og rettigheter etter profilen.
2. Brett fra malen, koblet til repoet, offentlig, med Auto-add (se Automatikk). Lederen som valg i feltet Responsible.
3. Porteføljekort på Project 13, med Owner.
4. Repoet som Hugo-modul, med startsidene og .github fra en eksisterende pilot, og huket av i org-secreten DOCS_REBUILD_TOKEN. Se [Opprette nytt modulrepo](/prosjektleveranser/loesninger/samhandlingsplattform/samt-bu-docs/teknisk-dokumentasjon/nytt-modulrepo/).
5. Registrert i samt-bu-docs (hugo.toml, hugo.yml, translations.yml), i tidslinjen (PROJECTS i timeline.py, se [Teknisk dokumentasjon](../teknisk-dokumentasjon/#tidslinje-med-avhengigheter)) og i tabellen [Hvem behandler pull requests](../konvensjoner/#hvem-behandler-pull-requests).
6. Ny rad i tabellen Ett repo til ett brett øverst på denne siden.

Et vanlig medlem av orgen kan gjøre det meste av dette. Å opprette team, invitere nye personer og gi repoet tilgang til org-secreten krever eier. Programmene lager da en forespørsel til eier i samt-bu-intern-admin (se [programmene](../teknisk-dokumentasjon/#nytt-delprosjekt-programmene)).

## Sidekommentarer

Kommentarer som gis på sider på docs.samt-bu.no, blir issues i repoet som sida ligger i, fordi kommentarpanelet bare finner dem der. De kommer derfor ikke på brettet til et delprosjekt av seg selv. De to kommentarene på case 24, som tidligere lå i samt-bu-docs og sto på brettet for Pilot 4, ble flyttet til samt-bu-needs 15.11.2026 og er lukket.
