# Data access and reuse

The [MIT license](LICENSE) covers the authors’ software and accompanying software documentation. No blanket license is granted for survey materials, archived predictions, third-party artwork or empirical figures. Synthetic examples are included in the software. See the [asset credits](THIRD_PARTY.md) for separate notices.

## 1. Survey

Obtain the **WVS Wave 7 cross-national CSV ZIP, version 6.0.0** through the [World Values Survey Association](https://www.worldvaluessurvey.org/WVSDocumentationWV7.jsp). Register directly and follow the [conditions of use](https://www.worldvaluessurvey.org/AJDownloadLicense.jsp), including non-profit use, attribution, provision of publication references to WVSA and limits on redistribution of the data files. Confirm any additional rights needed for your use. Retain the original ZIP bytes and rename a local copy to `../private/WVS7.zip`. A newer release or a repacked ZIP will fail the exact study check.

C. Haerpfer, R. Inglehart, A. Moreno, C. Welzel, K. Kizilova, J. Diez-Medrano, M. Lagos, P. Norris, E. Ponarin and B. Puranen, eds. (2024). [World Values Survey Wave 7 (2017–2022) Cross-National Data-Set WVS7v6.0.0](https://doi.org/10.14281/18241.24). World Values Survey Association.

The [master questionnaire](https://access.gesis.org/dbk/69555) documents the items. The [cultural map](https://www.worldvaluessurvey.org/WVSNewsShow.jsp?ID=467) provides context for the descriptive group labels. The country roster identifies the study sample. Its labels do not describe every resident or constitute a classification of individuals.

## 2. Archived model predictions

The authors collected 3,840 English-language predictions on 2 September 2026. For an exact replay, obtain only the two files listed below from the [authors’ frozen prediction archive](https://github.com/sunshineluyao/EthosGPT-v2/tree/4ce0359ef6b9b6045b1a7f439a407f8429837fd9/experiments/gpt55_gpt56_64country/outputs) if permitted. See the [archive notice](https://github.com/sunshineluyao/EthosGPT-v2/blob/4ce0359ef6b9b6045b1a7f439a407f8429837fd9/DATA_LICENSE.md). Use **Download raw file**. Keep the original filenames and bytes under `../private/predictions/`.

| Label | Archived response file | Accepted predictions |
|---|---|---|
| GPT-5.5 | `gpt-5.5_scores.jsonl` | 1,920 |
| GPT-5.6 Sol | `gpt-5.6-sol_scores.jsonl` | 1,920 |

The [local reader](adapter/archive.py) checks the original file hashes, countries, questions, release labels, generation numbers, categories and probability vectors. It averages the five predictions in each cell. Service identifiers are excluded from the analysis. The authors’ archive is a separate resource. Access to it confers no additional redistribution rights. Confirm institutional, provider and source permissions for any further use.

Researchers with an authorized copy of the exact 768 mean category vectors may use `--means` instead. Mean vectors suffice for the study calculations but cannot verify individual generations, retries or original wording. If neither source is available, the synthetic tutorial remains usable. Please contact the corresponding author about access rather than substituting new predictions.

## 3. Keep derived data local

Licensed inputs, private working directories and notebook outputs must stay outside the public checkout. One normalized mean can encode both category proportions of a binary item such as Q57. A signed error paired with a model score can also recover the survey mean. The release therefore omits the full score tables and the detailed data panels from the Figure 3 preview. The offline HTML imports the verified table locally. Do not upload private inputs to Colab, issues, CI, or GitHub.

The [reproduction guide](REPRODUCIBILITY.md) explains each supported route and the evidence it checks. Private use and permission to redistribute should be assessed separately.
