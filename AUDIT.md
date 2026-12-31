# How the survey comparison works

A model can get the average answer right while missing disagreement within a society. EthosGPT compares the **shares** of responses before reducing each item to a score for the funding simulation.

The [survey adapter](adapter/rebuild_pairs.py) matches 95,030 respondents in 64 societies and 561,318 valid item answers. The six items cover personal agency (Q48), science (Q159), trust (Q57), immigration (Q121), income equality (Q106) and individual responsibility (Q108). Venezuela lacks Q159 and Uruguay lacks the model predictions. The reference uses positive responses and the original W_WEIGHT within each society and item. The denominator can change by item.

The prediction protocol used the same English prompts for GPT-5.5 and GPT-5.6 Sol, with low reasoning effort, no tools and no survey shares. The archive contains five valid predictions per society, item and release, after seven retries for the older and three for the newer release. The [reader](adapter/archive.py) uses the accepted predictions. The reproduction does not rerun the collection protocol.

- **TVD** is half the sum of absolute category-share differences. It measures how much probability would have to move.
- **W1** averages absolute cumulative-share differences over the ordered cut points. It also considers how far probabilities move.
- **Signed score gap** is model minus survey after scaling category ranks from zero to one and reversing Q57 and Q106. The [funding rule](src/allocations.py) takes the directed scores as inputs. A loss value alone supplies no direction for policy.

The [audit](validate/audit.py) first averages over questions in each society, then averages equally across the 64 societies. A negative loss change means closer predictions. For each comparison, the 95% bias-corrected and accelerated bootstrap interval uses 20,000 paired society resamples in numeric code order with seed 20261005. Two-sided tests use 19,999 sign flips with seed 20261006 plus the observed statistic. Independent sign symmetry under the null is an assumption. Holm adjustment covers the two losses within each question set and a separate family of 12 question-level losses. Signed-score intervals are descriptive.

Two archived prompts contain inconsistencies. Q106 refers to incentives and labels income differences. Q121 uses conflicting descriptions for one category. Omitting both changes the TVD estimate to −0.00338 with adjusted p = 0.0817. Omitting Q106 and Q108 instead tests the role of distribution. Varying the Q121 weight in the economic rule changes only the decision exercise. Prompts refer to 2017–2022, while the Indian sample includes 2023.

Uncertainty is conditional on the archived predictions and survey estimates. Regional or language dependence may affect the intervals. The procedure does not measure survey-design or generation uncertainty. Rephrasing or translating an item requires a new study.
