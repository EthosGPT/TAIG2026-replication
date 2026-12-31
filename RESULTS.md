# From publication claims to checks

[Rebuild the study](REPRODUCIBILITY.md#reconstruct-the-study) once. Paths below refer to the new local study folder. [Machine-readable result map](results-index.json) · [Model](MODEL.md) · [Five figures](figures/README.md)

| ID | Question and evidence | Local calculation and output | Interpretation |
|---|---|---|---|
| R1 | Does the update improve representation? Mean TVD changes by −0.00378, with a 95% interval of [−0.00693, −0.00049]. Error falls in 41 societies and rises in 23. | [Audit](validate/audit.py) → `results/audit.json` and `results/item_loss_comparisons.csv` | W1 changes by −0.00091 [−0.00322, +0.00147]. An improvement in one measure need not generalize to another. |
| R2 | Can an update accelerate innovation and increase transition burdens? In 24 of the 41 cases with lower error, growth, both burdens and their gap rise. | [Transfer](src/transfer.py) → `results/all64.csv`. Count rows with negative delta_TVD and positive growth_change, groupA_change, groupB_change and gap_change. | The comparison varies the advice and holds the allocation rule fixed. It simulates a possible mechanism. |
| R3 | Does the choice of indicator matter? Excluding Q121 reverses 14 comparisons. | [Independent solver](validate/check64.py) → check the signs of dist_change and dist_change_no121 in `results/all64.csv`. | The fund relies on trust alone. The six-item audit stays fixed. |
| R4 | Can the same fund preserve growth and protect both groups? Fit meets both ceilings. Gain improves all three economic outcomes relative to Fit and the two AI plans. | [Derivation](MODEL.md#how-fit-and-gain-differ) · [Certificate](validate/allocations.py) → `results/scenarios.csv`, `items.csv`, `weights.csv` | The Kenya case was selected after observing the results. Neither alternative reaches the economic frontier. |
| R5 | Which comparisons survive a change of horizon or a minimum joint-research share? | [Dynamics](src/economy.py) → `results/paths.csv`, `results/floors.csv`, `results/frontier.csv` | Both groups start at 8% in transition. Time is measured in model units. |

The study evaluates two archived AI releases and a stated allocation rule. It does not identify a causal effect of AI advice on national economic growth or measure realized progress toward the SDGs.
