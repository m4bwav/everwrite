#!/usr/bin/env python3
"""Self-test for tells.py. Standard library only: python test_tells.py"""

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tells  # noqa: E402

FIXTURE = HERE.parent / "evals" / "fixtures" / "sloppy.md"


def cats(text, **kw):
    hits, _ = tells.check_text(text, **kw)
    return {(h["category"], h["severity"]) for h in hits}


def categories(text, **kw):
    return {c for c, _ in cats(text, **kw)}


class Rules(unittest.TestCase):
    def test_dashes(self):
        self.assertIn(("dash", "strong"), cats("It works \u2014 mostly."))
        self.assertIn(("dash", "strong"), cats("Pages 3\u20135 cover it."))
        self.assertIn(("dash", "strong"), cats("It works -- mostly."))
        self.assertNotIn("dash", categories("A well-known flag: --verbose is fine."))
        self.assertNotIn("dash", categories("It works \u2014 mostly.", allow_dashes=True))

    def test_residue(self):
        for s in ("Great question! It runs daily.", "I hope this helps.", "Let me know if you need more.",
                  "In conclusion, it works.", "It's important to note that it runs daily.", "Feel free to ask."):
            self.assertIn(("residue", "strong"), cats(s), s)

    def test_prompt_echo(self):
        for s in ("As requested, the flag is on.", "Here is the updated setup section.",
                  "I have added a verbose flag.", "This section has been updated to reflect the change.",
                  "It retries twice, per the prompt."):
            self.assertIn(("residue", "strong"), cats(s), s)
        for s in ("The server sends the requested file.", "Here is the config file.",
                  "I have a question about the flag.", "This page has been moved."):
            self.assertNotIn("residue", categories(s), s)

    def test_page_talk(self):
        for s in ("Here's what makes us different: we care.", "See what sets us apart.", "Why Choose Us?",
                  "Scroll down to see our services."):
            self.assertIn(("page-talk", "strong"), cats(s), s)
        for s in ("Below, you'll find our prices.", "Here are three reasons to switch.", "We've put together a list."):
            self.assertIn(("page-talk", "weak"), cats(s), s)
        for s in ("The clinic is open on Saturdays.", "Scroll the log down and read the last error.",
                  "What makes the cache fast is the index.", "The list below has three items."):
            self.assertNotIn("page-talk", categories(s), s)

    def test_contrast(self):
        self.assertIn(("contrast", "strong"), cats("It's not just a tool but a way of life."))
        self.assertIn(("contrast", "strong"), cats("It's not a bug, it's a feature."))
        self.assertIn(("contrast", "strong"), cats("No setup. No config. Just results."))
        self.assertIn(("contrast", "strong"), cats("This doesn't mean every choice is equal. It means none is checked."))
        self.assertIn(("contrast", "strong"), cats("Harbor isn't just an update, it's a new way to ship."))
        self.assertIn(("contrast", "weak"), cats("The fix is not the parser. It is the cache."))
        self.assertNotIn("contrast", categories("The build does not cache results between runs."))

    def test_rather_than_by_kind(self):
        # R-20261222-1: only the kinds that readers marked are single hits.
        for s in ("Rather than guess, we measured every run.",
                  "We treat the score as a signal rather than a verdict.",
                  "The page is meant as a map rather than a manual.",
                  "The gain is real rather than spurious.",
                  "The entry is archived rather than deleted.",
                  "The drop reflects the load at noon rather than noise in the timer."):
            self.assertIn(("contrast", "weak"), cats(s), s)
        for s in ("Use the lock file rather than the manifest.",
                  "The server writes to disk rather than memory when the file is over 2 MB.",
                  "The report goes to the owner rather than a mailing list nobody reads.",
                  "It retries twice rather than failing on the first timeout."):
            self.assertNotIn("contrast", categories(s), s)
        hits, _ = tells.check_text("One line.\nThe gain is real\nrather than spurious.")
        self.assertEqual([(h["line"], h["match"]) for h in hits if h["category"] == "contrast"],
                         [(3, "rather than spurious.")])

    def test_contrast_rate(self):
        # Three uses in 300 words are over the rate, whichever form they take; the same three in 2,300 words are not.
        filler = "The parser reads the file and keeps every record it can. " * 30
        for uses in ("It keeps names, not numbers. It stores counts, not scores. It prints lines, not files.",
                     "Use the lock file rather than the manifest. It asks the cache rather than the index. "
                     "It takes the name rather than the path.",
                     "It keeps names, not numbers. It stores counts,\nnot scores. Use the lock file rather than the manifest."):
            hits, words = tells.check_text(filler + "\n\n" + uses)
            found = [h for h in hits if h["category"] == "contrast-rate"]
            self.assertEqual([h["severity"] for h in found], ["weak"], uses)
            self.assertGreaterEqual(words, 300)
            self.assertNotIn("contrast-rate", categories(filler * 7 + "\n\n" + uses))
            self.assertNotIn("contrast-rate", categories(uses))
        both = [h for h in hits if h["category"] == "contrast-rate"][0]
        self.assertIn("1 'rather than', 2 ', not'", both["match"])
        self.assertIn("lines 3, 4", both["hint"])
        plain = "It runs daily, not only on Mondays. It is slow, not surprisingly. It waits, not `x`. Not one file is lost."
        self.assertNotIn("contrast-rate", categories(filler + "\n\n" + plain))
        table = "| a | b |\n|---|---|\n" + "| names, not numbers | rather than |\n" * 9
        self.assertNotIn("contrast-rate", categories(filler + "\n\n" + table))

    def test_vocabulary_cluster(self):
        self.assertIn(("vocabulary", "weak"), cats("The parser is robust to bad input."))
        self.assertIn(("vocabulary", "strong"), cats("We delve into a robust pipeline."))

    def test_setup_inflation_rider(self):
        self.assertIn(("setup", "strong"), cats("Here's the thing: it breaks."))
        self.assertIn(("setup", "strong"), cats("The best part: it learns."))
        self.assertIn(("setup", "weak"), cats("The point is that the record lives on disk."))
        self.assertNotIn(("setup", "weak"), cats("The point is to keep it small."))
        self.assertIn(("inflation", "strong"), cats("The launch marks a pivotal moment for the team."))
        self.assertIn(("rider", "strong"), cats("The cache moved to Redis, ensuring teams stay aligned."))

    def test_newer_model_tells(self):
        # R-20261017-4 (Graphite on Opus 5.5) and R-20261017-5 (humanizer PR #308).
        self.assertIn(("setup", "weak"), cats("The cache now lives on disk. This matters for cold starts."))
        self.assertIn(("setup", "weak"), cats("Here is why it matters."))
        self.assertNotIn(("setup", "weak"), cats("Nothing in this matters to the parser."))
        self.assertIn(("contrast", "strong"), cats("The tool is more than a linter, it's a habit."))
        self.assertIn(("setup", "strong"), cats("As we all know, builds are slow."))
        self.assertIn(("setup", "weak"), cats("Why? Because the cache was cold."))
        self.assertIn(("setup", "weak"), cats("You mentioned that the build is slow."))
        self.assertIn(("closer", "weak"), cats("Looking ahead, the team plans a second release."))
        self.assertIn(("closer", "weak"), cats("The new index adds another layer of safety."))
        self.assertIn(("vocabulary", "weak"), cats("The runner is dependable."))

    def test_uniform_rhythm(self):
        even = " ".join(["The parser reads each line and keeps the result %d." % i for i in range(6)])
        self.assertIn(("uniform-rhythm", "weak"), cats(even))
        varied = ("It broke. The parser reads each line and keeps the result in a cache on disk. "
                  "Then it stops. Nobody noticed for a week because the nightly job retried silently and reported green. "
                  "We fixed it. The fix was one line.")
        self.assertNotIn("uniform-rhythm", categories(varied))

    def test_markdown_structure(self):
        self.assertIn(("bold-label", "strong"), cats("- **Speed:** builds are faster."))
        self.assertIn(("emoji", "strong"), cats("Shipped \U0001F680"))
        self.assertIn(("title-case", "weak"), cats("## Release Notes For Harbor"))
        self.assertNotIn("title-case", categories("## Release notes for Harbor"))
        self.assertIn(("divider", "weak"), cats("a\n\n---\n\nb\n\n---\n\nc"))

    def test_long_sentence_and_openings(self):
        long = " ".join(["word"] * 35) + "."
        hits, words = tells.check_text(long)
        self.assertEqual(words, 35)
        self.assertEqual([h["category"] for h in hits], ["long-sentence"])
        self.assertNotIn("long-sentence", categories(long, max_words=40))
        self.assertIn("repeated-opening", categories("She ran. She hid. She waited."))
        hits, _ = tells.check_text("She ran. She hid. She waited.")
        self.assertIn("keep the topic", [h for h in hits if h["category"] == "repeated-opening"][0]["hint"])

    def test_markup_residue_sees_urls(self):
        self.assertIn(("markup", "strong"), cats("See [x](https://example.com/a?utm_source=chatgpt.com)."))
        self.assertIn(("markup", "strong"), cats("It rose 4% citeturn0search3 last year."))


class Skipping(unittest.TestCase):
    def test_code_frontmatter_comments_urls_off_regions(self):
        text = "\n".join([
            "---", "title: delve into a robust tapestry \u2014 x", "---",
            "Plain text here.",
            "```", "delve \u2014 robust -- tapestry", "```",
            "Run `delve --robust` now.",
            "<!-- I hope this helps -->",
            "Link: [docs](https://example.com/delve-robust-tapestry).",
            "<!-- tells: off -->", "In conclusion \u2014 delve into a robust tapestry.", "<!-- tells: on -->",
            "Done.",
        ])
        hits, _ = tells.check_text(text)
        self.assertEqual(hits, [])

    def test_line_numbers(self):
        hits, _ = tells.check_text("First line.\n\nSecond paragraph\ncontinues \u2014 here.")
        self.assertEqual([(h["line"], h["category"]) for h in hits], [(4, "dash")])

    def test_quoted_marker_does_not_switch_off(self):
        hits, _ = tells.check_text("Put `<!-- tells: off -->` on its own line.\n\nIt works \u2014 mostly.")
        self.assertEqual([h["category"] for h in hits], ["dash"])

    def test_only_newlines_split_lines(self):
        hits, _ = tells.check_text("a\u2028b\x0cc\n\nIt works \u2014 mostly.")
        self.assertEqual([(h["line"], h["category"]) for h in hits], [(3, "dash")])
        hits, _ = tells.check_text("First.\r\n\r\nIt works \u2014 mostly.\r\n")
        self.assertEqual([h["line"] for h in hits], [3])

    def test_setext_underline_is_not_a_divider(self):
        self.assertNotIn("divider", categories("Title\n---\n\nText.\n\nOther\n---\n\nMore."))

    def test_unclosed_fence_is_reported(self):
        self.assertIn(("input", "weak"), cats("Intro.\n\n```\ncode \u2014 here\n"))


class FalsePositives(unittest.TestCase):
    def test_conditional_negative_is_plain_prose(self):
        self.assertNotIn("contrast", categories("If the value is not set, it is treated as zero."))
        self.assertNotIn("contrast", categories("When it's not cached, it's fetched again."))

    def test_check_mark_is_not_emoji(self):
        self.assertNotIn("emoji", categories("| Linux | \u2713 |\n\nDone \u2714"))


class Hidden(unittest.TestCase):
    TAGS = "".join(chr(0xE0000 + ord(c)) for c in "hi")

    def test_covert_characters_are_strong(self):
        for s in ("Hello\u200bworld.", "soft\u00adhyphen", "a\u2060b", "left\u202eright", "x" + self.TAGS + "y",
                  "vs\U000E0100", "join\u200dme"):
            self.assertIn(("hidden-char", "strong"), cats(s), repr(s))

    def test_odd_spaces_are_weak(self):
        self.assertIn(("odd-space", "weak"), cats("10\u00a0km and 5\u202fkg."))
        self.assertNotIn("hidden-char", categories("10\u00a0km."))

    def test_plain_text_and_emoji_selector_are_clean(self):
        self.assertFalse({"hidden-char", "odd-space"} & categories("Plain words, plain spaces.\n\nDone."))
        self.assertNotIn("hidden-char", categories("Nice \u2764\ufe0f"))

    def test_seen_inside_code_and_named(self):
        hits, _ = tells.check_text("Text.\n\n```\nx = 1\u200b\u200b\n```\n")
        h = [h for h in hits if h["category"] == "hidden-char"]
        self.assertEqual(len(h), 1)
        self.assertEqual(h[0]["line"], 4)
        self.assertIn("U+200B ZERO WIDTH SPACE x2", h[0]["match"])

    def test_fix_hidden(self):
        fixed, n = tells.fix_hidden("a\u200bb\u00a0c" + self.TAGS + "\r\nd\u202fe")
        self.assertEqual(fixed, "ab c\r\nd e")
        self.assertEqual(n, 5)


class Speed(unittest.TestCase):
    def test_pathological_lines_stay_fast(self):
        import time
        for text in ("# a" + " " * 5000 + "b", "<!-- " * 20000, "](" * 30000, "`" * 20000, "a `b` " * 20000,
                     ". " + " " * 50000 + "x", "- **" + "a" * 50000, "​" * 50000, "\U000E0041" * 50000,
                     "rather than " * 20000, "treat as " * 20000 + "rather than x", "is a " * 20000 + "rather than x",
                     "a, " + " " * 50000 + "not", "a, not\n " * 20000):
            start = time.perf_counter()
            tells.check_text(text)
            self.assertLess(time.perf_counter() - start, 2.0, text[:20])


class Cli(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run([sys.executable, str(HERE / "tells.py"), *args], input=stdin,
                              capture_output=True, text=True, encoding="utf-8")

    def test_fixture_fails_with_many_strong(self):
        r = self.run_cli(str(FIXTURE), "--json")
        self.assertEqual(r.returncode, 1)
        data = json.loads(r.stdout)
        found = {h["category"] for h in data["hits"]}
        for c in ("dash", "residue", "contrast", "inflation", "rider", "vocabulary", "bold-label", "emoji", "title-case", "long-sentence"):
            self.assertIn(c, found, c)
        self.assertGreaterEqual(data["summary"]["strong"], 15)

    def test_clean_stdin_passes(self):
        r = self.run_cli("-", stdin="Harbor 2.4 builds in 41 seconds, down from 95.\n")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("tells: 0 strong", r.stdout)

    def test_missing_file_and_list(self):
        self.assertEqual(self.run_cli("no-such-file.md").returncode, 2)
        r = self.run_cli("--list")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Stock words", r.stdout)

    def test_fix_hidden_rewrites_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "note.md"
            p.write_bytes("Harbor 2.4 builds in 41 seconds.​\r\n".encode("utf-8"))
            self.assertEqual(self.run_cli(str(p)).returncode, 1)
            r = self.run_cli(str(p), "--fix-hidden")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("fixed", r.stdout)
            self.assertEqual(p.read_bytes(), b"Harbor 2.4 builds in 41 seconds.\r\n")
            self.assertEqual(self.run_cli("-", "--fix-hidden", stdin="x").returncode, 2)

    def test_repeated_heading_and_text(self):
        # A GitHub wiki prints the file name as the page title; the page's own `# Getting started` repeated it
        # on get-title-at-url's wiki (2026-09-30, the maintainer's correction).
        page = "# Getting started\n\n## Install\n\nRun the installer.\n"
        self.assertIn(("repeated-heading", "strong"), cats(page, page_title="Getting Started"))
        self.assertNotIn("repeated-heading", categories(page))
        self.assertNotIn("repeated-heading", categories("Intro first.\n\n# Getting started\n", page_title="Getting Started"))
        self.assertNotIn("repeated-heading", categories("# get-title-at-url\n\nText.\n", page_title="Home"))
        self.assertIn(("repeated-heading", "strong"), cats("## Install\n\n### Install\n\nRun it.\n"))
        self.assertNotIn("repeated-heading", categories("## Install\n\nRun it.\n\n## Install\n\nAgain.\n"))
        self.assertIn(("repeated-text", "strong"), cats("Harbor builds in 41 seconds.\n\nHarbor builds in 41 seconds.\n"))
        self.assertNotIn("repeated-text", categories("Harbor builds fast.\n\nHarbor builds in 41 seconds.\n"))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "Getting-Started.md"
            p.write_text(page, encoding="utf-8")
            self.assertEqual(self.run_cli(str(p)).returncode, 0)
            result = self.run_cli(str(p), "--wiki")
            self.assertEqual(result.returncode, 1)
            self.assertIn("repeated-heading", result.stdout)

    def test_wordy_and_announcer(self):
        self.assertIn(("wordy", "weak"), cats("We waited for a long period of time before the merge.\n"))
        self.assertIn(("wordy", "weak"), cats("Despite the fact that it failed, we shipped.\n"))
        self.assertIn(("announcer", "weak"), cats("This section describes the cache.\n"))
        self.assertIn(("announcer", "weak"), cats("The cache has been observed to drop entries.\n"))
        clean = "The cache drops entries after 41 seconds. Raise the limit to keep them.\n"
        self.assertFalse({"wordy", "announcer"} & categories(clean))

    def test_metadiscourse(self):
        for s in ("In this article we will compare the two caches.\n", "This report summarizes the quarter.\n",
                  "The following section explains the rollout.\n", "This guide will walk you through the setup.\n"):
            self.assertIn(("announcer", "weak"), cats(s), s)
        self.assertNotIn("announcer", categories("As we have seen, the cache drops entries.\n"))
        self.assertNotIn("announcer", categories("The next release covers Windows.\n"))

    def test_roadmap_opening_a_long_section_is_kept(self):
        body = "\n\n".join("Paragraph %d keeps the cache warm and drops old keys after a minute." % i for i in range(40))
        long_doc = "## Cache\n\nThis section covers sizing, eviction and metrics.\n\n" + body + "\n"
        self.assertNotIn("announcer", categories(long_doc))
        short_doc = "## Cache\n\nThis section covers sizing, eviction and metrics.\n\nIt drops old keys.\n"
        self.assertIn("announcer", categories(short_doc))
        later = "## Cache\n\nThe cache drops keys.\n\nThis section covers sizing.\n\n" + body + "\n"
        self.assertIn("announcer", categories(later))

    def test_doubled_connective(self):
        for s in ("The reason it failed is because the key expired.\n", "It passed twice, so therefore it ships.\n",
                  "We wanted a switch, but however the risk was high.\n",
                  "Because churn rose, therefore we paused the change.\n"):
            self.assertIn(("doubled-connective", "weak"), cats(s), s)
        for s in ("The reason is that the key expired.\n", "It failed because the key expired.\n",
                  "It passed, so it ships.\n", "Because churn rose, we paused. Therefore the price holds.\n"):
            self.assertNotIn("doubled-connective", categories(s), s)

    def test_count_mismatch(self):
        self.assertIn(("count-mismatch", "weak"),
                      cats("We missed for two reasons. First, offers were slow. Second, two left. Third, the recruiter quit.\n"))
        self.assertIn(("count-mismatch", "weak"),
                      cats("There are four reasons. First, it is slow.\n\nSecond, it leaks. Finally, it crashes.\n"))
        self.assertIn(("count-mismatch", "weak"), cats("The rollout has four steps:\n\n- Ship.\n- Enable.\n- Remove.\n"))
        ok = ("We missed for three reasons. First, offers were slow. Second, two left. Finally, the recruiter quit.\n",
              "The rollout has three steps:\n\n- Ship.\n  - behind a flag\n- Enable.\n- Remove.\n",
              "There are two ways to install it.\n\nUse npm or clone it.\n",
              "The first three steps are optional. First, read. Second, write.\n",
              "Install it in two steps. First, download it. Second, run it.\n\n## Next\n\nThird, unrelated text.\n")
        for s in ok:
            self.assertNotIn("count-mismatch", categories(s), s)

    def test_extra_checks_off_by_default(self):
        neg = "No user can not run it without a key.\n"
        slow = "The new retry policy for a failed upload on a slow mobile network in a rural area now waits.\n"
        self.assertNotIn("negative-stack", categories(neg))
        self.assertNotIn("slow-start", categories(slow))
        self.assertIn("negative-stack", categories(neg, extra=True))
        self.assertIn("slow-start", categories(slow, extra=True))
        quiet = "Uploads retry twice. If the network is slow, the client waits longer.\n"
        self.assertFalse({"negative-stack", "slow-start"} & categories(quiet, extra=True))

    def test_repeated_opening_keeps_topic_string(self):
        topic = "The parser reads a line. The parser splits it. The parser returns tokens.\n"
        self.assertNotIn("repeated-opening", categories(topic))
        name = "We like Harbor. Harbor builds fast. Harbor caches layers. Harbor ships images.\n"
        self.assertNotIn("repeated-opening", categories(name))
        drift = "The parser reads a line. The tokens follow. The result is cached.\n"
        self.assertIn("repeated-opening", categories(drift))
        self.assertIn("repeated-opening", categories("It reads. It splits. It returns.\n"))

    def test_zinsser_garner_weak_rules(self):
        bad = {
            "pomp": "We need assistance with numerous files.",
            "legalese": "The tenant shall pay rent pursuant to said agreement and/or the lease herein.",
            "wordy": "The majority of users log in on a daily basis.",
            "light-verb": "The team will conduct an examination of the logs.",
            "doublet": "Any and all fees are due and payable now.",
            "announcer": "It is interesting to note that the build passed.",
        }
        for cat, s in bad.items():
            self.assertIn((cat, "weak"), cats(s), s)
        good = "We need help with many files. The team will examine the logs. He said the contract was fine."
        self.assertFalse({"pomp", "legalese", "light-verb", "doublet"} & categories(good))

    def test_stock_lead_first_paragraph_only(self):
        lead = "When future archaeologists dig up our servers, they will find logs.\n\nThe parser runs daily.\n"
        self.assertIn(("stock-lead", "strong"), cats(lead))
        self.assertIn(("stock-lead", "strong"), cats("# Notes\n\nImagine a parser that never fails.\n"))
        later = "The parser runs daily.\n\nImagine a parser that never fails.\n"
        self.assertNotIn("stock-lead", categories(later))
        self.assertNotIn("stock-lead", categories("The parser runs daily. Users imagine more.\n"))

    def test_main_in_process(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = tells.main(["--list"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
