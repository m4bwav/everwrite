#!/usr/bin/env python3
"""tells.py: flag the mechanical signs of AI-written prose in markdown or plain text.

Part of the everwrite skill. Standard library only, Python 3.9 or later.

    python tells.py FILE_OR_DIR [...]     check files (directories: every .md and .txt inside)
    python tells.py -                     read stdin
    python tells.py --list                print every rule and the stock-word list
    python tells.py --fix-hidden FILE     strip invisible characters and odd spaces in place, then check
    python tells.py NEW --against OLD     also list numbers, names, links and code that the rewrite lost or added
    git show HEAD:NEW | python tells.py NEW --against -     the same, with the original from stdin

Invisible characters are checked on every line, code included; they are file hygiene, not a
watermark (Claude's and Gemini's text watermarks are statistical and add no characters).

Skips YAML frontmatter, fenced code, inline code, HTML comments, URLs and link
targets, and any region between lines holding only <!-- tells: off --> and <!-- tells: on -->.
Exit 0: no strong tells. Exit 1: at least one strong tell. Exit 2: bad input.
"""

import argparse
import bisect
import json
import re
import sys
import unicodedata
from pathlib import Path

# Everything the checker knows lives in the tables below; a refresh edits them here
# and logs the change in CHANGELOG.md with the RESEARCH.md finding behind it.

# Stock AI vocabulary. Two or more distinct words in one paragraph is a strong tell; one alone is weak.
STOCK_WORDS = [
    "align(?:s|ed)? with", "bolster(?:s|ed|ing)?", "crucial(?:ly)?", "cutting-edge", "deep dive",
    "delve(?:s|d)?", "delving", "diverse array", "elevate(?:s|d)?", "embark(?:s|ed)?", "empower(?:s|ed|ing)?",
    "emphasizing", "enduring", "enhance(?:s|d)?", "enhancing", "ever-evolving", "foster(?:s|ed|ing)?",
    "game[- ]chang(?:er|ing)", "garner(?:s|ed)?", "groundbreaking", "harness(?:es|ed|ing)?", "holistic",
    "interplay", "intricate", "intricacies", "landscape", "leverag(?:e|es|ed|ing)", "meticulous(?:ly)?",
    "multifaceted", "paramount", "pivotal", "profound", "realm", "renowned", "robust", "seamless",
    "showcas(?:e|es|ed|ing)", "streamlin(?:e|es|ed|ing)", "supercharg(?:e|es|ed|ing)", "tapestry",
    "testament", "transformative", "underscor(?:e|es|ed|ing)", "utiliz(?:e|es|ed|ing)", "vibrant",
    "beacon", "commitment to", "dependable",
]

# (category, severity, regex, hint[, flags]). Matched per paragraph, case-insensitive, over prose with
# code and URLs blanked. Flags: raw (also sees URLs), nocond (skip when the sentence opens a condition:
# "If the value is not set, it is zero" is plain technical prose).
RULES = [
    ("dash", "strong", r"[\u2014\u2013]", "use a period, comma, colon or parentheses"),
    ("dash", "strong", r"(?<=\s)--(?=\s)", "use a period, comma, colon or parentheses"),

    ("residue", "strong", r"\bI hope (?:this|that) helps\b", "delete the chat wrapper"),
    ("residue", "strong", r"\blet me know if\b", "delete the chat wrapper"),
    ("residue", "strong", r"\b(?:would|do) you like me to\b|\bwant me to\b|\bshould I continue\b", "delete the offer"),
    ("residue", "strong", r"\b(?:great|excellent|good) question\b|\byou'?re absolutely right\b", "delete the praise"),
    ("residue", "strong", r"(?:^|[.!?]\s+)(?:certainly|of course|absolutely|sure thing)!", "delete the chat wrapper"),
    ("residue", "strong", r"\bhere'?s (?:a |an )?(?:quick |brief |detailed |short )?(?:breakdown|overview|summary|rundown)\b", "start with the content"),
    ("residue", "strong", r"\blet'?s (?:dive|delve|jump) in(?:to)?\b|\bwithout further ado\b", "start with the content"),
    ("residue", "strong", r"\b(?:in conclusion|in summary|to sum up|to summarize)\b", "end on the last concrete point"),
    ("residue", "strong", r"\bit'?s (?:important|worth|crucial|critical) (?:to note|noting|to remember|to mention)\b|\bworth noting\b", "state the point"),
    ("residue", "strong", r"\b(?:happy|glad) to help\b|\bfeel free to\b|\bdon'?t hesitate to\b|\b(?:excited|thrilled) to (?:share|announce)\b", "say it directly"),
    ("residue", "strong", r"\bhope (?:this|my) (?:message |email |note )?finds you well\b|\bhope you'?re (?:doing )?well\b", "open with the reason for writing"),
    ("residue", "strong", r"\bas of my (?:last|latest) (?:knowledge |training )?(?:update|cutoff)\b|\bas an AI(?: language model)?\b", "delete the disclaimer"),
    # Prompt echo: the file narrates the request that produced it (rule idea from github/awesome-copilot
    # instructions/exclude-prompt-data.instructions.md, MIT; patterns written here).
    ("residue", "strong", r"\bas (?:you )?requested\b|\bper (?:the|your) (?:prompt|request|instructions)\b|\bas (?:instructed|specified) in the prompt\b", "delete the reference to the request"),
    ("residue", "strong", r"\bhere (?:is|are) (?:the |your )(?:updated|revised|rewritten|corrected|new|final|improved)\b", "start with the content"),
    ("residue", "strong", r"\bI(?:'ve| have) (?:now |also )?(?:added|updated|revised|rewritten|removed|made the changes)\b", "write the result, not the edit"),
    ("residue", "strong", r"\bthis (?:section|document|file|page|readme|guide) has been (?:updated|revised|rewritten|modified) to\b", "write it as if it always said this"),
    # Procedural statements (Wikipedia, Signs of AI writing, section added 2026-12-14): an edit summary that
    # names what it kept or avoided, "while preserving the original structure".
    ("residue", "weak", r"\bwhile (?:preserving|retaining|keeping intact|maintaining) (?:the |all |its |their |existing |original )\w+|\b(?:preserved|retained) (?:the |all )?(?:original|existing) \w+", "say what changed; drop what stayed the same unless the reader expected it to change"),
    ("residue", "strong", r"\bbased on (?:the )?available information\b|\bnot (?:widely|publicly|readily) (?:available|documented|disclosed)\b|\bmaintains a low profile\b", "say what the source does not show, or cut"),

    ("markup", "strong", r"contentReference\[|oaicite|oai_citation|turn\d+(?:search|image|news|file)\d+", "chatbot citation residue"),
    ("markup", "strong", r"\[cite:\s*\d|\(start_span\)|\(end_span\)|grok_card|grok_render|\u3010\d+\u2020|:::writing\{|\[attached_file:\d+\]|\[web:\d+\]", "chatbot citation residue"),
    ("markup", "strong", r"utm_source=(?:chatgpt\.com|openai|copilot\.com)|referrer=grok\.com", "strip the tracking parameter", "raw"),

    ("placeholder", "strong", r"\[(?:insert|your|add|enter) [^\]]{1,40}\]|\(add your [^)]{1,40}\)|\b20\d\d-xx-xx\b", "fill it in or cut it"),

    ("contrast", "strong", r"\bnot (?:just|only|merely|simply)\b[^.!?]{0,120}?\bbut\b", "state the second half directly"),
    ("contrast", "strong", r"\bmore than just\b|\bis more than an? [\w-]+(?: [\w-]+)?[,;] it(?:'s| is)\b", "state what it is"),
    ("contrast", "strong", r"\b(?:it|this|that)(?:'s| is| was) not (?:about )?[^.!?,;\n]{1,60}[,;] (?:it|this|that)(?:'s| is| was)\b", "state the second half directly", "nocond"),
    ("contrast", "strong", r"\b(?:is|was|are)(?:n'?t| not)\s+[^.!?,;\n]{1,60}[,;]\s+(?:it|this|that|they)(?:'s|'re| is| was| are)\b", "state the second half directly", "nocond"),
    ("contrast", "strong", r"\b(?:does|do|did)(?:n'?t| not) mean\b[^.!?]{1,80}\.\s+(?:it|this|that|they) means?\b", "state the second half directly"),
    ("contrast", "weak", r"\b(?:does|do|did)(?:n'?t| not) (?!mean\b)(\w+)\b[^.!?]{1,80}\.\s+(?:it|this|that|they) \1s?\b", "if the first sentence only sets up the second, state the second"),
    ("contrast", "weak", r"\b(?:is|was)(?:n'?t| not)\b[^.!?]{1,80}\.\s+(?:it|this|that)(?:'s| is| was)\b", "if the first sentence only sets up the second, state the second"),
    ("contrast", "strong", r"\bno [a-z]+, no [a-z]+, (?:just|only)\b", "say what it is"),
    ("contrast", "strong", r"(?:^|[.!?]\s+)(?:not|no) [^.!?]{1,30}\.\s+(?:not|no) [^.!?]{1,30}\.", "negative listing: say what it is"),

    ("setup", "strong", r"\bhere'?s the thing\b|\bthe thing is,|\blet me be (?:clear|honest)\b|\bto be clear\b|\bdon'?t get me wrong\b", "make the point"),
    ("setup", "strong", r"\bthe (?:honest |uncomfortable |simple |hard )?(?:truth|reality) is\b|\bthe (?:real|deeper) (?:question|issue|problem) is\b", "make the point"),
    ("setup", "strong", r"\bwhat (?:most|many) people (?:get wrong|miss|don'?t realize)\b|\bhere'?s what (?:nobody|no one) tells you\b|\bthe part (?:everyone|most people) miss(?:es)?\b", "make the claim stand alone"),
    ("setup", "strong", r"\bwhat if I told you\b|\blet that sink in\b|\bread that again\b|\bfull stop\.|\bplot twist:", "cut the staging"),
    ("setup", "strong", r"\b(?:the|one) (?:best|key|real|crazy|wild|surprising) (?:part|thing|takeaway|detail)(?: is)?:", "write it as a plain sentence"),
    ("setup", "strong", r"\bthat last part matters\b|\bthis (?:distinction|part|point) matters\b|\bthe key point is\b|\bas you can see\b", "show why instead of saying it matters"),
    ("setup", "weak", r"\bthe (?:whole |main |real )?point (?:here )?is that\b", "make the point"),
    ("setup", "weak", r"(?:^|[.!?:]\s+)(?:and |but )?(?:this|that) matters\b|\bwhy (?:this|it|that) matters\b", "show why instead of saying it matters"),
    ("setup", "strong", r"\bas we all know\b", "cut the staging"),
    ("setup", "weak", r"(?:^|[.!?]\s+)why\?\s+because\b|(?:^|[.!?]\s+)you mentioned (?:that )?", "answer directly"),
    ("closer", "weak", r"(?:^|[.!?]\s+)looking ahead,|\bwhat comes next\b|\badds? (?:another|a new|an extra) layer\b", "end on the last concrete fact"),
    ("setup", "strong", r"\ba tempting approach would be\b|\bone might be tempted to\b|\byou might think\b", "drop the option nobody raised"),
    ("setup", "strong", r"(?:^|[.!?]\s+)(?:honestly|look|real talk)[?,!]", "cut the staged candor"),
    ("setup", "strong", r"\bat its core\b|\bat the end of the day\b|\bin today'?s (?:fast[- ]paced |digital |modern )?world\b|\bin the age of\b", "delete"),

    ("inflation", "strong", r"\b(?:stands|serves) as an? (?:testament|reminder)\b|\bis a testament to\b|\bindelible mark\b", "state the fact"),
    ("inflation", "strong", r"\bplay(?:s|ed|ing)? an? (?:vital|pivotal|crucial|key|significant|central|critical) role\b", "say what it does"),
    ("inflation", "strong", r"\bmark(?:s|ed|ing)? an? (?:pivotal|significant|major|key|new) (?:moment|shift|milestone|turning point|era)\b", "state the fact"),
    ("inflation", "strong", r"\bsetting the stage for\b|\breflect(?:s|ing)? (?:a )?broader\b|\bevolving landscape\b|\bdespite (?:these|its|their) challenges\b", "state the fact"),
    ("inflation", "strong", r"\bthe future looks bright\b|\bexciting times (?:lie )?ahead\b|\ba step in the right direction\b", "end on the last concrete fact"),
    ("inflation", "strong", r"\bnestled\b|\bin the heart of\b|\bactive social media presence\b|\bnatural beauty\b|\bbreathtaking\b", "sales language: say what it is"),

    ("rider", "strong", r",\s+(?:highlighting|underscoring|emphasizing|showcasing|reflecting|symbolizing|ensuring|fostering|cultivating|contributing to|solidifying)\b", "cut the -ing tail or make it a real claim"),

    ("authority", "weak", r"\b(?:experts|observers|critics|analysts|researchers) (?:argue|say|agree|believe|note|suggest|have cited)\b|\bindustry reports\b|\bstudies (?:show|suggest)\b|\bwidely regarded as\b", "name the source or cut"),
    ("copula", "weak", r"\b(?:serves|stands|functions|acts|operates) as (?:a|an|the)\b|\bboasts\b", "use is, are or has"),
    ("association", "weak", r"\b(?:is|was|are|were|been|be) (?:closely |widely |particularly )?(?:associated|connected) with\b|\bin (?:connection|association) with\b", "name the relationship"),
    ("qualifier", "weak", r"\b(?:could|might|may) (?:potentially|possibly)\b|\bit could be argued\b|\barguably\b", "one hedge, only for real doubt"),
    ("adverb", "weak", r"\b(?:really|truly|actually|literally|genuinely|simply|fundamentally|incredibly|quietly|seamlessly|importantly)\b", "cut unless it carries meaning"),
    ("transition", "weak", r"(?:^|[.!?]\s+)(?:additionally|moreover|furthermore|notably),", "use also or and, or merge the sentences"),

    # Williams, Style: Lessons in Clarity and Grace, lesson 7 (concision): redundant categories, phrase for a word,
    # topic announcers and attribution metadiscourse.
    ("wordy", "weak", r"\b(?:period of time|(?:red|blue|green|yellow|pink|black|white|grey|gray|large|small|big|tiny|huge|round|square) in (?:colou?r|size|shape)|in an? \w+ (?:manner|fashion)|of an? \w+ nature|end result|final outcome|past history|future plans|each and every|full and complete|first and foremost)\b", "drop the category or the repeat word"),
    ("wordy", "weak", r"\b(?:despite|in spite of) the fact that\b|\bdue to the fact that\b|\bin the event that\b|\bin a (?:situation|case) where\b|\bthere is a need for\b|\bin a position to\b|\bit is possible that\b|\bprior to\b|\bhas the ability to\b|\bin order to\b|\bfor the purpose of\b|\bwith regard to\b|\bconcerning the matter of\b", "one word: even though, because, if, when, must, can, may, before, to, about"),
    # Pinker, The Sense of Style, ch. 2 (metadiscourse: the text as the subject). Flag roadmap: skipped in the opening
    # paragraph of a long section, where Armstrong (Thinking Like a Writer, ch. 3) wants a map of the parts.
    ("announcer", "weak", r"\bthis (?:section|document|page|post|article|guide|chapter|essay|paper|report|tutorial) (?:will )?(?:introduces?|discuss(?:es)?|covers?|describes?|explains?|outlines?|explores?|presents?|reviews?|summari[sz]es?|demonstrates?|examines?|walks? (?:you )?through|looks? at)\b|\bin (?:this|the following|the next) (?:section|document|post|article|guide|essay|chapter|paper|report|tutorial),? (?:I|we) (?:will|'ll|are going to)\b|\bthe (?:following|next|previous|preceding) (?:section|chapter|paragraphs?) (?:will )?(?:shows?|describes?|explains?|covers?|discuss(?:es)?|presents?|outlines?|reviews?)\b", "fold the topic into the subject and say the point", "roadmap"),
    # A page that narrates itself to the reader: a pitch announced instead of made, the reader steered round the page.
    ("page-talk", "strong", r"\bwhat (?:makes|sets) us (?:apart|different|unique|special)\b|\bhere'?s what makes (?:us|our)\b|\bwhy choose us\b|\bscroll down (?:to|for)\b", "make the pitch: name the difference itself"),
    ("page-talk", "weak", r"\bbelow,? you(?:'ll| will| can) (?:find|see|read)\b|\bhere are (?:\d+|two|three|four|five|six|seven|ten) (?:reasons|ways|things)\b|\bwe'?ve put together\b", "cut the tour; start with the content"),
    ("announcer", "weak", r"\bin regard(?:s)? to\b|\bso far as [^.!?]{1,40} is concerned\b", "fold the topic into the subject and say the point"),
    ("announcer", "weak", r"\b(?:has|have) been (?:observed|noted|found|shown|reported) to\b|\bit (?:has been|is|was) (?:noted|observed|reported) that\b", "state the fact; name the source if it matters"),

    # Zinsser, On Writing Well, ch. 3 (clutter): a long word with a short twin. utilize is already in STOCK_WORDS.
    ("pomp", "weak", r"\b(?:assistance|numerous|facilitat(?:e|es|ed|ing)|remainder|sufficient(?:ly)?|referred to as|presently)\b|\battempt(?:s|ed)? to\b", "short word: help, many, ease, rest, enough, called, now, try"),
    ("announcer", "weak", r"\bI might add\b|\bit should be pointed out\b|\bit is interesting to note\b|\bthis will interest you\b", "add it, point it out, or make it interesting"),
    # Garner, Legal Writing in Plain English, sections 12, 14-16, 36-37: legalese, displaced phrases, buried verbs, doublets.
    ("legalese", "weak", r"\b(?:herein(?:after|above|below)?|heretofore|thereafter|therein|thereto|aforementioned|aforesaid|witnesseth|pursuant to|inasmuch as|subsequent to|forthwith)\b|\band/or\b|\bprovided,? (?:however,? )?that\b|\bsaid (?:agreement|contract|property|party|parties|premises|document|notice|lease|amount)\b", "plain word: here, later, under, because, after, now; and/or: pick one"),
    ("wordy", "weak", r"\b(?:an adequate|a sufficient) number of\b|\bat (?:the present time|this point in time)\b|\bduring the course of\b|\bfor the reason that\b|\bnotwithstanding the fact that\b|\bon a daily basis\b|\bthe majority of\b|\buntil such time as\b|\bin the near future\b", "one word: enough, now, during, because, although, daily, most, until, soon"),
    ("light-verb", "weak", r"\b(?:make|makes|made|conduct(?:s|ed)?|provide[sd]?|submit(?:s|ted)?|perform(?:s|ed)?|give[sn]?|gave|furnish(?:es|ed)?|effect(?:s|ed)?) (?:a|an|the) \w+(?:ation|ment|ance|ence|ysis) (?:of|to|for|on|about)\b", "use the buried verb: examine, describe, apply, consider"),
    ("doublet", "weak", r"\b(?:due and payable|null and void|indemnify and hold harmless|last will and testament|cease and desist|any and all|true and correct|terms and conditions|rules and regulations|give,? devise,? and bequeath)\b", "if one word covers the other, keep that one"),
    # Zinsser, ch. 9: leads he retires. Strong, but only in the first prose paragraph (flag lead).
    ("stock-lead", "strong", r"\bwhen (?:some )?future archaeologists?\b|\bif a (?:visitor|creature|man) from Mars\b|\bone day not long ago\b|\bwhat do [^.!?]{3,80} have in common\?|\b(?:Webster's|the dictionary) defines\b|^imagine\b", "open on the subject or a hard detail", "lead"),

    # Pinker, ch. 5: one connective per relation. A readability slip more than an AI tell, so weak.
    ("doubled-connective", "weak", r"\bthe reason\b[^.!?;]{0,60}?\b(?:is|was) because\b|\bso (?:therefore|thus|hence)\b|\bbut (?:however|nevertheless|nonetheless)\b|\balso additionally\b|\bbecause\b[^.!?;]{1,80}?,\s*therefore\b", "keep one connective: the reason is that, so, but"),
]

# Announced counts (Armstrong, ch. 2 and 3): "for three reasons" must match the First/Second... or the list after it.
COUNT_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6}
ANNOUNCED = re.compile(
    r"(?<!first )(?<!last )(?<!next )(?<!other )(?<!these )(?<!those )(?<!both )(?<!all )(?<!of )(?<!top )"
    r"\b(two|three|four|five|six|[2-6]) (?:main |key |big |simple |good |major |important |basic |common |separate )?"
    r"(?:reasons|ways|things|steps|points|issues|problems|questions|options|parts|changes|benefits|causes|lessons|"
    r"rules|stages|phases|goals|factors|approaches|strategies|tips|mistakes|ideas|concerns|risks|requirements)\b", re.I)
ORDINALS = {"first": 1, "firstly": 1, "second": 2, "secondly": 2, "third": 3, "thirdly": 3, "fourth": 4,
            "fourthly": 4, "fifth": 5, "sixth": 6, "seventh": 7, "finally": 0, "lastly": 0}
ORDINAL_MARK = re.compile(r"(?:^|[.!?:]\s+)(?:(?:[-*+]|\d+[.)])\s+)?(?:\*\*|__)?(First(?:ly)?|Second(?:ly)?|Third(?:ly)?|"
                          r"Fourth(?:ly)?|Fifth|Sixth|Seventh|Finally|Lastly)\b(?!\s+(?:of|and|or|time|place|half|step|"
                          r"version|line|run|pass|day|week|year)\b)", re.M)
ROADMAP_MIN_WORDS = 400

# Off by default (noisy on human prose; --extra turns them on). Measured in R-20261119-1.
NEGATIVE = re.compile(r"\b(?:not|no|never|none|nothing|nor|cannot|without|unless|except|fail(?:s|ed)?|den(?:y|ies|ied)|prevent(?:s|ed)?|refus(?:e|es|ed)|preclude[sd]?)\b|n't\b", re.I)
FINITE = re.compile(r"^(?:is|are|was|were|be|been|am|has|have|had|do|does|did|can|could|will|would|shall|should|may|might|must|'s|'re|'ve|'ll|'d|\w+ed|\w+[^s]s)$", re.I)
SUBORD_OPEN = re.compile(r"^(?:if|when|while|because|since|although|though|after|before|once|until|unless|as|whether|for|in|on|at|by|with|from|to|of|during|after|over|under)$", re.I)

SMALL_WORDS = {
    "a", "an", "the", "and", "or", "but", "nor", "for", "so", "yet", "of", "in", "on", "at", "to", "by",
    "up", "as", "is", "if", "vs", "via", "per", "with", "from", "into", "onto", "over", "than",
}
# Invisible characters: covert-mark carriers (zero-width, word joiner, soft hyphen, bidi controls, tag and
# variation-selector runs) are strong; odd spaces (no-break, narrow no-break, figure) are weak because some
# typography wants them. Scanned over every line, code included. --fix-hidden deletes the first set and turns
# the second into plain spaces. U+FE0F stays with EMOJI. Research: R-20260928-6.
HIDDEN = re.compile("[\u00AD\u180E\u200B-\u200D\u2060-\u2064\u202A-\u202E\u2066-\u2069\uFEFF\uFE00-\uFE0E"
                    "\U000E0000-\U000E007F\U000E0100-\U000E01EF]")
ODD_SPACE = re.compile("[\u00A0\u2007\u202F]")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF\u2600-\u2712\u2715-\u27BF\u2B50\u2B55\uFE0F]")
ARROWS = re.compile("[\u2190-\u21FF\u27F0-\u27FF]")
CURLY = re.compile("[\u201C\u201D\u2018\u2019]")
BOLD_LABEL = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(?:\*\*|__)[^*_]{1,60}?(?::(?:\*\*|__)|(?:\*\*|__)\s*[:\u2014\u2013-])")
HEADING = re.compile(r"^\s{0,3}(#{1,6})(?:[ \t]+(.*))?$")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
RULE_LINE = re.compile(r"^\s{0,3}([-*_])(?:\s*\1){2,}\s*$")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
OFF = re.compile(r"<!--\s*tells:\s*off\s*-->", re.I)
ON = re.compile(r"<!--\s*tells:\s*on\s*-->", re.I)
WORD = re.compile(r"[A-Za-z0-9][\w'\u2019-]*")
SENTENCE_END = re.compile(r"(?<=[.!?])[\"')\]\u201D\u2019]*\s+")
CONDITIONAL = re.compile(r"\b(?:if|when|unless|whether|once|until|because|since|although|though|while|whereas)\b", re.I)

COMPILED = [(r[0], r[1], re.compile(r[2], re.I | re.M), r[3], r[4] if len(r) > 4 else "") for r in RULES]

# "rather than" and the clipped ", not Y" turn a view down. Papers by newer models use the pair five to twenty times
# as often as papers from 2019, and an edit that removes one form moves the contrast into the other, so the two are
# counted together, once per document (R-20261222-1). One use alone is a hit only when it is of a kind that readers
# marked as a view nobody holds; "rather than the" almost never was.
RATHER = re.compile(r"\brather than\b", re.I)
CLIPPED_NOT = re.compile(r"(?<=[\w\"')\]]),\s{1,40}not(?: |[ \t]{0,40}\n[ \t]{0,40})(?!(?:only|just|merely|simply|to mention|sure|"
                         r"surprisingly|least|all|always|necessarily|unlike)\b)(?=\w)", re.I)
CONTRAST_RATE, CONTRAST_USES = 1.5, 3
RATE_WORDS = 300  # under this length a rate says nothing
READ_AS = re.compile(r"\b(?:treat|view|interpret|read|regard|see[ns]?|report|consider|present|fram|position)\w*\b[^.;]*\bas\b|"
                     r"\b(?:intend(?:ed|s)?|meant|serv(?:e|es|ed|ing)|designed)\b[^.;]*\b(?:as|to|for)\b[^.;]*$", re.I)
IS_WORD = re.compile(r"\b(?:is|are|was|were|be|been|remains?|proves?|seems?)\s+(?:\w+ly\s+|not\s+)?[\w-]+\s*$", re.I)
ED_WORD = re.compile(r"\b\w+ed(?:\s+\w+ly)?\s*$", re.I)
OPTION = re.compile(r"\b(?:could|can|would|should|might|may|instead)\b", re.I)  # "Rather than X, we could Y" weighs two options
THEN_WORD = re.compile(r"\s*(?:a |an |just |merely |purely )?[\w-]+\s*(?:[.,:;)]|$)", re.I)
THEN_ED = re.compile(r"\s*(?:\w+ly\s+)?\w+ed\b", re.I)
FLAW = re.compile(r"^(?:art[ei]facts?|noise|leniency|bias(?:es)?|overfit\w*|heuristics?|guess\w*|chance|luck|coincidence|"
                  r"circular|assumptions?|hidden|shortcuts?|spurious|memori[sz]\w+|arbitrar\w+|guarantees?|failures?|"
                  r"degradation)$", re.I)
# Saying what a text does not show, prove or claim answers a doubt that few readers had. Papers by GPT-5.6 and GPT-6 do
# it 35 to 110 times as often as papers from 2019. One such line is often a limit worth having, so only the rate counts,
# once per document (R-20261223-2). "Did not establish" and "does not constitute" are left out: they are how courts rule,
# and without them the rule flags the same model papers.
DISCLAIMER = re.compile(
    (r"\b(?:(?:(?:do|does|can)NOT|cannot) (?:by (?:itself|themselves) |alone |necessarily |on (?:its|their) own )?"
     r"(?:establish|prove|imply|demonstrate|guarantee|warrant|license)|"
     r"(?:(?:should|must|need|can)NOT|cannot) be (?:read|taken|interpreted|treated|confused|mistaken|viewed|seen|regarded|"
     r"construed|understood) (?:as|for|to|with)|"
     r"(?:we|I)(?: therefore)?(?: do| would)?NOT(?: therefore)? claim|makes? no claims?|"
     r"(?:is|are|was|were)NOT (?:(?:by |in )?(?:itself|themselves) )?(?:evidence|proof|a (?:claim|guarantee|substitute|replacement))|"
     r"stops? short of|without (?:claiming|implying|suggesting)|"
     r"should (?:therefore |thus )?be (?:read|interpreted|viewed|understood|regarded|treated) (?:with caution|cautiously)|"
     r"should (?:therefore|thus) be (?:read|interpreted|viewed|understood|regarded) as)\b").replace("NOT", r"(?:n['\u2019]t| not)").replace(" ", r"\s+"), re.I)
DISCLAIMER_RATE, DISCLAIMER_USES = 0.3, 2
STOCK = re.compile(r"\b(?:%s)\b" % "|".join(STOCK_WORDS), re.I)


def _blank(match):
    return " " * len(match.group(0))


def blank_code_spans(line, spans=None):
    """Blank inline code: a run of k backticks up to the next run of exactly k (CommonMark). spans gets (offset, code)."""
    out, i, n = list(line), 0, len(line)
    while i < n:
        if line[i] != "`":
            i += 1
            continue
        j = i
        while j < n and line[j] == "`":
            j += 1
        k, p, close = j - i, j, -1
        while True:
            q = line.find("`" * k, p)
            if q < 0:
                break
            r = q
            while r < n and line[r] == "`":
                r += 1
            if r - q == k:
                close = q
                break
            p = r
        if close < 0:
            i = j
            continue
        out[i:close + k] = " " * (close + k - i)
        if spans is not None:
            spans.append((j, line[j:close]))
        i = close + k
    return "".join(out)


def blank_comments(line, in_comment):
    """Blank HTML comments; return the line and whether a comment is still open at its end."""
    out, i = [], 0
    while i < len(line):
        if in_comment:
            end = line.find("-->", i)
            if end < 0:
                out.append(" " * (len(line) - i))
                return "".join(out), True
            out.append(" " * (end + 3 - i))
            i, in_comment = end + 3, False
        else:
            start = line.find("<!--", i)
            if start < 0:
                out.append(line[i:])
                break
            out.append(line[i:start])
            i, in_comment = start, True
    return "".join(out), in_comment


def prepare(text, notes=None):
    """Yield (lineno, prose, raw, kind) for every line the checker should read.

    prose has code, comments, URLs and link targets blanked; raw keeps URLs.
    kind is one of text, heading, item, table, rule, blank. Problems with the
    input itself (an unclosed fence) are appended to notes as (lineno, message).
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() in ("---", "..."):
                i = j + 1
                break
    fence, fence_line = None, 0
    in_comment = False
    off = False
    prev_kind = "blank"
    for n in range(i, len(lines)):
        line = lines[n]
        lineno = n + 1
        if fence:
            m = FENCE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not line.strip()[len(m.group(1)):].strip():
                fence = None
            continue
        if OFF.fullmatch(line.strip()):
            off = True
            continue
        if ON.fullmatch(line.strip()):
            off = False
            continue
        if off:
            continue
        m = FENCE.match(line)
        if m and not in_comment:
            fence, fence_line = m.group(1), lineno
            continue
        line, in_comment = blank_comments(line, in_comment)
        line = blank_code_spans(line)
        raw = line
        prose = re.sub(r"<https?://[^>\s]*>|https?://\S+|www\.\S+", _blank, line)
        prose = re.sub(r"\]\([^)\n]{0,500}\)", lambda mm: "]" + " " * (len(mm.group(0)) - 1), prose)
        prose = re.sub(r"^\s*\[[^\]]{1,200}\]:\s*\S+.*$", _blank, prose)
        if not prose.strip():
            kind = "blank"
        elif HEADING.match(prose):
            kind = "heading"
        elif RULE_LINE.match(prose):
            # a rule right under a text line is a setext heading underline, not a divider
            kind = "blank" if prev_kind == "text" else "rule"
        elif prose.lstrip().startswith("|"):
            kind = "table"
        elif LIST_ITEM.match(prose):
            kind = "item"
        else:
            kind = "text"
        prev_kind = kind
        yield lineno, prose, raw, kind
    if fence and notes is not None:
        notes.append((fence_line, "code fence never closed; the rest of the file was not checked"))


def paragraphs(prepared):
    """Group prepared lines into paragraphs: headings, list items and table rows start new ones."""
    current = []
    for lineno, prose, raw, kind in prepared:
        if kind in ("blank", "rule"):
            if current:
                yield current
            current = []
            continue
        if kind in ("heading", "item", "table") and current:
            yield current
            current = []
        current.append((lineno, prose, raw, kind))
        if kind in ("heading", "table"):
            yield current
            current = []
    if current:
        yield current


def describe_chars(found):
    """'U+200B ZERO WIDTH SPACE x3, U+00AD SOFT HYPHEN' for the distinct characters in found."""
    counts = {}
    for ch in found:
        counts[ch] = counts.get(ch, 0) + 1
    parts = []
    for ch, k in counts.items():
        name = unicodedata.name(ch, "") or ("TAG" if 0xE0000 <= ord(ch) <= 0xE007F else "UNNAMED")
        parts.append("U+%04X %s%s" % (ord(ch), name, " x%d" % k if k > 1 else ""))
    return ", ".join(parts)


def fix_hidden(text):
    """Delete covert-mark characters and turn odd spaces into plain ones; return (text, changes)."""
    text, a = HIDDEN.subn("", text)
    text, b = ODD_SPACE.subn(" ", text)
    return text, a + b


def same_words(a, b):
    """Two texts that say the same thing word for word, ignoring case, markup and punctuation."""
    key = lambda s: " ".join(re.findall(r"\w+", s.lower()))
    return bool(key(a)) and key(a) == key(b)


DETERMINERS = {"the", "a", "an", "this", "that", "these", "those", "our", "my", "your", "its", "their"}


def topic_string(word, two_words, prose):
    """Williams (lesson 5): keep a paragraph's topic as its subject. Three openings on one noun phrase ("The
    parser ... The parser") or on a name also used mid-sentence ("Harbor") are a topic string, not a tell."""
    if word in DETERMINERS:
        first = two_words[0].split()
        return len(set(two_words)) == 1 and len(first) == 2 and first[1] not in SMALL_WORDS
    return word[:1].isalpha() and bool(re.search(r"[a-z,;] %s\b" % re.escape(word.capitalize()), prose))


def heading_level(para):
    m = HEADING.match(para[0][1]) if para[0][3] == "heading" else None
    return len(m.group(1)) if m else None


def roadmap_lines(paras):
    """Lines of each section's opening paragraph when the section runs ROADMAP_MIN_WORDS or more: a map of the
    parts is a roadsign there (Armstrong), not empty metadiscourse (Pinker). Text before any heading opens the
    whole document."""
    lines = set()
    for i in range(-1, len(paras)):
        level = 0 if i < 0 else heading_level(paras[i])
        if level is None or (i < 0 and paras and heading_level(paras[0]) is not None):
            continue
        j = i + 1
        if j >= len(paras) or paras[j][0][3] != "text":
            continue
        words, k = 0, j
        while k < len(paras):
            lv = heading_level(paras[k])
            if lv is not None and level and lv <= level:
                break
            if lv is None:
                words += sum(len(WORD.findall(p[1])) for p in paras[k])
            k += 1
        if words >= ROADMAP_MIN_WORDS:
            lines.update(p[0] for p in paras[j])
    return lines


def count_mismatches(paras):
    """Announced counts that the list or the First/Second... markers after them do not match. Yields
    (lineno, match, hint)."""
    for i, para in enumerate(paras):
        if para[0][3] == "heading" or para[0][3] == "table":
            continue
        text = "\n".join(p[1] for p in para)
        for m in ANNOUNCED.finditer(text):
            want = COUNT_WORDS[m.group(1).lower()]
            lineno = para[min(text.count("\n", 0, m.start()), len(para) - 1)][0]
            tail = text[m.end():]
            # List mode: the announcing sentence ends the paragraph with a colon and a list follows.
            if re.fullmatch(r"[^.!?]*:\s*", tail) and i + 1 < len(paras) and paras[i + 1][0][3] == "item":
                indent = len(paras[i + 1][0][1]) - len(paras[i + 1][0][1].lstrip())
                got = 0
                for nxt in paras[i + 1:]:
                    kind = nxt[0][3]
                    ind = len(nxt[0][1]) - len(nxt[0][1].lstrip())
                    if kind == "item" and ind == indent:
                        got += 1
                    elif kind == "item" and ind > indent or kind == "text" and ind > indent:
                        continue
                    else:
                        break
                if got != want:
                    yield lineno, "%s announced, %d listed" % (m.group(0), got), "make the count match the list"
                continue
            # Ordinal mode: First, Second... in the rest of this paragraph and the next few, up to a heading.
            window = [tail]
            for nxt in paras[i + 1:i + 9]:
                if nxt[0][3] in ("heading", "table"):
                    break
                window.append("\n".join(p[1] for p in nxt))
            seen, top, finally_after = [], 0, False
            for chunk in window:
                if seen and ANNOUNCED.search(chunk):
                    break
                for om in ORDINAL_MARK.finditer(chunk):
                    value = ORDINALS[om.group(1).lower()]
                    if value == 0:
                        finally_after = finally_after or bool(seen)
                        continue
                    if seen and value <= seen[-1]:
                        break
                    seen.append(value)
                    top = value
            if len(seen) < 2:
                continue
            got = top if top >= want else top + (1 if finally_after else 0)
            if got != want:
                yield lineno, "%s announced, %d marked" % (m.group(0), got), "make the count match the First, Second... that follow"


def disowned(left, right):
    """Which kind of "rather than" this is, given the sentence before it and after it; "" when it is none of them."""
    if not left.strip(" \n\"'(*[_") and not OPTION.search(right):
        return "opens the sentence with it"
    near = left[-90:]
    if READ_AS.search(near):
        return "says how not to read it"
    if IS_WORD.search(near) and THEN_WORD.match(right[:60]):
        return "one word against another"
    if ED_WORD.search(near) and THEN_ED.match(right[:60]):
        return "one word against another"
    if any(FLAW.match(w) for w in WORD.findall(right[:120])[:6]):
        return "denies a flaw nobody named"
    return ""


def check_text(text, max_words=30, allow_dashes=False, page_title=None, extra=False):
    """page_title: the title the host prints above the page (a GitHub wiki prints the file name), which the
    first heading must not repeat. extra: also run the off-by-default checks (negative-stack, slow-start)."""
    hits = []
    words = 0
    contrasts, disclaimers = [], []
    notes = []
    prepared = list(prepare(text, notes))

    def add(lineno, severity, category, match, hint):
        hits.append({"line": lineno, "severity": severity, "category": category,
                     "match": " ".join(match.split())[:70], "hint": hint})

    for n, line in enumerate(text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), 1):
        for regex, severity, category, hint in (
                (HIDDEN, "strong", "hidden-char", "invisible character: delete it (--fix-hidden)"),
                (ODD_SPACE, "weak", "odd-space", "plain space unless the typography needs it (--fix-hidden)")):
            found = regex.findall(line)
            if found:
                add(n, severity, category, describe_chars(found), hint)

    for lineno, message in notes:
        add(lineno, "weak", "input", "```", message)

    rules = [ln for ln in prepared if ln[3] == "rule"]
    if len(rules) >= 2:
        for lineno, _, _, _ in rules:
            add(lineno, "weak", "divider", "---", "one rule between every section is decoration")

    # The same thing said twice in a row: a heading straight under a heading with the same words (the title a
    # host prints and the page's own `# Title`, or `## Install` then `### Install`), or a paragraph repeated.
    previous = None
    first_heading = True
    for para in paragraphs(prepared):
        lineno, prose, _, kind = para[0]
        text_now = " ".join(p[1] for p in para)
        if kind == "heading":
            title_now = (HEADING.match(prose).group(2) or "").rstrip(" \t#")
            if first_heading and page_title and same_words(title_now, page_title) and not previous:
                add(lineno, "strong", "repeated-heading", title_now,
                    "the host already prints the page title; start with the first paragraph")
            elif previous and previous[0] == "heading" and same_words(title_now, previous[1]):
                add(lineno, "strong", "repeated-heading", title_now, "the same heading twice in a row; cut one")
            first_heading = False
            previous = ("heading", title_now)
        else:
            if previous and previous[0] == kind and kind in ("text", "item") and same_words(text_now, previous[1]):
                add(lineno, "strong", "repeated-text", text_now, "said twice in a row; cut one")
            previous = (kind, text_now)

    paras = list(paragraphs(prepared))
    roadmap = roadmap_lines(paras)
    for lineno, match, hint in count_mismatches(paras):
        add(lineno, "weak", "count-mismatch", match, hint)

    lead_para = next((i for i, p in enumerate(paras) if p[0][3] == "text"), -1)
    for index, para in enumerate(paras):
        starts, pos = [], 0
        prose_parts, raw_parts = [], []
        for lineno, prose, raw, kind in para:
            starts.append(pos)
            prose_parts.append(prose)
            raw_parts.append(raw)
            pos += len(prose) + 1
        prose_text = "\n".join(prose_parts)
        raw_text = "\n".join(raw_parts)
        first_kind = para[0][3]

        def line_at(offset):
            return para[bisect.bisect_right(starts, offset) - 1][0]

        for category, severity, regex, hint, flags in COMPILED:
            if category == "dash" and allow_dashes:
                continue
            source = raw_text if "raw" in flags else prose_text
            for m in regex.finditer(source):
                if "nocond" in flags:
                    boundary = max(source.rfind(c, 0, m.start()) for c in ".!?\n")
                    if CONDITIONAL.search(source, boundary + 1, m.start()):
                        continue
                if "roadmap" in flags and line_at(m.start()) in roadmap:
                    continue
                if "lead" in flags and index != lead_para:
                    continue
                add(line_at(m.start()), severity, category, m.group(0), hint)

        found = list(STOCK.finditer(prose_text))
        distinct = {m.group(0).lower() for m in found}
        for m in found:
            add(line_at(m.start()), "strong" if len(distinct) >= 2 else "weak", "vocabulary", m.group(0),
                "plain word or cut; never swap for another listed word")

        for lineno, prose, raw, kind in para:
            if EMOJI.search(prose):
                add(lineno, "strong", "emoji", EMOJI.search(prose).group(0), "remove")
            if kind in ("heading", "item") and ARROWS.search(prose):
                add(lineno, "weak", "decoration", ARROWS.search(prose).group(0), "arrows as decoration")
            if CURLY.search(prose):
                add(lineno, "weak", "curly-quote", CURLY.search(prose).group(0), "use straight quotes if the target does")
            if kind == "item" and BOLD_LABEL.match(prose):
                add(lineno, "strong", "bold-label", BOLD_LABEL.match(prose).group(0).strip(), "plain list or prose")
            if kind == "heading":
                title = (HEADING.match(prose).group(2) or "").rstrip(" \t#")
                significant = [w for w in re.findall(r"[A-Za-z][A-Za-z'\u2019]*", title) if w.lower() not in SMALL_WORDS]
                if len(significant) >= 3 and all(w[0].isupper() for w in significant) and not all(w.isupper() for w in significant):
                    add(lineno, "weak", "title-case", title, "sentence case")

        if first_kind in ("heading", "table"):
            continue
        body = LIST_ITEM.sub(_blank, prose_text, count=1)
        for m in CLIPPED_NOT.finditer(body):
            contrasts.append((line_at(m.start()), "', not'"))
        spans, start = [], 0
        for m in SENTENCE_END.finditer(body):
            spans.append((start, m.start()))
            start = m.end()
        spans.append((start, len(body)))
        openings, lengths = [], []
        for s, e in spans:
            sentence = body[s:e]
            count = len(WORD.findall(sentence))
            if not count:
                continue
            words += count
            lineno = line_at(s + len(sentence) - len(sentence.lstrip()))
            for m in RATHER.finditer(sentence):
                at = line_at(s + m.start())
                contrasts.append((at, "'rather than'"))
                kind = "" if re.match(r"\s+the\b", sentence[m.end():m.end() + 9], re.I) else \
                    disowned(sentence[:m.start()], sentence[m.end():])
                if kind:
                    add(at, "weak", "contrast", sentence[m.start():m.end() + 50], kind + "; who holds that view? if nobody, cut it")
            disclaimers.extend(line_at(s + m.start()) for m in DISCLAIMER.finditer(sentence))
            if count > max_words:
                add(lineno, "weak", "long-sentence", "%d words: %s" % (count, sentence.strip()[:40]), "split it; one idea per sentence")
            first = WORD.findall(sentence)[:1]
            openings.append((first[0].lower() if first else "", lineno, " ".join(WORD.findall(sentence)[:2]).lower()))
            if len(openings) >= 3 and openings[-1][0] and openings[-1][0] == openings[-2][0] == openings[-3][0] \
                    and not topic_string(openings[-1][0], [o[2] for o in openings[-3:]], prose_text):
                add(lineno, "weak", "repeated-opening", openings[-1][0], "merge them, or reword the subject but keep the topic")
            if extra:
                negs = NEGATIVE.findall(sentence)
                if len(negs) >= 3:
                    add(lineno, "weak", "negative-stack", "%d negatives: %s" % (len(negs), sentence.strip()[:40]),
                        "say it in the affirmative; keep a negative only when it is the point")
                tokens = WORD.findall(sentence)
                if tokens and not SUBORD_OPEN.match(tokens[0]):
                    lead = next((i for i, t in enumerate(tokens) if i and FINITE.match(t)
                                 and tokens[i - 1].lower() not in DETERMINERS), None)
                    if lead is not None and lead > 10:
                        add(lineno, "weak", "slow-start", "%d words before the verb: %s" % (lead, sentence.strip()[:40]),
                            "shorten the subject; get to the verb sooner")
            lengths.append((count, lineno))
        # Uniform rhythm: five or more sentences of nearly the same length (spread under a quarter of the mean).
        # A pass that clears words and dashes tends to leave this behind (R-20261017-6).
        if len(lengths) >= 5:
            sizes = [c for c, _ in lengths]
            mean = sum(sizes) / len(sizes)
            spread = (sum((c - mean) ** 2 for c in sizes) / len(sizes)) ** 0.5
            if min(sizes) >= 6 and spread < 0.25 * mean:
                add(lengths[0][1], "weak", "uniform-rhythm", "%d sentences of %d to %d words" % (len(sizes), min(sizes), max(sizes)), "vary the length: a short one, a longer one")

    def rate(found, uses, per_thousand, category, match, hint):
        """One weak hit per document for a habit that only its frequency gives away."""
        if len(found) >= uses and words >= RATE_WORDS and 1000 * len(found) > per_thousand * words:
            lines = sorted(set(found))
            add(lines[0], "weak", category, "%s in %d words" % (match, words), "lines %s%s: %s" % (
                ", ".join(map(str, lines[:12])), " and %d more" % (len(lines) - 12) if len(lines) > 12 else "", hint))

    forms = [f for _, f in contrasts]
    rate([n for n, _ in contrasts], CONTRAST_USES, CONTRAST_RATE, "contrast-rate",
         ", ".join("%d %s" % (forms.count(f), f) for f in ("'rather than'", "', not'") if f in forms),
         "keep those where a reader holds the rejected view, state the point in the others; the other form is no cure")
    rate(disclaimers, DISCLAIMER_USES, DISCLAIMER_RATE, "disclaimer-rate",
         "%d times what this does not show or claim" % len(disclaimers),
         "keep a limit a reader would get wrong, once, where the claim stands; cut the others and put no new claim in their place")

    seen, unique = set(), []
    for h in sorted(hits, key=lambda h: (h["line"], h["severity"] != "strong", h["category"])):
        key = (h["line"], h["category"], h["match"].lower())
        if key not in seen:
            seen.add(key)
            unique.append(h)
    return unique, words


# What a rewrite did to the facts (--against). Numbers, names, link targets and code are compared as sets, so a hit is
# exact: the thing stands in one of the two texts only. So a number swapped for one that the other text uses elsewhere goes
# unseen (changed by one, 27% of single digits were named and 84% of numbers with three or four), and signs, units and
# numbers in words are not compared. A "may", "only" or "not" that went, and a new relation between
# the same facts, cannot be seen this way: the words around them change too, and a check for it was wrong in most of its
# alarms on texts it was not tuned on. That stays a question for the reader (Step 4). Rewrites by 23 model versions kept
# 75 to 90% of the numbers and 70 to 87% of the names (R-20261223-1).
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
MONTH = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December|"
                   r"(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b\.?)(?=,? ?\d)|(?<=\d )(?:January|February|March|April|May|"
                   r"June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b")
NUMBER_WORDS = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split())}
NUMBER_WORDS.update({"twenty": "20", "thirty": "30", "forty": "40", "fifty": "50", "sixty": "60", "ninety": "90",
                     "hundred": "100", "thousand": "1000", "once": "1", "twice": "2", "double": "2", "both": "2",
                     "half": "50", "quarter": "25", "first": "1", "second": "2", "third": "3", "fourth": "4",
                     "fifth": "5", "single": "1"})
SCALES = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "billion": 1e9}
NUMBER = re.compile(r"(?<![\d.,])\d+(?:,\d{3})*(?:\.\d+)*(?!\d)(?:([kKM])\b| (thousand|million|billion)\b)?")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9&+#]*(?:['\u2019_-][A-Za-z0-9]+)*")
KEYWORDS = {"must", "not", "may", "shall", "should", "required", "recommended", "optional"}  # RFC 2119, no names
CONTRACTION = re.compile(r"['\u2019](?:ve|m|d|ll|re|t)$|^(?:it|that|there|here|what|let|who|where|how|he|she)['\u2019]s$", re.I)  # nor are "I've" and "There's"
ROUGH_BEFORE = re.compile(r"(?:~|\u2248|\b(?:about|around|some|roughly|approximately|circa|nearly|almost|at (?:least|most)|up to|over|under|"
                          r"above|below|(?:more|less|fewer) than|estimated))\s*(?:[$\u20AC\u00A3]\s?)?$", re.I)
ROUGH_AFTER = re.compile(r"\+|\s?%?(?:\s[\w-]+){0,2}\s(?:or (?:so|more|less|fewer)|at (?:least|most))\b", re.I)
LINK = re.compile(r"https?://[^\s<>\"'`]+|(?<=\]\()[^)\s]+")
SHOWN = 25  # hits per kind on the screen; --json has them all


def number_forms(match):
    """The ways a number may be written: 1,500 and 1500; 05 and 5; 10k, 10 thousand and 10000."""
    plain = re.match(r"[\d.,]+", match.group(0)).group(0).replace(",", "")
    plain = plain.lstrip("0") or "0" if "." not in plain else plain
    forms, scale = {plain}, match.group(1) or match.group(2)
    if scale and plain.count(".") < 2:
        forms.add("%d" % round(float(plain) * SCALES[scale.lower()]))
    return forms


def bare(word):
    """A word for comparison: no possessive, no plural s, lower case."""
    word = re.sub(r"['\u2019]s?$", "", word.lower())
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def spelled_out(text):
    """{abbreviation: full name} for every "Full Name (FN)" and "FN (full name)" in the text."""
    found = {}
    for m in re.finditer(r"\(([A-Z][A-Za-z0-9]{1,9})\)|\b([A-Z][a-z0-9]{0,8}[A-Z][A-Za-z0-9]{0,8}) \(([^()\n]{3,80})\)", text):
        short = m.group(1) or m.group(2)
        letters = re.sub(r"[^A-Z0-9]", "", short.rstrip("s")).lower()
        words = re.findall(r"[A-Za-z0-9]+", m.group(3) or text[max(0, m.start() - 90):m.start()])
        if len(letters) < 2 or not words:
            continue
        sizes = [len(words)] if m.group(3) else range(1, min(len(words), 9) + 1)
        for size in sizes:
            part = words[-size:]
            if letters in ("".join(w[0] for w in part).lower(),
                           "".join(w[0] for w in part if w.lower() not in SMALL_WORDS).lower()):
                found[short.rstrip("s")] = " ".join(part)
                break
    return found


def fact_items(text):
    """Numbers (line, match, words around it, is it "about" or "at least") and names (line, words) of the prose."""
    numbers, names = [], []
    for para in paragraphs(list(prepare(text))):
        kind, starts, pos, parts = para[0][3], [], 0, []
        for lineno, prose, _, _ in para:
            starts.append(pos)
            parts.append(prose)
            pos += len(prose) + 1
        body = LIST_ITEM.sub(_blank, "\n".join(parts), count=1)

        def line_at(offset):
            return para[bisect.bisect_right(starts, offset) - 1][0]

        for m in NUMBER.finditer(body):
            around = " ".join(body[max(0, m.start() - 25):m.end() + 25].split())
            rough = ROUGH_BEFORE.search(body[max(0, m.start() - 20):m.start()]) or ROUGH_AFTER.match(body[m.end():m.end() + 40])
            numbers.append((line_at(m.start()), m, around, bool(rough)))
        run, last_end = [], -1
        for m in TOKEN.finditer(body):
            word = m.group(0)
            capitals = sum(c.isupper() for c in word)
            before = body[max(0, m.start() - 6):m.start()].rstrip()
            opens = not body[:m.start()].strip() or before[-1:] in tuple(".!?:\"'\u201C\u2018(*_|-")
            is_name = word[0].isupper() and len(word) > 1 and word.lower() not in SMALL_WORDS and word.lower() not in KEYWORDS and \
                not CONTRACTION.search(word) and (
                capitals > 1 or (kind not in ("heading", "table") and not opens))
            if is_name:
                if run and body[last_end:m.start()].isspace():
                    run[-1][1].append(word)
                else:
                    run.append((line_at(m.start()), [word]))
                last_end = m.end()
        names += run
    return numbers, names


def verbatim(text):
    """(line, link target or piece of code) for all that a rewrite must leave exactly as it is."""
    found, para, fence = [], [], None

    def close():  # inline code may run over a line end, so a paragraph is read as one string
        body, spans = "\n".join(line for _, line in para), []
        rest = blank_code_spans(body, spans)
        spans += [(m.start(), m.group(0).rstrip(".,;:!?*_)]")) for m in LINK.finditer(rest)]
        starts = [0]
        for _, line in para:
            starts.append(starts[-1] + len(line) + 1)
        found.extend((para[bisect.bisect_right(starts, at) - 1][0], item) for at, item in sorted(spans))
        para.clear()

    for lineno, line in enumerate(text.splitlines(), 1):
        m = FENCE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not line.strip()[len(m.group(1)):].strip():
                fence = None
            else:
                found.append((lineno, line))
        elif m or not line.strip():
            close()
            fence = m.group(1) if m else None
        else:
            para.append((lineno, line))
    close()
    return [(lineno, " ".join(item.split())) for lineno, item in found if item.strip()]


def compare_facts(new, old):
    """Hits for what NEW lost or added against OLD; "in" says which of the two texts the line is in."""
    hits = []

    def add(where, lineno, category, match, hint):
        hits.append({"line": lineno, "severity": "weak", "category": category, "match": match[:90], "hint": hint, "in": where})

    sides = {"new": (new, fact_items(new)), "old": (old, fact_items(old))}
    numbers_in, words_in, rough_in, flat, joined = {}, {}, {}, {}, {}
    for side, (text, (numbers, _)) in sides.items():
        flat[side] = " ".join(text.split())
        joined[side] = re.sub(r"[\W_]+", "", text.lower())
        words_in[side] = {bare(w) for t in TOKEN.findall(text) for w in [t] + re.split(r"[-'\u2019]", t) if w}
        numbers_in[side] = {f for m in NUMBER.finditer(text) for f in number_forms(m)}
        lower = set(re.findall(r"[a-z]+", text.lower()))
        numbers_in[side] |= {NUMBER_WORDS[w] for w in lower if w in NUMBER_WORDS}
        months = {m.group(0)[:3].lower() for m in MONTH.finditer(text)}
        numbers_in[side] |= {str(i) for i, name in enumerate(MONTHS, 1) if name in months}
        rough_in[side] = {}
        for _, m, _, rough in numbers:
            for f in number_forms(m):
                rough_in[side].setdefault(f, []).append(rough)
    for side, other, category, hint in (
            ("new", "old", "fact-added", "not in the original: give its source or take it out"),
            ("old", "new", "fact-lost", "in the original only: put it back, or say why it went")):
        text, (numbers, names) = sides[side]
        done, last = set(), -1
        for lineno, m, around, rough in numbers:
            forms = number_forms(m)
            if forms & done:
                continue
            if not forms & numbers_in[other]:
                done |= forms
                add(side, lineno, category, "%s in: %s" % (m.group(0), around), hint)
            elif side == "old" and rough and any(f in rough_in["new"] and not any(rough_in["new"][f]) and all(rough_in["old"][f]) for f in forms):
                done |= forms
                add(side, lineno, category, "%s in: %s" % (m.group(0), around), "a rough number in the original, exact now")
        for lineno, run in names:
            name = " ".join(run)
            gone = [w for w in run if bare(w) not in words_in[other]
                    and not (MONTH.match(w + " 1") and str(MONTHS.index(w[:3].lower()) + 1) in numbers_in[other])]
            tight = re.sub(r"[\W_]+", "", name.lower())      # "Mac OS" and "macOS"
            if gone and name.lower() not in done and not (len(tight) > 4 and tight in joined[other]):
                done.add(name.lower())
                add(side, lineno, category, name, hint)
        for lineno, item in verbatim(text):
            if item in flat[other] or item in done:
                continue
            done.add(item)
            if lineno != last + 1:      # the next line of the same block is no news
                add(side, lineno, category, item, "code and links stay exactly as they are: " + hint.split(":")[0])
            last = lineno
    words = " ".join(re.findall(r"[a-z0-9]+", new.lower()))
    for short, full in spelled_out(old).items():
        use = re.search(r"\b%s" % re.escape(short), new)
        if use and full.lower() not in words:
            add("new", 1 + new.count("\n", 0, use.start()), "short-form", short, "its full name (%s) is gone; spell it out at first use" % full)
    order = {"fact-added": 0, "short-form": 1, "fact-lost": 2}
    return sorted(hits, key=lambda h: (order[h["category"]], h["line"]))


def gather(paths):
    files = []
    for p in paths:
        if p == "-":
            files.append("-")
            continue
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(str(f) for f in path.rglob("*") if f.suffix.lower() in (".md", ".txt") and f.is_file()))
        elif path.is_file():
            files.append(str(path))
        else:
            raise FileNotFoundError(p)
    return files


def read(name):
    if name == "-":
        data = sys.stdin.buffer.read()
    else:
        data = Path(name).read_bytes()
    return data.decode("utf-8-sig", errors="replace")


def print_rules():
    print("Rules (category, severity, hint):")
    for category, severity, _, hint, _ in COMPILED:
        print("  %-16s %-6s %s" % (category, severity, hint))
    print("  %-16s %-6s %s" % ("vocabulary", "both", "strong when two or more distinct words share a paragraph"))
    print("  also: emoji, bold-label, title-case, divider, curly-quote, decoration, long-sentence, repeated-opening,")
    print("  count-mismatch (weak: \"for three reasons\" against the list or the First, Second... after it)")
    print("  contrast (weak): \"rather than\" that opens a sentence, says how not to read something, sets one word against")
    print("  another or denies a flaw nobody named; contrast-rate (weak, once per file): \"rather than\" and \", not Y\"")
    print("  together over %.1f per 1,000 words, from %d uses and %d words up" % (CONTRAST_RATE, CONTRAST_USES, RATE_WORDS))
    print("  disclaimer-rate (weak, once per file): \"does not establish\", \"should not be read as\", \"we do not claim\" and")
    print("  their kin over %.1f per 1,000 words, from %d uses and %d words up" % (DISCLAIMER_RATE, DISCLAIMER_USES, RATE_WORDS))
    print("  with --extra (weak, noisy): negative-stack, slow-start")
    print("  with --against ORIGINAL (weak): fact-added and fact-lost (numbers, names, link targets, code), short-form (an")
    print("  abbreviation whose full name went)")
    print("  also (strong): repeated-heading (a heading straight under one with the same words, or with --wiki the")
    print("  first heading repeating the page title the host prints from the file name) and repeated-text (the same")
    print("  paragraph or list item twice in a row)")
    print("  also, over every line including code: hidden-char (strong: zero-width, soft hyphen, bidi, tag and")
    print("  variation-selector characters) and odd-space (weak: no-break, narrow no-break, figure space);")
    print("  --fix-hidden deletes the first and turns the second into plain spaces")
    print("Stock words (regex): " + ", ".join(STOCK_WORDS))


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Flag the mechanical signs of AI-written prose.")
    ap.add_argument("paths", nargs="*", help="files or directories (.md, .txt), or - for stdin")
    ap.add_argument("--max-words", type=int, default=30, help="flag sentences longer than this (default 30)")
    ap.add_argument("--allow-dashes", action="store_true", help="the author's own sample uses dashes")
    ap.add_argument("--wiki", action="store_true",
                    help="GitHub wiki pages: the host prints the file name as the page title, so a first heading "
                         "that repeats it is flagged")
    ap.add_argument("--extra", action="store_true",
                    help="also run the noisy checks: negative-stack (three negatives in a sentence) and slow-start "
                         "(over ten words before the main verb)")
    ap.add_argument("--against", metavar="ORIGINAL",
                    help="the text before the rewrite (- for stdin): also list the numbers, names, link targets and code "
                         "that the one file given lost or added, and abbreviations whose full name went")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--list", action="store_true", help="print the rules and the stock-word list")
    ap.add_argument("--fix-hidden", action="store_true",
                    help="rewrite the files in place without invisible characters and odd spaces, then check them")
    args = ap.parse_args(argv)
    if args.list:
        print_rules()
        return 0
    if not args.paths:
        ap.print_usage(sys.stderr)
        return 2
    try:
        files = gather(args.paths)
    except FileNotFoundError as exc:
        print("tells: no such file: %s" % exc, file=sys.stderr)
        return 2
    if args.against is not None and (len(files) != 1 or args.against == files[0] or
                                     args.against != "-" and not Path(args.against).is_file()):
        print("tells: --against takes one file to check and another one that exists, the original", file=sys.stderr)
        return 2
    if args.fix_hidden:
        if "-" in files:
            print("tells: --fix-hidden rewrites files; it cannot take stdin", file=sys.stderr)
            return 2
        for name in files:
            data = Path(name).read_bytes()
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                print("tells: %s is not UTF-8; left unchanged" % name, file=sys.stderr)
                continue
            fixed, changes = fix_hidden(text)
            if changes:
                Path(name).write_bytes(fixed.encode("utf-8"))
                print("fixed %s: %d invisible character(s) or odd space(s)" % (name, changes))
    report, total_words = [], 0
    for name in files:
        title = None
        if args.wiki and name != "-" and not Path(name).name.startswith("_"):
            title = Path(name).stem.replace("-", " ")
        new = read(name)  # once: stdin has nothing left the second time
        hits, words = check_text(new, args.max_words, args.allow_dashes, title, args.extra)
        total_words += words
        for h in hits:
            h["file"] = "<stdin>" if name == "-" else name
            report.append(h)
    strong = sum(1 for h in report if h["severity"] == "strong")
    weak = len(report) - strong
    summary = {"strong": strong, "weak": weak, "words": total_words, "files": len(files)}
    if args.against is not None:
        old = read(args.against)
        facts = compare_facts(new, old)
        for h in facts:
            name = args.against if h.pop("in") == "old" else files[0]
            h["file"] = "<stdin>" if name == "-" else name
        report += facts
        counts = [(c, sum(1 for h in facts if h["category"] == c)) for c in ("fact-added", "fact-lost", "short-form")]
        size = len(WORD.findall(old))
        summary["against"] = dict(counts, words=len(WORD.findall(new)), words_before=size)
    if args.json:
        print(json.dumps({"hits": report, "summary": summary}, ensure_ascii=False, indent=1))
    else:
        shown = {}
        for h in report:
            shown[h["category"]] = shown.get(h["category"], 0) + 1
            if h["category"] not in ("fact-added", "fact-lost") or shown[h["category"]] <= SHOWN:
                print("%s:%d: %s %s: %r (%s)" % (h["file"], h["line"], h["severity"], h["category"], h["match"], h["hint"]))
        for c in ("fact-added", "fact-lost"):
            if shown.get(c, 0) > SHOWN:
                print("%s: %d more, all of them with --json" % (c, shown[c] - SHOWN))
        print("tells: %d strong, %d weak, %d words, %d file(s)" % (strong, weak, total_words, len(files)))
        if args.against is not None:
            print("against %s: %s; %d words, before %d" % (args.against, ", ".join("%d %s" % (n, c) for c, n in counts),
                                                           summary["against"]["words"], size))
    return 1 if strong else 0


if __name__ == "__main__":
    sys.exit(main())
