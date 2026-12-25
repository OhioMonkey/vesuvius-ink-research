# When is blending harmful? A first look

> **EXPLORATORY.** Matthias changed the question on 24 December 2026, **after** seeing step 2's results. This can suggest ideas, but it can't confirm them. That needs a new locked test on other data.

**New question:** When does blending a fine-tuned ink detection model with its original make it worse instead of better?

**The old question and its result stay in the record:** [locked plan](step2-plan.md), [results](../results/step-02/README.md), [check](step2-check.md). The old prediction was half right.

I used only the saved step 2 predictions. No training, no renting, and 0841 stayed closed.

## Two kinds of harmful
- **O:** the blend's AUC is below the **original** model's.
- **N:** the blend's AUC is below **normal tuning's**, from the same run.
- **Clear:** it's still worse in at least 95% of 4,000 random redraws of the test letters. Many small losses aren't clear.

A blend's percentage is its share of the tuned model. 100% would be normal tuning.

## Main findings
1. **No blend was worse than both.** 0 of 90.
2. **Worse than the original happened only with 1 letter**, and it was never clear. The 25% blend never did it.
3. **Worse than normal tuning became more common with more letters.** At 50%: 1 of 10 runs with 1 letter, 4 of 10 with 3, and 10 of 10 with all.
4. **The two harms are opposites.** A blend loses to the original when tuning went badly. It loses to normal tuning when tuning went well: in all 15 such runs at 50%, normal tuning had gained at least 0.011.
5. **The 50% blend always beat the halfway point** between its two parents' scores, in 30 of 30 runs. We saw no sudden drop between the models.

| Harmful runs | 25% | 50% | 75% |
|---|---|---|---|
| Worse than the original, 1 letter | 0 of 10 | 3 of 10 | 3 of 10 |
| Worse than the original, 3 letters or all | 0 of 20 | 0 of 20 | 0 of 20 |
| Worse than normal, 1 letter | 1 of 10 | 1 of 10 | 1 of 10 |
| Worse than normal, 3 letters | 7 of 10 (3 clear) | 4 of 10 (2 clear) | 4 of 10 |
| Worse than normal, all letters | 10 of 10 (6 clear) | 10 of 10 (1 clear) | 9 of 10 |

**Biggest losses:** against the original, 0.002 at 50% and 0.014 at 75%. Against normal tuning, 0.011 at 50% and 0.021 at 25%.

**False ink:** no 50% blend marked more false ink than the original. 15 of 30 marked more than normal tuning.

### By page: harmful seeds out of 5

| Letters | Page | O at 25% | O at 50% | O at 75% | N at 25% | N at 50% | N at 75% |
|---|---|---|---|---|---|---|---|
| 1 | w058 | 0 | 2 | 2 | 0 | 0 | 0 |
| 1 | w060 | 0 | 1 | 1 | 1 | 1 | 1 |
| 3 | w058 | 0 | 0 | 0 | 2 | 2 | 2 |
| 3 | w060 | 0 | 0 | 0 | 5 | 2 | 2 |
| all | w058 | 0 | 0 | 0 | 5 | 5 | 4 |
| all | w060 | 0 | 0 | 0 | 5 | 5 | 5 |

## Every run
Each cell shows the change against the original / against normal tuning, in thousandths of AUC. **O** and **N** mark the harmful ones, and * marks a clear one.

| Letters | Page | Seed | Normal tuning | 25% | 50% | 75% |
|---|---|---|---|---|---|---|
| 1 | w058 | 1 | -9.4 | +0.3 / +9.7 | -2.0 / +7.5 **O** | -5.6 / +3.9 **O** |
| 1 | w058 | 2 | -0.3 | +7.2 / +7.5 | +9.7 / +10.0 | +7.0 / +7.3 |
| 1 | w058 | 3 | -17.9 | +2.0 / +19.9 | -1.0 / +17.0 **O** | -7.7 / +10.2 **O** |
| 1 | w058 | 4 | -9.0 | +6.2 / +15.2 | +6.7 / +15.7 | +1.3 / +10.3 |
| 1 | w058 | 5 | +6.8 | +8.3 / +1.5 | +10.8 / +4.0 | +9.8 / +3.1 |
| 1 | w060 | 1 | -26.7 | +3.4 / +30.1 | -1.6 / +25.1 **O** | -13.6 / +13.1 **O** |
| 1 | w060 | 2 | +31.9 | +15.1 / -16.8 **N** | +25.1 / -6.7 **N** | +30.2 / -1.7 **N** |
| 1 | w060 | 3 | +13.9 | +20.3 / +6.3 | +27.2 / +13.2 | +23.4 / +9.5 |
| 1 | w060 | 4 | -7.5 | +6.9 / +14.5 | +8.0 / +15.5 | +3.3 / +10.9 |
| 1 | w060 | 5 | -7.9 | +6.8 / +14.6 | +7.6 / +15.4 | +3.0 / +10.9 |
| 3 | w058 | 1 | -0.0 | +3.9 / +3.9 | +4.7 / +4.7 | +3.2 / +3.2 |
| 3 | w058 | 2 | +20.2 | +9.1 / -11.0 **N*** | +15.3 / -4.9 **N*** | +19.2 / -1.0 **N** |
| 3 | w058 | 3 | -5.1 | +2.9 / +8.0 | +2.7 / +7.9 | +0.1 / +5.3 |
| 3 | w058 | 4 | +11.2 | +5.6 / -5.7 **N** | +9.5 / -1.8 **N** | +11.1 / -0.1 **N** |
| 3 | w058 | 5 | +3.8 | +5.6 / +1.8 | +7.0 / +3.2 | +6.1 / +2.3 |
| 3 | w060 | 1 | +26.6 | +12.0 / -14.6 **N*** | +20.6 / -6.0 **N** | +24.9 / -1.7 **N** |
| 3 | w060 | 2 | +35.0 | +13.9 / -21.1 **N*** | +23.6 / -11.4 **N*** | +30.3 / -4.7 **N** |
| 3 | w060 | 3 | +18.6 | +14.7 / -3.9 **N** | +22.6 / +4.0 | +23.1 / +4.5 |
| 3 | w060 | 4 | +9.3 | +7.4 / -1.9 **N** | +10.9 / +1.6 | +11.3 / +2.0 |
| 3 | w060 | 5 | +21.4 | +17.5 / -3.9 **N** | +26.3 / +4.9 | +27.5 / +6.1 |
| all | w058 | 1 | +14.5 | +7.9 / -6.6 **N** | +12.9 / -1.6 **N** | +14.8 / +0.3 |
| all | w058 | 2 | +17.8 | +8.7 / -9.1 **N*** | +14.1 / -3.8 **N** | +17.0 / -0.8 **N** |
| all | w058 | 3 | +21.6 | +10.2 / -11.4 **N*** | +16.5 / -5.0 **N*** | +20.1 / -1.5 **N** |
| all | w058 | 4 | +21.0 | +9.7 / -11.3 **N*** | +16.1 / -5.0 **N** | +19.7 / -1.3 **N** |
| all | w058 | 5 | +18.5 | +9.2 / -9.3 **N*** | +15.0 / -3.4 **N** | +17.9 / -0.5 **N** |
| all | w060 | 1 | +27.6 | +12.1 / -15.5 **N*** | +20.5 / -7.1 **N** | +25.2 / -2.4 **N** |
| all | w060 | 2 | +22.6 | +11.1 / -11.5 **N** | +18.5 / -4.1 **N** | +22.4 / -0.2 **N** |
| all | w060 | 3 | +26.8 | +11.5 / -15.4 **N*** | +20.1 / -6.7 **N** | +25.0 / -1.9 **N** |
| all | w060 | 4 | +20.3 | +10.0 / -10.2 **N** | +16.7 / -3.5 **N** | +20.2 / -0.1 **N** |
| all | w060 | 5 | +21.3 | +10.2 / -11.1 **N** | +17.2 / -4.1 **N** | +20.9 / -0.4 **N** |

## What this can't tell us
- Step 2 changed only the number of letters. It didn't test wrong labels or longer training.
- The 25, 50 and 75% blends of one run share the same trained model, so they aren't separate evidence. With all letters, the 5 seeds are also nearly copies.
- "Worse than normal" is close to saying "normal tuning worked". The useful question is whether we can tell in advance.
- One scroll, two neighbouring pages, 10 and 12 test letters.

## Has anyone studied this before?
**Yes, in other fields, and partly in ink detection. The general question isn't new.** I opened each paper below; for most I read the summary and searched the text, not every page.

| Work | Field | What it says about failure |
|---|---|---|
| [WiSE-FT](https://arxiv.org/abs/2109.01903) | Images | The original method. Mostly reports gains |
| [FD-Align](https://arxiv.org/abs/2310.15105) | Images, few examples | A 50% blend was "notably inferior" to normal tuning. Their reason: few examples barely change the model, so the blend stays too close to the original |
| [BANG](https://arxiv.org/abs/2309.17230) | Images | Blends suffer when the tuned model is too sure of itself. Softer labels help. Our training already uses them |
| [VRF](https://arxiv.org/abs/2411.06966) | Images | The best mix for familiar data isn't the best mix for new kinds of data |
| [Model soups](https://arxiv.org/abs/2203.05482) | Images, text | Averaging tuned models can fail after a too-high learning rate |
| [Juneja and others](https://arxiv.org/abs/2205.12411) | Text | Some pairs of tuned models have a bad zone between them |
| [RoFt-Mol](https://arxiv.org/abs/2509.00614) | Molecules | Works for sorting into classes, struggles when predicting numbers |
| [The Mean is the Mirage](https://arxiv.org/abs/2602.21372) | Medical scans | Plain averaging of models from different hospitals can be unreliable |
| [Jonathan8520](https://github.com/Jonathan8520/vesuvius-3d-ink-labels/blob/main/docs/report.md) | **Ink detection** | On 0846B the 50% blend scored 1.8 points below normal tuning, but 6.1 above the original. Their 0841 and 1447 tests are [not independent of the labels](related-work.md) |

Model soups, Juneja and the medical paper average several tuned models with each other, which isn't quite our case.

**What I didn't find:** a study that blends an original model with one tuned on *wrong labels*, or one that compares these four causes for ink detection. My search was short, so this doesn't prove nobody has done it.
