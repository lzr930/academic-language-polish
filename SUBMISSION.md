# 写作02｜学术语言润色 — submission

This bundle ships the installable Skill at the bundle root and under `skills/`.

- `SKILL.md` — entry point (frontmatter name/description, workflow, output contract)
- `references/` — 9 rule documents (hedge, terminology, register, translationese, ...)
- `scripts/` — 7 Python scripts (stdlib only): intake, seed, audit, review, merge, assemble, selfcheck
- `assets/` — bilingual glossary seed and machine-readable style rules
- `tests/` — synthetic fixtures, 53 checks, simulated-baseline comparison
- `results/run.log` — output of `python src/reproduce.py`
- `trace/trace.jsonl` — authoring/validation trace

Install: copy this directory to `/skills/weekly-skill` (the evaluator does this).
Run: `python3 scripts/intake.py ...`, then audit/assemble/selfcheck as documented in SKILL.md.
