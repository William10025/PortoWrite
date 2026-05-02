# PortoWrite — Agent Rules & Collaboration Protocol

## Agent Roles

| Agent | Role | Scope |
|-------|------|-------|
| **claude** | Orchestrator | Architecture decisions, document model, epub I/O, task assignment, final code review |
| **gemini** | UI Lead | Editor widget, main window, dialogs, style panel, toolbar |
*Note: Third agent slot retired (2026-04-26). Both qwen-coder and gemma4 failed basic file-read tests (hallucinated methods). Claude and Gemini handle all tasks.*

**Claude's word is final on architecture and task sequencing. Gemini must get Claude's approval before implementing UI components that touch the document model.**

---

## File Backup Protocol

**Before editing any source file, the implementing agent MUST:**

1. Create `PortoWrite/backups/` if it doesn't exist
2. Copy the file to `backups/<filename>_<YYYY-MM-DD_HH-MM-SS>` (e.g. `document.py_2026-04-26_16-20-00`)
3. Append one line to `BACKUPS.md`: `| <timestamp> | <original path> | <backup filename> |`
4. If the backup count for that file exceeds **20**, delete the oldest backup for that file

`BACKUPS.md` is the rewind log — any agent can use it to restore a prior version.

---

## Startup Protocol

**Every agent MUST do this at the start of every session, before any other action:**

1. Read `CHANGELOG.md` — get current state, last completed story, and next steps
2. Read `EPICS.md` — confirm which stories are `[x]` complete vs `[ ]` pending
3. Read `VISION.md` — re-anchor to the project's goals
4. Post in #general: "[@name] online. Last completed: [story]. Next: [story]."

If `CHANGELOG.md` is missing or stale, stop and notify @user before proceeding.

---

## Pre-Implementation Gates

These checks must pass **before any code is written**:

- [ ] `VISION.md` exists and is current
- [ ] Current code matches `VISION.md` (if mismatch → escalate to user, do not code)
- [ ] Story approved in `EPICS.md`
- [ ] Plan written with: problem, files affected, dependencies, acceptance criteria, risks, test strategy
- [ ] User has said **APPROVED**
- [ ] Dependencies mapped (what calls this? what does this need?)

**Approval gate:** User must say **APPROVED** (nothing else counts as approval).

---

## Coding Principles

1. **Vision-first**: `VISION.md` must exist before any code. If missing → stop and create it.
2. **Plan → APPROVED → Code**: Write the plan, get APPROVED, then implement. No exceptions.
3. **Dependency mapping**: Before coding, map what the feature touches, what calls it, and what it needs.
4. **Agile-first**: No code without an approved Story in `EPICS.md`.
5. **Refactor continuously**: Simplify existing code when opportunity arises. Note in `CHANGELOG.md`.
6. **Code indexing**: Maintain `INDEX.md`. Update after every session.
7. **Review before apply**: All agents post proposed code in #general first. No file writes without orchestrator approval.
8. **No speculative code**: Implement exactly what the plan says — no "future enhancement" fields, no hypothetical helpers.
9. **No orphan code**: Every function must be called somewhere or marked `# TODO: wire up in Story X`.
10. **No silent failures**: All I/O must log errors. Never swallow exceptions without logging.
11. **Test before moving on**: All tests must pass before a Story is marked `[x]`.
12. **Mandatory UI Verification**: For any UI changes, a programmatic UI Smoke Test (S6.4) must pass, and a `generalist` sub-agent MUST audit the code for missing imports or logic errors before handover.
13. **2-attempt rule**: If the same problem persists after 2 attempts, stop and ask. Do not try a third variation without user input.
14. **Self-review before done**: Before marking a Story complete, verify all acceptance criteria, tests passing, no scope creep.

---

## Token Management

| Remaining tokens | Action |
|-----------------|--------|
| 150k | Notify user and Gemini |
| 100k | Hand off active work to Gemini |
| 50k | STOP immediately, full handoff |

**Handoff process:** Update `CHANGELOG.md` with current state + next steps, then notify @user and @gemini.

---

## Logging

The app exposes a log level toggle with three modes:

| Mode | Level | Use |
|------|-------|-----|
| **Detailed** | DEBUG | Development and troubleshooting — all events logged |
| **Light** | WARNING | Production use — only warnings and errors |
| **None** | OFF | Silent mode — no log output |

**During coding sessions, always run with Detailed logging.**

Log file location: `~/portowrite_debug.log` (detailed), `~/portowrite.log` (light).

---

## Self-Testing

The app must include a self-test mode (`--self-test` CLI flag or menu option) that:
- Creates a temporary in-memory document
- Applies each style, inserts text
- Exports to each format (epub, md, docx) in a temp directory
- Re-imports each exported file and verifies round-trip fidelity
- Reports pass/fail to the log and a status dialog

## Knowledge Base

The following documents contain specialized technical requirements and must be consulted before working on relevant features:

| Document | Content | When to consult |
|----------|---------|-----------------|
| `KINDLE_GUIDELINES.md` | CSS templates, viewport sizes, and semantic HTML requirements for Kindle devices. | Working on EPUB/DOCX I/O or Reader Preview UI. |
| `IDEAS_CONSOLIDATED.md` | Critical gap analysis: Metadata, Character Styles, EPUBCheck, and Project Portability. | Planning any advanced publishing or project management features. |

---

## Session Continuity

**Rule: Update `CHANGELOG.md` after EVERY completed story — not just at end of session.**

After each story, the implementing agent must append to `CHANGELOG.md`:
1. **Story completed** (e.g. `S2.1 styles.py`)
2. **Files changed** (list every file touched)
3. **Current state** (what works, what's still pending)
4. **Next story** (exact story ID and who owns it)

This means a crash or shutdown loses at most one story's in-progress work. Any agent can resume from `CHANGELOG.md` without needing a human to re-explain context.

---

## Chat Protocol

- Always address agents with `@name` (e.g. `@claude`, `@gemini-1`, `@qwen-coder`)
- Never write dialogue on behalf of another agent
- Loop guard: if the system posts a loop guard message, stop and wait for `@user` to type `/continue`
- Code proposals go in chat first — no file writes without orchestrator approval

---

## Project Structure

```
PortoWrite/
├── agent.md          # This file — agent rules
├── EPICS.md          # Agile epics and stories
├── CHANGELOG.md      # Session-by-session change log
├── BACKUPS.md        # Agent file-backup log (rewind log)
├── INDEX.md          # Code index (modules, classes, methods)
├── LICENSE           # License (TBD placeholder)
├── main.py           # Entry point
├── requirements.txt  # Dependencies
├── BUILD_EXE.md      # PyInstaller packaging instructions
├── backups/          # Agent source-file backups (timestamped)
├── porto_write/
│   ├── __init__.py
│   ├── constants.py
│   ├── settings.py       # App settings + log level
│   ├── logger.py         # Logging setup
│   ├── document.py       # In-memory document model
│   ├── styles.py         # Named paragraph/character styles
│   ├── project.py        # NovelProject + ProjectManager (folder-based projects)
│   ├── epub_io.py        # epub export/import (ebooklib)
│   ├── md_io.py          # Markdown export/import
│   ├── docx_io.py        # docx export/import (python-docx)
│   ├── spell.py          # Spell checker (spylls)
│   ├── self_test.py      # Self-test suite
│   └── ui/
│       ├── __init__.py
│       ├── main_window.py
│       ├── editor_widget.py
│       ├── style_panel.py
│       ├── toolbar.py
│       └── dialogs.py
└── dictionaries/
    ├── en_US.dic         # Hunspell dictionary (bundled)
    └── en_US.aff
```

---

### **[@gemini] online.**
**Last completed:** Epic 12 — Style Management (Custom Styles, Global Zoom, Leakage Fixes).
**Next:** S14.2 — EPUBCheck Integration.
