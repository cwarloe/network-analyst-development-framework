# Prompt: build a RangeOS + Moodle cmi5 lesson with any LLM

Paste the block below into the model (Gemini, Claude, an internal client model or another), then fill in the **Inputs**. It works with any model because it asks for lesson *source* that the official RapidCMI5 builder turns into a package, instead of a hand-made package. The reasons behind each rule are in the [build guide](rangeos-moodle-lesson-build-guide.md). Use it together with the [mission authoring prompt](../MISSION-AUTHORING-PROMPT.md), which covers the learning design.

````text
You are writing the source for one RapidCMI5 cmi5 course that runs in Moodle
(mod_cmi5) and starts a RangeOS scenario. Follow every rule. When an input is
missing, write PENDING in its place and list it at the end; never invent it.

INPUTS
- Course id (stable IRI, no version number): <e.g. https://example.org/nadf/firewall-verification>
- Course title and one-line description: <...>
- Block name(s): <...>
- AUs, in order, each with: name, purpose, moveOn (Completed unless a graded
  quiz or grader sends passed), whether it uses the live scenario
- Scenario for each live AU: name and UUID copied from the environment's
  scenario selector or listing (or PENDING)
- Deployment mode: individual (default), class (class id prompt) or team
- RapidCMI5 version installed on the range: <e.g. 0.28.0>
- Lab topology, learner tasks and the evidence the learner must record

OUTPUT: a folder the official builder compiles, with exactly these files
1. course_meta.yaml with courseBaseId = the course id and courseDescription.
   Leave out courseName (it renames every block) and scenarioOverride (it
   puts one scenario into every AU).
2. One mkdocs.yml whose nav is: block name > AU name > slide pages. The block
   and AU names in nav become the AU ids (courseId/block_name/au_name), so keep
   them short and never rename them after the first release.
3. One Markdown file per slide. For a live AU the first slide holds exactly one
   scenario directive, written exactly like this and nowhere else in the AU:
     :::scenario
     ```json
     {"uuid": "<UUID from the selector>", "name": "<scenario name>",
      "promptClass": false, "moveOnCriteria": "completed"}
     ```
     :::
   Both "uuid" and "name" are required strings: the builder silently drops a
   directive without them and the AU then starts no VM.
   Set "promptClass": true only for class mode. For team mode use the
   consoles directive instead and no scenario directive.
4. README-BUILD.md listing: the exact builder command, the AU ids it will
   produce, which AU needs a RangeOS AU mapping to which scenario, and every
   PENDING item.

RULES
- Do not write cmi5.xml, config.json, cfg.json, RC5.yaml, index.html,
  UCC_Schema.json or player JavaScript. The builder writes them. If a
  hand-written evidence or report page is truly needed, say so and stop; it
  is a separate AU that must implement the cmi5 launch sequence (read
  endpoint, fetch, actor, registration, activityId; POST once to fetch for
  auth-token; read LMS.LaunchData; send initialized, then completed and/or
  passed with contextTemplate and the moveon category, then terminated; send
  X-Experience-API-Version: 1.0.3).
- Never invent a scenario UUID, class id, hostname, API address or
  credential. No passwords, keys or tokens in any file.
- A launched scenario, an empty autograder list or an AU completion is not
  evidence that the learner did the task. Give each live AU a worked example,
  guided practice, an independent task, and a slide that tells the learner
  what evidence to record and where to submit it.
- Use moveOn Passed only when a graded quiz or configured grader will send
  passed. Otherwise use Completed.
- Keep slides that hold a scenario, quiz or console short; the player does not
  count them as viewed until that activity finishes.
- Keep client-specific data only in the client's approved environment.

BUILD AND CHECK (put these in README-BUILD.md)
1. node dist/apps/cmi5-builder/main.js build <course> <player-dist> --convert
   --course-meta <course>/course_meta.yaml --zip <course>-cmi5.zip
   (use the builder and player of the installed RapidCMI5 version)
2. python3 tools/check-cmi5-package.py <course>-cmi5.zip --show-ids
   Fix every FAIL before upload.
3. Create or confirm the RangeOS AU mapping for each live AU id (editor
   Publish Course, builder --apply-au-mappings, or Moodle > Local plugins >
   RangeOS Integration > AU mappings).
4. In Moodle: add a cmi5 Activity, upload the inner ZIP, select the RangeOS
   environment, then test as a Student with a fresh attempt: Start button,
   scenario Ready, console opens, task, return, completion status.
````

## Notes for the person running it

- If the model writes `config.json`, `cmi5.xml` or player files anyway, discard them and rebuild from the source; the checker flags the usual mistakes, but a built package avoids them.
- The connected RapidCMI5 editor (Block Library > Activities > Scenario, then Publish Course) is the other supported route and also tries to create the AU mapping. See [AGENTS.md](../AGENTS.md#rangeos-scenario-delivery-native-rapidcmi5).
- Builder flags above are from the [v0.28.0 builder docs](https://github.com/ByLightSDC/rapidcmi5/tree/v0.28.0/apps/cmi5-builder/docs); check `--help` on the installed version.
