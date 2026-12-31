# EthosGPT: Whose Values Guide Technological Change?

*Cultural Representation, Language-Model Updates, and Creative Destruction*

<picture>
  <source media="(max-width: 720px)" srcset="assets/hero/hero-mobile.svg">
  <img src="assets/hero/hero.svg" width="100%" alt="Public and private funders consult AI about local priorities. They weigh innovation investment against worker assistance. A model update reduced average prediction error in 41 of 64 societies. In 24 of those 41 simulations, innovation accelerated, both groups faced heavier transition burdens and the gap widened. Can funders keep the faster pace while protecting both groups?">
</picture>

[**3D experiment**](#try-a-funding-decision) · [**Open in Google Colab**](https://colab.research.google.com/github/EthosGPT/TAIG2026-replication/blob/main/tutorial/EthosGPT-Plot-by-Plot.ipynb) · [**Offline simulator**](https://raw.githubusercontent.com/EthosGPT/TAIG2026-replication/main/EthosGPT-Lab.html) · [**Five figures**](figures/README.md) · [**Reproduce the study**](REPRODUCIBILITY.md) · [**Data access**](DATA_LICENSE.md) · [**MIT code**](LICENSE)

**When a new machine displaces workers, how much should society invest in the next invention and how much in retraining?** A public agency, private investor or partnership may ask an AI adviser what local communities value. A model update can change the advice even if residents’ views stay the same.

[Philippe Aghion and Peter Howitt](https://doi.org/10.2307/2951599) explain how innovation sustains growth by replacing older technologies. EthosGPT adds a way to study how perceived priorities influence two decisions. Funders divide resources between innovation and worker assistance, then divide innovation funding between research hiring subsidies and joint research. Firms choose how many researchers to hire. As inventions replace old technologies, workers face different risks of displacement and recover at different rates.

**The open framework** lets researchers and communities change the questions, the model, the funding rule or the protections workers receive. You can test which conclusions survive each change. The comparison of two AI releases provides one example.

**Luyao Zhang** · Social Science Division and Digital Innovation Research Center, Duke Kunshan University  
[How to cite](CITATION.cff) · [Research and asset credits](THIRD_PARTY.md) · [Mobile illustration](assets/hero/hero-mobile.svg)

## Try a funding decision

**In 3D** · Choose **Play story** in the English or Chinese [interactive experiment](space/README.md). Why might a better estimate of local values leave more workers without support? Rotate the campus and follow one fictional community from two advisers’ estimates to research hiring, joint projects and retraining. Pause the paths of the two groups. Try to preserve the updated growth rate while limiting each group’s long-run burden. Then change how you measure cooperation.

[![The EthosGPT experiment in Harbor. The three districts represent research hiring, joint research and worker assistance. Long-run outcomes compare technology growth and both groups of workers in transition.](assets/hero/space-preview.jpg)](space/README.md)

[Run the 3D experiment locally](REPRODUCIBILITY.md#run-the-3d-experiment) · [Space deployment status](https://github.com/EthosGPT/TAIG2026-replication/actions/workflows/space.yml)

**In a browser** · Download [EthosGPT-Lab.html](EthosGPT-Lab.html) with **Download raw file** and open it locally. Select English or 中文. Start in Harbor, a fictional community. Compare the old and new advisers, then try **Fit** and **Gain**. Does the plan that best reflects the funder’s priorities also give the best outcomes for workers? The simulator makes no network requests.

**In Colab** · Open the [beginner notebook](tutorial/EthosGPT-Plot-by-Plot.ipynb) and select **Runtime → Run all**. It teaches the analysis one chart at a time and exports 25 graphics in PNG, SVG and PDF. The default lesson uses artificial profiles. Use local Jupyter for the paper’s data.

**In Python** · From a checkout with Python 3.12, run the Harbor example and checks without research data or an API key.

```sh
python -m pip install -r requirements.txt
make verify
```

The three percentages divide one fund. They say nothing about national spending levels. Growth measures expected log technology improvement. A group’s burden measures the share of workers still in transition. A smaller gap can coexist with a heavier burden for both groups.

## What did the study find?

The findings below come from the paper’s weighted survey comparison and conditional simulations. The synthetic lesson illustrates the method separately.

| Question | Method and evidence | What the comparison tells us |
|---|---|---|
| **Whose views does AI represent?** | [Figure 2](figures/previews/Print-2.png) · Compare two releases on six World Values Survey items in each of 64 societies. | Mean category-share error falls in 41 societies and rises in 23. The result depends on which views enter the evaluation. |
| **How could a model update change creative destruction?** | [Figure 1](figures/previews/Print-1.svg) · [Figure 3, panels C–F](figures/previews/Print-3-Mechanism.png) · Change the advice while holding the resource constraint and economic parameters fixed. | In 24 of the 41 profiles with less error, simulated innovation accelerates, both groups’ burdens increase and the gap widens. |
| **Can a fund sustain innovation while protecting both groups?** | [Figure 4](figures/previews/Print-4.png) · [Figure 5](figures/previews/Print-5.png) · Change the funding rule, enforce two burden limits and vary the cooperation indicator. | One reallocation preserves the newer growth rate and meets both limits in the Kenya example. Excluding Q121 changes the direction of movement relative to the frontier in 14 of 64 profiles. |

**Why Kenya?** After comparing all 64 profiles we selected a case with the third-smallest absolute change in category error and the largest simulated widening of the burden gap. It illustrates a tension that an average can hide. The exercise does not estimate Kenyan policy, labor outcomes or national growth.

[Compare the original growth mechanism and our extension](figures/previews/comparison.svg) · [Derive Fit and Gain](MODEL.md#how-fit-and-gain-differ) · [Inspect each result](RESULTS.md)

## Rebuild the paper locally

The public checkout contains the model, evaluation methods, figure sources, paper previews and synthetic examples. Obtain the [survey and archived predictions](DATA_LICENSE.md) separately. Keep inputs outside Git. This command creates a **new** private directory and checks the published results.

```sh
python -B reproduce.py --wvs ../private/WVS7.zip --archive ../private/predictions --out ../study
```

| Stage | Code | Local output under `../study/` |
|---|---|---|
| Weight survey responses and average archived predictions | [Archive reader](adapter/archive.py) · [Scoring](adapter/rebuild_pairs.py) | `input/paired.csv` |
| Compare accuracy and representation | [Survey audit](validate/audit.py) | `results/audit.json` |
| Trace spending, hiring, innovation and transitions | [Allocation rule](src/allocations.py) · [Growth model](src/mechanism.py) · [Across societies](src/transfer.py) | `results/all64.csv` |
| Test alternative plans, paths and indicators | [Economic simulations](src/economy.py) · [Independent solver](validate/check64.py) | `results/scenarios.csv`, `paths.csv`, `weights.csv` |
| Regenerate the five complete figures | Install [graphics tools](figures/README.md#build) and add `--figures` | `figures/output/` and `figures/EthosGPT-Galleries.drawio` |

Load the reconstructed `input/paired.csv` in the offline simulator to enable the 64 study profiles. Follow the [local notebook instructions](REPRODUCIBILITY.md#local-notebook) for the 25 plots. Replaying previous predictions requires no new model calls. New calls would answer a different question.

## Where can others take the framework?

- **Community researchers** can test a locally chosen measure of cooperation in place of attitudes toward immigration. [Question wording and uncertainty](AUDIT.md) matter for interpretation.
- **AI evaluators** can hold the questions and decision rule fixed across releases and compare both errors and decisions.
- **Growth researchers** can change the returns to collaboration or introduce [cross-border flows](MODEL.md#connecting-economies) of technology, workers and capital.
- **Funders and worker representatives** can negotiate a separate burden limit for each group, then compare feasible allocations with both limits in place.

Research related to [SDG 8](https://sdgs.un.org/goals/goal8) could compare simulated gains with productivity and reemployment after an investment. For [SDG 10](https://sdgs.un.org/goals/goal10), workers could identify groups that miss out on assistance. Both questions require additional evidence from workplaces and communities.

[Machine-readable results](results-index.json) · [Verification and limits](REPRODUCIBILITY.md#checks) · [Report a correction](CONTRIBUTING.md)
