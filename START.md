# Open fleet_test as the project in a fresh Codex chat

Paste the prompt below. It requests one demonstration of delegation, with a small usage budget. If skills are missing, open the trusted project root in a fresh session and check the skill picker for billy-mode.

```text
$billy-mode $ponytail full $unslop

Lead my interview project using PROJECT.md. PostgreSQL is required. Start with the one-question-at-a-time interview, give me your recommendation, then stop for my answer. Show which skills and agents actually ran at each milestone. After we agree on scope, run the project through local release readiness and a demo. Use the trial delegation plan: architect, builder, test_engineer and code_reviewer once each where useful. Keep prompts short, use one writer at a time, run real checks, and leave the review packet for my other chat. Stay local.
```

To resume after a break, open the same repo and send:

```text
$resume Read docs/HANDOFF.md and check the repo. Continue $billy-mode with $ponytail full and $unslop. Reuse completed work. PostgreSQL is required. Ask only about decisions still open.
```

For a review in the original chat, say "Review fleet_test using docs/HANDOFF.md, docs/RUN.md and the current diff. Check our interview demo against the spec and tell me what the agents actually verified." If the other chat lacks repo access, attach the handoff, log and relevant diff.

## How to watch the trial

Open the agent activity in Codex and compare it with docs/RUN.md. A skill is a set of instructions. Only a real delegated task counts as a subagent run. Inspect the files after each checkpoint. For a low-cost follow-up, ask the main chat to handle small edits inline. Avoid rerunning the whole project for each prompt.

The full catalog and the local role definitions are indexed in [WORKFLOW.md](WORKFLOW.md). For the planning conversation alone, use $talk-it-through. To preview the recommended route without edits use $billy-help.
