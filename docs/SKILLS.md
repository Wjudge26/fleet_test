# Fleet Test skill evidence

## FT-01 through FT-03

These are the skills recorded in [RUN.md](RUN.md) for the three tickets and their shared checks. The status update used the Trello connector. The architect worked on the earlier setup.

| Skill | Used for | Who |
|---|---|---|
| `record-decision` | Saved the physical removal rule and the three approved messages with their rationale. | Lead, FT-01 |
| `revise-plan` | Updated the product requirements, spec and worked example after Billy's decisions. | Lead, FT-01 |
| `unslop` | Edited the customer messages, evidence and handoff for clarity. | Lead, FT-01 and integration |
| `swarm` | Split lookup and placement work, coordinated shared files and collected independent reports. | Lead and builder, FT-02 and FT-03 |
| `build` | Implemented the serial lookup and placement catalog with focused tests. | Builder on FT-02 and lead on FT-03 |
| `ponytail` | Reused the inventory screen, scoped queries and migration runner. | Builder and lead |
| `verify` | Checked scoped reads, saved notes, upgrade behavior, restart and the keyboard demo. | Lead and test engineer |
| `find-edge-cases` | Tried a mixed-case serial, a duplicate occupant and another customer's slot on disposable data. | Test engineer |
| `review-code` | Inspected the integrated diff, placement constraints, seed retries and serial matching. | Code reviewer |
| `fix-bug` | Reproduced the mixed-case failure, corrected exact-match precedence and reran the regression checks. | Lead |
| `handoff` | Saved the demo, modified paths, test evidence and the next dependency. | Lead |

The earlier backlog work used `create-tickets` and `plan-sprint` for all 17 cards. Both also helped reconcile the board after approval. The approval and board update ran inline. The builder, test engineer and code reviewer ran once each during the implementation sprint. The current demo supports lookup and placement. The first handoff was checked on paper.

## Earlier planning records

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

The architect ran during initial setup. The main chat completed the plan inline. Builder, test_engineer and code_reviewer later ran during Sprint 1. The main chat read plan-sprint to check its prerequisites. See the later ticket and milestone entries in RUN.md for the completed backlog. No automated skill evaluation ran.
