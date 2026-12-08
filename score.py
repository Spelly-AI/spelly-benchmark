"""Compare Spelly's answers with the speechocean762 raters.

    python score.py results/2026-12-08/responses.jsonl.gz

Spelly gives each expected sound a `probability` (how likely it was said, 0 to 1) and each word and recording a
`pronunciation` (0 to 100). Nothing below is fitted to the raters and nothing uses a cut-off.

Sound level: each sound the raters scored (one of 39 CMU phones, 0 to 2) is matched with the sound Spelly expected
at that place, and gets that sound's probability and Spelly's verdict on it (`mistake`: a sure mistake).

- Mistakes found: the raters' "wrong" sounds are those scored below 1, their "right" sounds those all scored 2
  (sounds scored as accented, in between, are left out). Spelly "flags" a sound it calls a sure mistake.

- Correlations (Pearson): sound probability against the raters' 0-2; word pronunciation against the raters' word
  accuracy; sentence pronunciation against the raters' sentence accuracy and total.
- Finding the raters' errors: the raters' "wrong" sounds are those scored below 1, their "right" sounds those all
  scored 2 (sounds scored as accented, in between, are left out). 1 - probability ranks the sounds; the area under
  the ROC curve (AUC) says how often a wrong sound ranks above a right one, and the average precision how well the
  wrong sounds come first. A guess has an AUC of 0.5 and an average precision equal to the share of wrong sounds.
- Sentence with speaking rate: Spelly's pronunciation and its speaking rate (expected sounds per second between the
  first and the last word), each standardised and averaged with equal weight.
"""
import gzip
import json
import sys
import unicodedata
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, rankdata

# IPA to the CMU phones the raters used. Pairs first (diphthongs, affricates, r-coloured vowels).
PAIRS = {("e", "ɪ"): "EY", ("a", "ɪ"): "AY", ("ɑ", "ɪ"): "AY", ("ɔ", "ɪ"): "OY", ("o", "ɪ"): "OY", ("a", "ʊ"): "AW",
         ("æ", "ʊ"): "AW", ("o", "ʊ"): "OW", ("ə", "ʊ"): "OW", ("t", "ʃ"): "CH", ("d", "ʒ"): "JH", ("ɜ", "ɹ"): "ER",
         ("ə", "ɹ"): "ER", ("ə", "˞"): "ER", ("ɜ", "˞"): "ER"}
SINGLE = {"i": "IY", "ɪ": "IH", "ɨ": "IH", "e": "EY", "ɛ": "EH", "æ": "AE", "a": "A", "ɑ": "AA", "ɒ": "AA",
          "ɔ": "AO", "o": "OW", "ʊ": "UH", "u": "UW", "ʉ": "UW", "ʌ": "AH", "ə": "AH", "ɐ": "AH", "ɜ": "ER",
          "p": "P", "b": "B", "t": "T", "d": "D", "k": "K", "ɡ": "G", "g": "G", "f": "F", "v": "V", "θ": "TH",
          "ð": "DH", "s": "S", "z": "Z", "ʃ": "SH", "ʒ": "ZH", "h": "HH", "m": "M", "n": "N", "ŋ": "NG", "l": "L",
          "ɹ": "R", "r": "R", "ɾ": "DX", "ʔ": "Q", "j": "Y", "w": "W"}
# A flap or glottal stop is how American English says t (and d) in many places; a bare a is either open vowel.
COMPATIBLE = {"DX": {"T", "D"}, "Q": {"T"}, "A": {"AA", "AE"}}


def to_cmu(ipa: str) -> list:
    chars = [c for c in unicodedata.normalize("NFD", ipa)
             if c == "˞" or unicodedata.category(c) not in ("Mn", "Lm", "Sk")]
    out, i = [], 0
    while i < len(chars):
        if tuple(chars[i:i + 2]) in PAIRS:
            out.append(PAIRS[tuple(chars[i:i + 2])])
            i += 2
        else:
            out.append("R" if chars[i] == "˞" else SINGLE.get(chars[i], "X:" + chars[i]))
            i += 1
    return out


def same(rated: str, ours: str) -> bool:
    return ours == rated or rated in COMPATIBLE.get(ours, ())


def align(rated: list, ours: list) -> list:
    """For each rated phone, the index of our phone lined up with it, or None (edit distance)."""
    n, m = len(rated), len(ours)
    d = np.zeros((n + 1, m + 1), dtype=np.int32)
    d[:, 0], d[0, :] = np.arange(n + 1), np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (not same(rated[i - 1], ours[j - 1])))
    i, j, got = n, m, [None] * n
    while i > 0 and j > 0:
        if d[i, j] == d[i - 1, j - 1] + (not same(rated[i - 1], ours[j - 1])):
            got[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif d[i, j] == d[i - 1, j] + 1:
            i -= 1
        else:
            j -= 1
    return got


def r(a, b) -> float:
    return round(float(pearsonr(a, b)[0]), 4)


def separation(right: np.ndarray, wrong: np.ndarray) -> dict:
    """How well 1 - probability ranks the wrong sounds above the right ones, with no cut-off."""
    doubt = 1 - np.concatenate([right, wrong])
    is_error = np.concatenate([np.zeros(len(right), bool), np.ones(len(wrong), bool)])
    ranks = rankdata(doubt)
    auc = (ranks[is_error].sum() - len(wrong) * (len(wrong) + 1) / 2) / (len(wrong) * len(right))
    ordered = is_error[np.argsort(-doubt, kind="stable")]
    precision_at = np.cumsum(ordered) / np.arange(1, len(ordered) + 1)
    return {"wrong": len(wrong), "right": len(right), "auc": round(float(auc), 4),
            "average_precision": round(float(precision_at[ordered].sum() / len(wrong)), 4)}


def main() -> None:
    answers = [json.loads(line) for line in gzip.open(sys.argv[1], "rt", encoding="utf-8")]
    rated = {rec["id"]: rec for rec in map(json.loads, Path("data/test.jsonl").open(encoding="utf-8"))}

    sound_ours, sound_flagged, sound_rated, word_ours, word_rated, sentences, versions = [], [], [], [], [], [], set()
    refused = unmatched = 0
    for answer in answers:
        if answer["status"] != 200:
            refused += 1
            continue
        body, raters = answer["body"], rated[answer["id"]]
        versions.add(body["scoring_version"])
        words = body["analyzed_text"]
        expected = [d for w in words for d in w["phoneme_details"] if d["is_reference"]]
        timed = [w for w in words if w["start_time"] is not None and w["end_time"] is not None]
        span = timed[-1]["end_time"] - timed[0]["start_time"] if len(timed) > 1 else 0
        rate = len(expected) / span if span > 0 else np.nan
        sentences.append((body["pronunciation"], rate, raters["sentence"]["accuracy"], raters["sentence"]["total"]))
        if len(words) != len(raters["words"]):
            unmatched += 1
            continue
        for ours, theirs in zip(words, raters["words"]):
            if ours["pronunciation"] is not None:
                word_ours.append(ours["pronunciation"])
                word_rated.append(theirs["accuracy"])
            cmu, probability, sure = [], [], []
            for d in (d for d in ours["phoneme_details"] if d["is_reference"]):
                for phone in to_cmu(d["phoneme"]):
                    cmu.append(phone)
                    probability.append(d["probability"])
                    sure.append(bool(d["mistake"]))
            for k, j in enumerate(align([p.rstrip("012") for p in theirs["phones"]], cmu)):
                if j is not None:
                    sound_ours.append(probability[j])
                    sound_flagged.append(sure[j])
                    sound_rated.append(theirs["phones_accuracy"][k])

    ours, theirs, flagged = np.array(sound_ours), np.array(sound_rated), np.array(sound_flagged)
    wrong, right = theirs < 1, theirs >= 2
    tp, fp, fn = int((flagged & wrong).sum()), int((flagged & right).sum()), int((~flagged & wrong).sum())
    s = np.array(sentences, dtype=float)
    pronunciation, rate = s[:, 0], s[:, 1]
    standard = lambda x: (x - np.nanmean(x)) / np.nanstd(x)
    # A recording with fewer than two timed words has no speaking rate; its pronunciation stands alone.
    mixed = np.nanmean(np.vstack([standard(pronunciation), standard(rate)]), axis=0)

    report = {
        "scoring_version": versions.pop() if len(versions) == 1 else sorted(versions),
        "recordings": len(answers), "refused": refused, "word_count_differs": unmatched,
        "mistakes_found": {
            "flagged_wrong": tp, "flagged_right": fp, "accepted_wrong": fn, "accepted_right": int((~flagged & right).sum()),
            "wrong_flagged": round(tp / (tp + fn), 4), "right_flagged": round(fp / int(right.sum()), 4),
            "flags_real": round(tp / (tp + fp), 4), "f1": round(2 * tp / (2 * tp + fp + fn), 4),
        },
        "errors": separation(ours[right], ours[wrong]),
        "pearson": {
            "sound": r(ours, theirs),
            "word": r(word_ours, word_rated),
            "sentence_vs_accuracy": r(pronunciation, s[:, 2]),
            "sentence_vs_total": r(pronunciation, s[:, 3]),
            "sentence_with_speaking_rate_vs_accuracy": r(mixed, s[:, 2]),
            "sentence_with_speaking_rate_vs_total": r(mixed, s[:, 3]),
        },
    }
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
