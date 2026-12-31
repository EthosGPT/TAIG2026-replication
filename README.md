# EthosGPT: Whose Values Guide Technological Change?

*Cultural Representation, Language-Model Updates, and Creative Destruction*

[![Open EthosGPT in Hugging Face Spaces](https://huggingface.co/datasets/huggingface/badges/resolve/main/open-in-hf-spaces-md.svg)](https://huggingface.co/spaces/zlysunshine/EthosGPT)
[![View the 44-second tour guide and animated previews](assets/buttons/guide.svg)](#try-a-funding-decision)
[![EthosGPT on arXiv, 2504.09861](assets/buttons/arxiv.svg)](https://arxiv.org/abs/2504.09861)
[![Open the plot-by-plot notebook in Google Colab](assets/buttons/colab.svg)](https://colab.research.google.com/github/EthosGPT/TAIG2026-replication/blob/main/tutorial/EthosGPT-Plot-by-Plot.ipynb)
[![Zenodo software DOI for EthosGPT v1.0.0](https://zenodo.org/badge/DOI/10.5281/zenodo.25845352.svg)](https://doi.org/10.5281/zenodo.25845352)

<picture>
  <source media="(max-width: 720px)" srcset="assets/hero/hero-mobile.svg">
  <img src="assets/hero/hero.svg" width="100%" alt="Public and private funders consult AI about local priorities. They weigh innovation investment against worker assistance. A model update reduced average prediction error in 41 of 64 societies. In 24 of those 41 simulations, innovation accelerated, both groups faced heavier transition burdens and the gap widened. Can funders keep the faster pace while protecting both groups?">
</picture>

[![Cite EthosGPT software](assets/buttons/cite.svg)](CITATION.cff)
[![Explore the five figures and sources](assets/buttons/figures.svg)](figures/README.md)
[![Reproduce the study](assets/buttons/reproduce.svg)](REPRODUCIBILITY.md)
[![Inspect the results and evidence](assets/buttons/results.svg)](RESULTS.md)
[![Read the data access and reuse terms](assets/buttons/data.svg)](DATA_LICENSE.md)
[![MIT license for the code](assets/buttons/code.svg)](LICENSE)
[![View live GitHub Actions checks for public examples](assets/buttons/checks.svg)](https://github.com/EthosGPT/TAIG2026-replication/actions/workflows/reproduction.yml)

**When a new machine displaces workers, how much should society invest in the next invention and how much in retraining?** A public agency, private investor or partnership may ask an AI adviser what local communities value. A model update can change the advice even if residents’ views stay the same.

[Philippe Aghion and Peter Howitt](https://doi.org/10.2307/2951599) explain how innovation sustains growth by replacing older technologies. EthosGPT adds a way to study how perceived priorities influence two decisions. Funders divide resources between innovation and worker assistance, then divide innovation funding between research hiring subsidies and joint research. Firms choose how many researchers to hire. As inventions replace old technologies, workers face different risks of displacement and recover at different rates.

**The open framework** lets researchers and communities change the questions, the model, the funding rule or the protections workers receive. You can test which conclusions survive each change. The comparison of two AI releases provides one example.

**Luyao Zhang** · Social Science Division and Digital Innovation Research Center, Duke Kunshan University  
[Citation file](CITATION.cff) · [Research and asset credits](THIRD_PARTY.md) · [Mobile illustration](assets/hero/hero-mobile.svg)

**Cite the software.** For the TAIG 2026 replication package, cite [EthosGPT v1.0.0](https://github.com/EthosGPT/TAIG2026-replication/releases/tag/v1.0.0) with the version DOI [10.5281/zenodo.25845352](https://doi.org/10.5281/zenodo.25845352). To reference the project across releases, use the [all-versions DOI 10.5281/zenodo.25845351](https://doi.org/10.5281/zenodo.25845351).

## Try a funding decision

[**Open the bilingual 3D experiment on Hugging Face**](https://huggingface.co/spaces/zlysunshine/EthosGPT) and choose **Start with Harbor**. You manage a community fund. Can you keep the faster pace of innovation without leaving a larger share of either group of workers in transition? The four scenes take 44 seconds at normal speed. Use **Next** for a self-paced tour.

| 1 · Split the fund | 2 · Follow the money |
|:---:|:---:|
| [![Earlier AI, Updated AI, a manual budget and Fit protections in Harbor](assets/hero/space-choices.gif)](https://huggingface.co/spaces/zlysunshine/EthosGPT) | [![Rotate Harbor to find hiring in mint, shared research in blue and worker assistance in gold](assets/hero/space-city.gif)](https://huggingface.co/spaces/zlysunshine/EthosGPT) |

**How to read the previews.** Each animation loops independently. Click either to open the Space, or [view the still image](assets/hero/space-preview.jpg).

1. **Compare advice.** Switch from **Earlier AI** to **Updated AI**. The residents’ six scores stay fixed. Only the adviser’s estimates change. Under the same funding rule, does more money go to worker assistance?
2. **Take control.** Set **Innovation share** to 80% and **Hiring within innovation** to 75%. Hiring receives 60% of the whole fund, joint research 20% and worker assistance 20%. Drag to rotate. Tap a district or its label to see how spending affects hiring, research productivity or workers’ return to work.
3. **Test a safeguard.** Select **Fit protections** in Harbor. Compare technology growth with Updated AI and each group’s long-run burden with Earlier AI. Open **Worker transitions** to see whether the groups face a temporary increase along the way.
4. **Challenge the assumptions.** Follow the interactive [Figure 1](figures/previews/Print-1.svg) from six scores to efficiency and equity. Under **Cultural values**, reduce the weight on immigration attitudes to zero. Does using trust alone change your conclusion?

**Why three communities?** In Harbor and Meadow the updated adviser gets closer to the mock survey, yet assistance falls in Harbor and rises in Meadow. In Summit the adviser gets less accurate while both groups’ burdens fall. The fictional cases illustrate how accuracy and decisions can diverge. They tell us nothing about how common each outcome is. The [paper’s 64-society comparison](#what-did-the-study-find) uses separate evidence.

[Space guide and model assumptions](space/README.md) · [Run locally](REPRODUCIBILITY.md#run-the-3d-experiment) · [Offline simulator](https://raw.githubusercontent.com/EthosGPT/TAIG2026-replication/main/EthosGPT-Lab.html) · [Deployment and live checks](https://github.com/EthosGPT/TAIG2026-replication/actions/workflows/space.yml)

### Other ways to explore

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
