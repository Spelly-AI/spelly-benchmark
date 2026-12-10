# Natives

Every line Spelly sets by native speakers comes from the recordings listed here, for scoring version 3.1.3:

- a **sound** is a sure mistake below what all but 2% of natives' sounds reach;
- a **word** is missing (every sound likelier dropped) below what all but 0.5% of natives' words reach;
- a **recording** is green from the score 95% of natives' recordings reach, red below the one 99.5% reach, amber in
  between (a level check passes with an average in the green and no sentence in the red);
- a **pause** inside a phrase is long above what 99.5% of natives stay under, and a recording is **too slow** below
  the rate 99.5% of natives reach.
- a recording is **mostly breath or noise** (warning `breath_or_noise`) when its harmonics-to-noise ratio, measured on
  the audio that is scored, is under what 99.9% of natives reach, all varieties together.
- a recording is **saturated** (warning `saturated`, too loud and distorted) when its speech is both louder and more
  squashed than all but 1.82% of natives on each measure (mean level in dBFS; median peak-to-RMS of its 20 ms frames,
  in dB), so that 0.5% of natives are beyond both, all varieties together.

| File | What it holds |
|---|---|
| `recordings.tsv` | Every native recording used: its variety, its Common Voice clip name, the release it comes from and its half (`set` or `check`) |
| `lines.json` | Every line per variety: `sound_below` (a sound's probability, 0 to 1), `word_missing_below` and `recording_green_from` / `recording_red_below` (pronunciation, 0 to 100), `long_pause_above_s` (seconds), `too_slow_below_sounds_per_s`; and lines for every variety: `breath_or_noise_below_hnr_db` (dB), `saturated_speech_above_dbfs` with `saturated_frame_crest_below_db` (both together) |

## Where the recordings come from

All recordings are from [Mozilla Common Voice](https://commonvoice.mozilla.org), people reading sentences aloud,
released under CC0:

- Common Voice 22.0, every variety;
- Common Voice Scripted Speech 26.0 - British English (Mozilla Data Collective), British English;
- Common Voice Scripted Speech 27.0 - Spanish (Mozilla Data Collective), Spanish from Spain.

## How they were picked

For each variety, speakers who state its accent in Common Voice (Italian: every speaker, since Italian speakers almost
never state one), recordings of at least three words, at most three per speaker, picked in a fixed order (a hash of
the speaker and the clip), not chosen.

Then, without Spelly's scores, judged only by the listeners' votes, the sound itself and the text:

- a recording any Common Voice listener voted wrong is left out;
- a recording cut off at its start or end (speech still at full level in its first or last 50 ms), noisy (speech less
  than 20 dB above the background) or clipped is left out;
- a word that is a name (a capital inside the sentence) or holds a number is left out of the lines, since its
  expected pronunciation is only a guess.

| Variety | Stated accent | Speakers | Recordings |
|---|---|---|---|
| `ca-ES` | central | 1,095 | 2,768 |
| `de-DE` | Deutschland Deutsch | 1,216 | 3,003 |
| `en-GB` | England English | 1,611 | 3,206 |
| `en-US` | United States English | 1,287 | 2,028 |
| `es-ES` | España (any region) | 1,153 | 2,753 |
| `fr-FR` | Français de France | 1,269 | 3,171 |
| `it-IT` | every speaker | 2,363 | 3,142 |

## Set and check

Speakers are split in two halves by a hash of their Common Voice id, so no speaker is in both. The lines are set on
the `set` half and checked on the `check` half, whose recordings fall under them about as often as stated:

| Variety | Sounds under the sound line (aim 2%) | Recordings under green (aim 5%) | Under red (aim 0.5%) | Words missing (aim 0.5%) | Long pause (aim 0.5%) | Too slow (aim 0.5%) |
|---|---|---|---|---|---|---|
| `ca-ES` | 1.99% | 4.3% | 0.35% | 0.42% | 0.70% | 0.70% |
| `de-DE` | 2.24% | 4.4% | 0.52% | 0.60% | 0.46% | 0.13% |
| `en-GB` | 2.17% | 5.6% | 0.74% | 0.57% | 0.49% | 0.68% |
| `en-US` | 1.86% | 6.3% | 0.19% | 0.22% | 0.38% | 0.67% |
| `es-ES` | 2.01% | 5.0% | 0.36% | 0.55% | 0.59% | 0.65% |
| `fr-FR` | 2.00% | 4.8% | 0.39% | 0.63% | 0.73% | 1.09% |
| `it-IT` | 1.76% | 5.1% | 0.32% | 0.47% | 0.25% | 0.13% |

Breath or noise: 21 of the 20,071 recordings fall under its line (ca-ES 6, de-DE 3, en-GB 4, en-US 2, es-ES 1,
fr-FR 2, it-IT 3).
Saturated: 101 of the 20,071 recordings are beyond both of its lines (it-IT 29, fr-FR 22, en-GB 19, de-DE 11, en-US 10,
es-ES 6, ca-ES 4).

## Limits

- **A stated accent is not checked.** Common Voice speakers choose their accent themselves, and Italian uses every
  speaker.
- **Read speech.** These are sentences read aloud on the speakers' own microphones, not spontaneous speech.
