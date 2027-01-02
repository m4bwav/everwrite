# Patterns: examples and fixes

Before and after pairs for the patterns in [SKILL.md](../SKILL.md). Read this in edit mode and detect mode; a plain drafting task doesn't need it. The mechanical list (stock words, residue phrases, markup) lives in `scripts/tells.py` (`--list`), so it is not repeated here. Sources and the reasoning behind each entry: [RESEARCH.md](../RESEARCH.md).

<!-- tells: off -->
## Staging instead of stating

Not X but Y. The negative half names something nobody claimed so the positive half sounds bigger.
- Before: "Harbor isn't just a build tool, it's a new way to ship."
- After: "Harbor builds and deploys in one command."
- Split form. Before: "This doesn't mean every option is equal. It means no system ranks them." After: "No system ranks the options, though they still differ."
- Reversed form: "prioritizing speed rather than purity", "a map, not a manual". Papers by the newest GPT models hold two to four of these per 1,000 words, papers from 2019 about one in 5,000. Readers mind them most where the writer turns down a flaw of their own work that nobody named: "a real gain rather than noise". Keep one when both halves carry information and you can name who holds the other view.
- An edit that only removes "rather than" brings the contrast back as ", not Y". Rewrite the sentence around the point. The checker counts both forms together (`contrast-rate`).

Staged setups and faux insight.
- Before: "Here's what most teams get wrong: the cache is the bottleneck."
- After: "The cache is the bottleneck."
- Colon reveal. Before: "The best part: it learns from each run." After: "It learns from each run."
- Saying it matters (Opus 5.5's most overused phrase, about 100 times the human rate in Graphite's October 2026 count). Before: "The cache now lives on disk. This matters because cold starts were slow." After: "The cache now lives on disk, so cold starts take 2 seconds instead of 9." (Only with the real numbers.)
- Question and answer. Before: "Why? Because the cache was cold." After: "The cache was cold."

Arguing with no one.
- Before: "A tempting approach would be to restart the service nightly, but that drops sessions. Tokens rotate in place."
- After: "Tokens rotate in place, so sessions survive."
- Keep or cut: if you can name who holds the objection (a reader, a source, an earlier decision), keep it and answer it with a reason. If nobody holds it, cut it.
- Disclaimers (counted by `disclaimer-rate`: papers by GPT-5.6 and GPT-6 hold 35 to 110 times as many as papers from 2019). Before: "Recall rose from 0.71 to 0.78 on two public sets. This does not establish that the method generalizes, and the gain should not be read as evidence of robustness." After: "Recall rose from 0.71 to 0.78 on two public sets." The scope is in the sentence already. A limit that readers would miss stays, once, as a fact: "Both sets are English news." (Only if the source says so.) Where the question is what some evidence shows, as in a court opinion or a review of studies, "it does not prove" is the answer and stays.

Closers, fragments and kickers.
- Before: "Caching cuts repeat work.\n\nThat's the real win."
- After: "Caching cuts repeat work." (End there.)
- Before: "No setup. No config. Just results." After: "It runs with the defaults."
- Before: "Speed is the language of trust." After: "Users trust pages that load in under a second." (Only if the source says so.)
- Echo closer: a last line that repeats the first ("Caching cuts repeat work" opening and closing the same post), or a forward look ("Looking ahead, ...", "what comes next"). End on the last concrete fact.

## Inflation and borrowed authority

Inflated significance.
- Before: "The institute was founded in 1989, marking a pivotal moment in the evolution of regional statistics."
- After: "The institute was founded in 1989."
- Stock section. Before: "Despite these challenges, the town continues to thrive." After: cut it, or state the real problem ("The town has recurring water shortages.").

Shallow -ing riders.
- Before: "The release adds file search, highlighting the team's commitment to productivity."
- After: "The release adds file search, so users find old drafts without leaving the editor." (Only if that is the actual effect.)

Borrowed authority.
- Before: "Experts believe the river plays a crucial role in the ecosystem."
- After: name who said it and what they said, or "Researchers study the river." Never invent the source.

Sales language.
- Before: "Nestled in the heart of the valley, the vibrant town boasts stunning natural beauty."
- After: "The town is in the valley."

## Rhythm by rule

Forced triads.
- Before: "Attendees can expect innovation, inspiration, and insights."
- After: "The talks cover the new API and the migration plan."

Avoiding is and has.
- Before: "Gallery 825 serves as the exhibition space and features four rooms."
- After: "Gallery 825 is the exhibition space. It has four rooms."

Synonym cycling.
- Before: "The agent reviews the draft. The assistant scores it. The tool suggests fixes."
- After: "The agent reviews the draft, scores it and suggests fixes."

Repeated openings.
- Before: "She noted the door. She noted the lock. She filed both away."
- After: "She noted the door and its lock, then filed both away."
- Merge the sentences, or reword the subject but keep the topic. Rotating in unrelated subjects just to vary the first word scatters the paragraph.

Uniform rhythm. Newer models keep most sentences in a narrow band of lengths, with more periods and commas (one review of GPT-6 Astra, September 2026, counted about 60% of its sentences at 8 to 21 words; Wikipedia's "strict 8 to 20 word limit" came from that review and was withdrawn in December 2026). A cleanup pass that removes words and dashes makes this worse: in a blind test on blader/humanizer (issue #229) uniform-beat hits rose from 60 to 101 while vocabulary hits fell to 0. `tells.py` flags a paragraph of five or more near-equal sentences (`uniform-rhythm`, weak).
- Before: "The parser reads each line of the input file. It stores every result in a local cache. The cache lives on the same local disk. Each new run checks that cache before parsing. Any miss goes straight back to the parser."
- After: "The parser reads each line and caches the result on disk. Each run checks the cache first. Misses go back to the parser, which is slow."

Stacked qualifiers.
- Before: "It could potentially be argued that the policy might affect outcomes."
- After: "The policy may affect outcomes."

## Formatting by rule

Bold labels on every bullet.
- Before: "- **Speed:** Builds finish in 41 seconds.\n- **Caching:** The cache moved to Redis."
- After: "Builds finish in 41 seconds, and the cache moved to Redis."

Decorative headings: title case, emoji, arrows, a rule between every section, a top heading repeating the document title, a heading whose first sentence restates it. Use sentence case and let the title stand once.

The same thing twice in a row. A GitHub wiki prints the page's file name as its title, so a page `Getting-Started.md` that opens with `# Getting started` shows the title twice, one line under the other (get-title-at-url's wiki, 2026-09-30). The same goes for `## Install` straight above `### Install`, and a paragraph pasted twice. People almost never repeat themselves this way. Start the page with its first paragraph and keep one of each heading. `tells.py` flags these as strong (`repeated-heading`, `repeated-text`; `--wiki` for the page title).

## Leftovers from the chat and the draft

Chatbot residue wraps real content; remove the wrapper and keep the content.
- Before: "Great question! The revolution began in 1789. I hope this helps!"
- After: "The revolution began in 1789."

Knowledge-limit guesses.
- Before: "Details of her early life are not publicly available, suggesting she keeps a low profile. She likely grew up in a middle-class household."
- After: "Her early life isn't documented in the sources." (Or cut the section.)

Procedural statements (Wikipedia, 2026-12): an edit summary, commit message or PR description that names what it kept or avoided ("Revised the intro for clarity while preserving the original structure"). People rarely report what they did not touch; a prompt that said "keep Z" leaves it in the output.
- Before: "Tightened the install section while preserving all existing steps and avoiding changes to the API." After: "Tightened the install section."

Writing for the wrong reader (blader/humanizer 3.1.0): re-explaining what the reader already knows, or opening a reply by restating the user.
- Before: "You mentioned that the build is slow. Builds compile every file, and slow builds cost time." After: "The build recompiles every file because the cache key includes the timestamp."

The story of the search. A report body built from "First I", "Then I", "Next I", "Finally I" tells how the work went instead of what it found. Lead with the result and keep only the steps a reader must repeat. Logs, changelogs and handoff notes are exempt, because there the sequence is the content.
- Before: "First I read the config. Then I traced the call. Finally I found the cache key includes the timestamp."
- After: "The cache key includes the timestamp, so every build misses the cache."

The text as the subject (Pinker, The Sense of Style, ch. 2). "This section discusses", "In this article we will", "The following section explains" talk about the page instead of the subject. Start on the subject. A one-sentence map of the parts atop a long report or doc section is a roadsign (Armstrong, Thinking Like a Writer, ch. 3), and `tells.py` skips it when the section runs 400 words or more.
- Before: "In this article we will look at why the cache drops entries." After: "The cache drops entries because the size limit counts keys, not bytes."

Two connectives for one relation (Pinker, ch. 5): "the reason is because", "so therefore", "but however", "Because X, therefore Y". Keep one. A count that the parts don't match (Armstrong, ch. 2): "for three reasons" followed by four, or a "four steps:" list with three items. Fix the count or the parts.

Writing about the previous version (in docs, not changelogs).
- Before: "This function replaces the old approach of scanning every item."
- After: "This function looks items up in a hash map."

## Detect-mode report

One line per finding, strongest first:

```
12: not-X-but-Y: "isn't just a tool, it's a movement": say what it does
14: rider: ", highlighting its commitment": cut the tail
20: triad (weak, with 2 others in the paragraph): "fast, simple, and reliable": keep the two that are true
```

Then one sentence on how many strong and weak findings there were. No guess about who wrote it.
<!-- tells: on -->

Related: builds on [SKILL.md](../SKILL.md); see also [RESEARCH.md](../RESEARCH.md)
