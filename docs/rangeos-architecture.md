# RangeOS: how a learning lab is built and delivered

**Purpose:** Explain the moving parts of RangeOS-integrated training to instructors, infrastructure engineers and developers. This is a generic NADF architecture, not an inventory or a tested deployment of any particular customer's installation.

## The two production lanes

```mermaid
flowchart TD
  G["Git repository: versioned source"] --> T["Terraform or approved API: infrastructure definitions"]
  G --> RC["RapidCMI5: author and package instruction"]
  T --> S["RangeOS: scenario definition"]
  S --> P["Packages reference VM specs, networks, consoles and playbooks"]
  P --> D["Authorized deployment to an allocated range"]
  D --> V["Running guest VMs"]
  V --> CI["Cloud-init: supported first-boot setup"]
  V --> AN["Ansible: repeatable guest configuration"]
  CI --> R["Verified lab readiness"]
  AN --> R
  RC --> PK["cmi5 course package: AU structure and tracking"]
  PK --> M["Moodle Workplace: activity and enrollment"]
  S --> MAP["AU-to-scenario mapping"]
  M --> MAP
  MAP --> LA["Authorized learner launch"]
  R --> LA
  LA --> GU["Guacamole or supported console"]
  GU --> WORK["Learner works in real tools"]
  WORK --> E["Evidence and feedback"]
  K["Keycloak: identity"] -.-> M
  K -.-> S
  ACL["RangeOS MTO / ACLs: resource authorization"] -.-> D
  ACL -.-> LA
```

The arrows show logical dependencies, not guaranteed runtime call order. Depending on the product versions and deployment mode, a learner launch may create or attach to a deployment. Verify the actual lifecycle locally. Terraform may create component definitions without creating a running VM. Cloud-init and Ansible are distinct guest-configuration mechanisms; their relative timing must be verified on the installed system.

## What each technology does, using a generic firewall lab as an example

| Resource | Developer supplies | Result | Example | Lifecycle |
|---|---|---|---|---|
| GitLab or GitHub | Text, source, scripts, manifests | Versioned source and approved build artifacts | Lesson Markdown, Terraform HCL, Ansible roles | Author/build |
| Terraform | HCL, approved provider and local bindings | Managed infrastructure definitions and state | Firewall and workstation specs plus network and package references | Author/maintain |
| RangeOS | Published scenario and an allocated range | Runtime instance with VMs and network | Deploy an isolated classroom lab | Publish/deploy/runtime |
| Cloud-init | Supported image and user data | First-boot guest settings | Set approved host identity and network/bootstrap settings | Initial boot |
| Ansible | Roles, variables, guest access, playbooks | Repeatable prepared OS, tools and fixtures | Stage a benign test service and exercise files | Build/provision |
| Guacamole | Authorized console connection | Browser-mediated desktop or terminal | Learner opens workstation console | Runtime access |
| RapidCMI5 | Course source and activities | Publishable cmi5 package; connected editor may register mappings | Firewall worked example and practice | Author/build |
| cmi5 | Course/AU manifest and conforming content | Standardized launch/session and xAPI tracking contract | Identify AU, completion and termination | Package/launch/tracking |
| AU mapping | AU + approved scenario/environment binding | Connection between instruction and lab | Launch the isolated firewall practice scenario | Integration/launch |
| Moodle Workplace | Installed compatible plugins, package and enrollment | Learner-facing course/activity and status | Student opens practice and submits evidence | Delivery |
| Keycloak | Sign-in under approved realm/client and policy | Authenticated identity/token for authorized service | Learner signs in via SSO | Cross-cutting |
| MTO / ACLs | Resource permissions and groups | Allow or deny a scoped action | Student can use the assigned console but not edit shared definitions | Cross-cutting |

cmi5 is a specification, not another VM deployment engine. GitLab is a possible source host; NADF itself uses GitHub. Moodle roles and RangeOS ACLs are separate authorization domains even if they share identity. A Keycloak login alone does not establish access.

## Scenario definition: the blueprint

```mermaid
flowchart TD
 S["Scenario definition"] --> P1["Package A: infrastructure"]
 S --> P2["Package B: configuration"]
 S --> P3["Package C: optional simulation"]
 P1 --> NET["Networks / subnets / IPs"]
 P1 --> VM["VM specifications"]
 P1 --> CON["Console definitions"]
 VM --> IMG["Reference: approved boot image"]
 VM --> NIC["Reference: network interface/IP"]
 VM --> SIZE["CPU / RAM / disks / optional cloud-init"]
 CON -.-> VM
 P2 --> PB["Playbooks"]
 PB --> ROLE["Roles / variables / approved files"]
 PB -.-> VM
 P3 --> OPT["Traffic / telemetry / simulated services"]
```

The package boundaries shown are illustrative, not required. Links represent resource references (often IDs), not necessarily physical nesting in JSON. An image is reusable; a VM specification references it. A console is a separate connection definition referring to a VM or container, not a VM itself. A range supplies execution capacity; a deployed scenario is the actual running lab. Do not confuse design JSON, Terraform state, definition IDs, runtime IDs, or learner state.

## Build sequence: minimal proof before expansion

1. **Define the task and evidence.** For an illustrative firewall lesson, have the learner verify an allowed and denied flow, explain the relevant rule, and retain real observations. Start with the smallest scenario that supports that task.
2. **Identify approved local assets.** Confirm installed image versions, compatibility, resource sizes, permitted networks, roles and console access. Do not use an unverified image or bypass licensing.
3. **Build the definitions.** Create/reuse isolated networks, VM and console specs, roles and playbook attachments, packages, then a scenario. Terraform can resolve dependencies; GUI authoring or approved API are alternatives. Check the local contract.
4. **Deploy to an authorized test range.** Publish definitions, then perform the supported deployment operation. Verify deployment/job status; a queued job is not readiness.
5. **Provision and verify.** Use supported first-boot or configuration mechanism. Confirm clean guest access, network behavior, tools and data with the actual learner permissions. For policy testing, a workstation and firewall need an authorized test endpoint on the other side; keep lab traffic isolated.
6. **Build instruction in parallel.** Author a worked example, guided practice, separate independent case and reviewer solution from canonical lesson source. Build and validate a cmi5 ZIP, or the generic offline HTML path.
7. **Integrate.** Register the AU-to-scenario mapping through a supported editor/builder path in the authorized environment, import the cmi5 activity in Moodle and configure the environment. A ZIP upload alone does not prove a mapping exists.
8. **Test a fresh learner session.** Verify launch, deployment/assignment, console access, actual task, first submission, feedback and revision, and return to Moodle. Verify separate learner isolation and reset without losing submitted evidence. No deploy, quiz score or completion record is itself proof of competence.

In an NADF lesson, the real tool and the work product matter, not the orchestration layer. A generic lab may also use the alternate one-box delivery path.

## The learning hierarchy

```mermaid
flowchart TD
 M["Moodle course"] --> A["cmi5 activity / imported course package"]
 A --> B["cmi5 course / block"]
 B --> W["AU: worked example"]
 B --> G["AU: guided practice"]
 B --> I["AU: independent practice"]
 G --> GM["Authorized AU mapping"]
 I --> IM["Authorized AU mapping"]
 GM --> S["Reusable scenario definition"]
 IM --> S
 S --> D["Assigned or deployed instance (verify local behavior)"]
 D --> V["VM consoles and real tools"]
 I --> E["Separate work product / Moodle submission"]
```

AUs can be organized differently; follow the chosen builder's supported structure. Do not assume an AU mapping implies sharing an instance between learners or stages. Instance reuse and reset are local deployment decisions.

## Practical pointers

- [Existing NADF delivery paths](https://github.com/cwarloe/network-analyst-development-framework/blob/main/docs/delivery-paths.md)
- [RangeOS import and verification steps](https://github.com/cwarloe/network-analyst-development-framework/blob/main/lab/rangeos/IMPORT-STEPS.md)
- [Lab setup and reusable analyst lab](https://github.com/cwarloe/network-analyst-development-framework/blob/main/lab/README.md)
- [Published By Light RapidCMI5 v0.28.0 API specification](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/libs/frontend/clients/devops-api/src/lib/swagger.json) — versioned reference, not confirmation of a running instance.
- [By Light Moodle integration repository](https://github.com/ByLightSDC/moodle-mod_rangeos) — confirm the installed components and exact version.
- [Repository agent instructions](https://github.com/cwarloe/network-analyst-development-framework/blob/main/AGENTS.md)

For a nontechnical review, open the accompanying **rangeos-architecture.html** offline. For another AI assistant, supply **rangeos-agent-handoff.md** and the existing repository instructions.

**Boundary:** This document deliberately excludes customer documentation URLs, installation-specific configurations, identity/role findings, raw exports and all credentials. Local authentication, provider version, API availability, deployment behavior, provisioning order, privileges and mapping semantics are unverified until the authorized administrator confirms them.
