# From survey answers to the costs of innovation

A funder weighing investment against worker support might consult an AI adviser. Follow a prediction through the two budget decisions, then compare the rate of technological change with each worker group’s risk of remaining in transition.

[![Figure 1. Survey answers and AI estimates feed three priorities. A shared fund supports research hiring, joint projects and worker transitions. The model tracks quality growth and transition burdens.](previews/Print-1.svg)](previews/Print-1.png)

[Compare the original mechanism and the extension side by side](previews/comparison.svg). Blue traces the cycle of innovation, patent replacement and incentives to undertake research. Orange identifies the institutional decisions and worker outcomes added by EthosGPT. The drawings interpret the linear case in [Aghion and Howitt (1992)](https://doi.org/10.2307/2951599).

## Read the figures

| Figure | Question | What to look for |
|---|---|---|
| [1 · Framework](previews/Print-1.png) | How can a model update affect investment? | Hold survey answers fixed and change what the adviser predicts. |
| [2 · Representation](previews/Print-2.png) | Whose views are represented more accurately? | Compare the two error measures, then change how the six questions are weighted. |
| [3 · Transmission, panels C–F](previews/Print-3-Mechanism.png) | How does the fund respond? | Follow changes in the innovation and aid shares through firms’ hiring and workers’ transitions. |
| [4 · Redesign](previews/Print-4.png) | Can a different allocation protect both groups? | Compare growth, each group’s burden and the effect of changing the weight on immigration attitudes. |
| [5 · Implications](previews/Print-5.png) | Which findings should different stakeholders check? | Compare Kenya with the other profiles and examine how changes unfold over model time. |

The previews show the paper’s results. Figure 3’s preview omits the detailed survey and prediction table and the associated priorities. An authorized local run generates every panel, including 3A–B. Kenya illustrates an unusually large simulated increase in the burden gap despite a small change in average prediction error. The simulation makes no population-wide claim about workers in Kenya.

**Reading the labels.** WVS denotes weighted World Values Survey responses. 5.5 and 5.6 refer to GPT-5.5 and GPT-5.6 Sol. TVD measures differences in category shares. W1 also accounts for category order. An asterisk flags a mismatch in question wording. The abbreviations Hi and Lo distinguish hypothetical groups at higher and lower risk. A burden records the share of that group still in transition. Differences in shares are measured in percentage points (pp).

**Fit** best reflects GPT-5.6 Sol priorities subject to a growth floor at the newer release’s rate and separate burden ceilings at the older release’s levels. **Gain** illustrates an alternative with 49% of the fund for hiring subsidies, 17% for joint research and 34% for aid. See the [economic model](../MODEL.md) for the assumed response to each expenditure.

## Build

### Start without research data

The [beginner notebook](../tutorial/EthosGPT-Plot-by-Plot.ipynb) teaches the plots separately with artificial inputs. To draw the paper’s conceptual Figure 1 from repository code, use Python 3.12 and run the following commands from the repository root.

```sh
python -m pip install -r requirements-figures.txt
bash figures/render.sh --framework
python -B figures/src/check_previews.py
```

Open `figures/output/Print-1.svg` or `figures/output/Print-1.pdf`. The source is [draw_framework.py](src/draw_framework.py). The check inspects the preview file list, PNG chunks, SVG references and map columns. Review visible content separately before sharing a replacement.

### Rebuild the study in a private directory

Follow the [data access guide](../DATA_LICENSE.md) to obtain the matching survey and prediction inputs. Use a new output directory outside the repository. The full layout additionally requires Bash, Liberation Serif, pdfLaTeX with standalone, newtx and xcolor, Inkscape and Poppler utilities. The reference build used Inkscape 1.4, Poppler 25.03.0 and TeX Live 2025 on Linux.

```sh
python -B reproduce.py --wvs ../private/WVS7.zip --archive ../private/predictions --out ../study --figures
```

If you already built the private study without the figures, run the following from the repository root.

```sh
cd ../study
bash figures/render.sh --data
```

The study build creates these files beneath the **private** `../study/figures/` directory.

| Local output | Purpose |
|---|---|
| `output/Print-{1..5}.pdf` and SVG | Manuscript layouts for the 122 mm text block |
| `output/Gallery-{1..5}.pdf` and SVG | Full figures for screen viewing |
| `EthosGPT-Figures.pdf` | All five galleries in one document |
| `comparison/` | Two views of the comparison with the original growth model |
| `EthosGPT-Galleries.drawio` | A supplementary comparison sheet and Figures 2–5 in movable groups with embedded plot and equation artwork |
| `layout.json`, `charts/`, `art/` | Panel placements, intermediate charts, annotation values, map data and diagrams |

For an optional pixel comparison, run `python -B figures/src/check_previews.py --compare` from the private study directory. It compares the rendered print PDFs to the five public previews, including just panels C–F for Figure 3. Differences in fonts or graphics software can change pixels. This visual comparison supplements the numerical checks in the main build.

**Keep these outputs local.** Editable documents, image metadata and temporary tables can contain precise survey or prediction values. Use the diagrams.net desktop application offline to edit the draw.io file. Save edits separately before rebuilding.

## Adapt the design

- [Map preparation](src/check_inputs.py) joins approximate projected [marker positions](art/geo/positions.csv) to the [society roster](../input/countries.csv) and local paired table. It computes new minus old TVD × 100 for each society and question. The [map renderer](art/geo/rebuild.py) separates nearby symbols and draws the item-weight triangle using 20,000 paired resamples and seed 20261005. The contour marks a pointwise 95% upper BCa confidence limit of zero.
- [Data plots](src/plots.py) use seed 2030 for regional bars with 20,000 percentile bootstrap draws. The script derives numerical annotations from the study inputs and checks whether Kenya still supports the published interpretation.
- [Budget and frontier surfaces](art/make_surfaces.py) use the common economic model. [Equation artwork](src/formula.py) uses newtx mathematics. [Composition](src/compose.py) assembles the galleries and editable diagram. [Print layout](src/print.py) reflows panels for the manuscript.
- For a new survey, model or economic assumption, revise the case selection, labels, fixed axis ranges and study-specific tests before interpreting new plots.

Map outlines use [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) public-domain geography. The twelve [Tabler icons](tabler/sources.json) carry the [Tabler MIT notice](tabler/LICENSE). See the [source and reuse notes](../THIRD_PARTY.md) for fonts, graphics and research credits.
