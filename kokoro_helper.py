"""
Open-Source Kokoro-82M (v0.19 American English) Neural Voice Engine Helper.
Converts Misaki shorthand symbols into native Kokoro v0.19 eSpeak IPA phonemes
(including tense vowel length marks ː so words like 'release' and 'shield' sound crisp),
derives regular English inflections, and normalizes numbers, currency, and code tokens.
"""
import os
import re

LEXICON_VERSION_MARKER = "# focuspy-kokoro-espeak-ipa-v9"

MISAKI_TO_ESPEAK_TOKEN = {
    "A": "e ɪ",
    "I": "a ɪ",
    "O": "o ʊ",
    "W": "a ʊ",
    "Y": "ɔ ɪ",
    "ʤ": "d ʒ",
    "ʧ": "t ʃ",
    "ᵊ": "ə",
}

CUSTOM_LEXICON_ENTRIES = {
    "a": "ə",
    "the": "ð ə",
    "you": "j ˌ u ː",
    "into": "ˈ ɪ n t ˌ u ː",
    "for": "f ˈ ɔ ɹ",
    "inbox": "ˈ ɪ n b ˌ ɑ k s",
    "inboxes": "ˈ ɪ n b ˌ ɑ k s ɪ z",
    "route": "ɹ ˈ a ʊ t",
    "routed": "ɹ ˈ a ʊ ɾ ɪ d",
    "ay": "ˈ e ɪ",
    "heh": "h ˈ ɛ",
    "woof": "w ˈ ʊ f",
    "vec": "v ˈ ɛ k",
    "avg": "ˈ æ v ɡ",
    "dict": "d ˈ ɪ k t",
    "ups": "ˈ ʌ p s",
    "marcus": "m ˈ ɑ ː ɹ k ə s",
    "mei": "m ˈ e ɪ",
    "lin": "l ˈ ɪ n",
    "numpy": "n ˈ ʌ m p a ɪ",
    "py": "p ˈ a ɪ",
    "arg": "ˈ ɑ ː ɹ ɡ",
    "scikit": "s ˈ a ɪ k ɪ t",
    "automator": "ˈ ɔ ː ɾ ə m ˌ e ɪ ɾ ə ɹ",
    "multi": "m ˈ ʌ l t i",
    "un": "ˈ ʌ n",
}

COMPOUND_SPLITS = [
    (r"\bNumPy\b", "numpy"),
    (r"\bHarborShield\b", "Harbor Shield"),
    (r"\bharborshield\b", "harbor shield"),
    (r"\bunderwriting\b", "under writing"),
    (r"\bUnderwriting\b", "Under writing"),
    (r"\bsynthwave\b", "synth wave"),
    (r"\bSynthwave\b", "Synth wave"),
    (r"\bBayview\b", "Bay view"),
    (r"\bbayview\b", "bay view"),
    (r"\bPier9\b", "Pier 9"),
    (r"\bwhistleblower\b", "whistle blower"),
    (r"\bwhistleblowers\b", "whistle blowers"),
    (r"\bonboarded\b", "on boarded"),
    (r"\bKNeighborsClassifier\b", "K Neighbors Classifier"),
    (r"\bKNeighbors\b", "K Neighbors"),
    (r"\bLinearRegression\b", "Linear Regression"),
    (r"\bDataFrame\b", "Data Frame"),
    (r"\bdataframe\b", "data frame"),
    (r"\breadcsv\b", "read C S V"),
    (r"\bVLOOKUPs\b", "V look ups"),
    (r"\bVLOOKUP\b", "V look up"),
]

ACRONYM_MAP = [
    (r"\bA\s+M\b", "ay M"),
    (r"\bAM\b", "ay M"),
    (r"\bP\s+M\b", "P M"),
    (r"\bPM\b", "P M"),
    (r"\bGenAI\b", "Gen ay I"),
    (r"\bA\s+I\b", "ay I"),
    (r"\bAI\b", "ay I"),
    (r"\bSIU\b", "S I U"),
    (r"\bsiu\b", "S I U"),
    (r"\bCSV\b", "C S V"),
    (r"\bcsv\b", "C S V"),
    (r"\bFNOL\b", "F N O L"),
    (r"\bACH\b", "ay C H"),
    (r"\bTINs\b", "T I N s"),
    (r"\bTIN\b", "T I N"),
    (r"\bSTP\b", "S T P"),
    (r"\bBI\b", "B I"),
    (r"\bvs\.", "versus"),
    (r"\bvs\b", "versus"),
    (r"\bPOL\b", "policy"),
    (r"\bCLM\b", "C L M"),
    (r"\bACCT\b", "A C C T"),
    (r"\bIDs\b", "I D s"),
    (r"\bID\b", "I D"),
    (r"\bML\b", "M L"),
    (r"\b2D\b", "two D"),
    (r"\bmph\b", "miles per hour"),
    (r"\bdf\b", "D F"),
    (r"\bnp\b", "N P"),
    (r"\bpd\b", "P D"),
    (r"\bclf\b", "C L F"),
    (r"\bavg\b", "avg"),
    (r"\bargmax\b", "arg max"),
    (r"\bargmin\b", "arg min"),
    (r"\bgroupby\b", "group by"),
    (r"\bprnit\b", "print"),
    (r"\bAmont\b", "Amount"),
]

VOICELESS_ENDINGS = ("p", "t", "k", "f", "θ")
VOICELESS_ED_ENDINGS = ("p", "k", "f", "θ", "s", "ʃ")
SIBILANT_ENDINGS = ("s", "z", "ʃ", "ʒ")

_ONES = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
    "seventeen", "eighteen", "nineteen",
)
_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")


def misaki_to_espeak_ipa(phones: str) -> str:
    """Convert Misaki US lexicon tokens into Kokoro v0.19 native IPA tokens without distorting r-colored vowels."""
    clean = phones.replace("ᵊ", "ə").strip()
    mapped = [MISAKI_TO_ESPEAK_TOKEN.get(tok, tok) for tok in clean.split() if tok != "ʔ"]
    s = " ".join(mapped)
    # Keep ɜ ɹ and ə ɹ intact (mapping ɜ ɹ -> ɝː caused Kokoro v0.19 to mispronounce 'first'/'turn')
    # Add length mark ː only on stressed tense i and u (e.g., 'two' -> t ˈ u ː, 'shield' -> ʃ ˈ i ː l d)
    s = re.sub(r"([ˈˌ]\s*(?:i|u))\b", r"\1 ː", s)
    s = re.sub(r"([ˈˌ]\s*(?:i|u))\s+(?=[bdɡvðzʒmnŋlptkfθsʃ])", r"\1 ː ", s)
    s = re.sub(r"ː\s+ː", "ː", s)
    return re.sub(r"\s+", " ", s).strip()


def _int_to_words(n: int) -> str:
    if n < 0:
        return "minus " + _int_to_words(-n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        t, r = divmod(n, 10)
        return _TENS[t] if r == 0 else f"{_TENS[t]} {_ONES[r]}"
    if n < 1000:
        h, r = divmod(n, 100)
        return f"{_ONES[h]} hundred" if r == 0 else f"{_ONES[h]} hundred {_int_to_words(r)}"
    if n < 1_000_000:
        th, r = divmod(n, 1000)
        return f"{_int_to_words(th)} thousand" if r == 0 else f"{_int_to_words(th)} thousand {_int_to_words(r)}"
    m, r = divmod(n, 1_000_000)
    return f"{_int_to_words(m)} million" if r == 0 else f"{_int_to_words(m)} million {_int_to_words(r)}"


def _decimal_to_words(match: re.Match) -> str:
    whole, frac = match.group(1), match.group(2)
    whole_words = _int_to_words(int(whole))
    frac_words = " ".join(_ONES[int(ch)] for ch in frac)
    return f"{whole_words} point {frac_words}"


_ORDINALS = {
    1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth",
    6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth",
    11: "eleventh", 12: "twelfth", 13: "thirteenth", 14: "fourteenth",
    15: "fifteenth", 16: "sixteenth", 17: "seventeenth", 18: "eighteenth",
    19: "nineteenth", 20: "twentieth",
}


def normalize_for_kokoro(text: str) -> str:
    s = text or ""
    s = s.replace("`", "").replace("*", "")

    # Natural '101' reading in course headers ('Insurance 101' -> 'Insurance one oh one')
    s = re.sub(r"\bInsurance\s+101\b", "Insurance one oh one", s, flags=re.IGNORECASE)

    # Ordinals like 14th / 14TH -> fourteenth
    s = re.sub(
        r"\b(\d+)(?:st|nd|rd|th|ST|ND|RD|TH)\b",
        lambda m: _ORDINALS.get(int(m.group(1)), _int_to_words(int(m.group(1))) + "th"),
        s,
    )

    # Currency, percentages & multipliers
    s = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"\1 percent", s)
    s = re.sub(r"\$(\d+(?:\.\d+)?)\s*[Mm]\b", r"\1 million dollars", s)
    s = re.sub(r"\$(\d[\d,]*)", lambda m: f"{m.group(1).replace(',', '')} dollars", s)
    s = re.sub(r"\b(\d+(?:,\d{3})+)\b", lambda m: m.group(1).replace(",", ""), s)
    s = re.sub(r"(\d+(?:\.\d+)?)\s*x\b", r"\1 times", s)
    s = re.sub(r"#(\d+)\b", r"number \1", s)
    s = re.sub(r"\b(\d{1,2}):00\b", r"\1", s)
    s = re.sub(r"\b(\d{1,2}):(\d{2})\b", r"\1 \2", s)

    for pattern, repl in COMPOUND_SPLITS:
        s = re.sub(pattern, repl, s)

    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)

    s = s.replace("_", " ")
    s = s.replace("==", " double equals ")
    s = s.replace("!=", " not equal to ")
    s = s.replace(">=", " at least ")
    s = s.replace("<=", " at most ")
    s = s.replace(">", " greater than ")
    s = s.replace("<", " less than ")
    s = s.replace("=", " equals ")
    s = s.replace("+", " plus ")
    s = s.replace("&", " and ")
    s = re.sub(r"(?:(?<=[A-Za-z0-9])|(?<=[\s(])|^)\.(?=[A-Za-z_])", " dot ", s)
    s = re.sub(r"\s+/\s+", " divided by ", s)
    s = s.replace("/", " ")
    s = s.replace("-", " ")

    for ch in ('(', ')', '[', ']', '{', '}', '"'):
        s = s.replace(ch, " ")
    s = re.sub(r"(?<![A-Za-z])'|'(?![A-Za-z])", " ", s)

    def _fix_possessive(m: re.Match) -> str:
        stem = m.group(1)
        if stem.lower() in ("let", "it", "that", "what", "there", "here", "who", "he", "she"):
            return m.group(0)
        return stem + "s"

    s = re.sub(r"\b([A-Za-z]+)'s\b", _fix_possessive, s)

    for pattern, repl in ACRONYM_MAP:
        s = re.sub(pattern, repl, s)

    s = re.sub(r"\b(\d+)\.(\d+)\b", _decimal_to_words, s)
    s = re.sub(r"\b\d+\b", lambda m: _int_to_words(int(m.group(0))), s)

    s = re.sub(r"\s+", " ", s).strip()
    # Replace terminal ! or ? on short clauses with a clean period so Kokoro v0.19 never clips the final syllable
    if s.endswith(("!", "?")):
        s = s[:-1] + "."
    return s


def build_enriched_lexicon(model_dir: str) -> str:
    raw_lex = os.path.join(model_dir, "lexicon-us-en.txt")
    enriched_lex = os.path.join(model_dir, "lexicon-enriched.txt")
    if not os.path.isfile(raw_lex):
        return ""
    if os.path.isfile(enriched_lex) and os.path.getsize(enriched_lex) > os.path.getsize(raw_lex):
        with open(enriched_lex, "r", encoding="utf-8") as chk:
            first_line = chk.readline().strip()
        if first_line == LEXICON_VERSION_MARKER:
            return enriched_lex

    entries = {}
    with open(raw_lex, "r", encoding="utf-8") as f:
        for line in f:
            raw_line = line.strip()
            if not raw_line:
                continue
            parts = raw_line.split(maxsplit=1)
            if len(parts) == 2:
                word = parts[0].lower()
                entries[word] = misaki_to_espeak_ipa(parts[1])

    for word, phones in CUSTOM_LEXICON_ENTRIES.items():
        entries[word] = phones

    def _plural_phones(phones: str) -> str:
        last_tok = phones.split()[-1] if phones.split() else ""
        if last_tok in SIBILANT_ENDINGS or phones.endswith(("t ʃ", "d ʒ")):
            return phones + " ɪ z"
        if last_tok in VOICELESS_ENDINGS:
            return phones + " s"
        return phones + " z"

    def _past_phones(phones: str) -> str:
        last_tok = phones.split()[-1] if phones.split() else ""
        if last_tok in ("t", "d", "ɾ"):
            return phones + " ɪ d"
        if last_tok in VOICELESS_ED_ENDINGS or phones.endswith("t ʃ"):
            return phones + " t"
        return phones + " d"

    base_snapshot = list(entries.items())
    for word, phones in base_snapshot:
        if len(word) < 3 or not word.isalpha():
            continue

        s_form = word + "s"
        if s_form not in entries:
            p_str = (phones + " ɪ z") if (word.endswith(("ce", "se", "ge", "ze")) and not phones.endswith(("s", "z"))) else _plural_phones(phones)
            entries[s_form] = p_str

        if word.endswith(("x", "sh", "ch", "s", "z")):
            es_form = word + "es"
            if es_form not in entries:
                entries[es_form] = phones + " ɪ z"

        if word.endswith("y") and len(word) > 3 and word[-2] not in "aeiou":
            ies_form = word[:-1] + "ies"
            if ies_form not in entries:
                entries[ies_form] = phones + " z"
            ied_form = word[:-1] + "ied"
            if ied_form not in entries:
                entries[ied_form] = phones + " d"

        if word.endswith("e"):
            d_form = word + "d"
            if d_form not in entries:
                entries[d_form] = _past_phones(phones)
        else:
            ed_form = word + "ed"
            if ed_form not in entries:
                entries[ed_form] = _past_phones(phones)

        if word.endswith("e") and not word.endswith(("ee", "ye", "oe")) and len(word) > 3:
            ing_form = word[:-1] + "ing"
        else:
            ing_form = word + "ing"
        if ing_form not in entries:
            entries[ing_form] = phones + " ɪ ŋ"

    for word, phones in list(entries.items()):
        if len(word) >= 4 and word.isalpha() and word.endswith(("d", "ed", "able", "known")):
            un_form = "un" + word
            if un_form not in entries:
                entries[un_form] = "ʌ n " + phones

    with open(enriched_lex, "w", encoding="utf-8") as out:
        out.write(LEXICON_VERSION_MARKER + "\n")
        for word, phones in entries.items():
            out.write(f"{word} {phones}\n")

    return enriched_lex
