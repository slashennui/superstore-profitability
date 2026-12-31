# When does a sale lose money?

**[Open the interactive project](https://slashennui.github.io/superstore-profitability/)** · [Jupyter notebook](Superstore.ipynb) · [Python script](original_analysis.py)

**Which sales deserve a second look at checkout?** I compared a simple discount rule with a decision tree using 9,994 receipt lines from 5,009 Superstore orders. Staff have limited time, and rejecting a sale can cost the store money. **356 of 1,871 losing lines (19.0%) were on orders that earned a profit overall.**

**What I found.** Give each method the same 331 reviews, about 10% of the lines in 2017. With ties settled at random, the tree would flag an average of **&#36;37,478** in recorded losses, versus **&#36;34,972** for the discount rule. That’s about **&#36;2,506 more** for the same number of checks. At 14% the gap narrows to about **&#36;105**. The records cannot tell us how much a review would prevent.

**What I’d test.** Have someone check the whole receipt before acting on a warning. Count staff time and measure profit per checkout attempt, including zero sales when customers walk away.

[**Explore the interactive chart**](https://slashennui.github.io/superstore-profitability/#overview) · [How the comparison works](https://slashennui.github.io/superstore-profitability/#capacity) · [What could be at risk if a customer walks away?](https://slashennui.github.io/superstore-profitability/#stakes)

### One receipt to keep in mind

A customer buys two binders and five phones. The store loses **&#36;12.22** on the binders and earns **&#36;13.57** on the phones. Should a warning about one item stop the whole order?

## Choose where to start

- **[Start the guided lesson](https://slashennui.github.io/superstore-profitability/#origins)** if you’re new to data analysis. Follow one receipt through seven parts. Open the Python behind any calculation or choose **Show all lesson code**.
- **[Follow the original Python](https://slashennui.github.io/superstore-profitability/#process)** to see how the investigation unfolded. All 36 steps include the code and explanation, with saved outputs wherever the code produced them.

Each lesson part links to related Python steps. You can return from a step to the lesson without closing the code you opened. The [notebook](Superstore.ipynb) includes both versions, with the original analysis first.

## How the research question emerged

I started by comparing sales, profit and discounts across product groups. When I saw negative values in the profit plot, I counted the losses. The store was profitable overall, yet 18.7% of receipt lines lost money.

Binders brought that puzzle into focus. The group made money overall, but every line discounted by 70% or 80% lost money. **Could information available at checkout flag a likely loss before we knew the profit?** And when one item lost money, what happened to the rest of the order?

## Follow the original analysis

The [36-step walkthrough](https://slashennui.github.io/superstore-profitability/#process) includes every Python step from the first notebook, all 24 original charts and the intermediate results. Open any step to see its purpose, code, output and what it prompted me to check next. Choose **Expand all 36 steps** to read straight through.

| Steps | What I checked |
|---|---|
| [01–05](https://slashennui.github.io/superstore-profitability/#step-01) | Load the CSV, inspect the first rows, check missing values, duplicates and dates |
| [06–11](https://slashennui.github.io/superstore-profitability/#step-06) | Compare the full and zoomed plots, count losses and calculate margins |
| [12–17](https://slashennui.github.io/superstore-profitability/#step-12) | Compare discounts and product groups, including sample sizes and loss dollars |
| [18–22](https://slashennui.github.io/superstore-profitability/#step-18) | Follow the same ten Binder products, then check all Binders and Tables |
| [23–26](https://slashennui.github.io/superstore-profitability/#step-23) | Fit the first tree, compare it with the majority baseline and read the confusion matrices |
| [27–33](https://slashennui.github.io/superstore-profitability/#step-27) | Investigate missed losses and false alarms, then follow row 44 through the tree |
| [34–36](https://slashennui.github.io/superstore-profitability/#step-34) | Check earlier years and compare five cutoffs |

I inspected 2017 before going back to check 2015 and 2016. The walkthrough preserves that order. Step 2 accepts the Kaggle filename and shows only sales fields in the public preview. The other 35 Python cells retain their original code.

The [teaching version](https://slashennui.github.io/superstore-profitability/#first) starts again with the worked receipt. It adds whole-order comparisons, a discount-only rule, the cost of reviews and checks on small training groups. It presents earlier-year practice before the 2017 results.

## Four questions to try in class

1. **[Which sales would you check?](https://slashennui.github.io/superstore-profitability/#lab)** Move the warning cutoff from 50% to 25%. How many more losses did the tree find, and how many false alarms did it add?
2. **[How does a decision tree choose?](https://slashennui.github.io/superstore-profitability/#tree)** Follow four actual sales through the tree and see why a profitable pair of organisers triggered a warning.
3. **[Would the extra reviews pay for themselves?](https://slashennui.github.io/superstore-profitability/#cost)** Set a cost per review. See how much of the flagged loss a reviewer would have to prevent to cover the extra work.
4. **[Can a model catch more losses and still miss more money?](https://slashennui.github.io/superstore-profitability/#lesson-reversal)** See how one profitable sale of 12 credit card readers shaped the prediction for 13 tables.

## What the data showed

**296 profitable orders contained a losing line.** Across all four years, the file contains 5,009 orders. Checking a line and judging the entire receipt answer different questions.

**All 613 Binder lines at 70% or 80% off lost money.** Each location had just one observed Binder discount, so the sample cannot separate the effect of the discount from differences between places.

**The tree found more losing lines than a simple discount rule in all three years.** The dollar comparison changed from year to year.

| Year checked | Extra line reviews | Extra losing lines found | Change in loss dollars flagged |
|---|---:|---:|---:|
| 2015 | 41 | 27 | −&#36;206.56 |
| 2016 | 40 | 25 | +&#36;1,178.27 |
| 2017 | 61 | 39 | +&#36;1,734.16 |

The comparison above uses a fixed score cutoff, so review counts differ. The opening chart instead gives each method the same number of reviews. It ranks all 2017 cases at once and averages over tied scores. A checkout team would need to set a daily limit and test it on later orders.

In 2017 the tree caught 483 of 620 losses and raised 33 false alarms. It flagged 92.5% of all line loss dollars, compared with 89.3% for the discount rule. Reviewing each flagged order once instead would bring 18 more net-loss orders to a reviewer for 31 more order reviews. Actual savings depend on what a reviewer can change and how much the work costs.

Each model learns only from earlier years. The cutoff exercise uses 2015 and 2016. Because the original exploration included 2017, it remains a historical check. Testing any revised rule independently would require newer sales.

## Run the notebook

1. Download [Superstore Dataset, version 1, from Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final). Extract `Sample - Superstore.csv` into the same folder as [Superstore.ipynb](Superstore.ipynb) and [requirements.txt](requirements.txt).
2. In that folder, run these commands in a Python environment.

   ```shell
   python -m pip install -r requirements.txt
   python -m jupyterlab
   ```

3. Open `Superstore.ipynb`, choose the same environment and select **Restart Kernel and Run All Cells**. The first preview should show **9,994 rows and 21 columns** for the Kaggle file. The worked receipt in the teaching section should show **&#36;1.35** in profit. The 2017 comparison should show **516** tree warnings.

To run just the original sequence, open [original_analysis.py](original_analysis.py) in a Python editor that recognises `# %%` cell markers, or run `python original_analysis.py` from the folder containing the CSV. The interactive page and the single notebook both include the saved outputs.

The saved run used Python 3.14.7, pandas 3.1.2, Matplotlib 3.11.2 and scikit-learn 1.10.0. The tree uses seed 42 unless an experiment varies it. The loader reads Windows-1252 and checks the Kaggle filename first. It also recognises `superstore.csv` and a local 15-column copy called `superstore_teaching.csv`. You only need the original Kaggle file.

To teach offline, download [index.html](index.html) and open it in a browser. It includes the saved charts, code and exercises. Rerunning the notebook updates its own outputs only.

## Data source and use

Vivek Chowdhury (`vivek468`) shared the dataset on Kaggle and credits [Tableau’s Superstore sample](https://community.tableau.com/s/question/0D54T00000CWeX8SAL/sample-superstore-sales-excelxls). Kaggle lists the licence as “Other (specified in description)”. The uploader specifies “For educational purposes only.”

This educational repository links to Kaggle and includes no CSV. The analysis uses all 9,994 original lines from 2014–2017 and omits customer names and customer IDs from displays.
