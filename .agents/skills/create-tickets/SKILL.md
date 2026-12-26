---
name: create-tickets
description: "Create or refine Fleet Test tickets, Trello cards and milestones. Map dependencies, parallel work and handoffs with acceptance criteria, verification steps and checklists."
---

# Create Fleet Test tickets

Read the relevant requirements in `docs/SPEC.md`, decisions, existing `docs/TICKETS.md` and the files the work touches. Start with the riskiest observable handoff for one GPU. Split work into outcomes a teammate can demonstrate independently. Put unresolved product decisions on their own cards and block only the work that depends on them.

## Title, labels and status

- Use `FT-NN [Work area] Verb + specific outcome`. Keep the ID stable across titles, dependencies, commits and evidence. Give new work the next unused number. Use a familiar area and words a worker understands. A reader should know what changes without opening the card.
- Keep the sprint or phase and specialty labels. Add one named milestone label such as `M1 • Locate GPUs`. Add `Parallel path` when the card is on a branch that can overlap other work. Reuse labels by name. Leave list names and existing specialty and sprint labels intact.
- Preserve the six list names and their order. **Backlog** holds blocked or future work. **Ready** requires cleared blockers and verified dependencies. **Building** means someone has started the work. **In review** requires a change and a reproducible demo. **Verified** requires the observed result and a regression check. **Released** requires a local release demo. Record the blocker and next action whenever work stops.

## Milestones and parallel work

1. Read the existing milestone map and live blockers when available. Group tickets by a demonstrable outcome. Give each milestone a stable M number, a short name, its FT IDs and a completion demo. Keep FT numbers independent of schedule. A sprint sets timing. A milestone can span sprints.
2. Derive the order from required evidence. List only direct prerequisites under **Depends on**. Compute **Unblocks** by reversing those links. Check for missing IDs, self-dependencies and cycles. Flag unresolved links before publishing. Never infer a dependency solely from ticket numbers, sprint labels or a shared file.
3. In `docs/TICKETS.md`, show the paths in a compact table and Mermaid diagram. Identify the first ready work, independent branches, ordered steps and joins. For example, after FT-06, FT-07 and FT-08 can overlap if their individual decisions clear. FT-09 needs evidence from both. FT-13 can start after FT-03 even though its benchmark belongs to M4.
4. On every card, say what can run alongside it or why it must wait, what evidence clears the gate and who coordinates shared edits. Assign one writer per shared file at a time. Sequence integration and reserve time for the combined checks. Keep missing product decisions distinct from technical dependencies.
5. When publishing a plan, include a short board guide with milestone outcomes, branch points and joins. Explain that **Parallel path** describes possible overlap. Only **Ready** means someone can start now. Do not move a card just because it gained a milestone. Close a milestone when its cards have verification evidence and the team has demonstrated its outcome. Unrelated branches can progress independently.

## Card format

Use this order and Markdown in each description. Put the title, labels and status in their own fields. Include enough context for someone who missed the planning conversation.

### FT-02 [Inventory] Find a GPU by scanning or typing its serial

Sprint 1 · Worker UI · M1 • Locate GPUs · Parallel path · Ready

**Objective:** Let a site technician look up a GPU by keyboard or scanner without changing its placement.

**Files Involved:**
- `app/templates/inventory.html` and `app/static/inventory.css`
- `app/main.py`
- `tests/test_inventory.py`
- `docs/UI.md` for screen behavior

**Acceptance Criteria:**
- Typing G-104 and pressing Enter shows Acme, Dallas, T-07, slot 3 and In service.
- Editing the serial clears the previous result. An unknown serial shows a readable error and allows another scan.
- A lookup leaves placement unchanged. Acme cannot discover Birch's G-106.
- The full inventory, customer filter and staff note API still work.

**How to verify**
Run `docker compose up -d --build --wait`. Open the address printed by `docker compose port app 8000`. Look up G-104, an unknown serial and G-104 again using only the keyboard. Repeat at phone width. Run `docker compose run --build --rm tests` and then `docker compose stop test-db`. Attach the results and screenshots.

**Planning**
- Sprint 1 • S2, U1 in `docs/SPEC.md`
- Product owner: Billy
- Depends on: None
- Milestone: M1 • Locate GPUs
- Work order: Work alongside FT-03. Own the serial field and CSS. Agree on inventory fields and take turns editing `app/main.py`. Check the lookup against the migrated inventory.
- Unblocks: FT-04
- Blocker: None

### Tasks

- [ ] Add a labeled serial field, lookup button and keyboard focus.
- [ ] Reuse the customer-scoped read and clear stale results when the input changes.
- [ ] Handle missing, unknown and out-of-scope serials.
- [ ] Add regression coverage and capture desktop and narrow-screen evidence.

## Applying the example

- In **Objective**, name the actor, action and reason. In **Files Involved**, use repository-relative paths checked against the checkout. Mark proposed files as new. Include tests, migrations, fixtures, mockups or decisions where relevant.
- Make **Acceptance Criteria** observable. Give an input and expected result, a failure or retry and the behavior to preserve. Include customer isolation and rollback for relevant changes. For decision tickets, identify the decision maker, alternatives and the example they must settle.
- In **How to verify**, give the starting state, commands or demo steps, expected observations and evidence to attach. Use synthetic records and disposable PostgreSQL for destructive checks. Distinguish proposed checks from observed results.
- In **Planning**, include the sprint or phase, spec IDs, owner, direct prerequisites, milestone, work order, immediate successors and blocker. Link the FT IDs to the matching cards where available. Write `None` for empty dependencies, successors or blockers. Give a next action for each blocker. Add an implementer or dates only when agreed.
- Write **Tasks** as concrete actions in execution order. Aim for four separately checkable steps covering the change, edge cases and proof. Use a native Trello checklist named `Tasks` when publishing. Keep it outside the card description. Leave new items unchecked until supported by evidence.

## Save and verify

Keep `docs/TICKETS.md` as the local backlog. Include the sprint goal, demo, shared-file owners, dependencies, available time and review allowance when planning a sprint. Use real card links when available. Keep existing IDs, links and work outside the requested scope intact.

Only publish or edit Trello when the user asks. Inspect the target board first. Match existing cards by FT ID and stop on ambiguous matches. For a title-only request, change only the name. Preserve list names, positions, completed tasks, evidence and unrelated fields. After an interrupted write, read back the card before retrying to avoid duplicates.

After publishing, compare the board with the intended IDs, titles, labels, lists, descriptions and ordered checklist items. Verify each dependency has the reverse link, each planned card has one milestone, and parallel branches respect every gate. Recheck neighboring cards when a dependency changes. Use Trello for live progress and link it from the local backlog. Report what can start together, what must wait, what was verified and any gaps.
