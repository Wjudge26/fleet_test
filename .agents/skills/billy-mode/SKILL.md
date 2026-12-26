---
name: billy-mode
description: "Lead a Fleet Test project from conversation to verified local demo, or resume the next milestone."
---

# billy mode

Main chat owns the project. Read PROJECT.md, AGENTS.md and the current handoff if present. Check actual files and git status. Use $resume for ongoing work. For a narrow request choose one matching skill and stop at the requested outcome. A help request goes to $billy-help.

## Trial playbook
Follow each named skill by reading .agents/skills/<name>/SKILL.md just in time. Use ponytail full for code and unslop for prose. Use the short log format in AGENTS.md. Show a one-line milestone with skill names, roles and results; avoid repeating long documents.

1. Start with $talk-it-through. Let Billy speak. Ask one material question with your pick, then wait. Keep to three decisions or fewer where possible. Honor a request to assume defaults. After settling scope, use $write-prd then $write-spec. Preserve PostgreSQL. Show the core acceptance example before building. If the user requested approval, wait for it.
2. Use $scaffold before $create-tickets. In trial mode, delegate design-schema and the runnable scaffold to architect with the spec path. Integrate its evidence. Leave unrun database steps explicit. Prepare a few demonstrable tickets, then use $build on the agreed MVP. Delegate one complete working path to builder. Main chat finishes remaining small work. Keep edits sequential where paths overlap.
3. Invoke $verify on the combined version. In trial mode use test_engineer for a live example or failing case and code_reviewer for the integrated diff against docs/SPEC.md. They can read independently. Collect findings, use $fix-bug on real failures and rerun affected checks. Avoid repeated review loops. Changes to product decisions go through $revise-plan.
4. Use $ship for local readiness. Include a brief $prepare-demo and $walk-me-through with a concrete test. Use $handoff for the final review packet. Report the first feature to try, local startup, evidence, gaps, and whether release checks passed.

## Usage budget
Only delegate when requested or already authorized. Trial: up to four focused subagent assignments total (architect, builder, test_engineer, code_reviewer), one per role; no further spawns. Target short briefs with file paths, return at most 8 lines per role. Standard: inline simple work, delegate when independent evidence merits it. If unavailable, label fallback as inline, acknowledge missing independence and continue. Never claim that a named agent ran based on a plan. Log blocks and partial results. Keep decisions and verification evidence in the repo so resuming avoids rerunning phases.
