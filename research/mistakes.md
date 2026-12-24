# Mistakes that make a result look better than it is

## 1. Data leaks
A leak means the model has already seen part of the test.

| Mistake | Real example | How to avoid it |
|---|---|---|
| Test pixels next to training pixels | On 0139 w016, 99.1% of test pixels were within two patches of training pixels ([khj1222, docs/17](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/17_holdout_audit.md)) | Test on another segment, or better, another scroll |
| Two segments showing the same papyrus | Three Reader v2 training segments cover about 53% of the 0009B test segment ([PR-45](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)) | Compare 3D positions, not just names |
| Nearly touching segments | Letters on 0841 w00 and segment A come within 5.6 voxels (PR-39, same file) | Keep both on the same side of the split |
| The starting model saw the test scroll | Reader v2 trained on 0009B and 0500P2 ([README](https://github.com/DomRusso2/reader-v2)) | Check the whole family tree of the model |
| Labels made by a model that saw the test | Reader v2's labels are maps from a sharper-scan model ([README](https://github.com/DomRusso2/reader-v2)) | Score against human labels, and say where labels came from |
| Choosing the checkpoint on the test | The best of many checkpoints is partly luck | Choose on a practice scroll. Open the test once |

## 2. False letters
- Models can mark cracks, fibres and seams. On 0800, the strongest responses followed cracks and damage, not text ([research journal](https://github.com/louis-lazauche/vesuvius-research-journal)).
- Small windows help, because the model sees tiny spots and not whole letters. The Grand Prize team page gives this as a guard against invented text ([Grand Prize](https://scrollprize.org/grandprize)).
- Larger windows can close real gaps. Reader v2 (128 px) kept 79% of test gaps open, Reader V3 only 55% ([ScribblePU checks](https://github.com/DomRusso2/scribble-pu)).

**Checks to run every time**
1. Run on blank papyrus and report how much is marked as ink.
2. Reverse the layer order. Real ink should mostly vanish: Argus drops to AUC 0.512 on 0841 w00 ([card](https://huggingface.co/ruiconte/argus-v3)).
3. Train with labels moved to the wrong place. If that "helps" too, the gain isn't about ink.
4. Compare seeds. Trust strokes that stay.
5. Show the raw map, not only a cleaned one. Ask someone who hasn't seen the answer to read it.

"No letters seen" doesn't prove there is no ink. One [search](https://github.com/ArcheyChen/vesuvius-eligible-scouting) judged 0846A negative, and [letters were found there later](https://scrollprize.org/winners).

## 3. Bad validation
- **No test data at all.** The tutorial segment has none ([docs/09](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/09_validation_harness.md)). Our Run 01 can't give an accuracy score.
- **Counting unchecked papyrus as blank.** On 0841 only 0.9–1.4 cm² per segment was checked, though the validation mask is about 12 cm² (measured, see [data.md](data.md)).
- **Picking the best threshold on the test.** With a threshold fixed beforehand, scores are lower ([docs/26](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/26_fixed_threshold_finetuning.md)). Use AUC, or fix the threshold on practice data.
- **Trusting one number.** AUC can rise while letters stay blobs ([issue 1907](https://github.com/ScrollPrize/villa/issues/1907)). Balanced accuracy once preferred the less readable map ([ink9um-dense](https://github.com/DomRusso2/ink9um-dense)).

## 4. Unfair comparisons
- **One seed.** Two official seeds differed by 0.22 F1 on one region ([docs/14](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/14_ink9um_scorecard.md)). Use at least three.
- **A weak baseline.** Half of one fine-tuning gain vanished when compared with an average of two free checkpoints ([PR-50](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)).
- **Different test settings.** Reader V3 gets 0.881 on 0841 w00 in [its own test](https://github.com/DomRusso2/reader-v3) and 0.913 in [Argus's](https://huggingface.co/ruiconte/argus-v3), which averages eight turned and flipped copies. Run every model through the same code.
- **F1 without its floor.** Calling everything ink already gives F1 0.41 on 0841 ([docs/27](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/27_label_free_threshold.md)). Always show that number.
- **Changing two things at once.** Then you can't tell which one worked.

## 5. Broken files and settings
- Half-size copies of 18 public volumes were wrong ([report](https://github.com/EhimenNathan/vesuvius-ink-generalization)).
- The surface may be a few layers too high or low. Five layers one way cost 0.14–0.17 F1 ([docs/30](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/30_surface_offset_robust_ink.md)).
- **First test, always:** reproduce a published score. If you can't, stop and find out why.
