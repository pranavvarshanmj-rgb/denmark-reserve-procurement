STEP 94
CALENDAR-CONDITIONED DEPENDENCE ROBUSTNESS

Research country
Denmark

Electricity bidding zones
DK1 and DK2

Research objective
Examine whether reserve procurement differences persist
after preserving calendar month and hour-of-day forecast
error distributions.

Required original research archives
Research_Part_03_Stochastic_Scenarios.zip
Research_Part_04_Stochastic_Optimisation.zip
Research_Part_05_Out_of_Sample_Economic_Evaluation.zip

Required computational notebook
06_Denmark_Robustness_and_Data_Quality.ipynb

Training sample
2015-2018

Historical evaluation sample
2019

Experimental specifications
1. Joint empirical
2. Unrestricted permutation
3. Calendar-conditioned permutation

Calendar construction
Europe/Copenhagen local time.
Twelve months and twenty-four hours.
288 calendar combinations.

Permutation design
DK1 forecast errors remain fixed.
DK2 forecast errors are reassigned within calendar groups.
100 calendar-conditioned replications per training sample.

Robustness configurations
R01 - Full training and full evaluation
R02 - Full training and unflagged evaluation
R03 - Unflagged training and full evaluation
R04 - Unflagged training and unflagged evaluation

Principal research outputs
Table 62 - Individual historical policy evaluations
Table 63 - Consolidated calendar robustness results
Figure 15 - Reserve procurement differences

Computational coverage
402 statistical evaluations
402 stochastic optimisation problems
804 historical policy evaluations
7,038,618 policy-hour evaluations

Interpretation
Negative economic differences indicate lower modelled
system costs relative to the joint empirical reference.

Positive emergency differences indicate additional
modelled emergency balancing energy.

Permutation frequencies describe variation across
randomised training scenarios.

NA entries in reference-policy directional frequency
columns are intentional.

Reproduction instructions
Retain the original input archives and computational
notebook alongside this results archive.
Execute the notebook in chronological cell order.
Software versions, parameters and input checksums
are recorded in the research metadata file.

This archive contains research outputs and supporting
data. The computational notebook and original source
archives are maintained separately.