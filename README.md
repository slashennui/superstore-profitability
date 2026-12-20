# When does a sale lose money?

**[Read the interactive lesson](https://slashennui.github.io/superstore-profitability/)** | [Try the cutoff exercise](https://slashennui.github.io/superstore-profitability/#lab) | [Open the Jupyter notebook](Superstore.ipynb)

A customer buys two binders and five phones. The store loses **&#36;12.22** on the binders and earns **&#36;13.57** on the phones. Should a warning about the binders stop the whole order?

This teaching project starts with that receipt and follows 9,994 order lines through an analysis of discounts, profit and decision trees.

In section 4, lower the warning cutoff from 50% to 25%. How many more losses does the tree catch, and how many extra reviews does that create? You can also download [index.html](index.html) and open it in a browser to use the lesson offline.

## Three findings to discuss

| Question | What happened in this sample |
| --- | --- |
| Can an order earn money despite a losing item? | 296 profitable orders included a loss-making line. |
| Should the store cut discounts on Binders? | All 613 lines at 70% or 80% off lost money. Each location had just one Binder discount level, so the data cannot separate discount effects from differences between locations. |
| How useful was the tree? | In 2017 it caught 483 of 620 losses and raised 33 false alarms. Compared with a discount-only rule, it caught 39 more losses with 61 more reviews overall. |

The model learns from earlier years and checks its predictions on later ones. The cutoff exercise uses 2015 and 2016. The 2017 results are a historical check because that year had already been explored. A revised model would need a fresh evaluation on newer orders.

## Data source and use

[Superstore Dataset, version 1](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) was shared on Kaggle by **Vivek Chowdhury** (`vivek468`). The uploader credits [Tableau’s Superstore sample](https://community.tableau.com/s/question/0D54T00000CWeX8SAL/sample-superstore-sales-excelxls). Kaggle lists the licence as “Other (specified in description)”. The uploader specifies “For educational purposes only.”

This educational repository links to the dataset on Kaggle. The original CSV contains 9,994 rows and 21 columns, covering US orders from 2014 to 2017. The saved results use all rows and omit customer names and customer IDs from the displays.

## Run the analysis

1. Download version 1 from the Kaggle link above. Extract `Sample - Superstore.csv` into the same folder as `Superstore.ipynb`.
2. In that folder, install the dependencies and start JupyterLab in a Python environment.

   ```shell
   python -m pip install -r requirements.txt
   python -m jupyterlab
   ```

3. Open `Superstore.ipynb`, select the same environment and choose **Restart Kernel and Run All Cells**. The first receipt should show a total profit of **&#36;1.35**.

The saved run used Python 3.14.7, pandas 3.1.2, Matplotlib 3.11.2 and scikit-learn 1.10.0. The tree uses a random seed of 42. The HTML contains the saved analysis and five precomputed cutoff comparisons. Running the notebook updates its own outputs only.
