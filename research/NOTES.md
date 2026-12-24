# Working notes (in progress, 23 December 2026)

Findings confirmed so far by opening the source. The finished files will replace the short versions here.

- **The draft question is already partly answered.** Two people measured it:
  - khj1222: fine-tuning on one labelled Paris 4 segment took F1 from 0.496 to 0.822 on seven other segments. Half of that annotation kept 89% of the gain, 13.5% kept 56%. [docs/15](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/15_loso_cross_scroll.md)
  - The same recipe gained only 0.104 F1 on PHerc. 1667. [docs/18](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/18_uda_design.md)
  - ScribblePU: thin lines on 0.73% of the ink pixels of one 0009B segment gave 97% of the full-label gain, in one training run (one seed). [ScribblePU](https://github.com/DomRusso2/scribble-pu)
- **0009B and 0500P2** were not used to train the official `ink_9um` models ([model card](https://huggingface.co/scrollprize/ink_9um)), but both were used to train Reader v2 ([label card](https://huggingface.co/datasets/domenicor046/reader-v2-labels)), and Reader V3 kept the same training data ([V3](https://github.com/DomRusso2/reader-v3)).
- **PHerc. 0841** was kept out of Reader V3, Argus V3 and Reader V5 training ([V3](https://github.com/DomRusso2/reader-v3), [Argus V3](https://huggingface.co/ruiconte/argus-v3), [V5](https://github.com/DomRusso2/reader-v5)).
- **Progress Prize rules** discourage standalone analysis or evaluation tools and favour work that directly improves ink detection. Next deadline: 31 December 2026. [Prizes](https://scrollprize.org/prizes#progress-prizes)
