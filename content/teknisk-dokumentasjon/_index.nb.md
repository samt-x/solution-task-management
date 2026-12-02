---
id: 1d9f85e6-8f58-41b1-8eea-45815cfc56cc
title: "Teknisk dokumentasjon"
linkTitle: "Teknisk dokumentasjon"
weight: 40
lastmod: 2026-12-02T21:50:21+01:00
last_editor: Erik Hagen

---

Denne siden er for den som administrerer brettene. Den samler det vi har lært om hva GitHub Projects kan og ikke kan, og fellene i brukergrensesnittet.

## Hva som kan gjøres med skript

GitHub Projects kan styres gjennom GitHubs programmeringsgrensesnitt (GraphQL). Det krever en nøkkel med tilgang til prosjekter.

**Kan:**

- Opprette og endre felt
- Endre navn på valg i et felt uten å miste verdiene, når valgets id tas med
- Opprette visninger og endre navn, filter og synlige felt
- Kopiere et brett, for eksempel fra malen
- Koble et brett til et repo
- Flytte issues mellom repoer

**Kan ikke:**

- Sette gruppering («Column by»), og heller ikke sortering
- Bestemme rekkefølgen på kolonnene i en visning. Synlige felt kan velges, men et nytt felt havner alltid til høyre og må dras på plass i nettleseren.
- Endre automatiske regler (workflows). De kan bare leses, og filteret i en regel er usynlig.

Det som ikke kan gjøres med skript, må gjøres i nettleseren.

## Feller i brukergrensesnittet

- **Endringer i en visning er ulagret** til du trykker «Save changes». Rett under står «Save changes to new view», som lager en ny visning i stedet.
- **Automatiske regler må redigeres med Edit og lagres med Save.** Lagres Auto-add uten at filteret endres, lagres standardfilteret, som også tar med pull requests.
- **Rekkefølgen på valg i programmeringsgrensesnittet** sier ingenting om rekkefølgen på kolonnene i nettleseren.

## Samlebrettet: app og nøkkel

Workflowen som fyller samlebrettet (Project 12), logger inn som GitHub-appen **SAMT-BU Task sync**, ikke som en person. Appen eies av organisasjonen og er installert på alle repoene.

| | |
|---|---|
| Tilganger | Lese issues og metadata. Lese og skrive organisasjonsprosjekter. Lese medlemmene i organisasjonen (fra november 2026, for [Bidragsytere utenfor orgen](#bidragsytere-utenfor-orgen)). Ingen tilgang til kode. |
| Nøkkel | Privat nøkkel som repo-secret `TASK_SYNC_PRIVATE_KEY` i solution-task-management. Appens Client ID står i workflowen. En kopi av nøkkelen ligger i Bitwarden hos prosjektlederen. |
| Token | Lages på nytt ved hver kjøring og varer i én time. |
| Kjøring | Bare etter tidsplan og manuelt, aldri fra pull requests. Secrets sendes ikke til workflows fra forks. |

**Risiko:** Lekker nøkkelen, kan den brukes til å endre eller slette brett i organisasjonen, men ikke kode eller issues. Den kan også vise hvem som er medlem, også dem som har valgt å skjule medlemskapet. Brettene kan bygges opp igjen fra issuene, men statuser og felt kan gå tapt. Sannsynligheten er lav, fordi nøkkelen bare finnes i GitHub-secreten og i Bitwarden.

**Ved mistanke om lekkasje:** Gå til appens side under organisasjonens Settings → Developer settings → GitHub Apps → SAMT-BU Task sync → Credentials → Key pairs. Lag en ny nøkkel, legg den inn i secreten og i Bitwarden, og slett den gamle.

**Samlebrettet skal ikke ha automatiske regler.** Auto-close og andre regler som skriver, er slått av. Endringer gjort for hånd på samlebrettet overskrives ved neste kjøring.

## Øyeblikksbilde av status

Workflowen [Snapshot status](https://github.com/samt-x/solution-task-management/actions/workflows/snapshot-status.yml) kjører skriptet .github/scripts/snapshot-status.py hver time og ved manuell kjøring. Skriptet leser brettene i PROJECTS og skriver én Markdown-tabell per brett til status/. Workflowen committer bare når fila er endret, og meldingen har [skip ci], så docs ikke bygges på nytt. Fila har ingen tidsstempel; commit-datoen er tidspunktet.

Skriptet bruker samme app og nøkkel som samlebrettet, men bare til å lese brettene. Commiten gjøres med workflowens egen token (GITHUB_TOKEN), som bare gjelder dette repoet. Skriptet kan også kjøres lokalt med gh auth token.

Bakgrunn: [solution-task-management#15](https://github.com/samt-x/solution-task-management/issues/15).

## Tidslinje med avhengigheter

Workflowen [Timeline](https://github.com/samt-x/solution-task-management/actions/workflows/timeline.yml) kjører skriptet .github/scripts/timeline.py hver time og ved manuell kjøring. Skriptet leser brettene i PROJECTS (alle oppgavebrettene for delprosjektene og eksempelbrettet Project 20, ikke samlebrettet, porteføljen eller malene): status, Start date, Due date, Duration, statushistorikken og avhengighetene («Blocked by») på hvert issue. Det tegner én SVG per brett og språk til content/tidslinje/. Eksempelet vises på siden [Tidslinje](../tidslinje/), og de ekte brettene på siden Oppgaver og framdrift i delprosjektet som eier brettet. Sidene limer figurene rett inn med shortcoden inline-svg i temaet, så lenker og verktøytips virker. Ligger figuren på en annen side, får shortcoden stien dit som andre argument: inline-svg "project-5-nb.svg" "/prosjektleveranser/loesninger/samhandlingsplattform/oppgavestyring/tidslinje". Figurene lages dermed ett sted, og workflowen skriver ikke til andre repoer. Nytt brett: legg det inn i PROJECTS og lag siden Oppgaver og framdrift, se [Konvensjoner](../konvensjoner/#oppgaver-og-framdrift). Et vanlig bilde ville slått dem av. Id-ene i figuren har brettnummeret i seg, og for eksemplene også situasjonen, så flere figurer på samme side ikke kolliderer.

**Pilene.** GitHubs avhengigheter har ingen egne felt. Skriptet bygger derfor verktøytipset på pila av tre kilder: «Blocked by» (om pila finnes), hendelsen BlockedByAddedEvent i issuets tidslinje (hvem som koblet og når), og overskriften Avhengigheter i brødteksten til issuet som venter (hvorfor). Overskriften leses av funksjonen describe: punktlinjer som begynner med en issue-henvisning (#35, samt-x/samt-bu-pilot-6#12, samt-bu-pilot-6#12 eller full lenke). Står en henvisning der uten tilsvarende «Blocked by», tegnes ingen pil, men det kommer et varsel under figuren. Koblingen i GitHub er altså master, og teksten beskriver den bare. Slakk og overlapp regnes i arbeidsdager mellom slutt og start.

**Datoene.** Alle oppgavene på brettet tegnes. Funksjonen plan finner start og slutt for hver oppgave, i rekkefølgen som står på siden [Tidslinje](../tidslinje/#hvor-datoene-kommer-fra). Det som har skjedd, hentes fra hendelsene ProjectV2ItemStatusChangedEvent i issuets tidslinje, filtrert på brettet (første endring til In progress eller In review, siste endring til Done), og fra closedAt. Tidspunktene regnes om til maskinens tidssone. Duration er et tallfelt i arbeidsdager på alle oppgavebrettene (ikke porteføljen), fra november 2026. Uten Duration antas DEFAULT_DAYS (5). Start regnet fra avhengighetene går rekursivt gjennom oppgavene det ventes på, med vern mot avhengigheter i ring. Oppgaver på andre brett regnes ikke med. Stolpen har tre utseender: lys med kant når begge datoene er satt eller har skjedd, stiplet når en av dem er beregnet, og mørk over for det som har skjedd. Sen start (late_s) er en start fra Start date, eller regnet med en Duration noen har satt, som er passert uten at oppgaven er startet. Den gir gul kant og strek. Planlagt slutt (planned) er Due date, eller start pluss en Duration noen har satt. For åpne oppgaver regnes en prognose (f): faktisk start, ellers den seneste av i dag, Start date og dagen etter at oppgavene det ventes på er ventet ferdige, pluss varigheten (Duration, ellers arbeidsdagene fra Start date til Due date). Er f etter planned, fylles delen etter fristen rød, helt rød til i dag og lys etter. Pilene og avhengighetene bruker f, så forsinkelser forplanter seg. Lukkede oppgaver skilles på stateReason: COMPLETED gir ✓, NOT_PLANNED og DUPLICATE (DROPPED) gir ✕ og skravert stolpe uten mørk del. Shortcoden inline-svg viser figuren i full størrelse i en ramme som rulles begge veier, med en verktøylinje for zoom (− / + / 100 % / Tilpass bredden, og Ctrl + musehjul over figuren), dra med musa (flyttes musa mer enn 5 piksler, svelges klikket, så lenkene ikke åpnes) og en lenke til SVG-fila alene. Brett i NO_HISTORY (eksempelbrettet) leser Start date og Due date som det som har skjedd for oppgaver som er startet eller ferdige, fordi datoene flyttes hver uke.

**Vinduet.** Klikk på en issue-lenke i figuren fanges av partials/issue-popup.html i temaet, som inline-svg tar med. Det henter issuet fra GitHubs REST-API med Accept: application/vnd.github.html+json og viser body_html, GitHubs egen rensede gjengivelse. GitHub kan ikke vises i en iframe. Innloggede brukere bruker sin token (getStoredToken), andre er uten token (cirka 60 oppslag i timen per IP). Svar lagres i minnet så lenge siden er åpen. Pilene har class tl-dep, og da vises verktøytipset øverst i vinduet. Vinduet kan flyttes (pointer-hendelser på tittellinjen) og endres i størrelse (CSS resize). Det lukkes med Esc, × eller klikk utenfor vinduet på noe som ikke er klikkbart (lenke, knapp, skjemafelt). Klikket teller bare når musa også gikk ned utenfor vinduet, så en flytting eller endring av størrelse som slippes utenfor, lukker det ikke.

**Sub-issues, filter og Mine oppgaver** ([solution-task-management#44](https://github.com/samt-x/solution-task-management/issues/44)). Skriptet henter også parent, subIssuesSummary (completed, total) og assignees for hvert issue, og feltet Responsible (enkeltvalg med GitHub-brukernavn som valg). Funksjonen summarize gir hver oppgave depth og kids (sub-issuene på brettet). En forelder med barn på brettet får start, slutt og prognose fra barna (de dypeste regnes først) og ingen egne forsinkelser, og tegnes som en klamme: fargen fra forelderens status (COLORS), mørk fylling for det som har skjedd (funksjonen worked: periodene fra started til ended, eller til i dag, for sub-issuene nedover i treet, uten avbrutte, slått sammen når de møtes; et hull betyr at ingen var i arbeid; framdriften fra subIssuesSummary står bare som tekst), rød kant når is_late gjelder for minst ett barn, grå når forelderen er lukket og skravert når den er avbrutt (DROPPED). Funksjonen order legger barna rett under forelderen. Figuren får data-attributter som skriptet i shortcoden inline-svg bruker: svg har data-tl, data-tl-top og data-tl-rowh; hver rad er en gruppe g.tl-row med data-key, data-parent, data-y (opprinnelig y), data-state (open, done eller dropped), data-late og data-people (assignees og Responsible); pilene har data-from, data-to, data-x1 og data-x2. Stripene (tl-stripe), helgene (tl-vh), de loddrette strekene (tl-vy2) og alt under radene (tl-foot) tilpasses antallet synlige rader. Ved folding og filter flytter skriptet de synlige radene med transform, tegner pilene på nytt med samme regel som timeline.py, og endrer høyden på figuren. Knappene ▾/▸ (g.tl-fold) har display="none" i fila og vises først av skriptet, så figuren uten JavaScript, og «Åpne figuren i nytt vindu», er som før. Mine oppgaver vises bare når localStorage har samt-bu-gh-user (satt ved innlogging på docs), og sammenligner uten hensyn til store og små bokstaver.

**Tegnforklaringen og eksempler per situasjon** ([solution-task-management#45](https://github.com/samt-x/solution-task-management/issues/45)). Mens figuren tegnes, samler skriptet det som faktisk er tegnet (mengden used: piler, ringer, ⛔, mørk, lys og stiplet del, sen start, rødt etter fristen, ✓, ✕, klammer, ▾/▸ og, når en oppgave har assignee eller Responsible, gul for Mine oppgaver). Tegnforklaringen viser bare dette, i fast rekkefølge. Høyden avhenger av tegnforklaringen, så toppen av SVG-en legges til sist. For brett i EXAMPLES (eksempelbrettet) lages i tillegg én figur per merkelapp som begynner med example/, for eksempel example/sub-issues → content/tidslinje/example-sub-issues-nb.svg, med bare eksemplene som har merkelappen. Et eksempel kan ha flere merkelapper. Oppgaver det ventes på, men som ikke har merkelappen, er ikke med i figuren: pila mangler, ⛔ står fortsatt, og verktøytipset sier «ikke i figuren». Merkelappene hentes med labels i den samme spørringen.

Figuren har dagens dato, og endres derfor minst én gang i døgnet. Workflowen committer bare når en figur er endret. Commits fra github-actions[bot] utløser ikke Trigger rebuild, så workflowen ber selv samt-bu-docs bygge på nytt, med org-secreten DOCS_REBUILD_TOKEN. Lesingen bruker samme app som samlebrettet.

Lokalt: kjør skriptet med gh auth token. --out skriver figurene til en annen mappe, --data leser oppgavene fra en JSON-fil i stedet for API-et, og --today setter dagens dato. Avhengigheter kan bare settes i GitHub eller via REST (repos/…/issues/N/dependencies/blocked_by), ikke med gh før versjon 2.94.

Bakgrunn: [solution-task-management#32](https://github.com/samt-x/solution-task-management/issues/32).

## Eksempelbrettet

Eksemplene som brukes i dokumentasjonen, ligger i repoet [solution-task-management-examples](https://github.com/samt-x/solution-task-management-examples) og på [Project 20](https://github.com/orgs/samt-x/projects/20) «[EXAMPLE] Timeline». Repoet står i EXCLUDE i sync-all-tasks.py, så eksemplene kommer ikke på samlebrettet.

**Datoene følger dagens dato.** Før tidslinjen tegnes, kjører Timeline skriptet .github/scripts/example-dates.py. Det leser .github/scripts/example-dates.json, som har start og frist per issue i dager fra mandag denne uka (null = ingen dato), og eventuelt Duration som tredje tall, og skriver Start date, Due date og Duration på brettet med appens token. Lørdag og søndag regnes til neste uke, ellers ville pågående eksempler ha passert fristen i helgen. Bare felt som avviker, skrives, så datoene endres én gang i uka. Brettet er fortsatt master, og figuren og brettet viser det samme. Status, avhengigheter og beskrivelser settes i GitHub som ellers. --dry-run viser hva som ville blitt endret.

**Nytt eksempel:** lag issuet i eksempelrepoet med linjen «Eksempel, ikke en oppgave» først, legg det på brettet, gi det merkelappen for situasjonen (example/…), og legg inn nummeret med forskyvninger i example-dates.json. **Ny situasjon:** lag merkelappen example/<situasjon> i eksempelrepoet, gi eksemplene den, og legg et underkapittel med inline-svg "example-<situasjon>-nb.svg" (og -en) under Eksempler på siden Tidslinje. Figuren kommer ved neste kjøring. Bakgrunn: [solution-task-management#40](https://github.com/samt-x/solution-task-management/issues/40).

## Bidragsytere utenfor orgen

Skriptet .github/scripts/outside-contributors.py finner kontoer som har laget en PR, et issue, en kommentar eller en review i et offentlig repo i samt-x, uten å være medlem av orgen eller ha tilgang til repoet (authorAssociation OWNER, MEMBER eller COLLABORATOR). Boter og Eriks testkontoer (IGNORE) er ikke med. Workflowen Sync All tasks kjører det hver time med --update, og holder da issuet «Bidragsytere utenfor orgen (N)» i solution-task-management oppdatert ([solution-task-management#50](https://github.com/samt-x/solution-task-management/issues/50)). N er antallet til vurdering. Uten --update skrives bare lista ut. Det brukes ved sesjonsstart i Claude Code (outside-contributors.sh i workspace-roten).

**Avkrysning er tilstanden.** Den som har vurdert en konto, krysser den av i issuet. Skriptet leser avkrysningene og flytter kontoen til Vurdert, så den ikke dukker opp igjen. Kontoer som blir medlemmer, forsvinner fra lista. Issuet endres bare når lista er endret. Ny konto til vurdering gir en kommentar, så de som følger issuet, får varsel. Issuet har bare login og lenker til bidragene, som alt er offentlige. Navn og firma hører hjemme i medlemslista, som er privat.

**Lesingen bruker appen,** fordi den kan lese medlemmene. Uten den tilgangen skjuler GitHub private medlemskap også i authorAssociation, og alle med privat medlemskap ser ut som om de er utenfor orgen. Skriptet stopper derfor uten å skrive når tokenen ikke ser noen medlemmer. Issuet skrives med workflowens egen token (GITHUB_TOKEN).

Arbeidsflyten for å vurdere og gi tilgang: [solution-task-management#49](https://github.com/samt-x/solution-task-management/issues/49).

## CODEOWNERS

Skriptet .github/scripts/codeowners.py skriver .github/CODEOWNERS i alle repoene i orgen. Kilden er tabellen under «Hvem behandler pull requests» på [Konvensjoner](../konvensjoner/#hvem-behandler-pull-requests) (den norske sida). Hver fil har én linje, `*` og eieren, og en merknad om at fila er generert.

- Uten argument viser skriptet hva som ville blitt endret, og skriver ingenting. Med --apply skriver det filene som er ulike, gjennom API-et, med [skip ci] i commit-meldingen, så modulrepoene ikke starter et nytt docs-bygg.
- Det melder avvik: repoer i orgen som mangler i tabellen, repoer i tabellen som ikke finnes, og eiere uten Write på repoet. GitHub ignorerer en eier uten Write uten å si fra, så skriptet hopper over den linja.
- Etterpå kan GitHubs egen kontroll leses per repo: `gh api repos/samt-x/<repo>/codeowners/errors`. Den skal gi en tom liste.
- Write som et team har arvet fra foreldreteamet (`samt-bu-alle`), teller. Det gjelder blant annet redaksjonen på `samt-bu-needs` og `content-insight`.

Skriptet kjøres foreløpig for hånd (fra Claude Code) når tabellen endres. Det trenger Contents write på alle repoene, og det har ikke appen som workflowene bruker. Tatt i bruk 15. november 2026 ([solution-task-management#46](https://github.com/samt-x/solution-task-management/issues/46)).

## Nytt delprosjekt: programmene

To programmer i .github/scripts/delprosjekt/ setter opp et nytt delprosjekt etter reglene under [Nytt delprosjekt](../oppsett/#nytt-delprosjekt) i Oppsett. Brukt første gang for Pilot 10 i desember 2026 ([solution-task-management#56](https://github.com/samt-x/solution-task-management/issues/56)).

| Fil | Hva den gjør |
|---|---|
| felles.py | Felles kode: profilene (navn, topics, tilganger, mal, sti på docs), kall mot gh, og rapporten |
| opprett.py | Repo, brett, porteføljekort, innhold og registreringer |
| rettigheter.py | Team, medlemmer og tilganger |
| delprosjekter/pilot-N.toml | Spesifikasjonen for ett delprosjekt: nummer, type, kortnavn, titler og ingress på norsk og engelsk, fase, eier og medlemmer med rolle. Bare GitHub-brukernavn, ingen e-post |

**Kjøring.** Fra workspace-roten: `py -I solution-task-management/.github/scripts/delprosjekt/opprett.py pilot-10`. Uten --apply vises bare hva som ville blitt gjort. Hvert steg sjekker først hva som finnes, og hopper over det. Programmene kan derfor kjøres på nytt etter en feil, og en ny tørrkjøring etter --apply skal vise bare FINNES. Rapporten bruker FINNES, LAGES (tørrkjøring), LAGET, FEIL, GUI (gjøres i nettleseren), OBS, AVVIK (mer tilgang enn profilen) og EIER (krever eier av orgen, se under).

**Rekkefølgen.** Programmene kjører stegene i én fast rekkefølge, men det er få faste krav. Figuren viser hva som må komme før hva, og hvem som gjør stegene. En heltrukken pil betyr at steget til høyre feiler eller ikke kan gjøres før steget til venstre er ferdig. Pekeren over et steg eller en pil viser forklaringen, og et klikk på et steg framhever det det venter på og det det gjør mulig. Sporet øverst (repo, brett, innhold, push) gir sidene på docs. Sporet nederst (team, medlemmer, tilganger) gir rettighetene, og de to møtes først i CODEOWNERS. Eieren holder bare igjen sidene ett sted: docs-nøkkelen før push. Figuren lages av .github/scripts/delprosjekt/avhengigheter.py, som må oppdateres når programmene endres.

{{< inline-svg "delprosjekt-avhengigheter-nb.svg" >}}

**opprett.py** har stegene repo, secret, brett, kort, innhold, registrering og gui. --bare repo,brett velger steg.

- **repo:** offentlig repo med README og topics.
- **secret:** gir repoet tilgang til org-secreten DOCS_REBUILD_TOKEN, som får samt-bu-docs til å bygge på nytt når repoet endres. Med en vanlig token kan ikke tilgangen leses, så programmet ser i stedet om workflowen trigger-docs-rebuild har gått grønt.
- **brett:** kopi av malen (Project 7), koblet til repoet, offentlig og med beskrivelse.
- **kort:** porteføljekort i samt-bu-portfolio på Project 13, med Category, Status og Owner.
- **innhold:** kloner repoet, skriver go.mod, README og startsidene (forside, Om pilot N, Oppgaver og framdrift), kopierer .github fra forbildet (samt-bu-pilot-7) med reponavnet byttet, og committer. Det pushes først når secret-steget er gjort, ellers feiler første bygg av docs. Kjør da `--bare innhold` på nytt etterpå.
- **registrering:** skriver i de lokale klonene av samt-bu-docs (hugo.toml, hugo.yml, translations.yml), timeline.py (PROJECTS), Konvensjoner (CODEOWNERS-raden) og Oppsett (tabellen øverst). Endringene committes for hånd etter git diff. Den engelske Konvensjoner-sida har ikke én rad per pilot, og meldes som OBS.
- **gui:** sjekkliste for det som ikke kan gjøres med skript.

**rettigheter.py** lager pilotteamet under samt-bu-alle (lukket), legger inn medlemmene med rolle, gir teamene tilgang til repoet etter profilen og gir pilotteamet Write på brettet. Kontoer utenfor orgen inviteres gjennom teamet. En invitasjon som venter på svar, regnes som FINNES og sendes ikke på nytt. Har den feil rolle (invitasjoner fra GUI blir alltid member), går rolleendringen til eier. For hver invitasjon viser programmet en OBS-linje med datoen og fristen (sju dager), som påminnelse om å si fra til personen selv med lenke til [Deltakere og tilgang](/styring/deltakere-og-tilgang/#bli-med-i-arbeidet), slik [Administrere medlemmer og tilgang](/prosjektleveranser/loesninger/samhandlingsplattform/samt-bu-docs/teknisk-dokumentasjon/medlemmer-og-tilgang/) sier. GitHub varsler bare på e-post, ofte til en privat adresse. Det sjekker også at medlemmene står i medlemslista i samt-bu-intern-admin. --sjekk REPO kontrollerer bare tilgangen til et eksisterende repo mot profilen. --fjern tar bort medlemmer og tilganger som ikke står i spesifikasjonen. Uten --fjern meldes de bare som AVVIK. Alle team på et repo kan bare listes med admin, så med en vanlig token sjekkes bare teamene i profilen.

**Hvem kan kjøre hva.** Orgen er på gratisplanen, så det finnes ingen roller mellom medlem og eier. Et medlem kan opprette repo og blir admin på det, og kan da sette topics og gi team tilgang. Brett, porteføljekort, innhold og registreringer krever Write i de berørte repoene. Å opprette team, invitere nye personer og gi repoet tilgang til org-secreten krever eier.

**Gjør det du kan, be om resten** (fra desember 2026, [solution-task-management#57](https://github.com/samt-x/solution-task-management/issues/57)). Alle kan kjøre programmene med sin egen innlogging. Ingen trenger en annens token. Stegene som kan kreve eier (repo, secret, team, medlemmer og invitasjoner), prøves. Repoet er med fordi en finkornet token uten Administration på orgen får 403, selv om medlemmer har lov til å opprette repoer. Finnes ikke repoet, stopper opprett.py etter forespørselen, og resten tas ved neste kjøring. Lykkes de, er de gjort. Mangler rettigheten, blir de EIER i rapporten og samles i én forespørsel: et issue «Eier-steg for samt-bu-pilot-N (nytt delprosjekt)» i det private repoet samt-bu-intern-admin, med type Task og tildelt eieren som står i felles.py (EIER_MOTTAKERE). Issuet har en avkrysningsliste og kommandoene en eier kjører i et admin-vindu. Kjøres programmene på nytt, oppdateres det samme issuet, og steg som er krysset av, regnes som gjort. Har den som kjører ikke tilgang til samt-bu-intern-admin, skrives forespørselen ut, og må sendes til en eier på annen måte. Tørrkjøringen viser om den som kjører er eier, og --som-medlem viser hvordan det blir for et vanlig medlem.

**Gjøres i nettleseren:**

- Auto-add på brettet. Det finnes ikke noe API for automatiske regler, og malen har feil repo og et ugyldig filter i regelen, så begge må settes.
- Nye valg i Owner på Project 13, når eieren ikke er et valg fra før.

Valgene i Responsible på brettet kan settes med API så lenge brettet er tomt (updateProjectV2Field gir nye id-er til alle valgene).

**Etterpå:** codeowners.py --apply når teamet finnes, kjør Timeline for hånd, og legg delprosjektet inn i lista på siden [Tidslinje](../tidslinje/).

## Planlagte kjøringer

Tre workflows i solution-task-management kjører etter tidsplan:

| Workflow | Når | Hva den oppdaterer |
|---|---|---|
| [Sync All tasks](https://github.com/samt-x/solution-task-management/actions/workflows/sync-all-tasks.yml) | 17 minutter over hver time | Samlebrettet (Project 12) og issuet Bidragsytere utenfor orgen |
| [Timeline](https://github.com/samt-x/solution-task-management/actions/workflows/timeline.yml) | 17 minutter over hver time | Tidslinjene på docs, og datoene på eksempelbrettet |
| [Snapshot status](https://github.com/samt-x/solution-task-management/actions/workflows/snapshot-status.yml) | 47 minutter over hver time | Statushistorikken i status/ |

**Motoren er GitHub Actions.** Tidsplanen står som schedule med cron i hver workflow. GitHub starter kjøringen på sine egne maskiner, så det trengs ingen server hos oss. Alle tre kan også kjøres for hånd med «Run workflow». GitHub garanterer ikke tidspunktet: kjøringer kan bli forsinket når det er travelt hos GitHub, og en sjelden gang falle bort. Derfor brukes ikke hel time.

**Faste skript, ikke KI.** Workflowene kjører Python-skript som følger reglene som er beskrevet her og på siden [Tidslinje](../tidslinje/). Ingen KI vurderer noe underveis. Et tilfelle ingen har tenkt på, får derfor enten et svar etter reglene, som alltid har en siste utvei (for eksempel start i dag og én uke antatt varighet), eller så stopper skriptet med en feil. Da committes ingenting, og det forrige resultatet blir stående. Datoen under tidslinjen viser når figuren ble laget.

**Feil meldes som issue.** Siste steg i hver workflow kjører skriptet .github/scripts/workflow-alert.py. Feiler et steg, lager det issuet «Workflow failed: <navn>» med typen Problem og lenke til kjøringen. Issuet havner på Project 18 med Auto-add. Feiler workflowen igjen, kommer det en kommentar på det samme issuet. Neste vellykkede kjøring lukker det, med en kommentar. Skriptet bruker workflowens egen token (GITHUB_TOKEN med issues: write). Timeline har valget test_failure ved manuell kjøring, som feiler med vilje, så varslingen kan testes ([solution-task-management#41](https://github.com/samt-x/solution-task-management/issues/41) var testen).

**Tidsplanen kan bli slått av.** GitHub slår av planlagte workflows i offentlige repoer etter 60 dager uten aktivitet i repoet. Da kjører ingenting, og ingen feil meldes. Timeline og Snapshot status committer selv minst én gang i døgnet, så så lenge de virker, er det aktivitet. Er en workflow slått av, slås den på igjen under Actions → workflowen → «Enable workflow». Risikoen følges opp i [solution-task-management#42](https://github.com/samt-x/solution-task-management/issues/42).

## Flytte oppgaver mellom repoer

Når et issue flyttes til et annet repo, beholder det kommentarer og historikk, og blir stående på brettene det var på. Det får nytt nummer i det nye repoet. Gamle lenker sendes videre.

Merkelapper som ikke finnes i det nye repoet, faller bort.

## Nytt brett

For et nytt delprosjekt gjør opprett.py dette (se [Nytt delprosjekt: programmene](#nytt-delprosjekt-programmene)). For hånd:

1. Kopier malen (Project 7) eller et eksisterende brett
2. Gi det navnet «SAMT-BU» etterfulgt av arbeidsområdet
3. Koble det til repoet
4. Slå på Auto-add med filteret is:issue is:open, og sjekk at regelen er lagret
5. Opprett et chore-issue som spor
