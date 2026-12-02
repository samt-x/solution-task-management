---
id: 71a9801d-c1a0-4795-8c69-e935427a0b03
title: "Conventions"
linkTitle: "Conventions"
weight: 30
lastmod: 2026-12-02T02:27:43+01:00
last_editor: Erik Hagen

---

**Current practice from October 2026, open to adjustment.** The conventions build on the practice in solution-samt-bu-docs, which has worked well. One question remains open for the architecture group, see the bottom of the page.

## One task, one place

1. **One owner per task.** The task is created where the responsibility lies, see [User guide](../brukerveiledning/). We do not copy tasks between repositories.
2. **Link instead of copy.** If the task affects another area, link to it in a comment. GitHub shows the connection in both tasks.
3. **Waits for, or part of?** If a task waits for another, for example an architecture task waiting for a deliverable from a pilot, they are linked with «Blocked by», see [Blocked](#blocked) and [User guide](../brukerveiledning/#dependencies-between-tasks). If the other task is part of this one, it is added as a sub-issue, and progress is shown on the board. Both work across repositories.

The reason is that status and other fields are stored per board. If the same task is on two boards, it gets two statuses that soon diverge.

## The task on GitHub, the content on docs

**Each piece of information has one master.** Other places show it or link to it, but never copy it by hand. There is then never any doubt about where a change should be made, and no copy can drift out of sync.

| Information | Master | On docs |
|---|---|---|
| Status, responsible, deadline, type, progress | GitHub: the task and the fields on the board | Shown generated or as a link, never written by hand |
| The task itself: what, who, done when | The text of the task on GitHub | Can be shown, and eventually edited, but is always saved on GitHub |
| Content: plans, descriptions, assessments, results, decision text | Docs, in Norwegian and English | Is the master. The task links here in the field «Gjelder». |

1. **The task is short:** what to do, who does it and when it is done.
2. **Discussion may take place in the task,** but what is decided is moved to the page. The closing comment points to the page.
3. **Language:** the text of the task is written in one language, and that original is the master. The other language version on docs will be machine translated, marked «machine translated» and never edited by hand. Errors are corrected in the original. The translation is planned ([solution-task-management#30](https://github.com/samt-x/solution-task-management/issues/30)). Until it is in place, the text is shown in the original language.
4. **A generated view on docs** is a snapshot from the latest build. The link to GitHub is what counts.

See [solution-task-management#29](https://github.com/samt-x/solution-task-management/issues/29).

## Type and labels

**The type says what the issue is. The status says where it is in the flow.** Each issue has one type (issue type), and the types apply to all repositories in the organisation. The type should still be correct when the issue is done. That is why there is no type for «suggestion» or «input». That something is proposed and not yet considered is shown by the status Proposed.

| Type | Used for |
|---|---|
| Task | Something to be done – most things, including follow-up, exploration and investigation |
| Solution proposal | A proposed solution to be assessed, usually together with other proposals in a larger task |
| Question | Something that needs an answer |
| Decision | Something that requires a decision. Say what and by whom. |
| Risk | A risk or concern that should be assessed |
| Problem | Something that is wrong now: a tool that does not work, an error in content or a model, reasoning that does not hold, a contradiction between sources, or something in the way we work. What may go wrong is a Risk. The type was called Bug until October 2026. |

Labels come in addition to the type, and an issue can have several:

| Label | Used for |
|---|---|
| blocked | Waiting for something outside GitHub, see [Blocked](#blocked) |
| chore | Management and maintenance of repositories, boards and routines |
| future | Not now, but a candidate later |

The labels task, decision and question were used as types before the types arrived (October 2026). They have been replaced by the types and no longer exist. The same goes for GitHub's default labels bug, enhancement, duplicate, invalid and wontfix: the types and the close reasons (below) do the same job, so they were deleted everywhere they had not been used. bug and enhancement remain on older issues in the solution repositories, but are not to be used on new ones. Labels for topics are on hold. Instead, an issue can link to what it concerns (a page, a case, an element in the model) in the field «Gjelder» in the forms, see [samt-bu-architecture#35](https://github.com/samt-x/samt-bu-architecture/issues/35).

## Input and solution proposals

1. **Input is an issue in Proposed**, of any type. Whoever handles the input moves it to To do, or closes it.
2. **No assignment in Proposed.** Assignees are set only when the issue has been considered. The submitter can suggest who should look at it with an @-mention, in the forms' field «Forslag til hvem som bør se på dette» or in the text, for example «Suggestion: @name looks at this». They then get one notification and can follow the thread, without the issue appearing in their task lists as if they had agreed to it.
3. **Solution proposals are linked to the assessment.** When a solution proposal is taken into the work of assessing solutions, it is added as a sub-issue under the larger task. This shows in both directions where the proposal belongs, and the larger task shows how many proposals have been assessed.

## Closing

An issue can be closed from any status, also directly from Proposed. Always choose the right reason when closing, and write a short comment on why.

| Reason in GitHub | Used when | Icon |
|---|---|---|
| Completed | The issue is done. For a solution proposal: assessed and taken forward. | Purple check mark |
| Not planned | The issue is rejected, aborted or cancelled. The comment says which and why. | Grey circle with a slash |
| Duplicate | The issue already exists. Link to the other one. | Grey |

All closed issues end up in Done on the board. The reason is shown by the icon on the card, and you can search for it with «reason:completed» or «reason:"not planned"».

## Fixed headings in the description

- **Background** – why this is needed, what triggered it
- **What to do** – concretely
- **Done when** – what must be in place
- **Related** – links to other tasks, pages or documents (optional)
- **Avhengigheter** (dependencies) – one line per task this one waits for, with why, e.g. «- #35: needs legal clarification of consent» (optional). The link itself is set with «Mark as blocked by» under Relationships; the text only describes it. The text is shown on the arrow in the [timeline](../tidslinje/), and a line without a link gives a warning there.

For decisions also: **Alternatives** and **Recommendation**. The decision itself is written in the closing comment and recorded in the decision log on docs.samt-bu.no.

## Status and fields on the boards

Every board is based on the Standard template. The names in GitHub are in English, so the boards work for all readers. The table explains them.

| Status | Meaning | Shared level |
|---|---|---|
| Proposed | Suggested, not yet considered. Input starts here, see [Input and solution proposals](#input-and-solution-proposals). | Not started |
| To do | Agreed, but not started | Not started |
| Ready | Clarified and ready to start, next in line | Not started |
| In progress | Being worked on | In progress |
| In review | Out for review or comments | In progress |
| Done | Completed, the task is closed | Done |

**The shared level** is used when status is reported across boards. A board may add its own steps, as long as it is decided which shared level the step belongs to. Proposed was such a step on Project 5 until October 2026. It is now part of the template and on all boards.

**Ready** is needed when several people pick tasks from a shared queue. A board that does not need the step leaves the column empty.

**One template.** Until October 2026 there was also a Simple template, without Ready and In review. It was retired because two templates drifted apart. It is kept as Project 11 «[REFERENCE] Simple board», to be able to test that the shared level works across boards with different steps ([solution-task-management#22](https://github.com/samt-x/solution-task-management/issues/22)).

| Field | Content | |
|---|---|---|
| Responsible | The person who owns the task. GitHub username, otherwise full name. Never an email address, since the boards are public. | Should be filled in |
| Priority | High, Medium or Low | Optional |
| Effort | Small (less than one person-day), Medium (1–5 person-days) or Large (more than 5 person-days, consider splitting the task) | Optional |
| Estimate (person-days) | Estimate in person-days. Summed automatically in grouped views, for example per responsible person. | Optional |
| Start date and Due date | The current plan. Changed when the plan changes. | Optional |
| Duration | How long the task lasts, in working days from start to end. Used when Start date or Due date is missing. Not the same as Estimate: a task of two person-days may well last five working days. | Optional |
| Comment | The latest status comment, dated first, for example «23.10: Draft sent to Anders». Only the latest comment is kept in the field. Only on Project 5 for now. | Optional |

**Comment has no history in GitHub.** When the field is overwritten, the previous comment is gone from the board. The status of Project 5 is therefore written to a file every hour, and the [history of that file](https://github.com/samt-x/solution-task-management/commits/main/status/project-5.md) shows earlier comments and statuses. See [Setup](/en/prosjektleveranser/loesninger/samhandlingsplattform/oppgavestyring/oppsett/).

**Actual dates** are recorded by GitHub itself: when the task was created, when it was moved to In progress, and when it was closed. This relies on two habits: move the card to In progress when you start, and close the task when it is done. The [timeline](../tidslinje/) uses these dates ahead of Start date and Due date. Separate fields for planned and actual dates are therefore not needed.

### Blocked

**Blocked is not a step.** The task keeps its status. How the block is marked depends on what it is waiting for:

| Waiting for | How to mark it | Goes away |
|---|---|---|
| Another task, also in another repository | **Mark as blocked by** under Relationships in the issue. Say why under the heading Avhengigheter (dependencies). | By itself when the task being waited for is closed |
| Something outside GitHub, for example an answer, an agreement or a person | The label **blocked**. Say in a comment what it is waiting for. | When you remove the label, so remember to do it when the obstacle is gone |

Do not use both for the same obstacle. That gives two places to keep up to date. If the obstacle outside GitHub becomes a task of its own, replace the label with «Blocked by».

Searching across the repositories: **label:blocked** finds what waits for something outside GitHub, **is:blocked** what waits for another task. Only «Blocked by» gives arrows in the [timeline](../tidslinje/).

## Responsibility

- **Responsible**: one person who owns the task, given as GitHub username, otherwise full name
- **Assignees**: everyone working on the task, both the owner and contributors. They then get notifications of changes, and the task appears under «Assigned to me». Ownership is in Responsible, not in Assignees.
- Issues in Proposed are not assigned, see [Input and solution proposals](#input-and-solution-proposals).

## Who handles pull requests

Each repository has one owner for pull requests (PRs), usually a team. When a PR is opened, GitHub itself requests a review from the owner, and everyone in the team gets an email, also those who do not watch the repository. This is set in the file `.github/CODEOWNERS` in each repository.

- **The PR goes to those who can assess the change.** Subject repositories go to the subject team, technical and platform repositories to the solution team, and only project governance and administration to the core team. The core team should not collect everything that lacks an owner.
- **Shared content** that all participants can edit goes to the editorial team (`samt-bu-editorial`), which handles input and passes it on.
- **The owning team must have Write on the repository.** Otherwise GitHub ignores the line without saying so.
- Repositories for the organisation as a whole are assigned to one person for now.

The table below is the **source**: the CODEOWNERS files are written from it by a script, see [Technical documentation](../teknisk-dokumentasjon/#codeowners). Change the table, not the files. New repository → new row. The script reads the Norwegian version of this page.

| Repository | Owner |
|---|---|
| `samt-bu-docs`, `samt-bu-drafts`, `samt-bu-files`, `samt-bu-needs`, `content-insight` | `samt-bu-editorial` |
| `samt-bu-governance`, `samt-bu-portfolio`, `samt-bu-intern-admin`, `samt-bu-common-tasks` | `samt-bu-core-team` |
| `samt-bu-pilot-1` … `samt-bu-pilot-10` | `samt-bu-pilot-1` … `samt-bu-pilot-10` (one team per pilot) |
| `team-architecture`, `samt-bu-architecture` | `samt-bu-architecture` |
| `team-semantics`, `information-models` | `samt-bu-information-models` |
| `content-legal`, `samt-bu-legal` | `samt-bu-legal` |
| `samt-bu-market-engagement` | `samt-bu-market` |
| `samt-bu-archi-models`, `kode-archiscripts` | `samt-bu-archimate` |
| `solution-samt-bu-docs`, `hugo-theme-samt-bu` | `solution-samt-bu-docs` |
| `solution-task-management`, `solution-task-management-examples`, `.github` | `solution-task-management` |
| `samt-x-workspace`, `samt-x.github.io` | `@erikhag1git` |

See [solution-task-management#46](https://github.com/samt-x/solution-task-management/issues/46).

## Trace for administrative changes

Changes to repositories, boards, labels and routines get a chore task describing what, why and the outcome. It goes in the repository the change concerns. Deletion must always have such a trace before it is carried out.

## Repository names and topics

**Names.** Repositories for project-specific task management or clearly project-specific content get the project prefix, here `samt-bu-`. Repositories meant to live on after the project (`scope-shared`) get the type as prefix, the same word as in the topics below: `solution-` for solutions and `content-` for content, for example `content-legal`. The pilots, the drafts and the market dialogue are content too, but they belong to the project and therefore have `samt-bu-`. Existing names are changed only when they say something wrong, and then by agreement with those who use the repository. `team-architecture` and `team-semantics` are older names from before the rule and stay as they are for now. See [solution-task-management#51](https://github.com/samt-x/solution-task-management/issues/51).

**Topics.** What a repository is, is shown with topics, which can be changed at any time. They appear on the repository's front page and can be searched across the organisation (e.g. `topic:pilot`). Topics are public for public repositories.

| Dimension | Values | Meaning |
|---|---|---|
| Project | `project-samt-bu` | Used in or belongs to the project. A repository can have several. |
| Lifetime | `scope-project`, `scope-shared` | Belongs to the project, or is meant to live on after it, in new teams and projects |
| Type | `content`, `tasks`, `models`, `code`, `files`, `site`, `platform`, `solution`, `admin`, `pilot`, `examples` | What the repository contains. Several can be combined. |

A new repository gets topics when it is created. If `scope-*` is missing, the lifetime has not been settled yet. The distinction between project-specific and lasting is why architecture and semantics have content and tasks in separate repositories, while the pilots have both in one. See [solution-task-management#31](https://github.com/samt-x/solution-task-management/issues/31). Names, permissions and a checklist for a new pilot are under [New sub-project](/en/prosjektleveranser/loesninger/samhandlingsplattform/oppgavestyring/oppsett/#new-sub-project) in Set-up.

## Tasks and progress

Each sub-project with a board of its own shall have a page called **Oppgaver og framdrift** (English Tasks and progress) in its content repository, as the last page in the sub-project's menu. The page has the same content everywhere: a short introduction with a link to the board, and the [timeline](../tidslinje/) for the board, without subsections. The introduction says that the timeline is generated from GitHub as the master and updated continuously (with a delay of up to about an hour). The wording still holds if updates become more frequent or event-driven. From 2 December 2026 the table of the board's standard views has been removed, because the board shows them itself. Readers then find the tasks the same way in every sub-project, and whoever owns the content also owns the page. The direction is still described on the sub-project's own pages (for example Roadmap), the status on GitHub.

The name is not «Oppgavestyring» (task management), because that is the name of the solution. The overview of all the boards is under Governance → Tasks and follow-up.

Tried first for Project 5 and Project 18, and put into use for all boards on 2 November 2026 ([solution-task-management#32](https://github.com/samt-x/solution-task-management/issues/32)). The list of pages is on [Timeline](../tidslinje/#where-the-chart-is-used). New board: see [Technical documentation](../teknisk-dokumentasjon/#timeline-with-dependencies).

## Examples in the documentation

Issues and boards that only show how the solution works are examples, not tasks. They live in a repository of their own named after the solution plus `-examples`, for example [solution-task-management-examples](https://github.com/samt-x/solution-task-management-examples), on a board of their own with «[EXAMPLE]» at the start of its name.

- Each example starts with «Eksempel, ikke en oppgave» (example, not a task) and says where it is used.
- The repository gets the topic `examples` and is kept out of the aggregate board.
- The examples get one label per situation they show, for example `example/sub-issues`, so the documentation can show each situation on its own. An example can have several.
- The examples stay as long as the documentation uses them, and are maintained together with it. Dates can follow today's date, see [Technical documentation](../teknisk-dokumentasjon/#the-example-board).
- Do not create examples in a repository with real tasks. There they look like work to be done.

See [solution-task-management#40](https://github.com/samt-x/solution-task-management/issues/40).

## Writing tips

- When you write about a task without wanting to link to it, put the number in code format. Otherwise it becomes a link, and the mention appears in that task's timeline.
- Write «Project 5», not a hash sign before the number, for the same reason.
- Avoid @-mentions unless the person should be notified. A mention subscribes the person to the whole thread from then on.

## Open questions

One question is not settled by the practice alone, and has been put to the architecture group: [Who keeps track of tasks that cross architecture and pilots?](https://github.com/SAMT-X/solution-task-management/issues/1) Answers can be given in the issue, in Teams or at the architecture meeting.

The templates were introduced in October 2026, see [Setup](/en/prosjektleveranser/loesninger/samhandlingsplattform/oppgavestyring/oppsett/). The boards that existed before were moved over to the templates in [M2 Templates in use](https://github.com/samt-x/solution-task-management/issues/6).
