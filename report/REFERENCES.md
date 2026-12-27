# References (ACM format) — draft for the poster and supplemental report

Drafted with Claude (Anthropic), 2026-11-26, from SOURCES.md and the bonus
report's reference list. **Before using a reference, open its link and check
it** (course rule: every citation must be real and actually consulted).
Entries marked NEW were not in an earlier report; the DOIs and URLs below were
checked to resolve on 2026-11-26.

Poster: cite only the important ones (data, Peel rules, MobileNetV2, Gemma 4
via Ollama). Supplemental report: the full list.

## Format notes (ACM)

- People: full names, "A, B, and C" for several authors.
- Web pages: `Author/Organisation. Year. Title. Retrieved Month Day, Year from URL`
- Papers: `Authors. Year. Title. In Proceedings name. Pages. DOI`
- Titles of standalone works (datasets, software, websites) in *italics*.
- Order: alphabetical by first author's surname, or numbered in order of
  first use. Pick one and use it on both poster and supplemental (the
  progress reports used numbered).

## Full list (alphabetical)

1. François Chollet and others. 2015. *Keras*. Retrieved November 21, 2026 from https://keras.io
   (Replaces "Keras. 2019. Home - Keras Documentation.")

2. Circular Materials. 2025. *Peel Region*. Retrieved September 18, 2026 from https://www.circularmaterials.ca/resident-communities/peelregion/
   (Replaces "2025. Peel Region | Circular Materials. Circular Materials | Advancing the Circular Economy.")

3. NEW. Jia Deng, Wei Dong, Richard Socher, Li-Jia Li, Kai Li, and Li Fei-Fei. 2009. ImageNet: A large-scale hierarchical image database. In *2009 IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*. 248–255. https://doi.org/10.1109/CVPR.2009.5206848
   (The dataset MobileNetV2's frozen weights were trained on; supports the "inherits ImageNet's biases" point.)

4. Alistair King. 2024. *Recyclable and Household Waste Classification*. Dataset. Kaggle. Retrieved September 18, 2026 from https://www.kaggle.com/datasets/alistairking/recyclable-and-household-waste-classification

5. Ollama. 2026. *Ollama*. Retrieved November 21, 2026 from https://ollama.com

6. Ollama. 2026. *gemma4*. Model library page. Retrieved November 21, 2026 from https://ollama.com/library/gemma4

7. NEW. Adam Paszke, Sam Gross, Francisco Massa, Adam Lerer, James Bradbury, Gregory Chanan, Trevor Killeen, Zeming Lin, Natalia Gimelshein, Luca Antiga, Alban Desmaison, Andreas Köpf, Edward Yang, Zachary DeVito, Martin Raison, Alykhan Tejani, Sasank Chilamkurthy, Benoit Steiner, Lu Fang, Junjie Bai, and Soumith Chintala. 2019. PyTorch: An Imperative Style, High-Performance Deep Learning Library. In *Advances in Neural Information Processing Systems 32 (NeurIPS 2019)*. 8024–8035. https://proceedings.neurips.cc/paper/2019/hash/bdbca288fee7f92f2bfa9f7012727740-Abstract.html
   (Keras ran on the PyTorch backend.)

8. Region of Peel. 2026. *Waste Sorter*. Retrieved September 20, 2026 from https://peelregion.ca/waste/sorter
   (Replaces "2026. Waste Sorter - peelregion.ca. Peelregion.ca." Check the retrieval date you want: September 20 is when SOURCES.md records the sorter being opened.)

9. Mark Sandler, Andrew Howard, Menglong Zhu, Andrey Zhmoginov, and Liang-Chieh Chen. 2018. MobileNetV2: Inverted Residuals and Linear Bottlenecks. In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*. 4510–4520. https://doi.org/10.1109/CVPR.2018.00474
   (Replaces the PDF link with the published version's DOI.)

10. Lisa Zhang. 2026. Lab 4: Evaluating the Role of Data in a Gesture Classifier. *CSC 211H5: Slides, Project & Practice*. University of Toronto Mississauga. Retrieved November 21, 2026 from https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab04/lab04_handout.html

11. Lisa Zhang. 2026. Lab 8: Prompting an LLM. *CSC 211H5: Slides, Project & Practice*. University of Toronto Mississauga. Retrieved November 21, 2026 from https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab08/lab08_handout.html

## Optional (only if the text uses them)

- OpenCV (symbolic approach): Gary Bradski. 2000. The OpenCV Library. *Dr. Dobb's Journal of Software Tools* 25, 11 (2000), 120–125. — Only add after you have opened a source for it; this is the citation OpenCV asks for.
- Lab 9 (if the poster cites "a stated reason may not be how the model decided"): Lisa Zhang. 2026. Lab 9: Undesirable Behaviours of LLMs. *CSC 211H5: Slides, Project & Practice*. University of Toronto Mississauga. Retrieved November 24, 2026 from https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab09/lab09_handout.html

## Not a reference, but required

- **GenAI statement** (supplemental, "required!"): update the bonus report's
  version to also cover the final-submission work (v4/v5 harness changes,
  timing script, figures, drafting help for the poster, script and report).
- **Project link** (poster): left out, because the repository was private when the
  poster was submitted.
