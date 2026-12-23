# Learnings: everwrite

Procedural lessons for [SKILL.md](SKILL.md). Research findings live in [RESEARCH.md](RESEARCH.md); every change is logged in [CHANGELOG.md](CHANGELOG.md); test runs in [TESTS.md](TESTS.md); state in `evergreen.json`. Format and write-time gate: [MAINTENANCE.md](MAINTENANCE.md) (LEARNINGS-FORMAT). Retired entries go to LEARNINGS-ARCHIVE.md with a reason.

Write an entry the moment a real signal happens: a user correction, the same error twice, a discovered workaround, an environment fact, a stated preference, a failed test or a failure in use. Check existing entries first, by meaning (`evergreen.py search "<the lesson>" --kinds learnings` finds near-duplicates in every registered unit): add / update / retire / none. Trigger and Hypothesis are required. Promote after three confirmations; retire when harmful > helpful.

## Active

### L-018 · 2026-12-23 · Assert what only the right input can give
- Trigger: `tells.py - --against OLD` read stdin twice, so the comparison saw an empty text and called every fact lost. The test for that route passed: it asked for one lost fact, and an empty text gives that too.
- Hypothesis: a check on the loss alone can't tell "compared" from "compared with nothing".
- Rule: in a test of a route (stdin, a flag, a pipe) assert a value that an empty or missing input can't produce, such as the word count or something that came in.
- Evidence: C-20261223-5; test_against in scripts/test_tells.py

### L-017 · 2026-12-23 · Try a phrase rule on the trade that lives by the phrase
- Trigger: `disclaimer-rate` flagged 1 of 524 human documents nobody had opened, and up to 8.5% of court opinions. Single "rather than" hits looked fine on papers and were kept by the reader in 28 of 31 cases on design proposals.
- Hypothesis: a large mixed set of human text hides the one genre where the phrase does honest work (courts rule on what evidence establishes, proposals weigh one option against another).
- Rule: before a phrase rule ships, name the trade that needs the phrase, run the rule on a few hundred of its texts and read the hits. Then drop the variants that only that trade uses.
- Evidence: R-20261223-2, R-20261222-1

### L-016 · 2026-12-23 · Asking for a part "even if it is nothing" breeds a stock line
- Trigger: a sentence that asked for "what is left for them to do, even if that is nothing" made one writer close most of its replies with "no further action", once under work that had failed. A reader model still counted the part as present.
- Hypothesis: the escape clause names an answer that always fits, and a yes-or-no judge can't tell it from a real one.
- Rule: name the concrete things to report ("not done, not tested, or waiting for them") and leave out the clause for the empty case. After a wording change, read the endings and count the sentence that repeats before trusting a judge's score.
- Evidence: R-20261223-3

### L-015 · 2026-12-23 · Compare what can be compared exactly, and leave meaning to a question
- Trigger: a check for lost limits ("may", "only", "not") by the words around them was right in five or six of nine alarms on the rewrites it was tuned on, and in one to three of eighteen on another source and other models.
- Hypothesis: a rewrite changes the neighbours of a limit as well, so word overlap finds the wrong sentence or takes a paraphrase for a loss. More tuning only fits the set at hand.
- Rule: a comparison of two texts ships only what is exact (numbers, names, links, code). For meaning, name the thing in the question the model answers. Freeze a rule and try it on another source before it ships.
- Evidence: R-20261223-1; the limit check was dropped before release

### L-014 · 2026-11-21 · A rule meant for the opening needs a paragraph index, not a line number
- Trigger: stock leads ("Imagine...") are fine mid-document, so a strong rule would misfire anywhere but the first prose paragraph.
- Hypothesis: only the place among the paragraphs tells an opening from the same words later on. A line number shifts with headings and front matter.
- Rule: a rule flag (`lead`) skips every paragraph but the first of kind `text`; headings before it don't count. Add a mid-document quiet case for any such rule.
- Evidence: C-20261121-1; the `lead` flag in scripts/tells.py

### L-013 · 2026-11-19 · A topic string is not a repeated opening, and a digit is not a name
- Trigger: the first topic-string exemption (an opening word also seen capitalized mid-sentence) silenced a real hit whose opening was "0", because "0".capitalize() matches itself.
- Hypothesis: case tests on non-letters are always true, so any "looks like a name" check needs a letter first.
- Rule: name checks start with `word[:1].isalpha()`; compare the checker's hits before and after a rule change on the same corpus (diff of sorted output) before trusting new exemptions.
- Evidence: C-20261119-1: the lost hit came back once the check wanted a letter first

### L-012 · 2026-10-17 · Test an edited description in the slot users have, not through --plugin-dir
- Trigger: before the trigger-2 fix, the same unchanged description loaded with `--plugin-dir` (user copy switched off, skill listed as `everwrite:everwrite`) fired on trigger-1 only 1 of 3 runs, losing twice to editwright; as the installed user skill it fired 3 of 3 (T-20261017-2).
- Hypothesis: the namespaced name and the plugin listing change how the model weighs the skill against neighbours, so the harness measures a different listing than users get.
- Rule: measure before and after in the installed slot (the user skill the junction points at), swapping in the edited SKILL.md for the run and restoring it at once; use `--plugin-dir` only when nothing else is possible, and then run the before arm the same way.
- Evidence: T-20261017-2
- Scope: env:windows
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-17

### L-011 · 2026-10-17 · Short everyday writing needs its own words in the description
- Trigger: trigger-2 ("write me a short email to my landlord...") fired 2 of 3 on 2026-09-25 and 0 of 3 on 2026-10-17; every miss wrote the email with no tool call, though the description listed "emails" (T-20261017-1, T-20261017-2).
- Hypothesis: a list of document kinds reads as files and deliverables; a three-line email feels like a chat reply, so the model answers directly instead of loading a skill.
- Rule: the description says "however short", names letters and messages, and quotes the request form ('write me a quick email to...'). Measure held-out short requests (a text to a neighbour) and code or Q&A decoys after any description edit.
- Evidence: C-20261017-6, T-20261017-2
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-17

### L-010 · 2026-10-04 · Ghostwritten first person invents motives unless told not to
- Trigger: drafting two blog posts in Mark's name for markdavidrogers.com, the first draft said a question of his "was answered yes" and gave the whole month's work one motive. Neither was in any record; both were caught at the Step 4 reread, while every version number had been checked against the registries.
- Hypothesis: hard rule 2 reads as names, numbers and dates, so an agent checks those and still writes reasons, feelings and verdicts for the person, because a first-person blog asks for opinions.
- Rule: in first-person text written for someone, their reasons, feelings and verdicts are facts: use only what they said or their records show (logs, handoffs, notes), else write the plain version.
- Evidence: C-20261004-1; markdavidrogers-web PRs #32 and #33
- Scope: skill
- Status: promoted: C-20261004-1 · helpful 1 · harmful 0 · last_confirmed 2026-10-04

<!-- tells: off -->
### L-009 · 2026-10-04 · "The point is that" slipped past the checker
- Trigger: a blog draft had "The point is that the record lives on disk..."; `tells.py` passed it and only the reread caught the staging. The setup rules knew "the key point is" but not this form.
- Hypothesis: people also write "the point is", mostly as a purpose ("the point is to keep it small"); the staged form adds "that".
- Rule: "the (whole|main|real) point (here) is that" is a weak setup hit; the purpose form is not flagged. No hits on about 400 Markdown files across the Ai projects, so it adds no noise.
- Evidence: C-20261004-1 (`test_setup_inflation_rider`)
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-10-04
<!-- tells: on -->

### L-008 · 2026-09-30 · Saying the same thing twice in a row is a tell people don't make
- Trigger: Mark, looking at get-title-at-url's wiki: GitHub printed "Getting Started" from the file name, and the page's own `# Getting started` followed it. "Saying the same thing twice exactly is a mistake most humans wouldn't make" (2026-09-30). The wikiwright skill had taught it: its page-sets rule allowed a `#` heading repeating the title.
- Hypothesis: an agent writes each piece from its own template (a title, then a heading) and never sees the rendered page, so repeats the host or the previous block makes are invisible to it.
- Rule: never repeat the heading above, the title the host prints, or the paragraph before; `tells.py` flags them strong, with `--wiki` for wiki pages. Know what the host prints before writing the first line.
- Evidence: C-20260930-1; wikiwright:C-20260930-4 (its `check` does the same for wikis)
- Scope: skill
- Status: promoted: C-20260930-1 · helpful 1 · harmful 0 · last_confirmed 2026-09-30

### L-007 · 2026-09-28 · Scripts that save tokens: let the checker find and fix invisible characters
- Trigger: Mark asked to record every net token-saving process and script for the skills in use.
- Hypothesis: invisible characters can't be seen when rereading a file, so an agent checking by eye spends tokens and still misses them; the script finds all of them in one pass.
- Rule: never hunt for hidden characters by reading; run `tells.py <file>` and, on a `hidden-char` or `odd-space` hit, `tells.py --fix-hidden <file>`, which rewrites and re-checks in one call. The existing savers still apply: the checker's summary line instead of a reread for dashes and stock words (C-20260925-3, C-20260925-4), `--json` piped to a filter when only one category matters, and a batch run over a folder instead of one file at a time.
- Evidence: C-20260928-1; test `test_fix_hidden_rewrites_file`
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-09-28

### L-006 · 2026-09-25 · Clear `tests.failing` before re-running the failed case
- Trigger: the first rerun of outcome-1 after the fix still listed outcome-1 as failing in `evergreen.json`; one of three runs followed Step 0, reported it and ended with an offer, which failed the checker.
- Hypothesis: Step 0 is part of the skill, so the unit's own state is part of every test prompt.
- Rule: after a fix, clear the flag (`evergreen.py flag <unit> --clear-failing <id>`) before the confirming rerun, and record the run with `tested` afterwards.
- Evidence: T-20260925-4, confirmed 2026-09-25
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-09-25

### L-005 · 2026-09-25 · A headless `claude -p` runner tests this skill on native Windows, including shell cases
- Trigger: `claude plugin eval` refuses shell-granting cases on native Windows (evergreen-protocol:L-019), and action-1 needs a shell to run the checker.
- Hypothesis: plain `claude -p` has no sandbox requirement; an allowlist limits the shell to Python.
- Rule: stage a fresh folder per run, then run headless Claude Code with the prompt as its standard input: `claude -p --output-format stream-json --verbose --max-turns N --settings '{"disableAllHooks":true}' --allowedTools Skill Read Glob Grep Edit Write "Bash(python:*)"`, read `tool_use` events for Skill and the `tells.py` calls, and run the checker on the result yourself. A baseline adds `"skillOverrides":{"everwrite":"off"}` to the same settings. About 0.3 USD per action or outcome run, 0.2 per trigger run.
- Evidence: T-20260925-3, T-20260925-4
- Scope: env:windows
- Status: active · helpful 2 · harmful 0 · last_confirmed 2026-09-25

### L-004 · 2026-09-25 · Every regex in the checker gets a pathological-input test
- Trigger: the pre-publication review timed the first heading regex at 45 seconds on a 3,000-character line, and the comment and link-target substitutions went quadratic on 100 KB of repeated openers.
- Hypothesis: lazy groups followed by optional trailers (`(.*?)\s*#*\s*$`) and unbounded negated classes rescanned from every start position.
- Rule: bound repeated classes, prefer `str.find` loops for delimiters, and add each new rule's worst case to `Speed.test_pathological_lines_stay_fast`.
- Evidence: C-20260925-6, T-20260925-2, confirmed 2026-09-25
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-09-25

<!-- tells: off -->
### L-003 · 2026-09-25 · A negative sentence followed by "It ..." is usually a real list, not a contrast
- Trigger: the first version flagged "It does not trigger on the user's phrasing. It triggers and narrates..." in a human-reviewed README as a strong not-X-but-Y.
- Hypothesis: the split contrast is only reliable when the same framing verb repeats ("doesn't mean X. It means Y"); other verbs repeat for ordinary reasons.
- Rule: keep split-contrast rules strong only for the "mean" frame; any other repeated verb is weak. Probe every new strong rule on a few human-reviewed docs before release.
- Evidence: C-20260925-4, confirmed 2026-09-25
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-09-25

### L-002 · 2026-09-25 · Mojibake in piped PowerShell output is the console, not the checker
- Trigger: piping `python tells.py FILE` into `Select-String` in Windows PowerShell showed em dashes as three odd characters.
- Hypothesis: PowerShell decodes a native command's piped stdout with the console code page; the script writes UTF-8 correctly (it reconfigures stdout).
- Rule: read the checker's output directly or with `--json`; don't pipe it through PowerShell cmdlets when the matches matter.
- Evidence: same run printed correctly unpiped, 2026-09-25
- Scope: env:windows-powershell
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-09-25

### L-001 · 2026-09-25 · Off and on markers count only on their own line
- Trigger: SKILL.md mentions the marker in inline code; a review of the first checker version before its first run on SKILL.md found it would read that mention as a real marker and skip the rest of the file.
- Hypothesis: markers were matched before inline code was blanked.
- Rule: a marker switches the checker only when it is the whole line; a test covers the quoted case.
- Evidence: C-20260925-4 (`test_quoted_marker_does_not_switch_off`), confirmed 2026-09-25
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-09-25
<!-- tells: on -->
