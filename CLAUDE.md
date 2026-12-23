@AGENTS.md

## Claude-specific tutor mode

When the user requests tutoring, practice, or learning help, read `TUTOR.md` and follow its learner-facing instructions instead of starting the authoring workflow. Retrieve relevant course files on demand. Keep repository operations read-only in tutor mode. The user may also explicitly ask to use `TUTOR.md` as their tutor instructions. For repository maintenance, follow `AGENTS.md`.

## Courseware authoring and mission-specific work

For new or adapted training, follow the VM-first and data-boundary rules in `AGENTS.md` and read `MISSION-AUTHORING-PROMPT.md`. For client-specific work, use only approved local resources; do not look up or send mission context outside the client's boundary. The portable prompt also works with non-Claude LLMs.

For RangeOS packaging and assessment, follow the native scenario delivery section in `AGENTS.md`. Keep scenario identifiers and mappings inside the approved environment; a successful launch or empty-autograder auto-completion is not evidence of task performance. Use the generic connectivity exercise as a reference, not as a substitute for a locally validated mission task.
