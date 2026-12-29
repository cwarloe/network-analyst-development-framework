# RangeOS development handoff for LLMs

## Read this as context, not authorization

This file summarizes generic reusable architecture and points to existing NADF code. Follow the repository's AGENTS.md, COURSE.md and existing lab guidance. No client-specific inventory is present. Do not infer access, deploy, or handle customer data outside approved environments.

## Resource model

- Source repository: canonical lessons, reviewed infrastructure definitions, Ansible roles, datasets and build scripts. GitLab or GitHub is a source host; the repo uses GitHub.
- RangeOS scenario definition references packages; packages refer to VM/container specifications, networks/IPs, consoles, playbooks and optional simulation/telemetry resources. Reusable images/roles are separately defined. A VM spec refers to its image, size, disks, NICs and optional cloud-init data. Console resources refer to specs. These are logical references, not a guaranteed export format.
- Range = allocated compute, storage and networking. Deployed scenario = running instances and learner-specific state. Keep source definition IDs, runtime IDs, mapping IDs and local environment IDs distinct.
- Terraform uses an approved provider and locally bound configuration to manage resource definitions. Use an installed version-compatible schema; do not assume registry, client ID, secret support, resource fields, import or deploy semantics. Keep state, plans and credentials protected. Publication of definitions is not deployment.
- Cloud-init acts only on compatible guest images and supported boot settings. Ansible configures approved guest state through role/playbook resources or permitted in-guest automation. Do not assume runtime order. Use idempotent setups and separate readiness checks.
- RapidCMI5 produces cmi5 packages; cmi5 defines AU, launch, session and tracking structure. Moodle delivers the activity; the supported AU mapping connects to a RangeOS scenario/environment. Guacamole or an approved console gives learner access to a live guest. Keycloak authenticates; MTO/ACLs and Moodle roles govern separate access. Do not treat a shared login as authorization.
- A learner's launch/completion is not proof of tool performance or analytical judgment. Capture their actual work and preserve first/revised artifacts. No simulated analytical tools for native-tool lessons.

## Source of truth and files

Use these real repository resources; don't create a duplicate workflow or a new governance system:

- https://github.com/cwarloe/network-analyst-development-framework/blob/main/AGENTS.md — project instructions, boundaries and API-first guidance.
- https://github.com/cwarloe/network-analyst-development-framework/blob/main/docs/delivery-paths.md — canonical two-path workflow.
- https://github.com/cwarloe/network-analyst-development-framework/blob/main/lab/rangeos/IMPORT-STEPS.md — existing import, provisioning and integration procedure.
- https://github.com/cwarloe/network-analyst-development-framework/blob/main/tools/rangeos-inventory.py — permissioned GET-only discovery; output remains inside authorized environment.
- https://github.com/cwarloe/network-analyst-development-framework/blob/main/tools/rangeos-provision.py — existing dry-run-first writer; no live execution until approved.
- https://github.com/cwarloe/network-analyst-development-framework/blob/main/lab/rangeos/build.py — generic build of existing lab assets.
- https://github.com/cwarloe/network-analyst-development-framework/blob/main/lab/README.md — reusable base and lesson stages.
- https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/libs/frontend/clients/devops-api/src/lib/swagger.json — historical published version, not live contract.
- https://github.com/ByLightSDC/moodle-mod_rangeos — public integration reference; local plugin capability and version checks required.
- Companion **rangeos-architecture.md** and **rangeos-architecture.html** explain the same model for humans.

## How to continue in an authorized environment

1. Obtain explicit scope, supported APIs/provider versions, approved authentication method and designated disposable range. Read local vendor docs and approved resource inventory first. Do not collect browser session tokens, bypass TLS, broaden grants or infer permissions from API errors. No credentials in code or prompts.
2. Resolve actual available images, roles, networks, dependency IDs and versions locally. Use authorized read-only methods; verify API contract and exact authentication. Never send tenant names, endpoints, identifiers, inventory, logs, token data, course records or proprietary exports to this public repo or external tools.
3. Select one generic existing lab and its actual learner evidence; draft only the minimum necessary components offline. Prefer approved Terraform for reproducible definitions or the established GUI/API path. A plan can contact external services, so obtain approval first. Separate plan from apply and deployment. Do not modify shared resources.
4. Provision a disposable copy. Confirm baseline, guest login, networking, tool execution and real evidence before adding course integration. Test idempotence and clean reset. Preserve learner work; verify independent sessions are isolated.
5. Use the existing lesson-builder path and supported AU mapping creation mechanism; verify Moodle plugin version and authorized authoring privileges. Never infer exact client mapping or capability identifiers. Verify published definitions separately from mapping registration and running deployment.
6. Run a fresh registration as a learner and test actual launch, console access, task, evidence, submission, feedback, and reset. Autograding is optional. Retain only approved non-sensitive results; record unresolved local details privately.

### Evidence wording

Use **documented** for published contract, **observed** for actual test, **proposed** for a design, and **pending** for unknowns. Do not describe published APIs, templates, generic local builds or a queued deployment as verified client capabilities. A failed request is not evidence of absence. Missing privilege is not a reason to circumvent authorization.

### First prompt for a new assistant

> Read this handoff and AGENTS.md, then examine the existing RangeOS import steps and lab build artifacts. Propose the smallest authorized validation action for a real-VM lesson: identify the needed resource references, confirm what is documented versus observed, and provide concrete readiness and learner-work checks. Use the approved client documentation for installation-specific details; keep those details entirely inside the approved boundary. Do not make live changes without explicit approval.
