# Skill trial for the workflow review

## System image, worker screen and backlog

| Mark | Skill | Evidence |
|---|---|---|
| [x] | resume | Checked the handoff, Git status, app routes, template and proposed database against the new request. |
| [x] | design-system | [Architecture](ARCHITECTURE.md) traces a receipt request through one app and its transaction. [System view](SYSTEM.md) shows the roles. |
| [x] | create-tickets | [TICKETS.md](TICKETS.md) contains 17 ordered cards with blockers, owners, checks and preserved behavior. |
| [x] | plan-sprint | Sprint 1 gives Billy a scan and slot demo, independent tasks, shared-file ownership and three hours for verification. |
| [x] | handoff | [HANDOFF.md](HANDOFF.md) records the current board state and next product decision. |
| [x] | unslop | Edited worker instructions, errors and card titles for clear actions. |

The main chat used the Trello connector to verify the signed-in member and workspace. It consulted plugin management guidance and used the installed tools directly. Chrome rendered both local SVGs offline. No agent ran during board preparation.

## Prior workflow planning

Use this list to mark which instructions the main chat exercised for this planning request. The names follow the local SKILL.md files. A planning exercise proves that a skill produced an artifact. Runtime behavior needs a separate check. See [the milestone log](RUN.md) for earlier work.

| Mark | Skill | Evidence from this review |
|---|---|---|
| [x] | billy-mode | Used the local playbook to keep the work at the planning stage and reserve the remaining assignments. |
| [x] | resume | Compared the handoff, Git status, seeded rows, inventory routes and setup checks with PROJECT.md. |
| [x] | plan-project | [PLAN.md](PLAN.md) ranks the handoff risk and gives milestone order, release evidence and deferrals. |
| [x] | define-mvp | The first story ends with the warehouse receiving G-104 once. The second milestone completes the return. |
| [x] | revise-plan | Removed the same-site assumption in [PRD.md](PRD.md). Added cross-site acceptance example R1 in [SPEC.md](SPEC.md). No existing workflow tests or tickets implement that assumption. |
| [x] | record-decision | [Decision 001](DECISIONS.md) records Billy's choice, alternatives, tradeoff and reason to revisit it. |
| [x] | design-schema | [ARCHITECTURE.md](ARCHITECTURE.md) draws relationships and identifies the authoritative placement, constraints, reads, retry and conflict handling. |
| [x] | find-edge-cases | See the proposed cases below. These are counterexamples for a future implementation. |
| [x] | define-done | [PLAN.md](PLAN.md) describes evidence for every change and extra checks for migrations, physical moves and the interface. Existing commands are in [RUNBOOK.md](RUNBOOK.md). |
| [x] | show-your-work | [RUN.md](RUN.md) records inline work, decisions and gaps. |
| [x] | handoff | [HANDOFF.md](HANDOFF.md) links the visual, decision and next review question. |
| [x] | unslop | Edited the plan and review notes for direct wording. |
| [x] | talk-it-through | Recorded the ownership answer and asked one physical handoff question with a recommendation. The next answer is pending. |

## Cases for the next review

| Try this | Expected behavior and impact |
|---|---|
| Send the same receipt again after losing the response. | Return the saved job. A new receipt request for the same delivery conflicts. Neither adds a second job. |
| Two workers choose the last Acme slot at once. | One wins. Keep the other card in site custody and refresh the slot list. |
| Reuse a passing test after another repair. | Block release. The new repair needs its own pass. |
| Send an empty slot ID or an old version. | Reject invalid input or stale state. Preserve the prior job and placement. |
| Acme has no vacancy and Birch has one. | Hold G-104 for Acme. A Birch slot cannot satisfy the return rule. |

## Other tools and agents

The main chat consulted imagegen's diagram guidance and authored the SVG locally. Chrome rendered the PNG. No image generation model ran. Ponytail full guided the size of the solution. This milestone involved no app coding.

The architect ran during initial setup. The main chat completed the plan inline. Builder, test_engineer and code_reviewer have not run. The main chat read plan-sprint to check its prerequisites. Sprint planning and ticket creation are pending product review. No automated skill evaluation ran.
