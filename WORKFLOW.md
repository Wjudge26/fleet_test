# Billy's workflow for Fleet Test

Read [START.md](START.md) for the prompt and [PROJECT.md](PROJECT.md) for the project. Use $ followed by the skill name in the Codex picker. Only load the workflow needed for the current task.

## Core trial

Main chat runs the interview, writes the PRD and the spec. The architect sets up a working database path before ticket creation. Builder takes one ticket. Independent testing and code review follow integration. Fix reproducible failures, check the local release and prepare a live explanation. For a bug start directly with fix-bug. For read-only questions use trace-flow or trace-decision. For performance issues reproduce with the same input and measure before and after. Use recover on an incident, then check production only with authorized access.

## Roles

Leave the lead in the main chat. The optional project_lead is available for a separate planning assignment. Trial specialists are architect, builder, test_engineer and code_reviewer. Additional specialists are opt-in. Built-in explorer and worker are also available in supported Codex clients. Agents inherit the selected model unless the caller chooses another. Keep each assignment narrow and use low reasoning effort for the specialist profiles. Escalate reasoning for an unresolved design problem or a conflicting test result. Agent instructions specify read-only roles by policy. The host controls actual permissions.

- [project_lead](.codex/agents/project_lead.toml) — Coordinate a separate milestone when explicitly delegated. The main chat is normally lead.
- [architect](.codex/agents/architect.toml) — Design the data and API, check dependencies and prepare an assigned runnable scaffold.
- [builder](.codex/agents/builder.toml) — Implement a bounded vertical feature or fix a reproducible defect.
- [test_engineer](.codex/agents/test_engineer.toml) — Independently exercise acceptance behavior and report reproducible counterexamples.
- [code_reviewer](.codex/agents/code_reviewer.toml) — Read-only review of integrated changes against the spec and repo standards.
- [researcher](.codex/agents/researcher.toml) — Investigate an external dependency or a disputed engineering claim.
- [specialist_reviewer](.codex/agents/specialist_reviewer.toml) — Focused accessibility, security, or performance review of a specific change.
- [release_engineer](.codex/agents/release_engineer.toml) — Check release readiness, local runbooks and recovery evidence.
- [technical_writer](.codex/agents/technical_writer.toml) — Create a precise walkthrough, demo script or developer documentation.
- [code_explorer](.codex/agents/code_explorer.toml) — Trace existing behavior, find ownership and identify downstream users of a change.

## Shared rules

- [ponytail](.agents/skills/ponytail/SKILL.md) guides the smallest complete change. Full by default, lite for discussing alternatives, ultra for challenging scope.
- [unslop](.agents/skills/unslop/SKILL.md) edits prose for clarity. Use it in planning documents and explanations. Preserve code and precise terminology.
- [ui-unslop](.agents/skills/ui-unslop/SKILL.md) reviews screen design. Try `$ui-unslop Audit the G-104 inventory lookup at phone width. Report findings only.` For an edit, name the screen and the behavior to preserve.

## Start

| Skill | Purpose |
|---|---|
| [billy-help](.agents/skills/billy-help/SKILL.md) | Choose a workflow and get a pasteable prompt without starting work. |
| [billy-mode](.agents/skills/billy-mode/SKILL.md) | Lead a Fleet Test project from conversation to verified local demo, or resume the next milestone. |

## Planning

| Skill | Purpose |
|---|---|
| [talk-it-through](.agents/skills/talk-it-through/SKILL.md) | Interview Billy about the product before drafting requirements. |
| [write-prd](.agents/skills/write-prd/SKILL.md) | Write a local product requirements document from the agreed conversation. |
| [write-spec](.agents/skills/write-spec/SKILL.md) | Write technical behavior and acceptance examples from the PRD. |
| [plan-project](.agents/skills/plan-project/SKILL.md) | Plan milestones from a product idea to local release. |
| [compare-options](.agents/skills/compare-options/SKILL.md) | Compare two implementation or product options under the same conditions. |
| [research](.agents/skills/research/SKILL.md) | Resolve one technical question using primary evidence. |
| [define-mvp](.agents/skills/define-mvp/SKILL.md) | Reduce an idea to the first useful customer journey. |

## Design

| Skill | Purpose |
|---|---|
| [trace-flow](.agents/skills/trace-flow/SKILL.md) | Follow a concrete input from screen to storage and back. |
| [trace-decision](.agents/skills/trace-decision/SKILL.md) | Recover the reason for a design from repo evidence. |
| [design-system](.agents/skills/design-system/SKILL.md) | Choose module boundaries, types and API contracts. |
| [icm-architect](.agents/skills/icm-architect/SKILL.md) | Design a staged workspace or audit an existing one. Try `$icm-architect Map Fleet Test from ticket to demo. Show the proposed layout and stop before editing.` |
| [design-schema](.agents/skills/design-schema/SKILL.md) | Model physical GPU custody, installation and lifecycle in PostgreSQL before writing migrations. |
| [prototype](.agents/skills/prototype/SKILL.md) | Test a design uncertainty with a throwaway sample. |
| [define-done](.agents/skills/define-done/SKILL.md) | Set project-specific completion criteria. |
| [record-decision](.agents/skills/record-decision/SKILL.md) | Preserve an engineering choice and its rationale. |

## Preparation

| Skill | Purpose |
|---|---|
| [scaffold](.agents/skills/scaffold/SKILL.md) | Bootstrap a runnable local PostgreSQL application after agreeing on a spec. |
| [create-tickets](.agents/skills/create-tickets/SKILL.md) | Break a spec into small runnable steps with dependencies. |
| [plan-sprint](.agents/skills/plan-sprint/SKILL.md) | Choose the next coordinated milestone from ready tickets. |
| [check-impact](.agents/skills/check-impact/SKILL.md) | Map callers and preserved behavior before changing shared code. |
| [revise-plan](.agents/skills/revise-plan/SKILL.md) | Align plans and checks after an assumption changes. |

## Build

| Skill | Purpose |
|---|---|
| [build](.agents/skills/build/SKILL.md) | Implement one working ticket with its tests. |
| [fix-bug](.agents/skills/fix-bug/SKILL.md) | Diagnose a reproducible defect and prevent recurrence. |
| [test-first](.agents/skills/test-first/SKILL.md) | Develop a specific rule from a failing behavioral test. |
| [focused-edit](.agents/skills/focused-edit/SKILL.md) | Make a narrow revision while preserving named behavior or wording. |
| [simplify](.agents/skills/simplify/SKILL.md) | Clean up working code without changing externally visible behavior. |

## Verification

| Skill | Purpose |
|---|---|
| [verify](.agents/skills/verify/SKILL.md) | Independently check the running product against the original examples. |
| [find-edge-cases](.agents/skills/find-edge-cases/SKILL.md) | Challenge a feature with realistic cases the builder may have missed. |
| [review-code](.agents/skills/review-code/SKILL.md) | Review an integrated diff against the spec and maintainability standards. |
| [audit](.agents/skills/audit/SKILL.md) | Check one risk area such as accessibility, tenant separation or database performance. |
| [automate-check](.agents/skills/automate-check/SKILL.md) | Turn a repeatable manual scenario into a project check. |

## Release

| Skill | Purpose |
|---|---|
| [draft-pr](.agents/skills/draft-pr/SKILL.md) | Write a PR description from the actual changes and evidence. |
| [release-check](.agents/skills/release-check/SKILL.md) | Assess readiness with no deployment. |
| [ship](.agents/skills/ship/SKILL.md) | Verify a local release candidate or follow an explicitly authorized deployment. |
| [recover](.agents/skills/recover/SKILL.md) | Restore an affected release using an approved recovery procedure. |
| [check-production](.agents/skills/check-production/SKILL.md) | Inspect evidence for a live user symptom. |

## Learning

| Skill | Purpose |
|---|---|
| [walk-me-through](.agents/skills/walk-me-through/SKILL.md) | Explain an engineering choice in the actual project for an interview. |
| [prepare-demo](.agents/skills/prepare-demo/SKILL.md) | Create a short, repeatable interview demonstration. |
| [edit-writing](.agents/skills/edit-writing/SKILL.md) | Tighten user-facing technical prose using the repo copy of unslop. |
| [handoff](.agents/skills/handoff/SKILL.md) | Prepare a short review packet for a new chat. |
| [resume](.agents/skills/resume/SKILL.md) | Reconcile the latest project handoff with the actual working tree. |
| [retro](.agents/skills/retro/SKILL.md) | Identify repeat workflow friction after a milestone. |

## Optional techniques

| Skill | Purpose |
|---|---|
| [reframe](.agents/skills/reframe/SKILL.md) | Find precise engineering names for an idea expressed in ordinary language. |
| [sharpen](.agents/skills/sharpen/SKILL.md) | Improve a prompt before work starts. |
| [arena](.agents/skills/arena/SKILL.md) | Compare independent attempts at the same design question. |
| [swarm](.agents/skills/swarm/SKILL.md) | Split independent tasks among workers under one lead. |
| [show-your-work](.agents/skills/show-your-work/SKILL.md) | Capture a concise audit trail of decisions and checks. |
| [maintain-check](.agents/skills/maintain-check/SKILL.md) | Refresh an existing verification walkthrough after app changes. |

## Provenance

The Billy skills and agent definitions are locally written implementations of the earlier catalog. Their names describe their local behavior. They do not require upstream plugins or hooks. The original prose and coding skills retain their MIT licenses. The UI adaptation includes its own license and credit.

- [Addy Osmani](https://github.com/addyosmani/agent-skills) for incrementally verified changes, tests and review roles
- [Matt Pocock](https://github.com/mattpocock/skills) for interviews, spec, tickets and handoffs
- [Gradatim](https://github.com/citakilkay/gradatim) for keeping decisions, tasks and release evidence together
- [pstack](https://github.com/cursor/plugins/tree/main/pstack) for playbook routing, tracing and the original [unslop](https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md)
- [UI Unslop](.agents/skills/ui-unslop/SKILL.md) adapts [Damir Sokolovsky's Unslop](https://github.com/heydamir/unslop/tree/86c7e48a902b3ebab404a79489efdf16ae068773/skills/unslop) for Fleet Test under [CC BY 4.0](.agents/skills/ui-unslop/LICENSE).
- [ICM Architect](https://github.com/RinDig/icm-architect/tree/8bc2f5610d3843b3ffa31a142effe6b6337fef3c) by Jake Van Clief. The [local copy](.agents/skills/icm-architect/SKILL.md) includes the upstream [MIT license](.agents/skills/icm-architect/LICENSE), templates, references and four optional Python helpers.
- [Ponytail](https://github.com/DietrichGebert/ponytail) for the original coding skill

Check repo paths using the [Codex skills](https://developers.openai.com/codex/skills/) and [subagent](https://developers.openai.com/codex/subagents/) guides. A fresh chat opened in this repo tests discovery. Confirm role availability before counting a delegated check.
