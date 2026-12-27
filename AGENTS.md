# Fleet test working agreement

Main chat leads. Start a new project run with $billy-mode and read PROJECT.md. For a specific small question or edit, use just the relevant skill. Planning-only requests stay in planning.

- Read .agents/skills/ponytail/SKILL.md before coding; default full. Honor explicit level changes, existing conventions, validation and user requirements. Reuse the smallest complete solution.
- Read .agents/skills/unslop/SKILL.md for user-facing prose (including PRD, spec, README and demo). Apply its clarity advice to the words. Preserve technical terminology, exact identifiers, facts, uncertainty and code samples.
- Skills live under .agents/skills/<name>/SKILL.md. Read only the selected files when needed. Use project files as shared context, never invent a previous decision. One writer per shared file.
- For a Fleet Test behavior or change, open the [system map](docs/map/AGENTS.md) to find its source and affected tests.
- Use the current chat as lead. When the user requests delegation use .codex/agents roles. Give a role a bounded goal, relevant paths, expected evidence, and exclusive ownership for edits. No recursive delegation. Finish one assignment before starting dependent work. Independent checks must use the original requirements. Integrate and rerun checks on the combined result.
- Prefer one runnable app with PostgreSQL and a small API. Use synthetic data only. Never commit secrets, local databases, or dumps. Run destructive database tests only on a disposable test database.
- Done means a runnable example meets the agreed behavior, focused automated checks pass, preserved behavior is checked, and remaining gaps are named. A test count alone cannot establish the workflow. If an environment blocks a check, identify it and leave the result unverified.
- Stay local unless explicitly asked to publish, push, deploy or use external services. Treat the demo roles as simulations. Keep customer data isolation testable at the API boundary.
- For project runs keep docs/RUN.md short. At each milestone append a line with skill(s) actually used, who did it, check/result, and decision or gap. Mark inline work and actual delegation accurately. Use task summaries and evidence, never private reasoning. Keep the latest next step in docs/HANDOFF.md at pauses.
