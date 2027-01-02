# Handoff

Updated 2027-01-02. Read this first, then the [log](log/README.md); the skill's own history is in `skills/everwrite/` (CHANGELOG, LEARNINGS, TESTS, RESEARCH).

## Current state

- Public repository m4bwav/everwrite since 2026-09-25, released up to 1.8.0 (December 2026): `--against ORIGINAL`, the weak hits `contrast-rate` and `disclaimer-rate`, and what a reply that reports on finished work has to hold. CI (tests.yml) runs the self-test and the prose check on Linux, macOS and Windows with Python 3.9 and 3.13.
- Skill suite: the trigger cases and decoys last ran on 2026-10-17 (T-20261017-2) and the description has not changed since. The action and outcome cases last ran the same day (T-20261017-1). SKILL.md has changed seven times since then.
- Trigger tests run against the installed user skill, not `--plugin-dir` (LEARNINGS L-012), with a headless `claude -p` runner (L-005).
- Evergreen: last refresh 2027-01-02 (one clause on sentence length corrected in SKILL.md and patterns.md, no rule change, no release), next due in `skills/everwrite/evergreen.json`.
- GitHub wiki (https://github.com/m4bwav/everwrite/wiki, 9 pages): stood at 1.0.0 until December 2026, brought up with 1.8.0. A new rule or option changes three pages: What the checker flags, Commands, Versions and upgrading.
- Listed in the Claude directory since October 2026.

## Next single action

Run `evals/evals.json` with evergreen-test (action-1, action-2 and outcome-1 first). It needs fresh agent sessions. `action-2` has never run.

## Later

- Two questions wait for the owner in `skills/everwrite/RESEARCH.md` under Open questions: may an en dash in a numeric range pass the checker, and do "the hard part is X", a closing "Overall," verdict and colon reveals get weak rules (R-20270102-3).
- An eval case for closing replies: a fixture with a request and a work record whose notes hold private labels, and the checks that the reply says how to check the result and what is left, and explains or leaves out each label (R-20261223-3).
- README: the HTTPS marketplace URL, the `gh skill install` route and the options `--json`, `--wiki` and `--fix-hidden`.
- Shorten the long file name in `ai-docs/decisions/`. It breaks Windows clones under deep paths without core.longpaths.
