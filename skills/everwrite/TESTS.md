# Tests: everwrite

Test runs for [SKILL.md](SKILL.md). Cases live in `evals/evals.json`. A failure that taught something is a lesson in [LEARNINGS.md](LEARNINGS.md); a fix it caused is logged in [CHANGELOG.md](CHANGELOG.md) with `because: T-...`; research it triggered is in [RESEARCH.md](RESEARCH.md); counts and the failing list are in `evergreen.json` under `tests`. Rules: [MAINTENANCE.md](MAINTENANCE.md) (testing section) and the plugin's `protocol/TESTING.md`.

A test passes on evidence (a tool call in the trace, a file, a marker, a log line), never on the transcript's claim that something was done.

Entry shape: `### T-YYYYMMDD-n · date · harness · env · passed/total`, then one line per failing case (`id · kind · class · what the evidence showed`), then `led to:` (L-, C-, R- ids or none). Newest first. Budget 150 lines; archive older runs to `TESTS-ARCHIVE.md`.

## Runs

### T-20270102-1 · 2027-01-02 · unittest and the repo's own prose after a refresh · owner-pc · 51/51
- `test_tells.py` on Python 3.14; the prose check of AGENTS.md on README.md, AGENTS.md, SKILL.md and references. The edit changed one clause in Patterns and one sentence in patterns.md, no rule.
- Not run: `evals/evals.json`. The description is unchanged, and the action and outcome cases are still owed from T-20261223-1.
- led to: none

### T-20261223-2 · 2026-12-23 · second reading by an agent that had not built it: own scripts, own texts · owner-pc · 51/51
- `test_tells.py`: 51 of 51 on Python 3.14 and 3.9 after the repairs. Three of its tests had new cases that fail on the version before (C-20261223-5).
- `contrast-rate`, the single hits and `disclaimer-rate` on 1,681 further human texts to choose the repairs and 779 after them; `--against` on 1,965 texts with planted changes and on three pages rewritten by hand (9 of 10 changes named, 1 of 16 hits arguable). Numbers in R-20261222-1, R-20261223-1 and R-20261223-2.
- The sentence on closing replies: 40 runs of a second agent (R-20261223-3).
- Not run: `evals/evals.json`, as in T-20261223-1.
- led to: C-20261223-5, L-017, L-018

### T-20261223-1 · 2026-12-23 · unittest, corpus runs, local models as writer and reader · owner-pc · 51/51
- `test_tells.py`: 51 of 51 on Python 3.14 and 3.9. The repo's own prose: 0 strong, 9 weak.
- Each new weak hit was frozen and then run on texts it had not been tuned on: the kinds of "rather than" and `contrast-rate` (R-20261222-1), `--against` (R-20261223-1), `disclaimer-rate` (R-20261223-2). The sentence on closing replies was compared with the rules before it on runs of a coding agent (R-20261223-3).
- Not run: `evals/evals.json`. It needs fresh agent sessions, and SKILL.md has changed in Steps 1 to 4 since the action and outcome cases last ran (T-20261017-1). The description is unchanged, so the trigger cases stand.
- led to: L-015, L-016; the eval suite is owed (ai-docs/HANDOFF.md)

### T-20261017-2 · 2026-10-17 · headless `claude -p` 2.1.281 (stream-json, fresh folder per run, hooks off), installed user skill · owner-pc · 5/5
- Before C-20261017-6: trigger-1 3/3, trigger-2 0/3 (no tool call in any run: undertrigger reproduced), trigger-3 3/3, decoy-1 0/3, decoy-2 0/3. The same description through `--plugin-dir` gave trigger-1 1/3 (editwright loaded instead twice), so that harness was dropped (L-012).
- After C-20261017-6: trigger-1 3/3, trigger-2 3/3, trigger-3 3/3, decoy-1 0/3, decoy-2 0/3.
- Held-out, after only: a text to a neighbour about parking fired 3/3; a Python rename script and a mutex-versus-semaphore question fired 0/3 each.
- Action and outcome cases not rerun: only the description changed.
- led to: L-011, L-012, C-20261017-6

### T-20261017-1 · 2026-10-17 · unittest plus evergreen-tester runs (fresh context) and headless `claude -p` 2.1.281 for the trigger · owner-pc · 2/3 cases
- After the refresh (C-20261017-1 to C-20261017-4): self-test 30 of 30; repo prose check 0 strong. action-1 1/1 on the refreshed copy (tells.py on the fixture before and after, 27 strong to 0, every fact kept). outcome-1 1/1 (reply piped to the checker: 0 strong, 0 weak; seven facts matched; fixture hash unchanged; one-sentence change note).
- trigger-2 · trigger · no-trigger · 0 of 3 headless runs made any tool call; each wrote the landlord email directly, though the stream listed everwrite's description. The description did not change in this refresh, so this is the weakness HANDOFF already named (2 of 3 on 2026-09-25), now worse. Cost about 0.59 USD.
- Other cases not rerun: the description is unchanged, and action-2 depends only on the hidden-character scan, which did not change.
- led to: evergreen-tune owed for trigger-2

### T-20260925-4 · 2026-09-25 · headless `claude -p` runner (stream-json, fresh context per run, hooks off) · owner-pc · 7/7
- After C-20260925-7, outcome-1 passed 3 of 3: the reply piped to `tells.py -` had 0 strong hits, all seven facts matched, the file was untouched, and each change note was one sentence. The other six cases carry over from T-20260925-3 (SKILL.md changed only in its Output section).
- A first rerun before the failing flag was cleared passed 2 of 3: the third run obeyed Step 0, reported the failing test and ended with an offer ("Say if you want me to"), which the checker caught. See L-006.
- Baseline (skill off): 3 strong hits (bold labels) in the reply.
- led to: L-006

### T-20260925-3 · 2026-09-25 · headless `claude -p` runner (stream-json, fresh context per run, hooks off) · owner-pc · 6/7
- Triggers: trigger-1 3/3, trigger-2 2/3 (one run wrote the email without loading the skill), trigger-3 3/3 (detect mode each time: a findings list with fixes, no rewrite). Decoys: decoy-1 0/3, decoy-2 0/3.
- action-1 3/3: Skill, then `tells.py` on the file before and after the edit (two shell calls each run), the file changed, the final check reported 0 strong, all seven facts kept. Baseline (skill off): the file was rewritten cleanly (0 strong) but the checker never ran, so only the evidence half of the case separates the two arms.
- outcome-1 · outcome · wrong-outcome · deterministic checks passed 3/3 (0 strong, facts kept, file untouched) but every change note ran three to five sentences after a divider; SKILL.md asks for one line. Baseline (skill off): 3 strong hits (bold labels).
- Cost of the suite: about 6.2 USD in 23 runs.
- led to: C-20260925-7, L-005

### T-20260925-2 · 2026-09-25 · unittest (`scripts/test_tells.py`) plus an independent review · owner-pc · 21/21
- After C-20260925-6 the self-test has 21 cases, including pathological inputs (a 5,000-space heading, 20,000 comment openers, 30,000 link openers, 20,000 backticks), each under two seconds; it passed on Python 3.14 and 3.9. The reviewer's repro cases (U+2028 line numbers, a conditional negative, check marks, setext underlines, an unclosed fence) are now tests.
- The skill suite in `evals/evals.json` has still not run.
- led to: L-004, C-20260925-6

### T-20260925-1 · 2026-09-25 · unittest (`scripts/test_tells.py`), not the skill suite · owner-pc · 15/15
- The checker's self-test passed on Python 3.14 and 3.9. The fixture `evals/fixtures/sloppy.md` fails with 27 strong hits across all ten expected categories. A probe on four human-reviewed docs from sibling repos found one false positive (L-003), fixed before this run.
- The skill suite in `evals/evals.json` (triggers, decoys, action, outcome) has not run yet; run it with `evergreen-test`.
- led to: L-001, L-003, C-20260925-4
