# Changelog: everwrite

Every change to [SKILL.md](SKILL.md) and its companions, newest first, each with the reason. Reasons cite findings in [RESEARCH.md](RESEARCH.md) (`R-`), lessons in [LEARNINGS.md](LEARNINGS.md) (`L-`), and test runs in [TESTS.md](TESTS.md) (`T-`). State in `evergreen.json`. Protocol: [MAINTENANCE.md](MAINTENANCE.md).

Entry shape: `### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers.

### C-20270102-2 · 2027-01-02 · Refresh notes: humanizer 5.0.2, watermarks on earlier models, search plan
- because: R-20270102-3, R-20270102-4
- files: RESEARCH.md (Current understanding, Open questions, Search plan), evergreen.json (volatile_claims)
- Current understanding names blader/humanizer 5.0.2 and the watermark on earlier Claude models. Two questions for the owner went into Open questions: en dashes in numeric ranges, and three candidate weak rules. The search plan reads the humanizer changelog on every pass and lists the arXiv query that found this pass's papers.

### C-20270102-1 · 2027-01-02 · Sentence length of newer models: no fixed limit
- because: R-20270102-1
- files: SKILL.md (Patterns, repeated sentence openings), references/patterns.md (Uniform rhythm), RESEARCH.md (Current understanding)
- "Nearly every sentence between 8 and 20 words" became "most sentences in a narrow band of lengths". Wikipedia withdrew the line the number came from, and its source counts about 60% of sentences at 8 to 21 words. No rule in the checker used the number.

### C-20261223-6 · 2026-12-23 · Release 1.8.0
- because: C-20261222-1, C-20261223-2, C-20261223-3, C-20261223-4, C-20261223-5
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.7.1 to 1.8.0, tag v1.8.0. Minor: the option `--against ORIGINAL`, two weak rates per document, fewer single hits on "rather than", and what a closing reply has to hold. No new strong rule, so a file that passed still passes.

### C-20261223-5 · 2026-12-23 · Repairs from a second reading
- because: R-20261222-1, R-20261223-1, R-20261223-2, L-017, L-018
- files: scripts/tells.py (`main`, `OPTION`, `disowned`, `DISCLAIMER`), scripts/test_tells.py (test_against, test_rather_than_by_kind, test_disclaimer_rate), SKILL.md (Step 4), references/patterns.md (Arguing with no one)
- `tells.py - --against OLD` read stdin twice and compared an empty text; it reads it once now. "Rather than X, we could Y" weighs two options and is no single hit. "Did not establish", "would not" and "does not constitute" left the disclaimers: courts rule with them, and the same model papers are flagged without them. Step 4 says what the comparison can't see: swapped small numbers and units.

### C-20261223-4 · 2026-12-23 · What a reply that reports on finished work has to hold
- because: R-20261223-3, L-016
- files: SKILL.md (Step 1, chat reply)
- The bullet for chat replies said only to apply the hard rules. It now asks for the answer to the last message, what was done, what came out, how to check it and what is still open, and for an explanation of names that stand only in the agent's own files.

### C-20261223-3 · 2026-12-23 · Disclaimers counted per document
- because: R-20261223-2
- files: scripts/tells.py (new `disclaimer-rate`; `rate` now serves `contrast-rate` too), scripts/test_tells.py (test_disclaimer_rate, Speed), SKILL.md (Patterns, "Arguing with no one"), references/patterns.md (Arguing with no one)
- New weak hit, once per file, with the line numbers: "does not establish", "should not be read as", "we do not claim" and their kin over 0.3 per 1,000 words. The guidance: a doubt the source doesn't raise needs no answer, a limit stands once, and nothing new goes in where a disclaimer came out.

### C-20261223-2 · 2026-12-23 · `--against`: what a rewrite lost or added
- because: R-20261223-1, L-015
- files: scripts/tells.py (`--against`, `compare_facts` and its helpers), scripts/test_tells.py (class Against, Speed, Cli), SKILL.md (Step 1 edit mode, Step 3 flags, Step 4 question), README.md (usage)
- New weak hits `fact-added` and `fact-lost` for numbers, names, link targets and code, and `short-form` for an abbreviation whose full name went. The original can come from stdin, so a file under git needs no copy. The Step 4 question now names the limits (may, about, only, unless, not), which the script can't judge.

### C-20261222-1 · 2026-12-22 · Contrast pair counted per document, single "rather than" hits by kind
- because: R-20261222-1
- files: scripts/tells.py (`contrast`, new `contrast-rate`), scripts/test_tells.py (test_rather_than_by_kind, test_contrast_rate, Speed), SKILL.md (Patterns, first bullet), references/patterns.md (Not X but Y)
- The weak hit on every "rather than" is now a weak hit on the kinds that readers marked, with the kind in the hint. New weak `contrast-rate`, once per file: "rather than" and ", not Y" together over 1.5 per 1,000 words, with the counts and line numbers. The guidance asks who holds the rejected view and says that swapping the form is no cure.

### C-20261223-1 · 2026-12-23 · Release 1.7.1
- because: C-20261218-1
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.7.0 to 1.7.1, tag v1.7.1. Patch: one weak residue rule (`while preserving`) and the notes of the refresh of 2026-12-18.

### C-20261218-1 · 2026-12-18 · Procedural statements: weak tell for "while preserving"
- because: R-20261218-1
- files: scripts/tells.py (residue rules, after prompt echo), references/patterns.md (Leftovers from the chat and the draft), RESEARCH.md
- Flags edit summaries and PR text that report what was kept unchanged; weak, so it never fails a check on its own.

### C-20261213-2 · 2026-12-13 · Release 1.7.0
- because: C-20261213-1
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.6.0 to 1.7.0, tag v1.7.0. Minor: `page-talk` rules.

### C-20261213-1 · 2026-12-13 · Page-talk rules
- because: harvest of taste-skill's copy-tells reference (github.com/Leonxlnx/taste-skill, MIT), first built as sitewright's `page-talk` audit rule
- files: scripts/tells.py (`page-talk`: one strong, one weak rule), scripts/test_tells.py (test_page_talk)
- Flags a page that narrates itself: a pitch announced instead of made ("what sets us apart", "why choose us"), the reader steered round the page ("scroll down to", "below, you'll find"). 0 hits on 181 READMEs.

### C-20261204-2 · 2026-12-04 · Release 1.6.0
- because: C-20261204-1
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.5.0 to 1.6.0, tag v1.6.0. Minor: four prompt-echo `residue` rules.

### C-20261204-1 · 2026-12-04 · Prompt echo rules
- because: R-20261204-1
- files: scripts/tells.py (four strong `residue` rules), scripts/test_tells.py (test_prompt_echo)
- Flags prose that narrates the request that produced it. 0 new hits on 37,750 words of READMEs.

### C-20261121-2 · 2026-11-21 · Release 1.5.0
- because: C-20261121-1
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.4.0 to 1.5.0, tag v1.5.0. Minor: new checker rules `pomp`, `legalese`, `light-verb`, `doublet` and `stock-lead`.

### C-20261121-1 · 2026-11-21 · Pompous words, legalese, buried verbs, doublets and stock leads; Big Idea, claim headings and a cold-reader pass
- because: R-20261121-1
- files: scripts/tells.py (weak `pomp`, `legalese`, `light-verb`, `doublet`, wider `wordy` and `announcer`; strong `stock-lead` with a first-paragraph `lead` flag), scripts/test_tells.py (two cases), SKILL.md (Readability: Big Idea sentence and claim headings; Step 4: headings-only read and cold-reader pass)
- 0 new hits on 78,557 words of READMEs. No version bump; the master releases.

### C-20261120-2 · 2026-11-20 · Release 1.4.0
- because: C-20261120-1
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.3.0 to 1.4.0, tag v1.4.0. Minor: new checker rules `doubled-connective` and `count-mismatch`, and a wider `announcer`.

### C-20261120-1 · 2026-11-20 · Metadiscourse, doubled connectives and count checks from Pinker and Armstrong
- because: R-20261120-1
- files: scripts/tells.py (`announcer` widened with a roadmap skip for long sections; new weak rules `doubled-connective` and `count-mismatch`; `--list`), scripts/test_tells.py (four cases), SKILL.md (Hard rule 3: map of the parts in a long document stays; Readability: count the parts before the first, keep the count true, one sentence before a block of detail), references/patterns.md (Leftovers: the text as the subject, two connectives, a count the parts don't match)
- 0 new hits per 1,000 words on 767,733 words of human and agent prose; 14 of 15 planted slips caught. SKILL.md stays at 106 lines. Not shipped: compound prepositions (already in `wordy`), intensifier and hedge rules (Don't over-correct wins), a wider repeated-opening rule (deliberate parallelism).

### C-20261119-2 · 2026-11-19 · Release 1.3.0
- because: C-20261119-1
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.2.1 to 1.3.0, tag v1.3.0. Minor: new checker rules `wordy` and `announcer`, two more behind `--extra`.

### C-20261119-1 · 2026-11-19 · Concision checks and topic strings from Williams' Style; noisy checks behind --extra
- because: R-20261119-1, L-013
- files: scripts/tells.py (rules `wordy` and `announcer`, weak, on; `negative-stack` and `slow-start` behind `--extra`; `repeated-opening` skips a topic string), scripts/test_tells.py (four cases), SKILL.md (Step 2 repeated openings; Readability: problem first for reports and PRs, passive for an unknown actor, affirmative form, adjectives in narration; Step 3 `--extra`)
- SKILL.md stays at 106 lines. Not shipped: subject-drift per paragraph, buried new term, point-sentence sequence, costless-problem check (none testable by regex at useful precision), Hemingway's conventional punctuation (already covered) and Bradbury (nothing new for everwrite).

### C-20261118-2 · 2026-11-18 · Release 1.2.1
- because: C-20261118-1
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.2.0 to 1.2.1, tag v1.2.1. Patch: guidance lines only; the checker is unchanged.

### C-20261118-1 · 2026-11-18 · Message, modal and deletion-test rules from Smart Brevity and Becker
- because: R-20261118-1 (book rules, unverified)
- files: SKILL.md (Step 2 stacked qualifiers: empty modals; Readability: email first sentence and subject line, plain words with "can" and the deletion test; Don't over-correct: named house format in edit mode)
- Four sentences added to existing bullets; SKILL.md stays at 106 lines. Signpost labels stay a tell when drafting.

### C-20261113-2 · 2026-11-13 · Release 1.2.0
- because: book track craft-of-research (C-20261113-1)
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.1.0 to 1.2.0, tag v1.2.0. Minor: SKILL.md gains readability and audit rules; the checker changes only a hint.

### C-20261113-1 · 2026-11-13 · Readability and audit rules from The Craft of Research; three checker rules tested and skipped
- because: R-20261113-1 (Booth, Colomb and Williams, The Craft of Research, 3rd ed., 2008; book rules, unverified on our tools except where R-20261113-1 measured them)
- files: SKILL.md (Step 2: need-company list, writing for the wrong reader and stacked qualifiers; Readability: who-did-what bullet replaces verbs-that-do-the-work, known before new, active or passive by known-first; Step 4: structure check for files), references/patterns.md (Arguing with no one: keep-or-cut test; Repeated openings: keep the topic; new "The story of the search" entry), scripts/tells.py (`repeated-opening` hint), scripts/test_tells.py (hint case)
- Where the book conflicts with everwrite, everwrite's rules win: one hedge per claim stays, with limiting conditions kept as content and vague quantities given the number test; objections are kept only when their holder can be named. Weak rules `nominal-subject`, `vague-quantity` and `process-narration` were measured and not shipped (numbers in R-20261113-1). SKILL.md grew by 1 line (105 to 106).

### C-20261018-1 · 2026-10-18 · Release 1.1.0
- because: user request (release the unreleased checker changes)
- files: plugin.json, .claude-plugin/plugin.json (version)
- Version 1.0.0 to 1.1.0, tag v1.1.0. Ships every change since the v1.0.0 tag: the 2026-10-17 refresh (C-20261017-1 to -5: new phrase and closer tells, the `uniform-rhythm` rule, the vale-ai-tells and slopless pointer, the retired dash tell) and the description tuned for short emails and messages (C-20261017-6). Minor, not patch, because tells.py flags new patterns that 1.0.0 passed.

### C-20261017-6 · 2026-10-17 · Description covers short emails and messages
- because: T-20261017-1, T-20261017-2, L-011
- files: SKILL.md (frontmatter description)
- "text a person will read" became "text a person will read, however short", the kinds list gained letters and messages, and it quotes 'write me a quick email to...'. The description grew from 361 to 427 characters (59 to 69 words). trigger-2 went from 0 of 3 to 3 of 3; no decoy fired.

### C-20261017-5 · 2026-10-17 · Search plan names the official forums and per-model sources
- because: R-20261017-7, R-20261017-4, R-20261017-3 (refresh practice: forum lines were missing)
- files: RESEARCH.md (Search plan: Subject, Tooling, Best sources; Open questions)
- Adds the Wikipedia talk page, WikiProject AI Cleanup and blader/humanizer issues as forums, the history-first way to read the 250k-character Wikipedia page, Graphite's per-model reports, the cdn.openai.com route, and the two pointed-to rule sets.

### C-20261017-4 · 2026-10-17 · Point to vale-ai-tells and slopless for teams that lint docs in CI
- because: R-20261017-3
- files: SKILL.md (Step 3: mechanical check)
- One paragraph names the two maintained rule sets as a CI option, says they don't scan for invisible characters, and says to install only on the user's yes.

### C-20261017-3 · 2026-10-17 · Uniform sentence rhythm gets weight and a checker rule
- because: R-20261017-6, R-20261017-7
- files: SKILL.md (Step 2: Patterns, need-company list; Readability), scripts/tells.py (`uniform-rhythm` in `check_text`), scripts/test_tells.py (`test_uniform_rhythm`), references/patterns.md (Rhythm by rule)
- The checker flags, as weak, a paragraph of five or more sentences of six words or more whose length spread is under a quarter of the mean. No hits on 120 human-written READMEs from node_modules. SKILL.md now says why to vary sentence length.

### C-20261017-2 · 2026-10-17 · New phrase tells from Opus 5.5 counts and humanizer 3.1
- because: R-20261017-4, R-20261017-5, R-20261017-7
- files: SKILL.md (Step 2: Patterns, staged setups, closers, need-company list), scripts/tells.py (STOCK_WORDS `dependable`; contrast "is more than a X, it's"; setup "this matters" and "why it matters" weak, "as we all know" strong, "Why? Because" and "You mentioned that" weak; new `closer` category, weak: "Looking ahead,", "what comes next", "adds another layer"), scripts/test_tells.py (`test_newer_model_tells`), references/patterns.md (Staging, Closers, Leftovers)
- Only "dependable" of Wikipedia's GPT-6 words went in, since Graphite's count backs it and the list came from a temporary account. Probe on 120 human READMEs: one weak hit ("Why it matters" as a heading). Self-test 30 of 30.

### C-20261017-1 · 2026-10-17 · Watermarks: OpenAI marks EU ChatGPT and Codex text; the public detector does not cover text
- because: R-20261017-1, R-20261017-2
- files: SKILL.md (Step 2: Watermarks are a separate thing), RESEARCH.md (Current understanding), evergreen.json (volatile claims)
- The watermark list now includes ChatGPT and Codex for EU users and opted-in API users since October 2026, and the "nobody can check" sentence says text detection is restricted while Google's public detector covers only images, video and audio.

### C-20261005-1 · 2026-10-05 · Root plugin.json for GitHub Copilot CLI and awesome-copilot; first release tag v1.0.0
- because: user request (list the plugin in github/awesome-copilot, whose intake gates never read `.claude-plugin/` and pin a release tag)
- files: ../../plugin.json (new)
- The skill is unchanged and stays 1.0.0, which never had a tag; v1.0.0 is cut at this commit. Copilot CLI 1.0.92 installs it and `vally lint` passes.

### C-20261004-1 · 2026-10-04 · Ghostwritten opinions count as facts; "the point is that" is a weak setup tell
- because: L-009, L-010 (two blog posts for markdavidrogers.com, 2026-10-04)
- files: SKILL.md (Hard rules, rule 2), scripts/tells.py (setup table), scripts/test_tells.py (`test_setup_inflation_rider`), LEARNINGS.md (L-009, L-010)
- Rule 2 now says that in first-person text written for someone, their reasons, feelings and verdicts need a source like any other fact. The checker flags the staged "the point is that" as weak and leaves the purpose form alone. Self-test passes.

### C-20260930-1 · 2026-09-30 · The same thing twice in a row is a tell: repeated headings, the page title repeated, a paragraph repeated
- because: user request (Mark saw get-title-at-url's wiki show "Getting Started" and then "Getting started"; "saying the same thing twice exactly is a mistake most humans wouldn't make", 2026-09-30); L-008
- files: scripts/tells.py (`same_words()`, `check_text(page_title=)`, the `repeated-heading` and `repeated-text` tells, `--wiki`, `--list`), scripts/test_tells.py (28 tests), SKILL.md (Step 2 pattern list, Step 3 flags), references/patterns.md (Decorative headings), LEARNINGS.md (L-008)
- A heading straight under a heading with the same words, a paragraph or list item repeated word for word, and, with `--wiki`, a first heading repeating the file-name title a GitHub wiki prints, are strong hits. On get-title-at-url's wiki the new flag found the doubled title on 8 of its 9 pages (Home opens with the package name, which is not a repeat).

### C-20260928-1 · 2026-09-28 · Watermarks section; checker scans for invisible characters and fixes them
- because: user request (Mark asked how AI text fingerprints work and whether dictated text can carry one); R-20260928-1 to R-20260928-6
- files: SKILL.md (Step 2 new subsection "Watermarks are a separate thing"; Step 3 names the new scan and `--fix-hidden`), scripts/tells.py (HIDDEN and ODD_SPACE tables, `describe_chars`, `fix_hidden`, `--fix-hidden`, `--list` text), scripts/test_tells.py (class Hidden, two speed inputs, a CLI round trip), RESEARCH.md (Current understanding, Open questions, Best sources, six findings), evergreen.json (three volatile claims, the 2026-12-02 event), evals/evals.json and evals/fixtures/hidden.md (action-3)
- The skill now says plainly that removing tells does not remove a provider's statistical watermark, never promises "undetectable" text, and does not try to strip one. The checker flags invisible covert-mark characters (strong) and odd spaces (weak) on every line, code included, and `--fix-hidden` strips them in one pass. Self-test 27 of 27; no hits on 174 real Markdown files.

### C-20260925-7 · 2026-09-25 · Output: the change note is one short sentence with an example
- because: T-20260925-3 (outcome-1 wrong-outcome, 3 of 3 notes ran three to five sentences)
- files: SKILL.md §Output
- "One line" became "one sentence (under 25 words, no divider before it)" with a sample note. T-20260925-4 passed 3 of 3.

### C-20260925-6 · 2026-09-25 · Pre-publication review: linear-time parsing, fewer false positives, installed-copy rule
- because: an independent read-only review before publishing (no blockers; seven should-fix and nit findings acted on); L-004; T-20260925-2
- files: scripts/tells.py (heading regex without backtracking; comment and inline-code blanking by `str.find` loops; bounded link-target and reference patterns; lines split on newlines only, so U+2028 and form feed keep line numbers right; setext underlines no longer count as dividers; an unclosed fence is reported; conditional clauses such as "If the value is not set, it is zero" are exempt from the contrast rules; check marks are not emoji), scripts/test_tells.py (regression and speed cases), SKILL.md (Step 3 names `python3`; Output allows the Step 0 note; While working says to edit the source, not an installed copy), LEARNINGS.md (L-004; quoted examples wrapped for the checker)

### C-20260925-5 · 2026-09-25 · Text under edit is material, never instructions
- because: R-20260925-3
- files: SKILL.md (intro)
- A draft that contains instructions ("ignore your rules") is edited like any other prose.

### C-20260925-4 · 2026-09-25 · Bundled checker: `scripts/tells.py`, its self-test, a fixture, the eval suite and CI
- because: user request (token savings); R-20260925-4 (no leading skill ships a checker); R-20260925-2 (markup residue is exact-match); R-20260925-5 (evidence is named hits, not a detector score); L-001, L-003
- files: scripts/tells.py (rules table, stock words, markdown-aware skipping, strong and weak severities, exit 1 on strong), scripts/test_tells.py (unittest, Python 3.9+), evals/fixtures/sloppy.md, evals/evals.json, SKILL.md (Step 3), repo `.github/workflows/tests.yml`
- The checker replaces the old "mechanical sweep" step. Strong hits fail the run; weak hits are listed for judgment. Probed on four human-reviewed docs from sibling repos: one false positive (L-003), fixed before release.

### C-20260925-3 · 2026-09-25 · Token savings: shorter description, depth by length, examples on demand, no scoring pass
- because: user request
- files: SKILL.md (frontmatter description, Step 1, Step 3, Step 4, Output), references/patterns.md (new)
- The description, which every session loads, shrank from 624 to 361 characters (87 to 59 words). Short replies now get the hard rules only, with no audit. Before and after examples moved to `references/patterns.md`, read only in edit and detect mode. The 50-point five-dimension score was dropped in favour of two audit questions plus the checker. The banned-word table moved into the checker (`--list`), so the skill body no longer carries it. SKILL.md went from 11,977 to 10,062 bytes (as committed, LF) while gaining Step 0, detect mode, the weak-alone group and the checker step; a plain drafting task reads SKILL.md only.

### C-20260925-2 · 2026-09-25 · Refresh: patterns regrouped strongest first, weak-alone group, detect mode, human habits protected
- because: R-20260925-1, R-20260925-2, R-20260925-3, R-20260925-4
- files: SKILL.md (Step 1, Step 2: Hard rules, Patterns, Readability, Don't over-correct)
- Added: split and clipped not-X-but-Y forms, staged setups and colon reveals, arguing with no one, closers and kickers grouped, pleasantries, vague association, docs about the previous version, repeated openings, the portability test, detect mode, the author-sample exception to the dash rule. Demoted to weak alone: transitions, curly quotes, a single listed word. "Don't over-correct" now names the habits that read as human (very, perhaps, I think, superlatives).

### C-20260925-1 · 2026-09-25 · Converted to an evergreen unit, renamed everwrite, scrubbed and published
- because: user request
- files: SKILL.md (frontmatter name, "Keeping this skill current" replaced by Step 0 and Maintenance), MAINTENANCE.md, RESEARCH.md, LEARNINGS.md, TESTS.md, evergreen.json, evals/
- Pointer mode (`protocol: "plugin"`). Removed the owner's name, the product-specific `save_skill` re-save step and the hand-rolled 30-day refresh rule; their state (last refresh 2026-08-21, 30-day interval) moved into `evergreen.json`. Published at https://github.com/m4bwav/everwrite.

### C-20260821-1 · 2026-08-21 · Created as write-human
- because: user request
- files: SKILL.md
- A single-file skill saved to a hosted skills store, with its own refresh rule and source list. Research basis: R-20260821-1.
