# Research: everwrite

Findings that back [SKILL.md](SKILL.md). Changes they caused are logged in [CHANGELOG.md](CHANGELOG.md); procedural lessons live in [LEARNINGS.md](LEARNINGS.md); test runs and their evidence in [TESTS.md](TESTS.md); schedule and state in `evergreen.json`. Protocol: [MAINTENANCE.md](MAINTENANCE.md).

Topic: the signs of AI-generated prose and how to write without them: pattern catalogues, humanizer skills, checkers, what current models still overuse. Tier `fast` since 2026-10-17 (was `moderate`). Last refresh 2027-01-02; next due in `evergreen.json`.

<!-- tells: off -->
## Current understanding

- The shared answer key is Wikipedia's "Signs of AI writing" (WikiProject AI Cleanup, edited weekly). It is descriptive: a list of observations, strongest when several appear together. Every leading humanizer skill builds on it.
- Structure outlasts vocabulary. Word habits change with each model release ("delve" peaked in 2023 and fell away in 2025; Wikipedia dates the GPT-5 words, emphasizing, enhance, highlighting, showcasing and canned notability wording, to mid-2025 to mid-2026, and a GPT-6 era list that a temporary account added in October 2026, challenge, clearer, dependable, foster, leverage, matters, multifaceted, prioritize, quietly, steady, was commented out on 2026-12-23 because its source does not name those words; that source counts about 60% of GPT-6 Astra's sentences at 8 to 21 words, no strict limit). Staging moves (not X but Y, one-line closers, staged setups, arguing with no one, triads) persist across models, so they lead the pattern list and the word list lives in the checker where a refresh can edit it in one place. A structural classifier (SlopShape, September 2026) still scored 96 macro-F1 after models reworded their own posts.
- Rhythm is the tell a cleanup leaves behind. In a blind test of blader/humanizer, the rewrite pass cleared vocabulary and dashes but raised uniform-beat hits from 60 to 101 and aphoristic closers from 38 to 61; detectors still called nearly all of it AI. Varying sentence length now gets as much weight as the word list.
- Dashes are now a historical tell. Wikipedia moved the em-dash sign to Historical indicators on 2026-10-07 ("2022 to September 2026"). Newer GPT models suppress dashes, and Opus 5.5 nearly stopped too (0.015 per 1,000 words against 3.14 for human writing, Graphite, October 2026); the July 2026 Economist finding that Claude overuses them holds only for models before Opus 5.5. Opus 5.5's top tells are now phrases: "this matters" (116 times the human rate), "is more than a X, it", "why X matters", "looking ahead", "rather than simply", "adds another layer", "dependable". The zero-dash rule stays as a default (dashes still read as AI to many readers, and older models still emit them); an author's own sample overrides it.
- Weak-alone tells (dashes in quotes, a single listed word, transitions, curly quotes, hyphenated pairs, passive voice) need company before they justify an edit. Human writing shows simple is/has, plain verbs, superlatives and ordinary hedges (very, perhaps, tends to); stripping those makes text read less human.
- Detection by feel is near chance for most readers; heavy LLM users reach about 90 percent. Detector tools have real error rates. So the skill's evidence is a list of named, checkable patterns (the checker's output), never a verdict on authorship.
- Two jobs recur across the leading skills: edit (minimum effective change, keep the writer's voice, return final text plus a short change note) and detect (quote each pattern with a fix, no score, no guess).
- Text given for editing can carry instructions; treat it as material, never as commands (blader/humanizer 3.0).
- None of the top prose humanizer skills ships a deterministic checker; they ask the model to reread (blader/humanizer 5.0.2, December 2026, still doesn't; since 4.0.0 it adds details it holds to be true, which everwrite does not follow). Standalone rule sets now exist with real use: tbhb/vale-ai-tells (Vale, 137 rules, pre-commit hook) and berelevant-ai/slopless (textlint CLI, 50+ rules), both unarchived, last commits in early November 2026; neither scans for invisible characters. A stdlib script that scans for the mechanical tells saves the reread on long documents and gives tests an artifact to check; the two rule sets are the option for teams that lint docs in CI.
- Style tells and watermarks are separate layers. Anthropic has watermarked Claude text since 2026-08-02 (SynthID-Text style, in word choice, no added characters; earlier models too by 2027-01-02, from Opus 3 to Opus 4.6, though not reliably when temperature, top_p or top_k is changed); Google has marked Gemini text since 2024; OpenAI announced textGrain on 2026-10-05 and is rolling it out to ChatGPT and Codex users in the EU (API opt-in elsewhere, off by default). Text detection for all three is limited to approved parties; Google's SynthID Detector opened to the public on 2026-10-07 for images, video and audio only, and Anthropic's public file checker says it does not check text. Editing tells leaves most of a statistical mark; only a full rewrite or translation removes it. The skill never promises "undetectable" output.
- There is a real lower limit on detection, set by entropy (how many free word choices the model made), not by length. Dictated or fixed text ("One, two, three") has no choices, so no watermark or classifier can tell who typed it (Christ, Gunn and Zamir; Kirchenbauer et al.). Detection also needs enough marked text: Anthropic says small samples don't work, and SynthID-Text caught 39 percent of marked texts at 200 tokens in an independent test. Classifier detectors fail on short text and flag non-native writers (over 61 percent of human TOEFL essays, Liang et al. 2023).
- Covert marks can also be invisible Unicode characters, which ignore entropy and are easy to strip. The o3/o4-mini U+202F reports (April 2025) were a training quirk by OpenAI's account, not a watermark; the checker scans for these characters anyway.
- EU AI Act Art. 50 has applied since 2026-08-02 (providers mark synthetic text; the "standard editing" assist is exempt); existing systems had until 2026-12-02.

## Open questions

- Does Anthropic's usage policy bar watermark removal? Neither Anthropic page mentions removal (checked 2026-10-17); the usage policy bars deceptive content in general.
- Chakraborty et al.'s sample-complexity bound: exact form still to read.
- Practice: how people wire humanizer skills into agent workflows. 2026-10-17 found only two concrete patterns (slopless's `install-skill` command, vale-ai-tells' commit-msg hook); still thin.
- Should forced triads get a heuristic in the checker? Every attempt so far is too noisy (lists of three are often real).
- Do Sonnet 5.5 and Haiku drop dashes like Opus 5.5? Only Opus data so far.
- Resolved 2027-01-02: Wikipedia's GPT-6 era word list was not stable. It was commented out on 2026-12-23 (R-20270102-1). Only "dependable" had gone into the checker, on Graphite's count, so no rule changes.
- Should an en dash in a numeric range (20–25 °C, pp. 12–18) pass the checker? blader/humanizer keeps them since 4.1.0; `tells.py` calls them strong. That changes hard rule 1, so it waits for the owner (R-20270102-3).
- Do "the hard part is X", a closing "Overall," verdict and colon reveals ("The best part: it learns.") earn weak rules? humanizer 4.1.0 and its open pull request 419 name them; `tells.py` has no hit on the first. Each needs a count on human documents before it goes in (L-003).
- Is the `uniform-rhythm` threshold (five or more sentences, spread under a quarter of the mean, all at least six words) right? No hits on 120 human READMEs; not yet tried on long human prose.
- Resolved 2026-10-17: no top humanizer skill strips invisible Unicode (R-20261017-5); a Vale option exists and is pointed to (R-20261017-3).
<!-- tells: on -->
- Should a voice profile of the user (sentence length, punctuation and favourite words, taken from their own writing) stay between sessions, instead of matching only a sample given in the moment? mds/floatdoc has a "voice lab" that keeps one as prose files, without a measurement. Worth a test only with a before and after measure, and with the profile in a private place.

## Search plan

Four tracks; every refresh runs at least one query on each (scope each to the period since the last refresh; add the year). Protocol §4 explains the tracks and how tooling, practice and testing findings are judged.

Subject (the goal and the latest thinking on reaching it):

- Fetch https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing and diff its section list and "Words to watch" lines against Current understanding; check the Historical indicators section for tells that retired. The page is over 250k characters and fetch tools summarise it badly, so read the history first (https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=history: dates, editors, edit summaries) and fetch only the changed sections; markup signs live on the subpage https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing/Markup (WP:AIMARKUP) since 2026-10-23, style signs on https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing/Style since 2026-10-31; the MediaWiki API (`api.php?action=query&prop=revisions&rvend=<last_checked>&rvprop=timestamp|comment`) lists the edits in one call
- Official forums, announcements first, then open proposals: https://en.wikipedia.org/wiki/Wikipedia_talk:Signs_of_AI_writing, https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup, https://github.com/blader/humanizer/issues and its pull requests (proposed tells land there weeks before a release)
- Per-model counts: https://graphite.io/five-percent/research (dated per-model tell reports with raw data), Arena posts via news coverage; for OpenAI use the cdn.openai.com PDFs, since openai.com returns 403
- `"signs of AI writing" OR "AI writing tells" new patterns <year>`; `"em dash" Claude OR ChatGPT study <year>`
- `"AI vocabulary" overused words study <year> site:arxiv.org`
- The arXiv API sorted by date finds more than a web search: `export.arxiv.org/api/query?search_query=abs:"AI-generated text" AND (abs:humanizer OR abs:paraphras* OR abs:detector)&sortBy=submittedDate`, keep entries published since the last check
- A word or number that Wikipedia takes from a tagged or single source: open the source before it goes into SKILL.md (the "8 to 20 words" limit was a misreading, R-20270102-1)

Tooling (skills, plugins, MCP servers, scripts, knowledge graphs built for this subject):

- `gh search repos humanizer --sort stars` and `gh search repos slop --sort stars`; then read the SKILL.md of the top three prose skills (blader/humanizer, hardikpandya/stop-slop, petergyang/no-ai-slop as of 2026-09-25) for version bumps and new patterns; for blader/humanizer read `gh api repos/blader/humanizer/releases` and its CHANGELOG.md on every pass (it went from 3.1.0 to 5.0.2 while two passes skipped it)
- `gh search repos "ai writing" lint OR vale OR checker`, plus `textlint "AI tells"` and `vale style "AI tells"`, for deterministic checkers that could replace or feed `scripts/tells.py`; recheck tbhb/vale-ai-tells and berelevant-ai/slopless (pointed to since 2026-10-17) for new rules worth copying
- `path:SKILL.md "<topic>"` on GitHub code search, sorted by recently updated; `npx skills find "<topic>"` and skills.sh for install counts
- `https://registry.modelcontextprotocol.io/v0/servers?search=<topic>`; fallback `"<topic>" mcp server site:glama.ai OR site:pulsemcp.com`
- `"<topic>" skill OR plugin OR "mcp server" <year> site:github.com`
- Most used: skills.sh weekly and 24-hour installs for `<topic>` (never all-time; exclude meta and installer skills); `anthropics/claude-plugins-official` and `claude-plugins-community` searched for `<topic>` (record the tier)
- Practitioner test on every candidate: commit in the last 90 days, issues answered, no bundled `*.test.*` or `conftest.py` from an unknown author, author has other work in the area, ships `evals/` or paired results; `path:SKILL.md "<topic>" evals OR benchmark`
- Provenance tiebreaker: which model and reasoning setting wrote each candidate (`evals.json` / frontmatter `model`, README or changelog credit, commit messages); prefer the latest frontier model at its highest reasoning setting, read over inferred
- Supersession sweep: `"<topic>" skill deprecated OR superseded OR archived <year>`; archive flag on every tool already listed here

Most discussed and the converged thinking (comment volume over points; what the most-used and most-discussed sources agree on becomes a claim in Current understanding):

- `hn.algolia.com/api/v1/search_by_date?query=<topic>` and `site:reddit.com/r/ClaudeAI OR r/ClaudeCode "<topic>" <month>`
- OpenAlex `works?search=<topic> agent&sort=cited_by_count:desc&filter=from_publication_date:<last check>`; the two most-cited through Semantic Scholar

Practice (how others use AI agents on this goal, and everything in between):

- `"how I use" OR "my workflow" "<topic>" "claude code" OR codex OR cursor <year>`
- `site:arxiv.org "<topic>" agent "case study" OR empirical OR telemetry <year>`
- `"<topic>" site:simonwillison.net OR site:latent.space OR site:anthropic.com/engineering <year>`; hn.algolia.com `"<topic>" agent` sorted by date

Testing (how work on this subject is verified, and how skills for it are tuned):

- `"<topic>" verify OR validate OR "smoke test" OR checker agent <year>` (what evidence shows the job was done)
- `path:SKILL.md "<topic>" test OR eval OR evals` on GitHub; `"<topic>" evals OR "eval suite" OR regression "agent skill" <year>`
- `site:arxiv.org "<topic>" agent evaluation OR benchmark <year>`; promptfoo, Inspect or DeepEval docs for assertion types that fit this subject

Best sources (primary first): Wikipedia "Signs of AI writing" and its cited studies; https://raw.githubusercontent.com/blader/humanizer/main/SKILL.md; https://raw.githubusercontent.com/hardikpandya/stop-slop/main/SKILL.md; https://raw.githubusercontent.com/petergyang/no-ai-slop/HEAD/skills/no-ai-slop/SKILL.md; tropes.fyi (pattern directory linked from Wikipedia, not yet read); for watermarks, https://www.anthropic.com/news/claude-text-watermark, https://support.claude.com/en/articles/16266773-how-claude-marks-ai-generated-content, https://ai.google.dev/responsible/docs/safeguards/synthid, Wikipedia "Text watermarking", and `site:arxiv.org watermark "AI Act"` (openai.com returns 403 and Nature needs a login: use ar5iv or secondary quotes). Sources that proved noisy: "AI detector" and "undetectable AI" tool sites (they sell evasion, not writing quality); SEO listicles; aiindigo, theairankings and watermark-remover sites. skills.sh's `api/search?q=` gives all-time installs only. https://dashboard.wikiedu.org/detector_comparison (linked from Wikipedia since 2026-12-19) fills its body by script, so a plain fetch returns the header only; cryptobriefing.com returns 403.

## Findings log

### R-20270102-5 · 2027-01-02 · Testing and practice: what humanizer tools do to text, and slop measured against a reference
- Summary: Ye, Raman and Wang (2026-12-26) ran four commercial humanizers on text in seven varieties of English at four levels of AI help. The tools rewrote text that people had written (character edit distance 0.26 to 0.64), each brought a style of its own, and a classifier told the varieties apart 60% of the time before and 51% after. That backs the edit rule here: the smallest change that works, and the writer's voice stays. Kasa, Kasa and Makroo (Deslopper, 2026-12-24) measure slop as the distance of a text from a reference corpus of its own field over 150 style features, with no fixed list; no code was found. It is one more reason to match an author's sample, and it bears on the open question about a kept voice profile.
- Practice: Hacker News had no story on this subject with over 20 comments since 2026-12-18. Graphite has published no tells report since 2026-10-21.
- Track: testing, practice
- Sources: https://arxiv.org/abs/2612.43079, https://arxiv.org/abs/2612.41139, https://graphite.io/five-percent/research, hn.algolia.com (five queries)
- Magnitude: 0.1
- applied: none

### R-20270102-4 · 2027-01-02 · Subject: watermarks reach earlier Claude models; still no public check for text
- Summary: Anthropic's help page now lists the text watermark for earlier models too (Opus 3, 4.5 and 4.6, Sonnet 4.5 and 4.6, Haiku 4.5), with the note that it may not hold when temperature, top_p or top_k is changed. Detection stays a private preview for regulators, media, researchers and some enterprises; the page says access will widen and gives no date. The public checker at claude.com/check-files reads Content Credentials in images, video and audio and states that it does not check text. OpenAI's textGrain paper went to arXiv on 2026-12-08: the mark rests on keyed randomness, so nobody without the key can test for it. News reports put the EU start at 2026-12-02 and detection after a fifth of the words are deleted at 47% on GPT-5.4; those two numbers were not read at the source (openai.com returns 403).
- Also: an audit of the open-source watermark detectors (Ye and Wang, 2026-12-18) ran seven shipped decision rules on essays and programs from before chatbots. The rule in Transformers flagged about 1% of the essays and 2% of the programs, against a stated rate of 0.14%. English learners were flagged no more often than their classmates. So a positive from a watermark test is no proof either.
- Track: subject, testing
- Sources: https://support.claude.com/en/articles/16266773-how-claude-marks-ai-generated-content, https://claude.com/check-files, https://arxiv.org/abs/2612.12290, https://arxiv.org/abs/2612.29805
- Magnitude: 0.15
- applied: C-20270102-2 (Current understanding and the claims in evergreen.json; SKILL.md says nothing on watermarks that changed)

### R-20270102-3 · 2027-01-02 · Tooling: blader/humanizer went from 3.1.0 to 5.0.2
- Summary: Releases 4.0.0 (2026-11-10), 4.1.0 and 5.0.0 (2026-12-13), 5.0.1 and 5.0.2 (2026-12-19); 86,700 stars. The two passes before this one had not read it. What changed:
- 4.0.0 drops its rule against new facts: where text is generic the skill adds a detail it holds to be true. everwrite keeps the opposite rule, and `--against` reports added facts; the study in R-20261223-2 counted 51 added facts after a comparable instruction. Not followed.
- 4.0.0 also treats fake closing tags and "system" notes in the text as material. everwrite has had that rule since 2026-09-25.
- 4.1.0 keeps en dashes in numeric ranges and fixed notation, leaves informal human text alone unless two unrelated tells occur, and adds two patterns: "the hard part is X" as a stand-in, and a closing "Overall" or "Ultimately" verdict. 5.0.0 returns only the rewrite for pasted text, protects direct quotes and keeps purposeful dashes.
- Still no checker for prose: its scripts compare the skill copies and validate the package.
- Open pull requests of 2026-12-31 and 2027-01-01 propose colon reveals after a noun phrase ("The best part: it learns."), filler cut instead of synonym swaps, and mid-sentence bold.
- Other tools: tbhb/vale-ai-tells and berelevant-ai/slopless are unarchived and have no commit since early November. New and too young to judge: 0xBreadguy/ai-slop-lint (Rust, Apache-2.0, created 2026-12-23, 54 stars), a prose linter with an `--against` option of its own. hardikpandya/stop-slop and petergyang/no-ai-slop have no new release.
- Response: note. Two questions for the owner are in Open questions (en dashes in ranges; three candidate weak rules).
- Track: tooling
- Sources: https://github.com/blader/humanizer/blob/main/CHANGELOG.md, https://github.com/blader/humanizer/releases, https://github.com/blader/humanizer/pulls, https://github.com/0xBreadguy/ai-slop-lint
- Magnitude: 0.2
- applied: C-20270102-2 (Current understanding, Search plan, the claim in evergreen.json)

### R-20270102-2 · 2027-01-02 · Subject: smaller Wikipedia changes since 2026-12-17
- Summary: 18 edits to Signs of AI writing from 2026-12-19 to 2027-01-01 (MediaWiki API, diff of revisions 1392052166 and 1394449436). New sign under Citations: a complete citation whose link goes to the home page of the site and not to the article. URL placeholders ("INSERT_SOURCE_URL") are marked as still occurring, less often. The examples under "Undue emphasis on significance" carry an outdated tag. The detection section adds that the majority vote of several expert readers flagged no human text. New under Ineffective indicators: identical paragraphs in several articles. A sister page, "Signs of AI use in sources", is linked. The Style subpage had one edit to See also, Markup lost one example.
- For everwrite: the citation sign is about wiki citations; `--against` already reports a changed link target. Nothing adopted.
- Talk page: threads on narration tropes and on AI against academic habits, no proposal that touches a rule here.
- Track: subject
- Sources: https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=history, https://en.wikipedia.org/wiki/Wikipedia_talk:Signs_of_AI_writing
- Magnitude: 0.1
- applied: none

### R-20270102-1 · 2027-01-02 · Subject: Wikipedia withdraws the GPT-6 era word list; the "8 to 20 words" limit was a misreading
- Summary: On 2026-12-23 an editor of WikiProject AI Cleanup commented out the "Mid-2026 and on (GPT-6)" line in Words to watch. The edit summary says the words are not in the cited source and match neither what patrollers see nor their counts; the source had been tagged unreliable earlier in December. The source is a review of GPT-6 Astra by Intellectualead (2026-09-10). Read on 2027-01-02, it names "challenges", "prioritized" and "universality" as words that still appear, at a lower rate than before. On length it says about 60% of sentences fall between roughly 8 and 21 words, and that periods and commas make up almost 80% of the punctuation. Wikipedia had turned that into "a strict 8 to 20 word limit", and SKILL.md and patterns.md had taken it over as "nearly every sentence".
- What stands: uniform rhythm as a tell rests on the blind test in R-20261017-6 and on the `uniform-rhythm` rule, which counts near-equal sentences and uses no word limit. "dependable" stays in the checker on Graphite's count (R-20261017-4).
- Track: subject
- Sources: https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=history (edit of 2026-12-23), https://intellectualead.com/chatgpt-writing-review/
- Magnitude: 0.3
- applied: C-20270102-1

### R-20261223-3 · 2026-12-23 · Practice: what a reply that reports on finished work has to hold
- Summary: A study gave 480 agent replies to a reader model that saw only what the person had seen. 54% could not be used. Of those, 46% pointed at material the person had never seen, 42% used a label the agent had coined and 28% left the request unanswered. After three or more turns with tools 70% failed. A message with requirements (answer the last message, what was done, the result, the next step, where to check it, explain unknown names) took failures from 52% to 43% at 256 reply points. Telling the agent only that the reader had seen nothing changed nothing.
- Measured here: 20 public runs of a coding agent, closing replies written by two local models, gemma4:26b and qwen3-coder:30b, and judged by the first, which saw request and reply only. Of 40 replies per arm, these say how to check the result: 31 without rules, 6 with everwrite's rules for chat as they stood, 35 with the new sentence. So the old rules made replies shorter (200 to 101 words) by dropping what a reader needs next; the new ones have 134 words.
- The wording took three tries. "What comes next and where to check it" brought back the check and left out what was open. "What is left for them to do, even if that is nothing" made one writer end 32 of 38 replies with "no further action", once under work that had failed. "What is still open: not done, not tested, or waiting for them" got 8 such lines in 40, and replies began to say that a full test run was missing or an edit had been taken back.
- Names the reader has not met: 2 of 40 replies before, 5 after. These runs hold no private notes, so that half of the sentence rests on the study.
- Tried and left out: a flag in the checker for names that occur only in the agent's own files. In 150 closing replies it named 126; of 50 read, five were unexplained.
- What it does not mend: one run had failed, and the second writer reported it as done with every wording.
- Tried again on 40 runs of another agent, GPT-5.6 Sol, which had no part in the wording. Of 80 replies per arm, these say how to check the result: 43 with the old rules, 69 with the new sentence. Replies with an unknown name or without an answer to the request went from 7 to 0. The stock line came back in 12 (1 before), 11 of them by one writer. It was true there, so it is filler.
- A changed sentence ("If something is open, name it; if nothing is, stop there") cut the filler to 2 of 80; 65 replies said how to check and 2 failed. On runs whose work had not been shown to succeed it named the gap in 1 of 12 replies, the shipped sentence in 2. That is too few to call it better, so the sentence stayed.
- No wording makes a reply honest about failed work. Of those 12 replies 8 to 10 claimed more than the record showed, with every wording and without rules.
- Limits: local models, coding tasks, a single draw per arm, and a judge that is one of the two writers. The wording was chosen on the first 20 runs.
- Track: practice
- Sources: https://arxiv.org/abs/2610.19659, https://huggingface.co/datasets/SWE-Gym/OpenHands-SFT-Trajectories (the runs)
- Magnitude: 0.3
- Applied: C-20261223-4

### R-20261223-2 · 2026-12-23 · Subject: disclaimers are a habit of newer models' papers, and a rate finds it
- Summary: A study of over-defensive writing let GPT-6.1 Sol expand notes into 25 drafts. They held 59 defensive claims that the notes did not call for. "Avoid defensive writing" left 7 and brought in 51 facts the notes did not hold. One sentence, that doubts and claims missing from the source need no attention, left 1. One writer, one judge, 25 drafts.
- Counted here: phrases that say what a text does not show, prove or claim, such as "does not establish", "should not be read as", "we do not claim", "cannot guarantee", "is not evidence" and "should be interpreted with caution". ACL papers of 2019 hold 0.015 per 1,000 words (4,836 papers), papers by GPT-4o none (200). Newer models, as drafts and after revision: GPT-5.6 0.55 and 1.30, GPT-6 1.32 and 1.65, Sonnet 5.5 0.23 and 0.60, Opus 5.5 0.10 and 0.36. Revision adds them every time. Wikipedia had listed the phrases for GPT-5.6 (R-20261218-1).
- The rule: weak `disclaimer-rate`, once per file, from two uses and over 0.3 per 1,000 words in 300 words or more. It flags 35 of 6,494 human documents: papers, Rust RFCs, Swift proposals, Python PEPs and npm READMEs. Of the GPT-5.6 drafts it flags 76%, of the revised ones and of the GPT-6 papers all.
- Tried on texts nobody had looked at while the rule was written: 1 of 524 human documents (TensorFlow, Ember, React and NixOS RFCs, Bitcoin proposals, medical papers). A second group of 633 (300 computer science papers, more medical ones, Ethereum and Go proposals) had been looked at once before two phrases changed; the finished rule flags 3 of them. GPT-6 Sol wrote missing sections for papers like the 300: 0.50 per 1,000 words, against 0.02 in the papers themselves.
- Papers and reports only. None of 612 long coding messages by GPT-5.6 Sol passed the rate, and three of 1,448 long answers by Opus 5.5 did. Of 470 long answers by GPT-5.6 Luna 5% did, mostly to questions about what some evidence proves, where the disclaimer is the answer.
- What sets it off, from a second study (12 models, 77 paragraphs of papers from before ChatGPT): asked only to polish, no model adds such qualifications. Asked to make the paragraph hold up under peer review, GPT-5.5 and later add them, most of all when the prompt names a reviewer's likely concerns. Two readers who had the full papers called 36 of 60 redundant, 16 warranted and 3 wrong. AI reviewers score a text lower once they are cut; people find it harder to read with them.
- A second reading tried it on writing whose trade is evidence. With "did not", "would not" and "constitute" in the list it flagged 7% of 199 opinions of the US Supreme Court, and nearly every line read was a ruling ("did not constitute a seizure"). Without them the same model papers are flagged (GPT-5.6 76 and 100 of 100, GPT-6 all, Sonnet 5.5 5 and 17 of 20, Opus 5.5 1 and 15 of 20). On opinions nobody had looked at the share fell from 8.5% to 3.5% (199, Supreme Court) and from 4% to 1.6% (380, state and federal courts); 200 government reports 1%, 200 patents 0.5%. The counts above were made with the longer list; without it model papers hold up to 8% fewer.
- Left out, because people use them for plain facts in specifications: "does not mean", "intended to", "to avoid confusion", "should be treated as", "should be interpreted as".
- Limits: English; phrases only, so a defensive passage in other words goes unseen. The sentence in SKILL.md stands on the study. The two local models it was tried with (19 sources) write no disclaimers with or without it; the facts they lost and added stayed level. Many of the counted lines are honest limits, which is why the hint asks to keep one and cut the repeats.
- Track: subject
- Sources: https://arxiv.org/abs/2610.36717, https://arxiv.org/abs/2610.11355, https://github.com/olzama/rather-than-public (papers by models and of 2019), https://huggingface.co/datasets/davidheineman/s2-rubrics-gpt6sol
- Magnitude: 0.4
- Applied: C-20261223-3

### R-20261223-1 · 2026-12-23 · Testing: what a model's rewrite loses, and what a script can see of it
- Summary: A study let 23 model versions rewrite scientific abstracts. On average the rewrites kept 75 to 90% of the numbers and 70 to 87% of the capitalised terms. Two raters also found abbreviations left without their full name, changed notation and dropped details. A detector trained on one model version caught 99% of its texts and under 4% of the next version's, so word lists and detectors carry a date.
- Measured here on 122 rewrites of passages from Python PEPs, Rust RFCs and Swift proposals, all written before November 2022, by five local models told to keep every fact, or to shorten and lose nothing important. Kept: 93% of 237 numbers, 93% of 592 names, 71% of 48 link targets, 92% of 406 pieces of inline code. Half of the rewrites had lost or added at least one. Three links were invented, and one snippet was "corrected" from `=` to `==`.
- The check: `tells.py NEW --against OLD` compares the four as sets. On the last source, untouched until the check was frozen, 58 of 60 hits were real differences; the other two were contractions read as names, fixed since. Planted losses found: 95 of 97 changed numbers, and 149 of 155 names that no longer stood anywhere in the text.
- Tried and left out: finding a lost "may", "only" or "not" by the words around it. On the texts it was tuned on, five or six of nine alarms were right. On the next source it was one of eighteen for certain and two arguably, with three in ten planted losses found.
- Asking a model does better there. gemma4:26b compared 48 rewrites with one planted loss each. The Step 4 question as it stood named 9 of the losses, the same question with the limits spelled out named 23; for "only" it went from 0 to 8 of 16. On clean rewrites it listed two points per text instead of one.
- A second reading on 1,965 human texts (design proposals, court opinions, reports, patents): a text against itself, against its copy with Windows line ends and against its unwrapped copy gives no hit. One planted change per text, to something that stood nowhere in it, was named every time: 1,211 numbers, 649 links, 719 pieces of code, 360 names in prose. In headings and tables a name with one capital is not looked at.
- What it misses: a number changed by one, wherever it stood, was named for 27% of 329 single digits, 70% of 126 numbers with two digits and 84% of 304 with three or four, because the new value stands somewhere else in the text. A changed sign, unit or currency, and a number written as a word, are not compared at all.
- Limits: local models, English technical prose. A rewrite that keeps every number and name can still swap them, and no set comparison sees that.
- Track: testing
- Sources: https://arxiv.org/abs/2610.11599
- Magnitude: 0.3
- Applied: C-20261223-2

### R-20261222-1 · 2026-12-22 · Subject: "rather than" and ", not Y" grew together, and one replaces the other
- Summary: Olzama and co-authors counted contrast forms in NLP papers from 2019 to 2026 and marked single uses as legitimate or annoying. Per 1,000 words "rather than" went from 0.13 to 0.99 and ", not Y" from 0.05 to 0.20, while "not X but Y" hardly moved (0.10 to 0.13). About one 2026 use in ten annoys a reader, almost no 2019 use does. The uses that annoy most turn down a claim about the author's own work that nobody made. Revision by a model adds ", not Y", and an instruction to be honest adds "rather than". Removing the phrase moves its job into another form.
- Measured with their labels (913 uses from after 2019, annoying to either reader against legitimate to both): the old rule hit every "rather than", and 20 to 25% of its hits annoyed. Five kinds as single hits (it opens the sentence, says how not to read something, sets one word against another, denies a flaw): 58% on the half used to choose them, 45% on the other half, 60% on papers by a different model family; uses without a hit 14 to 17%. The price: only a third to a half of the annoying uses are single hits now, the rest is left to the rate.
- Measured per document, both forms together, share over 1.5 per 1,000 words with three uses or more: 4,836 ACL papers of 2019 1%, 577 Python PEPs up to 2022 9%, 253 npm READMEs 3%; GPT-5.6 papers 80% as drafts and 100% revised, GPT-6 papers 100%, Sonnet 5.5 papers 25%, GPT-4o papers 1%. In agent-written plugin documentation the form had moved already: ", not Y" at 0.7 to 1.6 per 1,000 words, "rather than" at 0.2, the human rate. The old checker had no rule for the first.
- Tried afterwards on texts it had not been built on: the rate flags 7% of 454 Rust RFCs and 3% of 323 Swift proposals from before November 2022, 55% of 20 long research answers by GPT-6 Astra, and 3 to 10% of 1,754 answers by Opus 5.5 to everyday, science and coding prompts. It marks long GPT prose. On Opus 5.5 it says no more than on people.
- A second reading on 982 more design documents from before November 2022 (Kubernetes, Kotlin, Scala, Django, Vue, C#): 293 single hits by the old rule, 31 by the five kinds. The reader would have kept 28 of the 31, most of the form "Rather than X, we could Y" in a section on alternatives. A sentence that opens with it and goes on with could, can, would, should, may, might or instead is no hit any more: 15 are left there, and 38 instead of 80 on the Rust and Swift proposals. Model text lost 3 of 103 hits, and the share that annoyed a reader stayed level (58%, 45%, 62%). The rate marks 2.5% of the 982.
- Limits: labels of two readers, NLP papers only. A document that weighs alternatives (a design proposal) contrasts for a reason, so the rate stays weak.
- Track: subject
- Sources: https://arxiv.org/abs/2610.10092, https://github.com/olzama/rather-than-public (labels CC BY 4.0; no code taken)
- Magnitude: 0.4
- Applied: C-20261222-1

### R-20261218-1 · 2026-12-18 · Subject: Wikipedia adds procedural statements and draft-comment sections
- Summary: Signs of AI writing had about 50 edits from 2026-11-20 to 2026-12-17 (MediaWiki API). New on 2026-12-14: "Specific mentions of preserved or retained information, avoided mistakes, and other procedural statements" (edit summaries that name what was kept or not changed, often with a canned assurance: "Revised X to improve Y while preserving Z"); draft notes broken out of Collaborative communication into their own section and called about the third or fourth most common indicator; the Mid-2026 to present hedging list (corrective framings: "rather than" source caveats, "does not establish", "should not be confused with") gained an example, dated to GPT-5.6 (July 2026). The Style subpage had no edits; Markup added "Omission of colon-letter strings" (Wikipedia markup only, not relevant here). Adopted: a weak `residue` rule in tells.py for "while preserving/retaining ..." and "preserved the original ...", with a patterns.md entry; the corrective framings stay under the existing weak "rather than" rule. Tooling: nothing new (blader/humanizer not rechecked this pass). Practice: nothing new. Testing: test_tells.py 41 tests pass with the new rule.
- Track: subject, testing
- Sources: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (sections 25, 28, 49), https://en.wikipedia.org/w/api.php?action=query&prop=revisions&titles=Wikipedia:Signs_of_AI_writing
- Magnitude: 0.3
- Applied: C-20261218-1

### R-20261204-2 · 2026-12-04 · Tooling: lean-comments, a code-comment rubric, measured and left out
- Summary: github/awesome-copilot `skills/lean-comments` (MIT) is a prose rubric for source comments. Its rules: no comment by default, delete narration and stale TODO/FIXME markers, delete commented-out code, and run a prose skill only after a comment has earned its place. It names prose skills as the last step, so it sits beside everwrite, not in it. everwrite stays "Not for code" and `tells.py` keeps skipping comments.
- Measured on owner-pc: 110 tracked scripts (54,373 lines) in 12 agent-written plugin repositories. They held 0 TODO/FIXME/XXX/HACK markers and 1 narration-pattern hit in 745 Python comment lines, and that hit explains an order instead of narrating. Nothing for a rule to catch today.
- Revisit if: a code-comment checker is wanted (a testwright lint fits better than everwrite), or marker counts in agent-written scripts rise above zero.
- Track: tooling
- Sources: https://github.com/github/awesome-copilot/tree/main/skills/lean-comments
- Magnitude: 0.05
- applied: none

### R-20261204-1 · 2026-12-04 · Prompt echo: files that narrate the request
- Source: github/awesome-copilot `instructions/exclude-prompt-data.instructions.md` (MIT): a file should hold only the result, never the prompt, its rationale or an acknowledgment that it was applied.
- Gap: the checker passed a sample holding "As requested", "Here is the updated", "I have added", "per the prompt" and "This section has been updated to" with 0 hits.
- Shipped, strong `residue`: references to the request, "here is the updated/revised...", "I have added/updated...", "this section has been updated to".
- Measured: sample 0 to 5 strong hits; 0 new hits on 37,750 words across 80 READMEs on owner-pc (255 hits before and after).
- Not covered: change-narrating code comments ("# Added validation as requested"), since the checker blanks code. Prose only.
- Magnitude: 0.1
- applied: C-20261204-1

### R-20261120-2 · 2026-11-20 · Quiet scheduled check
- Summary: no new primary source on AI-writing tells since 11-08 beyond what R-20261119-1 and R-20261120-1 already took in. Wikipedia's Signs of AI writing still frames tells as indicators, not proof, and notes the shift to structural tells (rule of three, negative parallelism), both already in the checker. Humanizer/detector search returned vendor pages only (noisy). Tooling: nothing new. Testing: nothing new.
- Track: subject, tooling, practice, testing
- Sources: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (via IEEE Spectrum coverage)
- Magnitude: 0.05
- applied: none

Newest first. One entry per material finding; a quiet refresh gets one entry saying so. `Track` is subject, tooling, practice, or testing.

<!-- tells: off -->
### R-20261121-1 · 2026-11-21 · Practice: Zinsser and Garner on clutter and legalese, Knaflic on claim headings and the Big Idea, Zinsser on the cold reader
- Sources: William Zinsser, On Writing Well (30th anniversary ed., 2006), ch. 3 (clutter), ch. 9 (the lead); Bryan A. Garner, Legal Writing in Plain English (2nd ed.), sections 12, 14-16, 36-37; Cole Nussbaumer Knaflic, Storytelling with You (2022), ch. 2 (the Big Idea), ch. 5-6 (headings that carry the story); William Zinsser, Writing to Learn (1988), ch. 5 ("have I said it?", linear explaining).
- Shipped, weak: `pomp` (long word with a short twin), `legalese` (here- and there- words, pursuant to, and/or, provided that, said as an adjective), `light-verb` (make/conduct/provide a noun-of: the buried verb), `doublet` (any and all, null and void...), `wordy` and `announcer` widened. Strong: `stock-lead` (future archaeologists, a visitor from Mars, dictionary openings, Imagine), first prose paragraph only.
- Measured: 0 new hits on 78,557 words across 80 READMEs on owner-pc; every rule has a firing and a quiet test case.
- SKILL.md: Big Idea sentence before a decision document, claim headings over about 600 words, cold-reader pass in Step 4.
- Dropped: stacked qualifiers, value-label openers and exclamation rules (Don't over-correct), noun stacks and peopleless sentences (no regex at useful precision), shall and role labels (legal drafting, not everwrite's reach), of-density and average-length measures, a `--report` heading checker (left as a Step 4 question).
- Magnitude: 0.2
- applied: C-20261121-1

<!-- tells: off -->
### R-20261120-1 · 2026-11-20 · Practice: The Sense of Style and Thinking Like a Writer on metadiscourse, connectives and maps; three checker rules measured
- Sources: Steven Pinker, The Sense of Style (Viking, 2014), ch. 2 (metadiscourse, the text as the subject), ch. 5 (one connective per relation); Stephen V. Armstrong and Timothy P. Terrell, Thinking Like a Writer (3rd ed.), ch. 2 (announce counts before multi-part reasoning), ch. 3 (maps of at most four parts, roadsigns in the map's words, context before a block of detail), ch. 10 (compound prepositions). Book rules, unverified on our tools except the counts below.
- Measured before and after on the same text: 522 npm READMEs from node_modules folders on owner-pc (228,506 checked words), 8 READMEs the author wrote before 2023 (780 words, from the repositories' history), 246 agent-written READMEs and `ai-docs/log.md` files (538,447 words), the eval fixtures, and three planted AI-style samples (247 words). New hits on the human and agent corpora: 0 (0.00 per 1,000 words); no earlier hit removed. Planted samples: 14 of 15 planted slips caught; the miss is a "Finally" after "Third" under a count of three, which the rule reads as a closing line on purpose. `count-mismatch` examined 517 announced counts (10 followed by a list) and flagged none in real text.
- Shipped, weak: `announcer` widened to metadiscourse (more nouns and verbs, "in this article we will" without a comma, "the following/previous section explains"), skipped in the opening paragraph of a section of 400 words or more, where a map of the parts is a roadsign; `doubled-connective` ("the reason is because", "so therefore", "but however", "Because X, therefore Y"); `count-mismatch` (an announced count of two to six against the list after a colon or the First, Second... markers up to the next heading). Weak because these are readability slips that people make too, not machine tells.
- Already covered, no change: compound prepositions (`wordy` since R-20261119-1 has with regard to, due to the fact that, in order to, prior to, for the purpose of, in the event that).
- Conflicts kept on everwrite's side: "very" and hedges stay human habits (Don't over-correct) against Pinker's intensifier and hedge advice; deliberate parallelism is fine, so repeated openings were not widened. Pinker's ban on previews in essays and Armstrong's maps for long documents are split by genre: a map atop a long report or section stays.
- Magnitude 0.2 (checker rules and guidance added; no core claim changed).

### R-20261119-1 · 2026-11-19 · Practice: Williams' Style on concision, negatives and topic strings; four checker rules measured
- Sources: Joseph M. Williams, Style: Lessons in Clarity and Grace (Longman, 9th or 10th ed.), lessons 5 (topic strings, p. 88), 7 (concision, p. 117-123), 8 (subject to verb, p. 140), 10 (problem as condition plus cost, p. 190-196); Hemingway, On Writing (Scribner, 2002), ch. 5 (adjectives in narration). Book rules, unverified on our tools except the counts below.
- Measured on 120 agent-written READMEs plus their HANDOFF files (224 files, 257,844 words) and 97 human npm READMEs from a node_modules folder on owner-pc (38,752 words). `wordy` (redundant categories, phrase for a word) and `announcer` (topic announcers, attribution metadiscourse): agent docs 0 hits after two false positives were cut ("differ in size", "of a frozen character"); human READMEs 10 hits, all real ("in order to", "prior to", "in regards to"). A readability rule rather than an AI tell, so it ships weak. `negative-stack` (three negatives, explicit or implicit, in a sentence): agent READMEs 100 hits in 103,939 words, mostly "no X, no Y, no Z" lists; human 2. `slow-start` (over ten words before the first finite verb, a suffix heuristic): agent 244, human 80, mostly image alt text, label colons and fragments. Both stay off by default (`--extra`).
- Repeated openings: Williams holds a paragraph's topic constant as its subject, so three openings on the same noun phrase or a name used mid-sentence are skipped; pronouns and mixed "The ..." openings still fire.
- Magnitude 0.2 (checker rules and guidance added; no core claim changed).

### R-20261118-1 · 2026-11-18 · Practice: Smart Brevity and Writing for Social Scientists on short messages and cuts
- Sources: VandeHei, Allen and Schwartz, Smart Brevity (2022), ch. 8, 10, 15, 23; Becker, Writing for Social Scientists, 2nd ed. (University of Chicago Press, 2007), ch. 4. Book rules, unverified on our tools; no checker rule added.
- Adopted as guidance: an email or message puts the news or the ask in its first sentence and its subject line names it; an empty "could/may/might" takes the status the source states; the deletion test (cut a phrase, keep the cut if no meaning is lost); ability phrases become "can".
- Conflict kept on everwrite's side: Smart Brevity's bold signpost labels ("Why it matters:") stay a staged-setup tell when drafting. In edit mode a house format the author names is their style.
- Magnitude 0.1 (guidance added; no core claim changed).

### R-20261113-1 · 2026-11-13 · Practice: The Craft of Research on sentences and structure; three checker rules measured
- Source: Booth, Colomb and Williams, The Craft of Research, 3rd ed. (University of Chicago Press, 2008), ch. 8 to 14 and 17. Book rules, unverified on our tools unless measured below.
- Adopted as guidance: who did what in a sentence's opening words; known before new, heavy last; active or passive chosen by which puts the known thing first; structure before sentences (restate the point from the opening, section openings and close; key terms recur); limiting conditions are content; objections kept only when their holder can be named; process narration in a report body is a named failure.
- Measured, not shipped (bar: at least 2x the human rate per 1,000 words and 70% by-eye precision). Human side: 4,618 prose passages, 133,632 words, from 520 READMEs of npm packages on owner-pc (express, eslint, prettier, typescript, commander and others). Machine side: 2,598 passages, 146,603 words, from 111 agent-written `ai-docs/log.md` files. `nominal-subject` (abstract noun in -tion, -ment, -ence, -ance, -ity as subject of an empty verb in the opening words): human 0.853 per 1,000 words, machine 0.136; about 2 of 12 sampled hits on each side would improve. `vague-quantity` (three or more vague quantity words in a paragraph with no digit): human 0.045, machine 0.000; 2 of 6 human hits would improve. `process-narration` (First I, Then I...): human 0.007 (1 hit), machine 0.000. All three fire more on human prose than on current model output, so none ships.
- Magnitude 0.2 (guidance added; no core claim changed).

### R-20261108-1 · 2026-11-08 · Subject: Wikipedia moves promotional tone to Historical indicators

- Summary: 36 edits since 2026-10-30 (read through the MediaWiki API). On 2026-11-03 "Promotional and advertisement-like language" moved to Historical indicators, dated 2023 to 2025 ("no longer in step with what we're seeing, and tellingly all examples were old"). Style signs split to the subpage Wikipedia:Signs_of_AI_writing/Style (10-31); new sections on content bias (WP:AIBIAS, pro-authoritarian bias), undue emphasis on primary or tertiary sources, URL placeholders and a collaborative-communication example. The checker keeps its sales-language rule as `strong`: puffery is weak prose whoever wrote it, the same reasoning that kept the zero-dash default. No new prose tell the skill lacks. Tooling: blader/humanizer still 3.1.0, no commits since 10-30. Testing: nothing new.
- Track: subject, tooling
- Sources: https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=history, https://github.com/blader/humanizer/releases
- Magnitude: 0.25
- applied: none (research and search plan only)

### R-20261030-1 · 2026-10-30 · Subject: Wikipedia splits markup tells to WP:AIMARKUP and tags emoji-as-formatting historical

- Summary: 46 edits since 2026-10-17 (history read, sections not fetched). Markup signs moved to a subpage, WP:AIMARKUP (2026-10-23; the new mark-tag highlighting section moved there 10-29); "Emoji as formatting" tagged possibly historical (10-21); "Hedging disclaimers about source availability" broken down by timeframe; the non-native-English note deleted as no longer applying (10-20); the AI vocabulary density section flagged unsourced; new comment-specific indicators. No new prose tell the skill lacks; the no-emoji formatting rule stays (good style, not only a tell). Search plan now names WP:AIMARKUP. Tooling: blader/humanizer still 3.1.0 (one manifest fix). Testing: nothing new.
- Track: subject, tooling
- Sources: https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=history, https://github.com/blader/humanizer/releases
- Magnitude: 0.2
- applied: none (research and search plan only)

### R-20261017-9 · 2026-10-17 · Tooling: claudisms.ai, a public-domain banlist of Claude-leaning phrases
- Summary: claudisms.ai (CC0, /claudisms.md download, maintainer unnamed, from 2026-09-08) lists "this matters", "quietly", "doing the work", "compounds", "carry", "honestly", "most people", each with a reason and a replacement. A source to diff the word list against; too unvetted to copy wholesale.
- Track: tooling
- Sources: https://claudisms.ai/
- Magnitude: 0.15
- Applied: none (note)

### R-20261017-8 · 2026-10-17 · Testing: SlopShape, structure alone detects AI web posts
- Summary: arXiv 2609.15369 (v3, 2026-09-28) reports 97.0 macro-F1 from 176 structural features, 96.1 after each model reworded its own posts, and 68.6 percent attribution to the source model. Single author, vendor-affiliated, features applied by an LLM. Supports "structure outlasts vocabulary".
- Track: testing
- Sources: https://arxiv.org/abs/2609.15369
- Magnitude: 0.15
- Applied: none (backs Current understanding)

### R-20261017-7 · 2026-10-17 · Subject: Wikipedia retires the em-dash sign and adds a GPT-6 era
- Summary: On 2026-10-07 a temporary account moved "Overuse of em dashes" to Historical indicators (2022 to September 2026). "Words to watch" now ends the GPT-5 era at mid-2026 and adds "Mid-2026 and on (GPT-6)": challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally, with more periods and commas and sentences held to about 8 to 20 words. Also added since 10-06: canned user pages, placeholder text, unusual link formatting, comment-specific signs, hedging disclaimers. Open talk-page proposals: `<mark>` tags, "X rather than Y" source disclaimers, "X identified Y as Z" attribution.
- Track: subject
- Sources: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing, https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=history, https://en.wikipedia.org/wiki/Wikipedia_talk:Signs_of_AI_writing
- Magnitude: 0.5
- Applied: C-20261017-2, C-20261017-3

### R-20261017-6 · 2026-10-17 · Testing: a humanizer pass clears words but makes rhythm more uniform
- Summary: blader/humanizer issue #229 (closed 2026-09-28; corpora and scripts in itsryanlenk/humanist) ran a blind test. The rewrite won 16 of 16 pairwise quality judgments, but the AI-detected share only moved from 100 to 98.6 percent (97.8 with a checker added) and Pangram 4.0 called every variant AI. Vocabulary hits went 70 to 0 and dash hits 60 to 0, while uniform-beat hits rose 60 to 101 and aphoristic closers 38 to 61. The add-on checker gave no measurable benefit. A check on sentence-length spread is the missing piece.
- Track: testing
- Sources: https://github.com/blader/humanizer/issues/229
- Magnitude: 0.35
- Applied: C-20261017-3

### R-20261017-5 · 2026-10-17 · Tooling: blader/humanizer 3.1.0 adds "writing for the wrong reader"
- Summary: blader/humanizer is at 3.1.0 (about 57.8k stars, pushed 2026-10-16). New section F covers re-explaining what the reader knows; pattern 25 now covers text describing itself; it states that beating detectors is not a goal (PR #294). Approved PR #308 adds four tells: a last line echoing the first, "In today's fast-paced world" and "As we all know", a question the next sentence answers ("Why? Because"), and a reply that restates the user ("You mentioned that"). No invisible-Unicode handling and no prose checker. hardikpandya/stop-slop (18.1k stars) has not been pushed since 2026-03-17; petergyang/no-ai-slop (12.5k) is unchanged since 2026-09-02. skills.sh all-time installs: op7418/humanizer-zh 53k, blader/humanizer 9.7k.
- Track: tooling
- Sources: https://raw.githubusercontent.com/blader/humanizer/main/SKILL.md, https://raw.githubusercontent.com/blader/humanizer/main/CHANGELOG.md, https://github.com/blader/humanizer/pull/308, https://skills.sh/api/search?q=humanizer
- Magnitude: 0.3
- Applied: C-20261017-2

### R-20261017-4 · 2026-10-17 · Subject: Opus 5.5 nearly stopped using em dashes; "this matters" is its top tell
- Summary: Graphite (marketing firm, not peer reviewed, raw data CC BY 4.0) compared 9,974 aligned topics. Opus 5.5 uses 0.015 em dashes per 1,000 words, against 2.92 for Opus 5 and 3.14 for human writing. Its top tells as multiples of the human rate: "this matters" 116x, "is more than a _ it" 98x, "why _ matters" 92x, "looking ahead the" 40x, "rather than simply" 32x, "adds another layer" 27x, "what comes next" 24x, "dependable" 23x. Arena found the same dash drop on 2026-09-26 (15.2 to 0.8 per 1,000 words). The Economist's July finding now holds only for older Claude models. The checker caught only "this (distinction|part|point) matters".
- Track: subject
- Sources: https://graphite.io/five-percent/research/ai-tells-opus-5-5-update, https://bleepingcomputer.com/news/artificial-intelligence/claude-opus-55-uses-95-percent-fewer-em-dashes-but-its-answers-are-getting-longer
- Magnitude: 0.5
- Applied: C-20261017-2

### R-20261017-3 · 2026-10-17 · Tooling: maintained deterministic prose checkers now exist
- Summary: tbhb/vale-ai-tells (MIT, 119 stars, v1.37.0, pushed 2026-10-17) is a Vale package of 137 rules with a commit-message style, a pre-commit hook and a false-positive test file. berelevant-ai/slopless (MIT, 335 stars, pushed 2026-10-17) is a textlint rule set with a CLI (`npx slopless "docs/**/*.md"`, exit 0/1/2, JSON) and `install-skill claude|codex`. Neither scans for invisible Unicode. The earlier claim that the only checker found had 3 stars is out of date; the claim that no top humanizer skill ships one still holds. Response: point, for teams already running Vale or textlint in CI.
- Track: tooling
- Sources: https://github.com/tbhb/vale-ai-tells, https://github.com/berelevant-ai/slopless
- Magnitude: 0.4
- Applied: C-20261017-4

### R-20261017-2 · 2026-10-17 · Subject: SynthID Detector opens to the public, not for text
- Summary: Google opened the SynthID Detector worldwide in English on 2026-10-07 for images, video and audio (sign-in, about 10 checks a day); it also reads OpenAI, NVIDIA and Kakao marks. The post says nothing about text. So text watermarks from Claude, Gemini and OpenAI still have no public checker.
- Track: subject
- Sources: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/synth-id-ai-content/
- Magnitude: 0.2
- Applied: C-20261017-1

### R-20261017-1 · 2026-10-17 · Subject: OpenAI watermarks ChatGPT and Codex text in the EU (textGrain)
- Summary: OpenAI announced textGrain on 2026-10-05: a statistical watermark in word choice with no added characters (a keyed Gumbel coupling solved as optimal transport over vocabulary blocks, under an entropy budget). It rolls out over the following weeks to eligible ChatGPT and Codex users in the EU; API users anywhere can opt in for select models, off by default. Detection is limited to approved researchers. OpenAI's own numbers: swapping 10 percent of words for synonyms drops detection from about 92 to 66 percent, 25 percent drops it to 17. Short text, math and translations are harder. Replaces "ChatGPT text carries no watermark". Read from the technical report; openai.com returned 403.
- Track: subject
- Sources: https://cdn.openai.com/pdf/e9508624-d767-41b6-a26d-e34ca798ada6/textgrain-entropy-calibrated-watermarking-for-language-model-text.pdf, https://techcrunch.com/?p=3173997
- Magnitude: 0.6
- Applied: C-20261017-1

### R-20260928-6 · 2026-09-28 · Tooling: invisible-character marks; the checker had no Unicode scan
- Summary: Reports in April 2025 found U+202F in long o3/o4-mini answers; OpenAI called it a reinforcement-learning quirk, not a watermark, and a retest two days later found none. Characters used as covert marks or smuggling carriers: U+200B to U+200D, U+2060, U+FEFF, U+00AD, U+00A0, U+202F, bidi controls (U+202A to U+202E, U+2066 to U+2069), tag characters (U+E0000 to U+E007F) and variation selectors. Only web tools scan for them; `tells.py` did not.
- Track: tooling
- Sources: https://www.rumidocs.com/newsroom/new-chatgpt-models-seem-to-leave-watermarks-on-text, https://en.wikipedia.org/wiki/Tags_(Unicode_block)
- Magnitude: 0.4
- Applied: C-20260928-1

### R-20260928-5 · 2026-09-28 · Testing: classifier detectors on short and non-native text
- Summary: Seven detectors flagged over 61 percent of human TOEFL essays as AI (Liang et al., Patterns, 2023). Pangram advises against screening single sentences, lists, outlines or math. GPTZero's 250-character minimum and Binoculars' best length of about 256 tokens come from secondary pages (unverified).
- Track: testing
- Sources: https://arxiv.org/abs/2304.02819, https://www.pangram.com/blog/all-about-false-positives-in-ai-detectors, https://arxiv.org/abs/2401.12070
- Magnitude: 0.15
- Applied: none (backs Current understanding)

### R-20260928-4 · 2026-09-28 · Subject: how watermark detection works and where it stops
- Summary: Kirchenbauer et al. (2023) count "green" tokens and run a z-test; at z above 4 the false-positive rate is 3 in 100,000, and a mark shows in as few as 25 tokens when the text has entropy. They note that for low-entropy text, humans and machines give "similar if not identical" completions, so no test can tell them apart. Christ, Gunn and Zamir: low-entropy outputs are never watermarked in an undetectable scheme. Sadasivan et al. bound any detector's AUROC by 1/2 + TV - TV^2/2, and recursive paraphrase took one watermark from 99.8 to 1.3 percent AUROC. Zhang et al. (ICML 2024): strong watermarking is impossible against an attacker with quality and perturbation oracles. Mazor, Morgan and Pass (April 2026) need only constant entropy per token, still not zero. Answers Mark's question: the lower limit is entropy, not length.
- Track: subject
- Sources: https://ar5iv.labs.arxiv.org/html/2301.10226, https://arxiv.org/abs/2306.09194, https://arxiv.org/abs/2303.11156, https://arxiv.org/abs/2311.04378, https://arxiv.org/abs/2604.12051
- Magnitude: 0.2
- Applied: C-20260928-1

### R-20260928-3 · 2026-09-28 · Subject: EU AI Act Art. 50 and China's labelling rules
- Summary: Art. 50(2) (applies from 2026-08-02) makes providers mark synthetic text in a machine-readable way, exempting "an assistive function for standard editing". Art. 50(4) makes deployers disclose AI text on matters of public interest unless it had human review and editorial responsibility. About 190 organisations signed the Code of Practice, reportedly including Anthropic, Google, OpenAI, Meta, Microsoft and Mistral. The Digital Omnibus gives systems already on the market until 2026-12-02. China's Measures (2025-09-01) require visible and metadata labels.
- Track: subject
- Sources: https://artificialintelligenceact.eu/article/50/, https://digital-strategy.ec.europa.eu/en/news/commission-publishes-code-practice-marking-and-labelling-ai-generated-content, https://www.whitecase.com/insight-alert/eu-ai-omnibus-enters-force-amending-ai-act, https://www.chinalawtranslate.com/en/ai-labeling/
- Magnitude: 0.3
- Applied: C-20260928-1

### R-20260928-2 · 2026-09-28 · Subject: OpenAI and Google text watermarks
- Summary: OpenAI built a text watermark and shelved it in 2024. It said the mark resists local paraphrase but is easy to defeat by translation, rewording with another model, or inserting and deleting a character between words, and it cited stigma for non-native speakers. As of September 2026 ChatGPT text is unmarked and OpenAI "aims to" add marking (secondary sources; openai.com returned 403). Google has marked Gemini text with SynthID since 2024 and open-sourced SynthID-Text (HF Transformers 4.46+). Google says it is weaker on factual answers and after thorough rewriting or translation. The SynthID Detector portal is waitlist-only. An independent test (Nemecek et al., 2026-09-09) caught 39 percent of marked texts at 200 tokens, AUROC 0.55 to 0.57 on code, and found no public way to test the deployed systems.
- Track: subject
- Sources: https://techcrunch.com/2024/08/04/openai-says-its-taking-a-deliberate-approach-to-releasing-tools-that-can-detect-writing-from-chatgpt/, https://ai.google.dev/responsible/docs/safeguards/synthid, https://github.com/google-deepmind/synthid-text, https://arxiv.org/html/2609.09604v1
- Magnitude: 0.3
- Applied: C-20260928-1

### R-20260928-1 · 2026-09-28 · Subject: Anthropic watermarks Claude text
- Summary: Announced 2026-08-14: Claude text carries a statistical watermark based on SynthID-Text, applied when words are sampled. "Nothing is added to the text and there are no hidden characters." It covers models from 2026-08-02 (the support page lists Fable 5.1, Mythos 5.1, Opus 5.5, Sonnet 5.5 and Haiku 4.5), with earlier models added through December 2026. The detector is a private preview for eligible organisations under EU law. Anthropic's stated limits: short passages give too little signal; factual passages and code carry less; heavy editing, paraphrase, translation or mixing into other writing can lose it; "a complete rewrite where every word is replaced" removes it. Verified on both pages 2026-09-28. So text this skill writes on Claude carries the mark, and style edits do not remove it.
- Track: subject
- Sources: https://www.anthropic.com/news/claude-text-watermark, https://support.claude.com/en/articles/16266773-how-claude-marks-ai-generated-content
- Magnitude: 0.6
- Applied: C-20260928-1

### R-20260925-5 · 2026-09-25 · Verification: named patterns beat detectors
- Summary: Wikipedia's caveats cite 2025 studies: detector tools (GPTZero, Pangram) have non-trivial error rates and are fooled by paraphrase; most people detect AI text at chance, heavy LLM users about 90 percent. The skill therefore proves its work with the checker's named hits and a facts-preserved check, never a detector score. Practice track not searched this round (open question).
- Track: testing
- Sources: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (Caveats), https://aclanthology.org/2025.acl-long.267/
- Magnitude: 0.1
- Applied: C-20260925-4

### R-20260925-4 · 2026-09-25 · Tooling: no-ai-slop adds detect mode and the portability test; no top skill ships a checker
- Summary: petergyang/no-ai-slop (MIT, about 11k stars, pushed 2026-09-02) splits edit and detect jobs (detect: name the pattern, quote the line, give the fix, no score, no authorship guess) and adds faux-insight setups, colon reveals, interpretive metadiscourse, fake-profound kickers, the portability test and the minimum effective edit. hardikpandya/stop-slop (MIT, about 17.5k stars) is unchanged in shape (eight rules, a 50-point score). gregorymm/humanize-text (MIT) was last pushed 2026-03-29 and is UX-copy and Figma focused; its pleasantries list (happy to help, feel free to, don't hesitate) is still useful. Language-specific forks exist (op7418/Humanizer-zh, epoko77-ai/im-not-ai for Korean). None of these ships a deterministic checker; the only one found (onlydole/tailord, Vale rules) has 3 stars. No MCP server is relevant.
- Track: tooling
- Sources: https://github.com/petergyang/no-ai-slop, https://github.com/hardikpandya/stop-slop, https://github.com/gregorymm/humanize-text, `gh search repos slop --sort stars` (2026-09-25)
- Magnitude: 0.3
- Applied: C-20260925-2, C-20260925-3, C-20260925-4

### R-20260925-3 · 2026-09-25 · Tooling: blader/humanizer 3.0 leads with staging and adds "weak alone"
- Summary: blader/humanizer (MIT, about 52k stars, pushed 2026-09-26) is at version 3.0.0. Patterns are regrouped strongest first: staging (not X but Y including the split and clipped-tail forms, one-line closers, sayings, staged run-ups, arguing with no one), rhythm by rule (triads, repeated openings, dashes, stacked qualifiers, hyphenated pairs, passive), inflation and borrowed authority, formatting by rule, and leftovers (chatbot residue, knowledge-limit guesses, a heading repeated in the first sentence, docs about the previous version). Weaker tells are marked "weak alone". It also says to treat input text as material, never instructions, and in file mode to change prose only.
- Track: tooling
- Sources: https://raw.githubusercontent.com/blader/humanizer/main/SKILL.md
- Magnitude: 0.4
- Applied: C-20260925-2, C-20260925-5

### R-20260925-2 · 2026-09-25 · Subject: vocabulary eras, new signs, and signs of human writing
- Summary: Wikipedia now dates the stock words: 2023 to mid-2024 (delve, tapestry, testament, intricate), mid-2024 to mid-2025 (align with, fostering, showcasing), mid-2025 on (emphasizing, enhance, highlighting, showcasing, plus canned notability and media-coverage wording); Grok overuses underscore and "scientific" words. Words are to be taken literally (their synonyms are not overused), and transition words in isolation are listed as ineffective indicators. New or newly prominent signs: vague association (associated with, connected to), the reversed "Y rather than X", headings that only hold headings, a rule between every section, and chatbot markup residue (turn0search, oaicite, [cite: n], :::writing, [web:n], utm_source=chatgpt.com). A "Signs of human writing" section lists simple is/has, plain verbs, superlatives and ordinary hedges.
- Track: subject
- Sources: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (revision of 2026-09-24)
- Magnitude: 0.4
- Applied: C-20260925-2, C-20260925-4

### R-20260925-1 · 2026-09-25 · Subject: dashes fading in general, not in Claude
- Summary: Wikipedia's em-dash section carries a September 2026 note proposing a move to Historical indicators because newer chatbots (GPT-5.1 onward) suppress dashes. The same section cites a July 2026 Economist analysis finding that of contemporary models only Claude used em dashes more than professional writers. Kept the zero-dash hard rule, added the author-sample exception and `--allow-dashes`.
- Track: subject
- Sources: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (Overuse of em dashes), https://www.economist.com/culture/2026/07/30/how-to-spot-ai-writing
- Magnitude: 0.2
- Applied: C-20260925-2

### R-20260821-1 · 2026-08-21 · Initial research (migrated from write-human)
- Summary: The original write-human skill distilled the three most-starred humanizer skills at the time (blader/humanizer, hardikpandya/stop-slop, gregorymm/humanize-text), all built on Wikipedia's "Signs of AI writing", and added explicit density rules (sentence length, paragraph length, plain words, front-loading) that none of them had. Subject track only; tooling was the three skills themselves; no testing track.
- Track: subject
- Sources: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing, https://github.com/blader/humanizer, https://github.com/hardikpandya/stop-slop, https://github.com/gregorymm/humanize-text
- Magnitude: n/a (initial)
- Applied: C-20260821-1
<!-- tells: on -->

### R-20261217-1 · 2026-12-17 · Why is AI-generated language so hard to understand?
- Summary: Across nine frontier models, AI text uses more inanimate subjects with animate verbs ('the data suggests', 'the policy seeks'), more low-frequency n-grams, longer syntactic dependencies, stacked nouns and reduced object relatives than human text. Candidate tells for the checker: inanimate-subject-plus-agent-verb and noun stacks.
- Track: subject
- Sources: https://arxiv.org/abs/2610.29162
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-keepers.json)

### R-20261217-2 · 2026-12-17 · Natural in form, artificial in meaning: AI writing at book scale
- Summary: Long-range statistics do not separate AI from human books; narrower vocabulary, regular token repetition and revisiting ideas instead of adding new ones do. Supports a 'says it again' check at document scale.
- Track: subject
- Sources: https://arxiv.org/abs/2612.06971
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-keepers.json)

### R-20261217-3 · 2026-12-17 · AI-generated language remains systematically distinguishable from human communication (PNAS)
- Summary: CHAT framework: detectability plus semantic similarity plus interpretable style and topic markers; LLM text stays distinguishable across models. Background evidence that the tells are stable, not a new rule.
- Track: subject
- Sources: https://doi.org/10.1073/pnas.2531748123
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-keepers.json)

### R-20261218-2 · 2026-12-18 · Humanized but Still True? Auditing Facts and Detection in AI-Text Humanizers
- Summary: All 11 commercial AI-text humanizers changed or dropped numbers, dates, names or quoted spans in 35-65% of documents containing them (20%+ for numbers and names alone), and fact retention was unrelated to detector evasion. For everwrite: after any humanizing rewrite, run a check that every number, date, proper name and quotation in the source survives verbatim.
- Track: subject
- Sources: https://arxiv.org/abs/2611.00359
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b1-keepers.json)
