---
title: EthosGPT
emoji: 🌐
colorFrom: blue
colorTo: green
sdk: static
app_file: index.html
pinned: false
license: mit
short_description: How AI advice shapes innovation and worker support
tags:
  - economics
  - simulation
  - ai-evaluation
  - creative-destruction
---

# EthosGPT · Whose values guide technological change?

[**Open the interactive experiment**](https://huggingface.co/spaces/zlysunshine/EthosGPT) · [Animated walkthrough](https://github.com/EthosGPT/TAIG2026-replication#try-a-funding-decision) · [Paper (arXiv v2, revised 31 December 2026)](https://arxiv.org/abs/2504.09861v2)

You manage a community fund. New machines can improve productivity while displacing workers. How much would you invest in innovation, and how much would you reserve for retraining? Ask two fictional AI advisers what residents value. The residents stay the same, but the advice can change. Explore in English or 中文.

[![Zenodo software DOI for EthosGPT v1.0.0](https://zenodo.org/badge/DOI/10.5281/zenodo.25845352.svg)](https://doi.org/10.5281/zenodo.25845352)

**Cite the software.** Luyao Zhang. *EthosGPT: Whose Values Guide Technological Change? Cultural Representation, Language-Model Updates, and Creative Destruction*. [Version 1.0.0](https://github.com/EthosGPT/TAIG2026-replication/releases/tag/v1.0.0). Zenodo. [10.5281/zenodo.25845352](https://doi.org/10.5281/zenodo.25845352) · [All versions](https://doi.org/10.5281/zenodo.25845351)

## Start with one question

Select **Start with Harbor** for a 44-second tour at normal speed. Pause or use **Next** to move at your own pace. With reduced motion enabled, advance manually. Try to match the updated growth rate while keeping each group’s long-run burden at or below its earlier level.

| Fictional community | What changes when you switch to Updated AI at default settings? |
|---|---|
| Harbor | The estimates improve. Aid falls, innovation speeds up and a larger share of each worker group remains in transition. |
| Meadow | The estimates also improve. Aid rises, innovation slows and both burdens fall. |
| Summit | The estimates worsen. Aid rises and both burdens still fall. |

We chose contrasting examples to ask whether better predictions lead to better decisions. The names have no geographic meaning. The three examples represent possible outcomes under one rule, with no claim about their frequency in real communities.

## Follow the money

1. Compare **Survey**, **Earlier AI** and **Updated AI**. Six scores describe opportunity, coordination and distribution. The funding rule turns the three priorities into shares of one fund.
2. Try two choices. Set the innovation share to 80% and the hiring share within innovation to 75%. The resulting split is 60% for hiring subsidies, 20% for joint research and 20% for worker assistance. Drag the scene or use the arrow keys. Tap a district or activate its label to inspect the mechanism. **Home** restores the view.
3. Read **Figure 1 in action**. Mint marks the cultural inputs. Blue shows how research, patent profits and replacement interact in Aghion and Howitt’s model. Gold shows the added decisions and worker transitions. Expand the equations to check each step.
4. Compare **efficiency** (log technology growth per unit of model time) with **equity** (the share of each group still in transition and the gap between groups). In Harbor, **Fit protections** enforces two separate long-run limits. Scrub the timeline to check temporary costs. A disabled Fit button means the solver has no verified Fit plan for the current settings.
5. **Try Gain** applies a fixed 49% / 17% / 34% split. Under **Growth frontier**, compare attainable outcomes. Under **Cultural values**, test whether the results change when trust alone measures cooperation. **Export plans** saves the comparison on your device.

## What the demonstration measures

The illuminated arcs show shares of the fund. The buildings and bridge lights are illustrative. The browser calculates outcomes from the [research model](https://github.com/EthosGPT/TAIG2026-replication/blob/main/MODEL.md). The demo compares the mean absolute error across six synthetic scores. The paper compares full response distributions in 64 societies. No survey records, archived predictions, external model calls, uploads or model weights enter the demo.

**Luyao Zhang**, Duke Kunshan University. [EthosGPT on arXiv](https://arxiv.org/abs/2504.09861) · [Source and empirical reproduction](https://github.com/EthosGPT/TAIG2026-replication) · [Model and assumptions](https://github.com/EthosGPT/TAIG2026-replication/blob/main/MODEL.md) · [Data access and reuse](https://github.com/EthosGPT/TAIG2026-replication/blob/main/DATA_LICENSE.md).

The code and original 3D scene in this Space are distributed under the [MIT license](LICENSE). The empirical study requires separate access to its inputs.
