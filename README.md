# Healthcare Utilization and Billing Analysis

An R analysis of 55,500 **synthetic** patient encounters (May 2019 to May 2024). It asks whether
condition, insurer, admission type, age or length of stay explain billing, and whether they can
predict an abnormal test result.

**[Open the interactive report](https://duythuccao.github.io/healthcare-data-analysis/report.html)**

## Answer

**Almost nothing in this data set explains billing or test results.** The value of the project is in
testing each claim and reporting a null result clearly, not in finding cost drivers.

| Question | Result on 55,392 cleaned encounters |
|---|---|
| What is a typical bill? | Median $25,574, mean $25,590. The distribution is symmetric (skewness 0.00), with no long tail of costly cases |
| Do emergency admissions cost more? | No. Medians: elective $25,691, urgent $25,602, emergency $25,445 (Kruskal-Wallis p = 0.74) |
| Do conditions differ in billing? | Barely. Medians run from $24,991 (cancer) to $26,167 (obesity), p = 0.051 |
| Does billing rise with age or length of stay? | No. r = -0.004 (p = 0.38) for age and r = -0.006 (p = 0.19) for length of stay |
| Is admission type related to condition? | Chi-square 18.57, df = 10, p = 0.046, but the effect is negligible (Cramer's V = 0.013) |
| How much billing variance does a regression explain? | R-squared 0.0003, overall p = 0.25 |

### Predicting an abnormal test result

| Model (5-fold cross-validation) | ROC AUC | Accuracy |
|---|---:|---:|
| Logistic regression | about 0.50 | about 67% |
| Random forest, tuned | about 0.52 | about 67% |

An AUC of 0.50 is a coin flip. The 67% accuracy is not a success either: about 66% of results are not
abnormal, so a rule that always answers "not abnormal" does as well.

> **Correction, December 2026.** An earlier version of this page reported emergency admissions as more
> expensive, a right-skewed billing distribution, older Medicare patients and a chi-square p-value
> below 0.001. None of these hold in the data, and the rendered report never showed them. The page now
> matches the report.

## Method

1. **Cleaning.** Standardized names, parsed dates, removed 108 records with non-positive billing.
2. **Features.** Age groups, length-of-stay bands, billing quartiles, admission weekday.
3. **Exploration.** Summary tables and interactive plots by condition, insurer and admission type.
4. **Tests.** Chi-square, correlation, multivariable linear regression.
5. **Prediction.** `tidymodels` pipeline with a stratified 75/25 split, SMOTE, logistic regression and
   a `ranger` random forest.

Names, doctors, hospitals and room numbers are left out of every table and model, even though the
records are synthetic.

## Limitations

- The records are synthetic, so nothing here describes real patients, hospitals or insurers.
- The file contains 534 exact duplicate rows. They were not removed.
- Several tests were run without a correction for multiple testing. The chi-square result would not
  survive one.

## Run it

```r
install.packages(c("tidyverse", "tidymodels", "janitor", "lubridate", "plotly", "DT",
                   "knitr", "rmarkdown", "kableExtra", "ranger", "themis", "vip"))
rmarkdown::render("analysis/Healthcare-Data-Analysis.Rmd")
rmarkdown::render("analysis/Healthcare-Data-Analysis-ML.Rmd")
```

## Repository

```text
analysis/Healthcare-Data-Analysis.Rmd       exploration and tests
analysis/Healthcare-Data-Analysis-ML.Rmd    classification models
data/healthcare_prediction_dataset.csv      synthetic records
docs/                                       web page and rendered report
```

## License

MIT
