# Reproduction guide

Start with the question you want to answer. To see how a funding rule works, use the fictional Harbor example. To check the paper’s findings, obtain the original inputs independently and run the local study. No path calls a model API.

## Quick check

Python 3.12 on Linux is the reference environment. A CPU is sufficient. Use a virtual environment with ordinary Python assertions enabled. From the repository root run

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make verify
```

This command checks file integrity and the public data boundary, exercises a fictional survey and forecasts, simulates three sources of advice and two alternative plans, and runs the regression tests. On systems without Make, run `python -B validate/release.py`, `python -B demo.py`, `python -B adapter/synthetic_test.py` and `python -B -m unittest discover -s tests -v`. The standalone HTML runs without Python.

## Run the 3D experiment

Use the [public Space](https://huggingface.co/spaces/zlysunshine/EthosGPT) or open [space/index.html](space/index.html) from a local checkout, keeping the files in [space/](space/README.md) together. You can also serve the application locally and visit [localhost](http://127.0.0.1:7860).

```sh
python -m http.server 7860 --bind 127.0.0.1 --directory space
```

Select **Start with Harbor** to play the four chapters. See the [guided exercise](README.md#try-a-funding-decision) for the controls and the [Space card](space/README.md) for the three scenarios. Hold residents’ survey scores fixed and change the adviser. The display compares average absolute differences across six synthetic scores. The empirical paper compares full response distributions. Fit protects long-run outcomes within the model. Scrubbing a transition path can reveal temporary increases. Changing the immigration weight changes the cooperation rule while preserving all six scores. An unavailable Fit indicates an uncertified solution.

With the Python requirements above and Node.js 22 or later, compare the [browser calculations](space/engine.js) with the [Python model](src/mechanism.py). Run the extra deployment checks locally without credentials. The optional browser test uses Playwright and Chromium.

```sh
python -B tests/check_engine.py space/engine.js
python -m pip install PyYAML==6.0.3
python -B scripts/deploy_space.py
python -B scripts/test_deploy_space.py
python -m pip install playwright
python -m playwright install chromium
python -B tests/check_space_ui.py
```

To check a matching **published** version against your checkout, run `python -B tests/check_live_space.py` after installing Chromium as above. To test a local server instead, run `python -B tests/check_live_space.py http://127.0.0.1:7860/index.html`. The test checks asset identity, 56 plans, 201 frontier points and 19 time paths against Python, then exercises funding decisions, the six model panels, 3D controls, playback and the Chinese mobile layout. It requires no login.

The [publication workflow](.github/workflows/space.yml) runs when relevant files change on the main branch or a maintainer selects **Run workflow**. It checks the public file manifest, the computations and the seven static files before using the repository secret `HF_TOKEN` scoped to [zlysunshine/EthosGPT](https://huggingface.co/spaces/zlysunshine/EthosGPT). A skipped deploy job means the workflow did not publish an update. Only the static application is sent. The workflow checks the destination, reads back the file hashes and tests the served assets when the Space is public. A separate Chromium job checks the deployed app without credentials.

## Reconstruct the study

1. Read the [source terms and file list](DATA_LICENSE.md). Keep the original authorized files outside the checkout. Place the WVS Wave 7 v6.0.0 CSV ZIP at `../private/WVS7.zip` and the two archived prediction files in `../private/predictions/`.
2. Choose a **new** directory beside the checkout for output. The parent must already exist. Use a local, non-synced directory. The study creates sensitive derived tables.
3. Run the following command. It verifies the source bytes and never downloads, publishes or replaces the supplied files.

```sh
python -B reproduce.py --wvs ../private/WVS7.zip --archive ../private/predictions --out ../study
```

The [loader](adapter/archive.py) constructs 768 mean model vectors temporarily and checks their digest. The [comparison](adapter/rebuild_pairs.py) reconstructs weighted shares, scores and distances in memory. The [audit](AUDIT.md) and [economic model](MODEL.md) then generate seven checked tables. See the [evidence index](RESULTS.md) for individual results.

**Two alternative entry points.** Provide the exact approved model means with `--means ../private/means.csv` instead of `--archive ../private/predictions`. Or replay the downstream calculations from an authorized prior run using `python -B reproduce.py --paired ../study/input/paired.csv --out ../replay`. The second path skips the survey and model aggregation step. [Study hashes](adapter/study.sha256) pin all supported files. The low-level adapter also supports private diagnostic comparisons. The full study always requires a matching hash.

**Last step for the paper figures.** Install [graphics dependencies](figures/README.md#build) and add `--figures` to the first command, or run the two commands below after building the tables.

```sh
python -m pip install -r requirements-figures.txt
(cd ../study && bash figures/render.sh --data && python -B figures/src/check_previews.py --compare)
```

The print and gallery figures, editable diagram, map and all intermediate tables stay in the separate directory. The standalone Figure 1 build also works without survey or model data. The reference setup uses system fonts, TeX, Inkscape and Poppler. Rendering may vary slightly on different systems.

## Local notebook

The [beginner notebook](tutorial/EthosGPT-Plot-by-Plot.ipynb) starts with artificial data and produces 25 separate graphics in three formats. The fictitious profiles illustrate the method. They are independent of the Harbor teaching example.

For the paper plots, copy the notebook into a private local directory **outside** Git before running it. Install Jupyter and the graphics dependencies. Set `STUDY_PATH` in the first code cell to the absolute path to your reconstructed study directory. Alternatively, add `--tutorial-zip` during reconstruction and supply the path to the resulting `EthosGPT-study.zip`. The archive contains paired.csv, all64.csv and scenarios.csv. Keep the working notebook, ZIP and exports local. Study mode is disabled in Google Colab.

## Offline simulator

Open [EthosGPT-Lab.html](EthosGPT-Lab.html) locally. Start with Harbor, Meadow or Summit. To inspect the paper’s 64 profiles, choose **Load paired.csv** and select the verified `../study/input/paired.csv`. Switch languages or change the collaboration indicator. Clear the data to return to the fictional cases. No file is sent to a server. The HTML accepts only the exact study table. A file resaved by spreadsheet software may fail its integrity check.

| Display | Meaning | Local identifier |
|---|---|---|
| WVS, GPT-5.5, GPT-5.6 Sol | Source of the six directed scores | Same name |
| Fit | Best match to newer priorities with a growth floor and two earlier burden ceilings | C |
| Gain | Illustrative 49% hiring subsidies, 17% joint research and 34% aid | D |
| Hi, Lo | Groups with higher and lower exposure to displacement | A, B |

Growth is expected log quality improvement in percent per model time unit. A burden is a share of a group in transition, expressed as a percentage. The gap is Hi minus Lo in percentage points. Frontier distance uses all three steady-state outcomes scaled by their feasible ranges. Relative proximity alone does not establish a welfare improvement.

## Checks

The study adapter checks the exact input bytes and the 768-row result. Its SHA-256 is `7da2641bff02453570cacc57f1e83f034376dfa53068868d80e8a432b1cdc31b`. The [reference file](validate/reference.json) encodes each of seven tables as a single fingerprint of its column order, labels, row order and numbers rounded to six decimals. A fingerprint covers the whole table. It does not publish individual reference values. A separate solver verifies the direction of the changes under continuous frontier minimization, and the [allocation tests](validate/allocations.py) check the optimality conditions. The figure build can be compared with the public previews.

For offline browser testing, run the following after installing the browser. Omit both file arguments for a demo-only check.

```sh
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
python -B validate/browser.py --paired ../study/input/paired.csv --all64 ../study/results/all64.csv
```

A checksum error may indicate a different release, archive format or line endings. Obtain the exact originals. Keep experiments with other data separate and report them as new analyses. The full run needs ample space for a private working copy and the survey archive. A CPU with 4 GB of available memory is a reasonable starting point. Installation may require internet access. After setup, the scripts run offline.

## What can change?

The [allocation function](src/allocations.py) maps six scores to three priorities. The funding rule, the meaning of cooperation, resource limits, displacement risks and research technology are all open to challenge. The Fit certificate is specific to a binding-capacity case. A change in parameters may require a new optimization and a different frontier. Neither the simulator nor the archive can establish how actual funders use AI, or how workers respond to a policy.
