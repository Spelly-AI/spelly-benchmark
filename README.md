# Spelly on speechocean762

How Spelly's pronunciation assessment compares with expert human raters on
[speechocean762](https://www.openslr.org/101/), a public set of English recordings by learners whose first
language is Mandarin. Spelly was never trained on any of speechocean762.

This repository has everything needed to check the numbers on
[spelly.ch/docs/benchmark](https://spelly.ch/docs/benchmark): Spelly's answers for all 2,500 test
recordings, the script that scores them against the raters, and the scripts to run the test again yourself.

## Results (10 December 2026, scoring version 3.1.3)

All 2,500 test recordings were scored as American English by the same scoring that answers `POST /api/assess`
(every answer names its `scoring_version`), run directly rather than over the network. Two were refused because
nothing could be heard in them.

**Sound by sound.** A sound counts as flagged when Spelly calls it a sure mistake (`mistake`): less likely said than
all but 2% of native speakers' sounds in the same language. The raters scored each sound 0 to 2: below 1 is wrong,
2 is right; sounds scored as accented, in between, are left out.

| | Raters: wrong | Raters: right |
| --- | --- | --- |
| Spelly flags it | 1,367 | 1,257 |
| Spelly accepts it | 564 | 37,195 |

- 70.8% of the wrong sounds are flagged; 3.3% of the right sounds are flagged.
- 52% of Spelly's flags fall on sounds the raters marked wrong.
- F1 0.60.

**Without a cut-off.** Each sound also gets a `probability` (how likely it was said, 0 to 1). Ranking the sounds by
1 − probability, a wrong sound ranks above a right one 94.6% of the time (AUC 0.946; a guess: 0.5), with an average
precision of 0.558 (a guess: 0.048).

**Agreement with the raters' scores (Pearson).**

| Level | |
| --- | --- |
| Sound (probability) | 0.48 |
| Word (pronunciation) | 0.44 |
| Sentence (pronunciation) | 0.56 |
| Sentence pronunciation and speaking rate, equal weight, nothing fitted | 0.63 |

Speaking rate is the number of expected sounds per second between the first and the last word. Both values
come from the API's answer. Spelly reports them separately; they are combined here only because the raters'
sentence score also rewards a smooth, steady pace.

## Files

| Path | What it is |
| --- | --- |
| `data/test.jsonl` | The 2,500 test recordings: id, text and the raters' scores for the sentence, each word and each sound |
| `results/2026-12-10/responses.jsonl.gz` | Spelly's answer for each recording, in the API’s format (scoring version 3.1.3), with the scores and sounds and without the audio clips |
| `results/2026-12-10/scores.json` | The output of `score.py` for that run |
| `results/2026-12-08/` | The run of scoring version 3.1.2, in the same format |
| `results/2026-11-24/` | The first published run, in that day's format (flags instead of probabilities); `score.py` as of that date, in this repository's history, scores it |
| `score.py` | Scores a set of answers against the raters |
| `run.py` | Sends every recording to the API and saves the answers |
| `natives/` | The native recordings behind every natives' line (sound, word, recording colour, pause, rate), and the lines themselves (see `natives/README.md`) |
| `prepare.py` | Downloads speechocean762 and writes the test recordings as WAV files |

## Checking the published numbers

Python 3.10 or newer:

```bash
pip install -r requirements.txt
python score.py results/2026-12-10/responses.jsonl.gz
```

## Running it again

You need a Spelly API key and about 520 MB of disk space for the corpus. Each recording costs one unit.

**A free trial key:** sign up at [spelly.ch/operators/trial-signup](https://spelly.ch/operators/trial-signup),
open the link we email you and create your API key in the console. No credit card. The trial has 100 units,
enough for the first 100 recordings (add `--limit 100` to `run.py`); the full test needs 2,500. A trial key may
send 60 requests a minute, and `run.py` waits when it is told to slow down.

```bash
pip install -r requirements.txt
python prepare.py
export SPELLY_API_KEY=your-key
python run.py --out results/my-run/responses.jsonl.gz
python score.py results/my-run/responses.jsonl.gz
```

`run.py` can be stopped and started again; it skips recordings it has already answered.

## How sounds are matched

Spelly answers in IPA; the raters scored the 39 CMU phones. `score.py` turns each expected Spelly sound into CMU
phones (diphthongs and affricates are one phone) and lines them up with the raters' phones by edit distance.
A flap counts as a t or d, and a glottal stop as a t, as American English says them.

## Limits

- One language and one group of learners: English, read by speakers of Mandarin.
- Read sentences, not free speech.
- The raters are the reference. Where they let a missing sound pass, Spelly's low probability for it counts
  against Spelly.

## Sources

- Zhang, J., Zhang, Z., Wang, Y., Yan, Z., Song, Q., Huang, Y., Li, K., Povey, D., & Wang, Y. (2021).
  speechocean762: An open-source non-native English speech corpus for pronunciation assessment.
  Proc. Interspeech 2021. https://arxiv.org/abs/2104.01378
- `data/test.jsonl` is derived from speechocean762, released under CC BY 4.0.

## License

The code and Spelly's answers are under the MIT License (see `LICENSE`). `data/test.jsonl` keeps the
speechocean762 licence, CC BY 4.0.
