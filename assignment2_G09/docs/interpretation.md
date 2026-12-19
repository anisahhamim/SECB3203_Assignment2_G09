# Interpretation - Expression Analysis Toolkit

Run the pipeline on YOUR data first (python src/a2_expression.py data results) and answer from YOUR numbers.
Write in your own words. Short, precise answers (3 to 6 sentences each) are better than long ones.
This file is marked by the lecturer. Group ID: G09

## 1. What the cleaning did

Based on the cleaning log:
- rows_in = 41
- nrows_out = 39
- duplicates_removed = 1
- missing_filled = 1
<br><br>The cleaning decision that could change the results most is when we drop a row for one negative value. For example, Sample S34 was removed because of a single negative gene_A value, and this also threw away its valid gene_B and gene_D values, leaving 18 controls instead of 19. With fewer samples, losing a row like this could change the group's mean.

## 2. The cleaned expression table

Gene differs most between treated and control: gene_D
<br>The two means: 
- treated mean: 4.3952
- control mean: 7.6778
<br>Difference = treated mean - control mean
<br>Difference = -3.2826
<br><br>The batches are not perfectly balanced:
- B1: 8 controls and 6 treated
- B2: 5 controls and 8 treated
- B3: 5 controls and 7 treated
<br><br>Next I would compare treated and control samples within each batch, to see whether the differences between batches are real or just caused by the uneven number of treated and control samples.

## 3. The counts pipeline

The CPM filter kept 19 of 20 genes. Only gene_10 was removed, because its CPM never reached 15,000. We filter low-count genes before ranking because their counts are noisy, so a small change in a few reads can give a large fold change that is not reliable.
<br><br>Top three genes in ranking_counts.csv:
|rank|gene|log2_fold_change|t_stat|
|---|---|---|---|
|1|gene_05|1.7478|36.5522|
|2|gene_16|-0.1796|-6.5445|
|3|gene_15|-0.1568|-6.3388|

Q: Is the gene with the largest '|t|' also the gene with the largest fold change? Why can the two differ?
<br>A: Yes, gene_05 has both the largest '|t|' and the largest fold change. The two measures can still differ because the t-statistic also takes the spread within each group into account, so a small but consistent change can score higher than a bigger one.

## 4. A large fold change with few samples

The treated group looks different. But with only samples per group, this does not prove the treatment caused it.
<ol type="a">
  <li>A mean of 4 values is not very stable. One unusual sample can shift it a lot, so the fold change could easily be too big or too small.</li>
  <li>The t-statistic adds comparison of the difference between the groups to the spread inside each group.</li>
  <li>P-value and a correction for many genes are not in this toolkit is because the toolkit only ranks genes and is NumPy-only, so it does not turn t into a p-value or correct for testing many genes. This matters because without them, we cannot tell a real effect from chance. With 19 genes tested, some will look strong by luck, so we cannot call any gene significant.</li>
  <li>We will collect more samples, add a p-value and an FDR correction, and check the raw counts to make sure one sample is not driving the result.</li>
</ol>

## 5. Two tables, two answers

The cleaned expression table has 18 controls and 21 treated samples, while the counts table has only 4 per group. Thus, the expression ranking is more reliable because its means and standard deviations are more stable. The counts ranking is more fragile since one unusual sample can change a mean of 4 values, even though gene_05 has a very large t. The two tables also use different genes and scales, so their rankings should not be compared gene by gene.

## 6. Limits of this work

Data: Both tables are synthetic, and the counts table has only 8 samples.
<br>Method: Genes are ranked only by Welch t and fold change, with no p-values, no FDR correction and no batch adjustment. The counts table's control/treated labels are assigned by column position.
<br>Code: Cleaning removes a whole row for one negative value and fills gaps with the median, which are simple choices.
<br>A reviewer should NOT conclude that gene_05 or gene_D is a proven treatment effect or a real biomarker from these results.
