# everwrite

![A fountain pen writing warm handwritten letters on cream paper at a wooden desk by a sunny window, a small evergreen sprig in a vase](https://raw.githubusercontent.com/m4bwav/everwrite/master/.github/images/banner.jpg)

A skill for AI agents that makes their prose read like a person wrote it. It strips the patterns that mark text as machine-written and keeps sentences short enough to read in one pass. A small script checks the result, so the model doesn't have to reread its own draft.

It works in Claude Code, GitHub Copilot (VS Code and CLI), Codex, Cursor and any other agent that reads `SKILL.md` skills.

## What it does

- Writes and edits reports, docs, READMEs, emails and release notes without the usual tells. Those include dashes everywhere, stock words, "not X but Y" contrasts, staged setups, inflated significance, bold labels on every bullet and chatbot sign-offs.
- Never invents facts while rewriting. A vague true sentence beats a specific made-up one.
- Detect mode: asked "is this AI slop?", it lists each pattern with the line, a quote and a short fix, and doesn't guess who wrote the text.
- Checks a rewrite against the original: which numbers, names, links and pieces of code went missing or came in.
- Knows the newer habits too: a page that describes itself ("scroll down to"), prose that repeats the request behind it, pompous and legal wording, announcements of a number of points that then doesn't match.
- Ships `scripts/tells.py`, a checker that needs only Python 3.9 or later. It reads markdown or plain text, skips code, frontmatter, comments and URLs, prints one line per hit and exits 1 while a strong tell remains. Weak hits are listed for judgment and never change the exit code. The agent reads a few lines of output instead of rereading a long document, which saves tokens and leaves evidence that the check ran.

```
python skills/everwrite/scripts/tells.py draft.md
python skills/everwrite/scripts/tells.py --list      # every rule and the stock-word list
python skills/everwrite/scripts/tells.py new.md --against old.md      # also the numbers, names, links and code a rewrite lost or added
python skills/everwrite/scripts/tells.py --fix-hidden note.md         # remove invisible characters and odd spaces, then check
```

It also reads a folder or stdin. `--wiki` adds a check for GitHub wiki pages, `--json` is for scripts, and `--extra` turns on two noisy checks. The [wiki](https://github.com/m4bwav/everwrite/wiki) has [every option with its output](https://github.com/m4bwav/everwrite/wiki/Commands), [what each category catches](https://github.com/m4bwav/everwrite/wiki/What-The-Checker-Flags), and recipes for a pre-commit hook and a CI step.

## Install

Claude Code, as a plugin:

```
/plugin marketplace add m4bwav/everwrite
/plugin install everwrite@everwrite
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/everwrite`.

Any agent that reads personal skills: clone this repository and link or copy `skills/everwrite` into the agent's skills folder (`~/.claude/skills/everwrite`, `~/.agents/skills/everwrite` or `~/.copilot/skills/everwrite`). Hosted skill stores: zip the `skills/everwrite` folder and upload it.

## Evergreen

AI tells drift. Models get trained away from old habits and pick up new ones, so a fixed pattern list goes stale. This skill follows the [Evergreen Protocol](https://github.com/m4bwav/evergreen-protocol): it re-researches its sources on a schedule (`evergreen.json`), logs each finding (`RESEARCH.md`), each change with its reason (`CHANGELOG.md`) and each lesson (`LEARNINGS.md`), and carries the test cases that prove it triggers and acts (`TESTS.md`, `evals/evals.json`). Without the evergreen plugin installed the skill still works; `MAINTENANCE.md` says how to refresh it by hand.

## Layout

- [skills/everwrite/SKILL.md](skills/everwrite/SKILL.md): the skill.
- [skills/everwrite/references/patterns.md](skills/everwrite/references/patterns.md): before and after examples, read in edit and detect mode.
- [skills/everwrite/scripts/tells.py](skills/everwrite/scripts/tells.py): the checker; `test_tells.py` is its self-test.
- [skills/everwrite/RESEARCH.md](skills/everwrite/RESEARCH.md): what the rules rest on and when they were last checked.
- [ai-docs/INDEX.md](ai-docs/INDEX.md): notes left by past work sessions on this repository.

## Privacy

everwrite collects nothing. The skill is instructions for the agent, and its checker (`skills/everwrite/scripts/tells.py`) is a standard-library Python script that reads the files you point it at on your own machine. Neither one sends data anywhere, calls a server or keeps a copy of your text. Whatever your AI app does with the conversation is covered by that app's own privacy policy.

## Credits

The patterns come from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup) and from the ideas in [blader/humanizer](https://github.com/blader/humanizer), [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop), [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) and [gregorymm/humanize-text](https://github.com/gregorymm/humanize-text), all MIT licensed. The rules on readability and plain wording draw on books about writing, among them Williams' *Style*, Pinker's *The Sense of Style*, Zinsser's *On Writing Well* and Garner's *Legal Writing in Plain English*; `RESEARCH.md` names the chapters. The wording, the density rules and the checker are this project's own.

## Listed in

- Claude directory: [Everwrite](https://claude.ai/directory) (search "Everwrite"; listed for Claude Code, Cowork and the Claude apps)

## License

MIT. See [LICENSE](LICENSE).
