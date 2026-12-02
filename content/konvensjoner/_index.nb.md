---
id: 71a9801d-c1a0-4795-8c69-e935427a0b03
title: "Konvensjoner"
linkTitle: "Konvensjoner"
weight: 30
lastmod: 2026-12-02T01:55:40+01:00
last_editor: Erik Hagen

---

**Gjeldende praksis fra oktober 2026, med mulighet til å justere.** Konvensjonene bygger på praksisen i solution-samt-bu-docs, som har fungert godt. Ett spørsmål står åpent for arkitekturgruppa, se nederst på siden.

## Én oppgave, ett sted

1. **Én eier per oppgave.** Oppgaven opprettes der ansvaret ligger, se [Brukerveiledning](../brukerveiledning/). Vi kopierer ikke oppgaver mellom repoer.
2. **Lenke i stedet for kopi.** Berører oppgaven et annet område, lenkes det til den i en kommentar. GitHub viser koblingen i begge oppgavene.
3. **Venter på, eller del av?** Venter en oppgave på en annen, for eksempel en arkitekturoppgave på en leveranse fra en pilot, kobles de med «Blocked by», se [Blokkert](#blokkert) og [Brukerveiledning](../brukerveiledning/#avhengigheter-mellom-oppgaver). Er den andre oppgaven en del av denne, legges den inn som underoppgave (sub-issue), og fremdriften vises på brettet. Begge virker på tvers av repoer.

Grunnen er at status og andre felt lagres per brett. Ligger samme oppgave på to brett, får den to statuser som fort blir ulike.

## Oppgaven på GitHub, innholdet på docs

**Hver opplysning har én master.** Andre steder viser den eller lenker til den, men kopierer den aldri for hånd. Da er det aldri tvil om hvor en endring skal gjøres, og ingen kopi kan gli ut av synk.

| Opplysning | Master | På docs |
|---|---|---|
| Status, ansvarlig, frist, type, framdrift | GitHub: oppgaven og feltene på brettet | Vises generert eller med lenke, aldri skrevet for hånd |
| Selve oppgaven: hva, hvem, ferdig når | Teksten i oppgaven på GitHub | Kan vises, og etter hvert redigeres, men lagres alltid på GitHub |
| Innhold: planer, beskrivelser, vurderinger, resultater, beslutningstekst | Docs, på norsk og engelsk | Er master. Oppgaven lenker hit i feltet «Gjelder». |

1. **Oppgaven er kort:** hva som skal gjøres, hvem som gjør det og når det er ferdig.
2. **Diskusjonen kan foregå i oppgaven,** men det som besluttes, flyttes til siden. Sluttkommentaren peker til siden.
3. **Språk:** teksten i oppgaven skrives på ett språk, og den originalen er master. Den andre språkversjonen på docs blir maskinoversatt, merket «maskinoversatt» og aldri redigert for hånd. Feil rettes i originalen. Oversettelsen er planlagt ([solution-task-management#30](https://github.com/samt-x/solution-task-management/issues/30)). Til den er på plass, vises teksten på originalspråket.
4. **En generert visning på docs** er et øyeblikksbilde fra siste bygg. Lenken til GitHub er det som gjelder.

Se [solution-task-management#29](https://github.com/samt-x/solution-task-management/issues/29).

## Type og merkelapper

**Typen sier hva saken er. Statusen sier hvor den er i løpet.** Hver sak har én type (issue type), og typene gjelder alle repoene i organisasjonen. Typen skal fortsatt være riktig når saken er ferdig. Derfor finnes det ingen type for «forslag» eller «innspill». At noe er foreslått og ikke behandlet, viser statusen Proposed.

| Type | Brukes til |
|---|---|
| Task | Noe som skal gjøres – det meste, også oppfølging, utforsking og utredning |
| Solution proposal | Et løsningsforslag som skal vurderes, som regel sammen med andre forslag i en større oppgave |
| Question | Noe som trenger et svar |
| Decision | Noe som krever en beslutning. Si hva og av hvem. |
| Risk | En risiko eller bekymring som bør vurderes |
| Problem | Noe som er galt nå: et verktøy som ikke virker, en feil i innhold eller en modell, et resonnement som ikke holder, en motsetning mellom kilder, eller noe i måten vi jobber på. Det som kan gå galt, er Risk. Typen het Bug til oktober 2026. |

Merkelapper kommer i tillegg til typen, og en sak kan ha flere:

| Merkelapp | Brukes til |
|---|---|
| blocked | Venter på noe utenfor GitHub, se [Blokkert](#blokkert) |
| chore | Styring og vedlikehold av repo, brett og rutiner |
| future | Ikke nå, men kandidat senere |

Merkelappene task, decision og question ble brukt som type før typene kom (oktober 2026). De er erstattet av typene og finnes ikke lenger. Det samme gjelder GitHubs standardmerkelapper bug, enhancement, duplicate, invalid og wontfix: typene og lukkegrunnene (under) gjør samme jobb, så de ble slettet overalt der de ikke var brukt. bug og enhancement står igjen på eldre saker i løsningsrepoene, men skal ikke brukes på nye. Merkelapper for tema står på vent. I stedet kan en sak lenke til det den gjelder (en side, et case, et element i modellen) i feltet «Gjelder» i skjemaene, se [samt-bu-architecture#35](https://github.com/samt-x/samt-bu-architecture/issues/35).

## Innspill og løsningsforslag

1. **Et innspill er en sak i Proposed**, av hvilken som helst type. Den som behandler innspillet, flytter det til To do, eller lukker det.
2. **Ingen tildeling i Proposed.** Assignees settes først når saken er behandlet. Den som sender inn, kan foreslå hvem som bør se på saken med @-omtale, i skjemaenes felt «Forslag til hvem som bør se på dette» eller i teksten, for eksempel «Forslag: @navn ser på dette». Da får de ett varsel og kan følge tråden, uten at saken havner i oppgavelistene deres som om de hadde sagt ja.
3. **Løsningsforslag kobles til vurderingen.** Når et løsningsforslag tas inn i arbeidet med å vurdere løsninger, legges det inn som underoppgave (sub-issue) under den større oppgaven. Da ser man i begge retninger hvor forslaget hører hjemme, og den større oppgaven viser hvor mange forslag som er vurdert.

## Lukking

En sak kan lukkes fra hvilken som helst status, også rett fra Proposed. Velg alltid riktig grunn når du lukker, og skriv en kort kommentar om hvorfor.

| Grunn i GitHub | Brukes når | Ikon |
|---|---|---|
| Completed | Saken er gjort. For et løsningsforslag: vurdert og tatt med videre. | Lilla hake |
| Not planned | Saken er avvist, avbrutt eller kansellert. Kommentaren sier hvilket og hvorfor. | Grå sirkel med strek |
| Duplicate | Saken finnes allerede. Lenk til den andre. | Grå |

Alle lukkede saker havner i Done på brettet. Grunnen ser du på ikonet på kortet, og du kan søke på den med «reason:completed» eller «reason:"not planned"».

## Faste overskrifter i beskrivelsen

- **Bakgrunn** – hvorfor dette trengs, hva som utløste det
- **Hva skal gjøres** – konkret
- **Ferdig når** – hva som skal foreligge
- **Relatert** – lenker til andre oppgaver, sider eller dokumenter (valgfritt)
- **Avhengigheter** – én linje per oppgave denne venter på, med hvorfor, f.eks. «- #35: trenger juridisk avklaring av samtykke» (valgfritt). Selve koblingen settes med «Mark as blocked by» under Relationships; teksten beskriver den bare. Teksten vises på pila i [tidslinjen](../tidslinje/), og en linje uten kobling gir et varsel der.

For beslutninger i tillegg: **Alternativer** og **Anbefaling**. Selve beslutningen skrives i sluttkommentaren og føres i beslutningsloggen på docs.samt-bu.no.

## Status og felt på brettene

Alle brett bygger på malen Standard. Navnene i GitHub er på engelsk, slik at brettene fungerer for alle lesere. Tabellen forklarer dem.

| Status | Betydning | Felles nivå |
|---|---|---|
| Proposed | Foreslått, ikke behandlet. Her starter innspill, se [Innspill og løsningsforslag](#innspill-og-løsningsforslag). | Ikke startet |
| To do | Bestemt, men ikke startet | Ikke startet |
| Ready | Avklart og klar til å starte, neste i køen | Ikke startet |
| In progress | Under arbeid | Pågår |
| In review | Ute til gjennomgang eller kommentarer | Pågår |
| Done | Ferdig, oppgaven er lukket | Ferdig |

**Felles nivå** brukes når status rapporteres på tvers av brett. Et brett kan legge til egne steg, så lenge det er bestemt hvilket felles nivå steget hører til. Proposed var et slikt eget steg på Project 5 til oktober 2026. Nå er det med i malen og på alle brettene.

**Ready** trengs når flere velger oppgaver fra en felles kø. Et brett som ikke trenger steget, lar kolonnen stå tom.

**Én mal.** Til oktober 2026 fantes også malen Enkel, uten Ready og In review. Den ble lagt bort fordi to maler gled fra hverandre. Den er tatt vare på som Project 11 «[REFERENCE] Simple board», for å kunne teste at felles nivå virker på tvers av brett med ulike steg ([solution-task-management#22](https://github.com/samt-x/solution-task-management/issues/22)).

| Felt | Innhold | |
|---|---|---|
| Responsible | Den som eier oppgaven. GitHub-brukernavn, ellers fullt navn. Aldri e-post, for brettene er offentlige. | Bør fylles ut |
| Priority | High, Medium eller Low | Frivillig |
| Effort | Small (under ett dagsverk), Medium (1–5 dagsverk) eller Large (over 5 dagsverk, vurder å dele opp oppgaven) | Frivillig |
| Estimate (person-days) | Anslag i dagsverk. Summeres automatisk i grupperte visninger, for eksempel per ansvarlig. | Frivillig |
| Start date og Due date | Gjeldende plan. Endres når planen endres. | Frivillig |
| Duration | Hvor lenge oppgaven varer, i arbeidsdager fra start til slutt. Brukes når Start date eller Due date mangler. Ikke det samme som Estimate: en oppgave på to dagsverk kan godt vare i fem arbeidsdager. | Frivillig |
| Comment | Siste statuskommentar, med dato først, for eksempel «23.10: Utkast sendt til Anders». Bare siste kommentar står i feltet. Foreløpig bare på Project 5. | Frivillig |

**Comment har ingen historikk i GitHub.** Skrives feltet over, er forrige kommentar borte fra brettet. Statusen på Project 5 skrives derfor hver time til en fil, og [historikken til fila](https://github.com/samt-x/solution-task-management/commits/main/status/project-5.md) viser tidligere kommentarer og statuser. Se [Oppsett](../oppsett/).

**Faktiske datoer** registrerer GitHub selv: når oppgaven ble opprettet, når den ble flyttet til In progress, og når den ble lukket. Det forutsetter to vaner: flytt kortet til In progress når du begynner, og lukk oppgaven når den er ferdig. [Tidslinjen](../tidslinje/) bruker disse datoene foran Start date og Due date. Egne felt for planlagte og faktiske datoer trengs derfor ikke.

### Blokkert

**Blokkert er ikke et steg.** Oppgaven beholder statusen sin. Hvordan blokkeringen merkes, kommer an på hva den venter på:

| Venter på | Slik merkes det | Forsvinner |
|---|---|---|
| En annen oppgave, også i et annet repo | **Mark as blocked by** under Relationships i issuet. Skriv hvorfor under overskriften Avhengigheter. | Av seg selv når oppgaven det ventes på, lukkes |
| Noe utenfor GitHub, for eksempel et svar, en avtale eller en person | Merkelappen **blocked**. Skriv i en kommentar hva den venter på. | Når du fjerner merkelappen, så husk det når hindringen er borte |

Bruk ikke begge for samme hindring. Da er det to steder å holde ved like. Blir hindringen utenfor GitHub en egen oppgave, bytt merkelappen ut med «Blocked by».

Søk på tvers av repoene: **label:blocked** finner det som venter på noe utenfor GitHub, **is:blocked** det som venter på en annen oppgave. Bare «Blocked by» gir piler i [tidslinjen](../tidslinje/).

## Ansvar

- **Responsible**: én person som eier oppgaven, angitt med GitHub-brukernavn, ellers fullt navn
- **Assignees**: alle som jobber med oppgaven, både den ansvarlige og bidragsyterne. Da får de varsler ved endringer, og oppgaven vises under «Assigned to me». Eierskapet står i Responsible, ikke i Assignees.
- Saker i Proposed tildeles ikke, se [Innspill og løsningsforslag](#innspill-og-løsningsforslag).

## Hvem behandler pull requests

Hvert repo har én eier for pull requests (PR), oftest et team. Når en PR åpnes, ber GitHub selv eieren om review, og alle i teamet får e-post, også de som ikke følger repoet. Det står i fila `.github/CODEOWNERS` i hvert repo.

- **PR-en går til dem som kan vurdere endringen.** Fagrepoer går til fagteamet, tekniske og plattformnære repoer til løsningsteamet, og bare prosjektstyring og administrasjon til kjerneteamet. Kjerneteamet skal ikke samle opp alt som mangler eier.
- **Fellesinnhold** som alle deltakere kan redigere, går til redaksjonen (`samt-bu-editorial`), som behandler innspill og sender dem videre.
- **Eierteamet må ha Write på repoet.** Ellers ignorerer GitHub linja uten å si fra.
- Repoer for orgen som helhet står foreløpig på én person.

Tabellen under er **kilden**: CODEOWNERS-filene skrives fra den av et skript, se [Teknisk dokumentasjon](../teknisk-dokumentasjon/#codeowners). Endre tabellen, ikke filene. Nytt repo → ny rad.

| Repo | Eier |
|---|---|
| `samt-bu-docs`, `samt-bu-drafts`, `samt-bu-files`, `samt-bu-needs`, `content-insight` | `samt-bu-editorial` |
| `samt-bu-governance`, `samt-bu-portfolio`, `samt-bu-intern-admin`, `samt-bu-common-tasks` | `samt-bu-core-team` |
| `samt-bu-pilot-1` | `samt-bu-pilot-1` |
| `samt-bu-pilot-2` | `samt-bu-pilot-2` |
| `samt-bu-pilot-3` | `samt-bu-pilot-3` |
| `samt-bu-pilot-4` | `samt-bu-pilot-4` |
| `samt-bu-pilot-5` | `samt-bu-pilot-5` |
| `samt-bu-pilot-6` | `samt-bu-pilot-6` |
| `samt-bu-pilot-7` | `samt-bu-pilot-7` |
| `samt-bu-pilot-8` | `samt-bu-pilot-8` |
| `samt-bu-pilot-9` | `samt-bu-pilot-9` |
| `samt-bu-pilot-10` | `samt-bu-pilot-10` |
| `team-architecture`, `samt-bu-architecture` | `samt-bu-architecture` |
| `team-semantics`, `information-models` | `samt-bu-information-models` |
| `content-legal`, `samt-bu-legal` | `samt-bu-legal` |
| `samt-bu-market-engagement` | `samt-bu-market` |
| `samt-bu-archi-models`, `kode-archiscripts` | `samt-bu-archimate` |
| `solution-samt-bu-docs`, `hugo-theme-samt-bu` | `solution-samt-bu-docs` |
| `solution-task-management`, `solution-task-management-examples`, `.github` | `solution-task-management` |
| `samt-x-workspace`, `samt-x.github.io` | `@erikhag1git` |

Se [solution-task-management#46](https://github.com/samt-x/solution-task-management/issues/46).

## Spor for administrative endringer

Endringer i repoer, brett, merkelapper og rutiner får en chore-oppgave som beskriver hva, hvorfor og resultatet. Den legges i repoet endringen gjelder. Sletting skal alltid ha et slikt spor før den gjøres.

## Navn og topics på repoer

**Navn.** Repoer for prosjektspesifikk oppgavestyring eller klart prosjektspesifikt innhold får prosjektprefikset, her `samt-bu-`. Repoer som skal leve videre etter prosjektet (`scope-shared`), får typen som prefiks, det samme ordet som i topicene under: `solution-` for løsninger og `content-` for innhold, for eksempel `content-legal`. Pilotene, utkastene og markedsdialogen er også innhold, men de tilhører prosjektet og har derfor `samt-bu-`. Eksisterende navn endres bare når de sier noe feil, og da etter avtale med dem som bruker repoet. `team-architecture` og `team-semantics` er eldre navn fra før regelen og blir stående inntil videre. Se [solution-task-management#51](https://github.com/samt-x/solution-task-management/issues/51).

**Topics.** Hva et repo er, vises med topics, som kan endres når som helst. De står på repoets forside og kan søkes fram i orgen (f.eks. `topic:pilot`). Topics er offentlige for offentlige repoer.

| Dimensjon | Verdier | Betyr |
|---|---|---|
| Prosjekt | `project-samt-bu` | Brukes i eller tilhører prosjektet. Et repo kan ha flere. |
| Levetid | `scope-project`, `scope-shared` | Tilhører prosjektet, eller er ment å leve videre etter det, i nye team og prosjekter |
| Type | `content`, `tasks`, `models`, `code`, `files`, `site`, `platform`, `solution`, `admin`, `pilot`, `examples` | Hva repoet inneholder. Flere kan stå sammen. |

Et nytt repo får topics når det opprettes. Mangler `scope-*`, er levetiden ikke avklart ennå. Skillet mellom prosjektspesifikt og varig er grunnen til at arkitektur og semantikk har innhold og oppgaver i hvert sitt repo, mens pilotene har begge deler i ett. Se [solution-task-management#31](https://github.com/samt-x/solution-task-management/issues/31). Navn, rettigheter og sjekkliste for en ny pilot står under [Nytt delprosjekt](../oppsett/#nytt-delprosjekt) i Oppsett.

## Oppgaver og framdrift

Hvert delprosjekt med eget brett skal ha en side som heter **Oppgaver og framdrift** (engelsk Tasks and progress) i sitt innholdsrepo, siste side i delprosjektets meny. Siden har samme innhold overalt: en kort innledning med lenke til brettet, og [tidslinjen](../tidslinje/) for brettet, uten underkapitler. Innledningen sier at tidslinjen genereres fra GitHub som master og oppdateres løpende (med inntil ca. en times forsinkelse). Ordlyden holder også om oppdateringen blir hyppigere eller hendelsesstyrt. Fra 2. desember 2026 er tabellen over de faste visningene på brettet tatt bort, fordi brettet viser dem selv. Da finner leserne oppgavene på samme måte i alle delprosjekter, og den som eier innholdet, eier også siden. Retningen står fortsatt på delprosjektets egne sider (for eksempel Veikart), statusen på GitHub.

Navnet er ikke «Oppgavestyring», fordi det er navnet på løsningen. Oversikten over alle brettene står under Styring → Oppgaver og oppfølging.

Prøvd først for Project 5 og Project 18, og tatt i bruk for alle brettene 2. november 2026 ([solution-task-management#32](https://github.com/samt-x/solution-task-management/issues/32)). Listen over sidene står på [Tidslinje](../tidslinje/#hvor-figuren-brukes). Nytt brett: se [Teknisk dokumentasjon](../teknisk-dokumentasjon/#tidslinje-med-avhengigheter).

## Eksempler i dokumentasjonen

Issues og brett som bare skal vise hvordan løsningen virker, er eksempler, ikke oppgaver. De ligger i et eget repo med navnet til løsningen og `-examples`, for eksempel [solution-task-management-examples](https://github.com/samt-x/solution-task-management-examples), på et eget brett med «[EXAMPLE]» først i navnet.

- Hvert eksempel begynner med «Eksempel, ikke en oppgave» og sier hvor det brukes.
- Repoet får topic `examples` og holdes utenfor samlebrettet.
- Eksemplene får en merkelapp per situasjon de viser, for eksempel `example/sub-issues`, så dokumentasjonen kan vise hver situasjon for seg. Et eksempel kan ha flere.
- Eksemplene står så lenge dokumentasjonen bruker dem, og vedlikeholdes sammen med den. Datoer kan følge dagens dato, se [Teknisk dokumentasjon](../teknisk-dokumentasjon/#eksempelbrettet).
- Lag ikke eksempler i et repo med ekte oppgaver. Der ser de ut som arbeid som skal gjøres.

Se [solution-task-management#40](https://github.com/samt-x/solution-task-management/issues/40).

## Skrivetips

- Når du skriver om en oppgave uten å ville lenke til den, sett nummeret i kodeformat. Ellers blir det en lenke, og omtalen havner i tidslinjen til den oppgaven.
- Skriv «Project 5», ikke nummertegn foran tallet, av samme grunn.
- Unngå @-omtale med mindre personen skal varsles. En omtale melder personen på hele tråden framover.

## Åpne spørsmål

Ett spørsmål avgjøres ikke av praksisen alene, og er lagt fram for arkitekturgruppa: [Hvem følger med på oppgaver som krysser arkitektur og piloter?](https://github.com/SAMT-X/solution-task-management/issues/1) Svar kan gis i saken, i Teams eller på arkitekturmøtet.

Malene ble innført i oktober 2026, se [Oppsett](../oppsett/). Brettene som fantes fra før, ble lagt over på malene i [M2 Malene tatt i bruk](https://github.com/samt-x/solution-task-management/issues/6).
