# VM connectivity pilot — can the client reach the target?

Supplementary lab for proving a VM-first learning experience, not a replacement for NADF Lesson 02 or a validated assessment. This generic exercise uses a firewall/router VM (such as pfSense) and a workstation VM on an isolated authorized training network. It does not describe a particular deployed scenario.

**Assignment:** A teammate asks whether the client can communicate with an assigned lab target. Use actual endpoint and firewall observations to give an evidence-bounded answer. Do not alter configuration or test external or production targets.

**Outcome:** Given two connected lab consoles, the approved scope, and two locally preflighted targets, determine which routes and endpoints are relevant, predict and observe a bounded connectivity check, and submit a reproducible handoff that distinguishes observation from inference.

| Enabling objective | Evidence | Support |
| --- | --- | --- |
| Distinguish endpoint and forwarding device | Identify the two consoles and record client interface/route and relevant firewall interface | Brief explanation just before opening the VMs |
| Predict and test reachability | Record predicted result, actual diagnostic output, source and target, time | Worked demonstration, then guided test |
| Explain the limits of the result | Handoff for a distinct authorized target: response or absence, what it establishes, alternative explanation and next evidence | Feedback only after initial work |
  
## Open the lab

Launch the authorized scenario in the lesson. Wait until the scenario and both VMs are ready, then open the workstation and firewall consoles. If a login or required diagnostic view is unavailable, report the blocker. Do not attempt to work around access controls.

Your instructor supplies two approved targets, an expected network diagram or connection description, and a read-only diagnostic workflow for the workstation. Do not use arbitrary addresses, scan, test public targets, or change any settings. Use only the assigned lab scope.

## Worked example: a reachable target

Before looking at the firewall, predict whether the workstation needs a gateway to reach the instructor's first target. A host on a directly connected subnet ordinarily uses that local link; traffic for a remote subnet normally needs a route via a next hop. The installed route and subnet configuration matter, not the label on a device.

On the workstation, inspect its addresses and routes using the approved read-only tools (for example, Linux `ip address` and `ip route`, or Windows `ipconfig` and `route print`). Identify the interface, subnet, route and next hop applicable to the target. In a pfSense GUI with explicitly authorized access, inspect **Diagnostics > Routes** to compare the firewall's relevant routing entries; if the GUI is unavailable, use only the instructor's approved console view. A route entry is a forwarding intention, not proof that a packet traversed the firewall.

From the workstation run a bounded ping to the first assigned target only (Linux `ping -c 3 <approved-target>` or Windows `ping -n 3 <approved-target>`). Record the actual response or absence. Do not run these commands against example placeholders. If the teacher has approved a firewall-originated diagnostic, pfSense's **Diagnostics > Ping** can test reachability from the firewall; it is a different source and does not establish client-to-target reachability. Stop after the assigned test.

**Worked reasoning:** If a client-originated ICMP echo reply is observed, the target responded to that test from that observation point. It does not establish that a web application accepts connections, or that every intervening firewall rule allows every service. If no reply arrives, the test shows no reply was observed, not that a firewall is necessarily blocking the packet. You would need additional evidence to discriminate routing, packet loss, policy and target behavior.

The instructor demonstrates the complete actual worked case in the preflighted lab, not by inventing expected addresses or successful output.

## Guided practice

Before repeating the check, identify one observation from the other console that helps you interpret the client result. Record your prediction, inspect that observation and compare. If you need help selecting a route or reading diagnostic output, return to the worked example. Save your notes.

## Independent finding

A different teammate asks whether a second approved target is reachable. Without the worked steps, select the appropriate diagnostic and evidence from both VMs. Predict and run the permitted check, distinguish the two vantage points and identify the next useful observation. If the result is unavailable or ambiguous, state that limit; do not broaden the scope or guess the cause.

Submit a short handoff in the course's approved submission method:

- Operational question and your direct answer.
- Time, originating VM, relevant interface/route, destination, actual command or diagnostic and output.
- What the evidence shows; what it does not establish about policy or application reachability.
- One reasonable next check and why it could change your conclusion.
- Help used, if any.

Keep the initial handoff. After feedback, revise it and state what you changed. In a later session use a distinct preflighted lab case with different route/response evidence; if already familiar, treat it as practice rather than independent transfer.

## Instructor preparation and review (do not include with initial learner task)

Before assigning, identify the actual workstation OS, firewall console/GUI access, isolated network topology, two targets authorized for limited connectivity checks, expected routing and observable outcomes. Preflight all learner actions, including the distinct case and tool access. If targets or access are inadequate, adapt the task locally or do not launch it. Do not assume any particular product, topology, address, credential, autograder or telemetry is present in an existing scenario. Record locally approved mappings and data. Reference: [pfSense route table](https://docs.netgate.com/pfsense/en/latest/monitoring/status/routes.html) and [diagnostic ping](https://docs.netgate.com/pfsense/en/latest/diagnostics/ping.html).

Check the actual first and revised products: can you reproduce the observation from the stated source and target? Does the learner distinguish route intent, observed ICMP response and application reachability? Did they avoid blaming a firewall for a missing reply without further evidence? Did the next check discriminate between plausible explanations? If they confuse tests originating at the firewall and workstation, have them revisit the evidence. Keep actual performance distinct from conceptual answers and platform events. No validated proficiency score is claimed.

If the deployment has an authorized preconfigured autograder, review what its predicate actually tests before assigning it. E.g., a verified successful permitted diagnostic might establish a specific observable outcome, but not the learner's explanation. Do not add an arbitrary grader to a shared range. Begin with no learner task complete, verify an unsuccessful attempt does not trigger success, run the intended authorized task, then verify actual task state and reported learning records. A zero-task scenario may complete automatically, so preserve a separate submission regardless. If no grader exists use instructor-reviewed work. Test VM restart/reset and independence of learner sessions before release.

**Validation status:** Draft generic task. Native scenario selection, publishing, Moodle launch and opening a multi-VM console have been exercised in a user-reported technical pilot; observed early automatic scoring is consistent with the documented empty-list code path but the installed scenario's autograder list was not confirmed. This lesson's target topology, expected outputs, VM interaction after boot, live autograder performance, submission, and learner trial are unverified. No local scenario details are included.

By Light references (v0.28.0): [scenario integration tests](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/apps/cc-cmi5-moodle-e2e/README.md), [autograder progress logic](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/apps/cc-cmi5-player/src/app/components/scenario/hooks/useAutoGraderProgress.ts), [empty-list and failed-fetch tests](https://github.com/ByLightSDC/rapidcmi5/blob/v0.28.0/apps/cc-cmi5-player/src/app/components/scenario/hooks/useAutoGraderProgress.spec.tsx).
