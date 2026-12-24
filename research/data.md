# Data: what is labelled, and which scroll is really "new"?

Checked 23 December 2026. "Measured" means I read the public label files and counted. The numbers and script are in [measurements/](measurements/).

## Words first
- **Segment**: one flattened piece of a scroll.
- **Ink label**: a drawing of where the ink is.
- **Supervision mask**: the area where the label can be trusted. Outside it, "no ink" means "nobody checked".
- **µm**: micrometre. Smaller means a sharper scan.

## Public human-checked labels (official set, version 20260918)

Source: the [public data bucket](https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/?list-type=2&delimiter=/&prefix=PHerc0841/segments/), browsable at the [Data Browser](https://scrollprize.org/data_browser). Areas are measured.

| Scroll | Labelled segments | Checked area | Label scan |
|---|---:|---:|---|
| Paris 4 (Scroll 1) | 8 | 82.0 cm² | 2.4 µm |
| 1667 (Scroll 4) | 6 | 28.7 cm² | 2.399 µm |
| 0139 | 8 | 6.8 cm² | 2.399 µm; 5 also at 9.362 µm |
| 0841 | 3 | 3.4 cm² | 2.403 µm |
| 0009B | 1 | 2.6 cm² | 2.401 µm |
| 0500P2 | 1 | 2.2 cm² | 2.215 µm |
| 0814 | 1 | 0.5 cm² | 2.399 µm |

Total: 28 segments, about 126 cm². Almost 90% is from two scrolls.

**Another set:** [PHerc. 1447, by Youssef Nader](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces), at 8.64 µm. Labels exist for w058 (2.9 cm² checked, 9 big ink shapes) and w060 (2.4 cm², 9 big ink shapes). Areas and shapes are measured. Some shapes hold several touching letters: by eye I count about 10 letters on w058 and 12 on w060 ([picture](measurements/1447-letters.png)). Licence: CC BY-NC 4.0.

[HercuLabels](https://github.com/Dreamskid/herculabels) collects many community labels and records where each came from. Check each set's source and licence before using it.

### How few letters is "few"?
- 0841 has only **18 labelled letters**: 7, 6 and 5 ([count, PR-39](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)).
- 0009B's public segment has **10** (same source, PR-46).
- A test on so few letters is noisy. One odd letter can move the score.

![Labels for 0009B, 0500P2 and 0841](measurements/labels.png)

*White: ink. Green and grey: checked area. Blue: marked as validation, but not checked for ink. Top: 0009B, 0500P2, 0841 w00. Bottom: the two other 0841 segments.*

## Which model trained on which scroll?

| Model | Trained on | 0009B | 0500P2 | 0841 | 1447 |
|---|---|---|---|---|---|
| [ink_9um](https://huggingface.co/scrollprize/ink_9um) (official) | 0139, 1667, Paris 4, 0814 | new | new | new | new |
| [Reader v2](https://github.com/DomRusso2/reader-v2) | 70 segments, including 0009B, 0500P2, 0343P, 0172 | **used** | **used** | new | new |
| [Reader V3](https://github.com/DomRusso2/reader-v3) | same data as v2 | **used** | **used** | new | new |
| [Argus V3](https://huggingface.co/ruiconte/argus-v3) | Reader V3, then the v2 labels again | **used** | **used** | new | new |
| [Reader V5](https://github.com/DomRusso2/reader-v5) | V3's data plus hand labels | **used** | **used** | new | new |
| [HercUeNet](https://github.com/jeff-j-chen/HercUeNet) | 0846A/B plus letters from other scrolls | **used** | **used** | **used** | **used** |
| [v8-in](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) base | no 1447; full list not verified | not verified | not verified | not verified | new |
| [Hecate](https://huggingface.co/scrollprize/hecate) (official) | full list not verified | not verified | not verified | not verified | not verified |
| [ink_canonical_2um](https://huggingface.co/scrollprize/ink_canonical_2um) (official) | not stated on its card | not verified | not verified | not verified | not verified |

## Answer: which scroll can fairly be "new"?

**0009B: only for ink_9um.** Not for the Readers or Argus. Even its "held-out" public segment is not clean: three Reader v2 training segments lie on the same papyrus and cover about 53% of it ([contamination check, PR-45](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)).

**0500P2: only for ink_9um.** Reader v2 trained on [18 of its segments](https://github.com/DomRusso2/reader-v2).

**0841: the best final test.** The Readers and Argus never trained on it. Two warnings:
- w00 and segment A (`…144552896`) nearly touch: some of their letters are 5.6 voxels apart ([PR-39](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)). **Never train on one and test on the other.** Segment B (`…174252405`) is safely apart.
- Many people have already tested on it, so it is new to the models but not to the community.

**1447: the best practice scroll.** The same models never trained on it, and it has the scan type (8.64 µm, 116 keV) used by [11 of the 22 First Letters scrolls](https://github.com/DomRusso2/reader-v2).

**How separate are the 1447 pages?** w058 and w060 are neighbouring layers, typically 26 voxels (0.23 mm) apart. Their checked areas never come closer than 14 voxels ([measured](measurements/1447-distance.txt)).

**My pick:** practise on 1447, then test once on 0841. This works with Reader V3 or Argus V3, not with HercUeNet.

## Traps in the files
- 18 of 33 older public volumes had a broken small-size copy (level 2), including 0009B, 0500P2 and 0841. Fixing it raised one ink_9um score from 0.54 to over 0.9 ([report](https://github.com/EhimenNathan/vesuvius-ink-generalization)). Test your copy before training.
- 0841's validation mask covers about 12 cm² per segment, but only 0.9 to 1.4 cm² was checked for letters (measured). Score only inside the supervision mask.
- The official label files use zarr version 3. My zarr 2 reader could not open them.
