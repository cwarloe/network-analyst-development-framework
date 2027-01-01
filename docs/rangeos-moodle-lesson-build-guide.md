# Building RangeOS + Moodle cmi5 lessons that launch: lessons learned

For anyone, person or LLM, who builds a cmi5 lesson that runs in Moodle and opens a RangeOS VM. It explains the chain a lesson has to pass through, where LLM-built lessons have broken, and how to check a package before upload. The [LLM build prompt](llm-lesson-build-prompt.md) turns this into instructions any model can follow, and [`tools/check-cmi5-package.py`](../tools/check-cmi5-package.py) runs the offline checks.

Each finding is marked:

- **Documented**: read in By Light's published source ([mod_cmi5](https://github.com/ByLightSDC/moodle-mod_cmi5), [local_rangeos](https://github.com/ByLightSDC/moodle-mod_rangeos), [RapidCMI5](https://github.com/ByLightSDC/rapidcmi5), read January 2027; the player findings were also checked in the compiled v0.28.0 player) or the [cmi5 specification](https://github.com/AICC/CMI-5_Spec_Current). Installed versions can differ: check yours.
- **Verified in the repo**: NADF's own builds and tests show it.
- **Inferred**: reasoned from the above, not yet seen on a range.

No step here has been watched end to end on a live range from this repo. [RANGEOS-MOODLE-LABS.md](../lab/rangeos/RANGEOS-MOODLE-LABS.md) covers lab design and commissioning; this page covers the package and the launch.

## Gate 1: the Start button

Nothing else matters until a Student sees **Start**. No scenario or VM is reachable without it. In Moodle's cmi5 activity (mod_cmi5) the button is missing for only these reasons:

| Cause | What you see | How to check before upload | Basis |
|---|---|---|---|
| The account lacks `mod/cmi5:launch`: only the Student role has it by default | The AU list shows, but no button in any row | Test with a Student account, not a teacher or manager | Documented (`db/access.php`, `view.php`) |
| `cmi5.xml` is not at the ZIP root (the folder was zipped, or the outer download wrapper was uploaded) | Upload fails: "cmi5.xml not found in the package" | `check-cmi5-package.py` P1 | Verified with mod_cmi5's own parser |
| `<au>` elements sit inside `<course>` or another wrapper | "No assignable units found in this package" | P3 | Verified with mod_cmi5's own parser |
| Namespace-prefixed elements (`<cmi5:au>`) | Upload fails: "Missing course element" | P2 | Verified with mod_cmi5's own parser |
| Every AU is already satisfied | The top card says the course is done; rows say Review | Use a fresh registration | Documented |
| The ZIP was added as a File, SCORM package or Moodle plugin instead of a cmi5 Activity | No cmi5 page at all | Add Activity > cmi5 | Inferred |

Two of these can be tested with Moodle's real parser before upload: `php tools/mod-cmi5-parse.php <mod_cmi5 checkout>/classes/cmi5_package.php package.zip` prints how many Start buttons Moodle will show. Test gate 1 with the smallest package that can pass it, then gate 2 (the VM), then the real lesson.

## The launch chain

A learner sees a working lab only if every link holds. When one breaks, the learner usually sees the same thing: no button, or a lesson with no console.

| # | Step | Owner | What must be true | Basis |
|---|---|---|---|---|
| 1 | Moodle reads the package | mod_cmi5 | `cmi5.xml` at the ZIP root; `<courseStructure>` with a `<course id>`; each `<au>` has an id and a `<url>` | Documented |
| 2 | Moodle shows **Start** | mod_cmi5 | The user holds `mod/cmi5:launch`. By default only the **Student** role has it, so a teacher or manager account sees the AU list with no button | Documented |
| 3 | Moodle launches the AU | mod_cmi5 | The AU `url` file exists. Moodle adds `endpoint`, `fetch`, `actor` (the learner's email), `registration`, `activityId` to the URL | Documented |
| 4 | The AU starts its cmi5 session | AU | POST once to `fetch` for the `auth-token`, read the `LMS.LaunchData` state, send `initialized` | Documented |
| 5 | The player loads its files | RapidCMI5 player | `./config.json` (the slides and AU settings), `./cfg.json`, `../RC5.yaml`, and the shared `main.*.js` the AU `index.html` points to | Documented |
| 6 | The player finds RangeOS | Player + Moodle | RangeOS addresses come from `launchParameters`, which the Moodle RangeOS environment supplies as the activity's launch profile. `cfg.json` is the fallback (the entry whose `url` appears in the Moodle address, else `default`) | Documented |
| 7 | The player decides it has a scenario | Player | `config.json` has a top-level `rangeosScenarioUUID` or `rangeosScenarioName`. A `:::scenario` block inside a slide is not enough on its own | Documented |
| 8 | RangeOS deploys the VM | RangeOS | The player POSTs to `/v1/cmi5/scenarios` with the cmi5 token. RangeOS picks the scenario from an **AU mapping** keyed on the exact AU id | Documented (player side); inferred (server side) |
| 9 | Consoles appear | Player | A deployed scenario and console credentials come back. Until then the console buttons stay hidden; the player retries 5 times and then shows the error | Documented |
| 10 | The learner finishes | Player / AU + Moodle | The AU sends `completed` and/or `passed` as `moveOn` needs, then `terminated` | Documented |

## What went wrong, and what to do instead

### 1. The package was written by hand instead of built

Most failures trace to files an LLM wrote that the official builder would have written for it: a missing `cfg.json`, a scenario only in a slide, an AU id that no mapping uses, player paths that point nowhere.

**Do:** write only the lesson source (Markdown slides and `course_meta.yaml`) and run the official RapidCMI5 builder pinned to the version installed on the range, as the [DNS course workflow](../.github/workflows/rapidcmi5-dns-course.yml) does. **Verified in the repo:** the DNS and transport packages build this way in CI and pass the repo's ZIP checks. Never copy a player folder from one build into another; the Palo Alto package's `UCC_Schema.json` still names the DNS pilot, which shows it was assembled from another build.

### 2. No Start button in Moodle

Check in this order:

1. **Role.** Test with a Student account. `mod/cmi5:launch` is granted to students only (documented, mod_cmi5 `db/access.php`). An admin sees it; an editing teacher does not.
2. **Package shape.** `cmi5.xml` must be at the root, not inside a folder. Upload the inner cmi5 ZIP, not a GitHub artifact wrapper (documented, mod_cmi5 reads `tempdir/cmi5.xml` only; verified in the repo, the workflows say so).
3. **Where the AUs sit.** Put `<au>` elements directly under `<courseStructure>` or inside `<block>`, never inside `<course>` or another wrapper, and use unprefixed names (`<au>`, not `<cmi5:au>`). Otherwise Moodle says "No assignable units found in this package" or rejects the file (verified: mod_cmi5's own parser run on test copies of the Palo Alto zip).
4. **AUs.** At least one `<au>` with an id, title and existing `url`. Once every AU is satisfied the "next" card is replaced by "course satisfied", but each row keeps its Review button (documented).

### 3. The lesson opens but no VM or console

1. **Scenario fields.** `config.json` needs top-level `rangeosScenarioUUID` (and name) equal to the one `:::scenario` block's `uuid`. The builder fills these from the first scenario block, but only when its JSON has both `uuid` and `name` as strings; a block missing either is dropped without an error. A hand-edited `config.json` often lacks these fields (documented, player `AuManager`, builder `generateCourseJson`, `ScenarioContentSchema`).
2. **Real scenario UUID.** Pick it in the connected editor's scenario selector or from the environment's own listing. Never invent one. On publish the editor checks that the UUID exists in that environment (documented).
3. **AU mapping.** RangeOS must map this AU's exact id to the scenario in the same environment. The editor's Publish Course tries to create it; the builder can with `--apply-au-mappings` or `--generate-tf`; Moodle admins can in **Site administration > Plugins > Local plugins > RangeOS Integration**, which also messages admins about unmapped AUs when a package is deployed through RapidCMI5 (documented). Uploading a ZIP straight to Moodle creates no mapping (documented in [AGENTS.md](../AGENTS.md); inferred from the source).
4. **Builder overrides.** In `course_meta.yaml`, `courseName` renames every block to the course name, and `scenarioOverride` puts the same scenario first in every AU. Both change what gets mapped; leave them out of a course with several blocks or only some live AUs (documented, builder `courseOverrides.ts`).
5. **Stable AU ids.** The builder makes each AU id as `courseId/block_name/au_name` (lower case, other characters become `_`). Renaming the course id, a block or an AU changes the id and orphans the mapping. Keep the course id free of version numbers (documented).
6. **Environment.** Select the RangeOS environment on the cmi5 activity. It sets the launch profile that gives the player the right API and Keycloak addresses. Without it the player uses `cfg.json`, which may point at another range (documented).
7. **One mode per AU.** One `:::scenario` (individual or class), or team `:::consoles`, not both. If class mode is on, a class with ready seats must exist for the class id the learner types (documented).

### 4. The learner is stuck on the scenario slide

A slide holding `:::scenario`, `:::quiz`, `:::ctf`, `:::codeRunner` or `:::consoles` does not count as viewed until its activity finishes. If the scenario never starts, the AU never completes (documented). Other slides count after 60 seconds or a scroll to the bottom (`slideDwellSeconds`).

The v0.28.0 scenario player reports completion as soon as it reads an empty autograder list. **Verified in the repo** ([AGENTS.md](../AGENTS.md)): completion can come before any learner action. Treat it as a sign that the lab started, not that the task was done, and collect evidence separately, as the Palo Alto lab does.

### 5. Completion never records, or records too early

- `moveOn` in `cmi5.xml` decides in Moodle. `Passed` needs something that sends `passed` (a graded quiz or a grader); with neither the learner can never finish (documented).
- Player `moveOnCriteria` in `config.json` is lower case (`completed`, `passed`, `completed-and-passed`, `not-applicable`); anything else fails the player's schema check (documented).
- A hand-written AU must send `initialized` first, use `contextTemplate` from `LMS.LaunchData` (it carries the session id), add the moveOn category to `completed`/`passed`, send `terminated` last, and send the `X-Experience-API-Version` header. The `fetch` URL works once per launch (documented, cmi5 spec).

### 6. Edits that do nothing

The player shows the slide text stored in `config.json`, not the `.md` files beside it. Editing a `.md` file in a built package changes nothing; edit the source and rebuild (documented).

## Pass/fail checklist

Run `python3 tools/check-cmi5-package.py package.zip --show-ids` first. It covers the **P**, **R**, **C** and **S** rows; the **M** rows happen on the range.

| ID | Check | Fail means |
|---|---|---|
| P1 | `cmi5.xml` at the ZIP root; inner cmi5 ZIP, not a wrapper | No AUs in Moodle |
| P2 | `cmi5.xml` parses; no namespace prefixes; `<course id>` | Package rejected |
| P3 | AUs directly under `<courseStructure>` or `<block>`; every AU: absolute IRI id, title, `url` that exists, valid `moveOn`, `launchMethod`, `masteryScore` 0 to 1, JSON `launchParameters` | No button, or a broken launch |
| P4 | AU ids unique | Moodle merges AUs |
| P5 | Course id has no version suffix (warning) | Mappings orphaned on each release |
| R2 | Player `index.html` script and style paths exist | Blank page |
| R3 | `config.json`: `auName`, `dirPath`, non-empty `slides`, lower-case `moveOnCriteria` | "Error loading config.json" |
| R4 | `cfg.json` with a `default` location and `DEVOPS_API_URL` | Player cannot reach RangeOS |
| R5 | `../RC5.yaml` exists and parses | "Error loading RC5.yaml" |
| R6 | AU id equals the builder's id; `RC5.yaml` courseId equals `cmi5.xml` (warning) | Editor- or builder-made mappings miss |
| R7 | One scenario block per AU, real UUID, matching top-level `rangeosScenarioUUID`; no team mix | No VM, no console button |
| R8 | Prints the AU id that needs a mapping (info) | |
| R9 | `moveOn` matches `moveOnCriteria`; `Passed` has something that sends passed | Never completes |
| R10 | `.md` matches `config.json` (warning) | Edits not shown |
| R11 | `UCC_Schema.json` matches (warning) | Hand-assembled package |
| C1-C4 | Hand-written AU reads the launch parameters, POSTs to `fetch`, reads `LMS.LaunchData`, sends `initialized` / `completed` or `passed` / `terminated` with context (text search) | No tracking |
| S1, S2 | No secrets; no scripts from other sites (warning) | |
| M1 | cmi5 activity has the RangeOS environment selected | Wrong range or none |
| M2 | AU mapping exists for the exact AU id in that environment | No VM |
| M3 | Tested as a Student | No button seen |
| M4 | Fresh registration after each package change | Old state hides the fix |
| M5 | Class mode: ready class seats exist | "No deployed scenarios found for Class Id" |
| M6 | Scenario Ready, console button shows and opens, task works, learner returns, Moodle status updates | Not yet a working lab |

## The Palo Alto Firewall Live Lab v0.3.0, checked

The package passes every offline check (0 fail, 2 warnings): `cmi5.xml` at the root, both AU ids built the way the builder builds them, scenario UUID in both the slide and `config.json`, `cfg.json`, `RC5.yaml` and the player files in place, `.md` files matching `config.json`, and a hand-written evidence AU that follows the cmi5 launch sequence. The warnings: the course id ends in `/v3`, and `UCC_Schema.json` was copied from the DNS pilot. It is the pattern to copy: one player AU with the scenario and worked, guided and independent steps, and one AU for the learner's evidence. Whether it works on a range still depends on M1 to M6. The checker's full output stays with the package, outside this repo, because it names the range and scenario.

## For client builds

Follow the [two delivery lanes](../AGENTS.md): client lessons are built with the client's approved LLM, builder and repository. This guide, the prompt and the checker hold no client data and can be copied in. Scenario UUIDs, environment addresses and AU mappings stay inside the client's environment.
