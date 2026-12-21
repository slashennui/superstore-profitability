# Superstore | Original analysis in 36 steps
# Run from the folder containing Sample - Superstore.csv from Kaggle.
# https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
# Educational sample shared by Vivek Chowdhury, who credits Tableau.
# Run the numbered cells in order in an editor supporting # %% or use Python.
# Step 2 accepts alternate filenames and limits the public preview to sales fields.
# For the extensions and interactive exercises see Superstore.ipynb and index.html.

# %% 01 · Get ready to explore the sales
# Which products earn the most profit, and where do discounts and losses appear together? Start with pandas, a Python library for working with tables.
import pandas as pd
# The import gives pandas the short name pd. A successful import usually displays nothing.

# %% 02 · Read the first five rows
# Load the CSV into a table called df. Its shape gives the number of rows and columns, and head() shows the first five rows.
from pathlib import Path
from IPython.display import display

names = ["Sample - Superstore.csv", "superstore.csv", "superstore_teaching.csv"]
file = next((Path(name) for name in names if Path(name).is_file()), None)
if file is None:
    raise FileNotFoundError("Unzip Sample - Superstore.csv beside this notebook.")

df = pd.read_csv(file, encoding="windows-1252")
print("Dataset shape:", df.shape)

# Preview only fields needed to understand a receipt line.
preview = ["Order ID", "Sub-Category", "Quantity", "Discount", "Sales", "Profit"]
display(df[preview].head())
# The Kaggle file has 9,994 rows and 21 columns. The first two rows share an order number. In the fourth row, the store sold $957.58 of Tables and lost $383.03. A large sale can still lose money.

# %% 03 · Check for gaps and duplicates
# Check how pandas read each column and look for missing values or repeated rows before adding up any money.
df.info()

print("\nMissing values by column:")
display(df.isna().sum().sort_values(ascending=False))

print("\nExact duplicate rows:", df.duplicated().sum())
# There are no missing values and no exact duplicates. What if the same purchase has two different row numbers? The teaching version checks that too and finds the pair 3406 and 3407.

# %% 04 · Turn text into dates
# The two date columns came in as text. Tell pandas to read the month first, then the day and year, so we can compare dates correctly.
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y")

print(df[["Order Date", "Ship Date"]].dtypes)
display(df[["Order Date", "Ship Date"]].head())
# The first order date now reads 2016-11-08, meaning 8 November 2016. Both columns now hold dates we can sort and compare.

# %% 05 · Check the order of events
# Find the first and last dates, then compare each shipping date with its order date. Summing the True results counts any lines shipped too early.
print("Order date range:", df["Order Date"].min(), "to", df["Order Date"].max())
print("Ship date range:", df["Ship Date"].min(), "to", df["Ship Date"].max())
print("Rows shipped before the order date:",
      (df["Ship Date"] < df["Order Date"]).sum())
# Orders run from 3 January 2014 to 30 December 2017. Some shipments reached January 2018, but none came before the order date.

# %% 06 · What does a typical line earn?
# Use describe() to compare the average, middle value and extremes for each measure. Each row covers one item on an order, which can include several units.
display(df[["Sales", "Quantity", "Discount", "Profit"]].describe().round(2))
# Average profit was $28.66 per line and the median was $8.67, yet one line lost $6,599.98. How much do such extreme values affect the picture?

# %% 07 · Plot the full range
# Draw separate box plots for sales and profit. Each box covers the middle half of the values, with a line marking the median.
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
df.boxplot(column="Sales", ax=axes[0])
df.boxplot(column="Profit", ax=axes[1])
plt.tight_layout()
plt.show()
# A few large values stretch the scales so far that the boxes are hard to see. The dots beyond the whiskers deserve a closer look before treating any as errors.

# %% 08 · Zoom in on the middle
# Hide the dots beyond the whiskers so the boxes are easier to read. All 9,994 lines stay in the data.
fig, axes = plt.subplots(1, 2, figsize=(10, 4))

df.boxplot(column="Sales", ax=axes[0], showfliers=False)
axes[0].set_title("Sales — outlier markers hidden")

df.boxplot(column="Profit", ax=axes[1], showfliers=False)
axes[1].set_title("Profit — outlier markers hidden")

plt.tight_layout()
plt.show()
# The middle half of profits runs from $1.73 to $29.36, but the lower whisker reaches below zero. How often did a line actually lose money?

# %% 09 · Count the losses
# Profit below zero gives True, so a line that breaks even counts as no loss. Sum the True values and divide by the number of lines to get the loss rate.
loss_count = (df["Profit"] < 0).sum()
print(f"Loss-making product lines: {loss_count:,} ({loss_count / len(df):.1%})")
# Of 9,994 lines, 1,871 lost money, or 18.7%. A single order can contain both gains and losses, so this percentage describes lines.

# %% 10 · Compare the three categories
# Use groupby to gather the lines for each category, then add up their sales and profit. Which category earned the most dollars?
category_summary = (
    df.groupby("Category")[["Sales", "Profit"]]
      .sum()
      .sort_values("Profit", ascending=False)
)

display(category_summary.round(2))
# Technology led with $145,454.95 in profit. Furniture sold more than Office Supplies but earned far less, so it helps to compare profit per dollar sold.

# %% 11 · Compare profit per $100 sold
# Divide each category’s total profit by its total sales and multiply by 100. This gives the profit margin and lets us compare categories of different sizes.
category_summary["Profit Margin (%)"] = (
    category_summary["Profit"] / category_summary["Sales"] * 100
)

display(category_summary.round(2))

ax = category_summary["Profit Margin (%)"].sort_values().plot(
    kind="barh",
    title="Profit Margin by Category",
    xlabel="Profit margin (%)",
    ylabel="",
    figsize=(7, 3)
)
plt.tight_layout()
plt.show()
# For every $100 sold, Technology earned $17.40, Office Supplies $17.04 and Furniture just $2.49. One possible clue is how much the store discounted each line.

# %% 12 · Group losses by discount
# Save the True or False result for each line in Is Loss. Within each discount group, the average of these flags gives the share of lines that lost money.
df["Is Loss"] = df["Profit"] < 0

discount_summary = df.groupby("Discount").agg(
    product_lines=("Is Loss", "size"),
    loss_rate=("Is Loss", "mean")
)
discount_summary["loss_rate"] *= 100

display(discount_summary.round(1))

ax = discount_summary["loss_rate"].plot(
    kind="bar",
    title="Loss-making product lines by discount",
    xlabel="Discount (0.20 means 20%)",
    ylabel="Lines with a loss (%)",
    figsize=(8, 4)
)
plt.tight_layout()
plt.show()
# At 20% off, 13.7% of lines lost money. At 30% off, 91.6% did, but how many lines sit behind each percentage?

# %% 13 · Put counts beside the rates
# Read the two charts vertically. The upper bar shows the loss rate and the lower bar shows how many lines contributed to it.
summary = discount_summary.sort_index()
x = range(len(summary))
discount_labels = [f"{d:.0%}" for d in summary.index]

fig, (ax_rate, ax_count) = plt.subplots(
    2, 1, figsize=(10, 7), sharex=True,
    gridspec_kw={"height_ratios": [2, 1]}
)

rate_bars = ax_rate.bar(x, summary["loss_rate"], color="steelblue")
ax_rate.bar_label(rate_bars, fmt="%.1f%%", padding=3, fontsize=8)
ax_rate.set_ylabel("Lines with a loss (%)")
ax_rate.set_title("Loss rate and number of product lines by discount")
ax_rate.set_ylim(0, 115)

count_bars = ax_count.bar(x, summary["product_lines"], color="gray")
ax_count.bar_label(count_bars, fmt="%.0f", padding=3, fontsize=8)
ax_count.set_ylabel("Number of lines")
ax_count.set_xlabel("Discount")
ax_count.set_xticks(list(x), discount_labels)

plt.tight_layout()
plt.show()
# All 11 lines at 45% off lost money, as did all 418 at 70% off. The same percentage can rest on very different amounts of evidence.

# %% 14 · Does the product mix matter?
# Compare categories at the same discount by reading down one column. The letter n gives the line count, and a blank means there were no examples.
by_category = df.groupby(["Category", "Discount"]).agg(
    product_lines=("Is Loss", "size"),
    loss_rate=("Is Loss", "mean")
)

loss_rates = by_category["loss_rate"].unstack("Discount") * 100
line_counts = by_category["product_lines"].unstack("Discount")

fig, ax = plt.subplots(figsize=(13, 4))
image = ax.imshow(loss_rates, cmap="YlOrRd", vmin=0, vmax=100, aspect="auto")

for row, category in enumerate(loss_rates.index):
    for col, discount in enumerate(loss_rates.columns):
        rate = loss_rates.loc[category, discount]
        count = line_counts.loc[category, discount]

        if pd.notna(rate):
            ax.text(
                col, row, f"{rate:.0f}%\nn={count:.0f}",
                ha="center", va="center", fontsize=8
            )

ax.set_xticks(range(len(loss_rates.columns)),
              [f"{d:.0%}" for d in loss_rates.columns])
ax.set_yticks(range(len(loss_rates.index)), loss_rates.index)
ax.set_xlabel("Discount")
ax.set_title("Loss-making product lines by category and discount")
fig.colorbar(image, ax=ax, label="Lines with a loss (%)")

plt.tight_layout()
plt.show()
# At 30% off, Furniture supplied 222 of 227 lines and about 93% lost money. Technology had only five lines and one loss, so the overall rate mostly reflects Furniture.

# %% 15 · Look inside each category
# Compare profit margin with loss rate for each smaller product group. Can a group still earn money when many of its lines lose money?
subcat_summary = df.groupby("Sub-Category").agg(
    product_lines=("Profit", "size"),
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    loss_rate=("Is Loss", "mean")
)

subcat_summary["Profit Margin (%)"] = (
    subcat_summary["Profit"] / subcat_summary["Sales"] * 100
)
subcat_summary["Loss Rate (%)"] = subcat_summary["loss_rate"] * 100

plot_data = subcat_summary.sort_values("Profit Margin (%)")
display(plot_data[["product_lines", "Profit", "Profit Margin (%)", "Loss Rate (%)"]].round(1))

fig, axes = plt.subplots(1, 2, figsize=(13, 7), sharey=True)

axes[0].barh(plot_data.index, plot_data["Profit Margin (%)"])
axes[0].axvline(0, color="black", linewidth=0.8)
axes[0].set_xlabel("Profit margin (%)")
axes[0].set_title("Profit margin by sub-category")

bars = axes[1].barh(plot_data.index, plot_data["Loss Rate (%)"])
axes[1].set_xlabel("Product lines with a loss (%)")
axes[1].set_title("Loss rate by sub-category")

for position, (rate, count) in enumerate(
    zip(plot_data["Loss Rate (%)"], plot_data["product_lines"])
):
    axes[1].text(rate + 1, position, f"{rate:.0f}% (n={count})", va="center", fontsize=8)

axes[1].set_xlim(0, plot_data["Loss Rate (%)"].max() + 20)
plt.tight_layout()
plt.show()
# Tables had the largest net loss, about $17,725. Binders earned about $30,222 overall even though 40.2% of their lines lost money.

# %% 16 · Find the largest dollar losses
# For each product group and discount, total just the losses and show their size as a positive number. Net profit also includes gains on other lines.
discount_detail = df.groupby(["Sub-Category", "Discount"]).agg(
    product_lines=("Profit", "size"),
    loss_rate=("Is Loss", "mean"),
    net_profit=("Profit", "sum"),
    loss_dollars=("Profit", lambda profits: -profits[profits < 0].sum())
)

discount_detail["loss_rate"] *= 100
top_losses = discount_detail.sort_values(
    "loss_dollars", ascending=False
).head(10)

display(top_losses.round(2))

labels = [
    f"{subcat} at {discount:.0%}"
    for subcat, discount in top_losses.index
]

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(labels, top_losses["loss_dollars"])
ax.invert_yaxis()
ax.set_xlabel("Total dollars lost on loss-making lines")
ax.set_title("Largest loss amounts by sub-category and discount")

for bar, amount in zip(bars, top_losses["loss_dollars"]):
    ax.text(
        amount, bar.get_y() + bar.get_height() / 2,
        f"  ${amount:,.0f}", va="center"
    )

ax.set_xlim(0, top_losses["loss_dollars"].max() * 1.2)
plt.tight_layout()
plt.show()
# Binders at 80% off lost $21,909.40 across 233 lines. Machines at 70% off lost almost as much, $19,579.32, in just 23 lines.

# %% 17 · Compare discounts within product groups
# Compare Binders, Machines and Tables at each discount shown. A blank means that combination was absent. Read the discount labels carefully because the chart follows the order in the table.
import numpy as np

focus = discount_detail.loc[
    discount_detail.index.get_level_values("Sub-Category").isin(
        ["Binders", "Machines", "Tables"]
    )
]

display(focus.round(1))

rates = focus["loss_rate"].unstack("Discount")
counts = focus["product_lines"].unstack("Discount")

fig, ax = plt.subplots(figsize=(12, 3))
image = ax.imshow(
    np.ma.masked_invalid(rates.to_numpy()),
    cmap="YlOrRd",
    vmin=0,
    vmax=100,
    aspect="auto"
)

for row in range(len(rates.index)):
    for col in range(len(rates.columns)):
        rate = rates.iloc[row, col]
        if pd.notna(rate):
            count = counts.iloc[row, col]
            ax.text(
                col, row, f"{rate:.0f}%\nn={count:.0f}",
                ha="center", va="center", fontsize=8
            )

ax.set_xticks(range(len(rates.columns)),
              [f"{d:.0%}" for d in rates.columns])
ax.set_yticks(range(len(rates.index)), rates.index)
ax.set_xlabel("Discount")
ax.set_title("Loss rate by discount: Binders, Machines, and Tables")
fig.colorbar(image, ax=ax, label="Product lines with a loss (%)")

plt.tight_layout()
plt.show()
# Every Binder line at 70% or 80% off lost money, while none did at 0% or 20% off. Did a few products account for most of the losses at 80% off?

# %% 18 · Rank Binder products by losses
# Keep only Binders sold at 80% off. Add the losses for each product name and calculate how much of the group’s loss came from the top ten.
binders_80 = df[
    (df["Sub-Category"] == "Binders") &
    (df["Discount"] == 0.8)
]

binder_product_losses = binders_80.groupby("Product Name").agg(
    product_lines=("Profit", "size"),
    loss_dollars=("Profit", lambda profit: -profit[profit < 0].sum())
).sort_values("loss_dollars", ascending=False)

top10 = binder_product_losses.head(10)
display(top10.round(2))

top10_share = top10["loss_dollars"].sum() / binder_product_losses["loss_dollars"].sum()
print(f"Share of this group's losses from its top 10 products: {top10_share:.1%}")

ax = top10["loss_dollars"].sort_values().plot(
    kind="barh",
    title="Top 10 Binders products by loss at 80% discount",
    xlabel="Total loss dollars",
    ylabel="",
    figsize=(9, 5)
)
plt.tight_layout()
plt.show()
# Ten product names accounted for 83.6% of these losses. Just two lines for the biggest contributor lost $5,552.84 together.

# %% 19 · Follow the same ten products
# Return to the full table and find those ten names at every recorded discount. Compare the average profit per line and check how many lines support each average.
top_binder_comparison = (
    df[
        (df["Sub-Category"] == "Binders") &
        (df["Product Name"].isin(top10.index))
    ]
    .groupby(["Product Name", "Discount"])
    .agg(
        product_lines=("Profit", "size"),
        average_profit=("Profit", "mean"),
        total_profit=("Profit", "sum"),
        loss_rate=("Is Loss", "mean")
    )
)

top_binder_comparison["loss_rate"] *= 100

display(top_binder_comparison.round(1))
# All ten names averaged a profit at full price and at 20% off. Only seven appeared at 70% off, so the next chart needs a way to show gaps.

# %% 20 · Read across one product at a time
# Use colour to show average profit or loss. Grey means there were no sales at that discount, and n tells us how many lines went into each average.
from textwrap import fill
from matplotlib.colors import TwoSlopeNorm

mean_profit = top_binder_comparison["average_profit"].unstack("Discount")
line_counts = top_binder_comparison["product_lines"].unstack("Discount")

values = mean_profit.to_numpy()
limit = abs(values[~pd.isna(values)]).max()

cmap = plt.cm.RdYlGn.copy()
cmap.set_bad("lightgray")  # Gray means no records for that product/discount.

fig, ax = plt.subplots(figsize=(12, 7))
image = ax.imshow(
    np.ma.masked_invalid(values),
    cmap=cmap,
    norm=TwoSlopeNorm(vmin=-limit, vcenter=0, vmax=limit),
    aspect="auto"
)

for row in range(len(mean_profit.index)):
    for col in range(len(mean_profit.columns)):
        profit = mean_profit.iloc[row, col]
        if pd.notna(profit):
            count = line_counts.iloc[row, col]
            ax.text(
                col, row, f"${profit:,.0f}\nn={count:.0f}",
                ha="center", va="center", fontsize=8
            )

ax.set_xticks(
    range(len(mean_profit.columns)),
    [f"{discount:.0%}" for discount in mean_profit.columns]
)
ax.set_yticks(
    range(len(mean_profit.index)),
    [fill(name, width=28) for name in mean_profit.index]
)
ax.set_xlabel("Discount")
ax.set_title("Average profit per product line by discount")
fig.colorbar(image, ax=ax, label="Average profit ($)")

plt.tight_layout()
plt.show()
# Some averages come from a single line. Since we picked these products for their large losses at 80% off, the next check includes every Binder product.

# %% 21 · Check all Binder sales
# Group all 1,523 Binder lines by discount. Compare profit per line, total profit and the share of lines that lost money.
binders_by_discount = (
    df[df["Sub-Category"] == "Binders"]
    .groupby("Discount")
    .agg(
        product_lines=("Profit", "size"),
        average_profit=("Profit", "mean"),
        total_profit=("Profit", "sum"),
        loss_rate=("Is Loss", "mean")
    )
)

binders_by_discount["loss_rate"] *= 100
display(binders_by_discount.round(2))

colors = [
    "tomato" if profit < 0 else "seagreen"
    for profit in binders_by_discount["average_profit"]
]

fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(
    [f"{discount:.0%}" for discount in binders_by_discount.index],
    binders_by_discount["average_profit"],
    color=colors
)

ax.axhline(0, color="black", linewidth=0.8)
ax.set_title("Average profit per Binders line by discount")
ax.set_xlabel("Discount")
ax.set_ylabel("Average profit ($)")

for bar, (_, row) in zip(bars, binders_by_discount.iterrows()):
    y = bar.get_height()
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        y + (40 if y >= 0 else -40),
        f"${y:,.0f}\nn={row['product_lines']:.0f}",
        ha="center",
        va="bottom" if y >= 0 else "top"
    )

plt.tight_layout()
plt.show()
# All 613 lines at 70% or 80% off lost money and all 910 at 0% or 20% off earned money. There are no Binder sales between these discount levels to tell us what happens in the gap.

# %% 22 · Try the same check on Tables
# Tables had the largest overall loss. Do higher discounts also go with more losses in this group?
tables_by_discount = (
    df[df["Sub-Category"] == "Tables"]
    .groupby("Discount")
    .agg(
        product_lines=("Profit", "size"),
        average_profit=("Profit", "mean"),
        total_profit=("Profit", "sum"),
        loss_rate=("Is Loss", "mean")
    )
)

tables_by_discount["loss_rate"] *= 100
display(tables_by_discount.round(2))

colors = [
    "tomato" if profit < 0 else "seagreen"
    for profit in tables_by_discount["average_profit"]
]

fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(
    [f"{discount:.0%}" for discount in tables_by_discount.index],
    tables_by_discount["average_profit"],
    color=colors
)

ax.axhline(0, color="black", linewidth=0.8)
ax.set_title("Average profit per Tables line by discount")
ax.set_xlabel("Discount")
ax.set_ylabel("Average profit ($)")

for bar, (_, row) in zip(bars, tables_by_discount.iterrows()):
    y = bar.get_height()
    label = f"{'-' if y < 0 else ''}${abs(y):,.0f}\nn={row['product_lines']:.0f}"

    if y <= -50:
        label_y = y / 2
        va = "center"
    elif y < 0:
        label_y = y - 35
        va = "top"
    else:
        label_y = y + 10
        va = "bottom"

    ax.text(
        bar.get_x() + bar.get_width() / 2,
        label_y,
        label,
        ha="center",
        va=va,
        fontsize=8
    )
plt.tight_layout()
plt.show()
# At 20% off, 31 of 71 lines lost money. Every line at 40%, 45% or 50% off lost money, a pattern worth testing for prediction even though it cannot establish cause.

# %% 23 · Could we flag losses in advance?
# Put checkout details in X and the actual loss flag in y. Assume the proposed sales amount is already known, and keep profit out of the inputs.
feature_cols = [
    "Discount", "Category", "Sub-Category", "Quantity",
    "Sales", "Region", "Segment", "Ship Mode"
]

X = df[feature_cols]
y = df["Is Loss"].astype(int)

train_mask = df["Order Date"].dt.year < 2017
test_mask = df["Order Date"].dt.year == 2017

X_train, X_test = X.loc[train_mask], X.loc[test_mask]
y_train, y_test = y.loc[train_mask], y.loc[test_mask]

print("Training rows:", len(X_train))
print("Test rows:", len(X_test))
print("Loss rate in training data:", f"{y_train.mean():.1%}")
print("Loss rate in test data:", f"{y_test.mean():.1%}")
# The model will learn from 6,682 lines in 2014–2016 and face 3,312 later lines in 2017. Both sets have a loss rate of 18.7%, so always predicting no loss could look surprisingly accurate.

# %% 24 · Train a tree and a baseline
# Turn text categories into yes or no columns. Compare a tree that asks up to four questions with a baseline that always predicts the most common outcome, no loss.
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import classification_report, ConfusionMatrixDisplay

categorical_features = [
    "Category", "Sub-Category", "Region", "Segment", "Ship Mode"
]
numeric_features = ["Discount", "Quantity", "Sales"]

preprocessor = make_column_transformer(
    (OneHotEncoder(handle_unknown="ignore"), categorical_features),
    remainder="passthrough"
)

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)
baseline_predictions = baseline.predict(X_test)

model = make_pipeline(
    preprocessor,
    DecisionTreeClassifier(max_depth=4, random_state=42)
)
model.fit(X_train, y_train)
predictions = model.predict(X_test)

print("Baseline — always predicts no loss:")
print(classification_report(
    y_test, baseline_predictions,
    target_names=["No loss", "Loss"],
    zero_division=0
))

print("Decision tree:")
print(classification_report(
    y_test, predictions,
    target_names=["No loss", "Loss"],
    zero_division=0
))

ConfusionMatrixDisplay.from_predictions(
    y_test, predictions,
    display_labels=["No loss", "Loss"],
    values_format="d",
    cmap="Blues"
)
plt.title("Decision tree predictions on 2017 sales")
plt.show()
# The baseline missed all 620 losses in 2017. The tree caught 483, missed 137 and raised 33 false alarms.

# %% 25 · Read the prediction counts
# Read each grid by actual outcome down the side and prediction across the top. The perfect grid uses the known answers as a reference.
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    ConfusionMatrixDisplay
)

comparison = pd.DataFrame(
    {
        "Accuracy (%)": [
            accuracy_score(y_test, baseline_predictions) * 100,
            accuracy_score(y_test, predictions) * 100,
            100.0
        ],
        "Loss precision (%)": [
            precision_score(y_test, baseline_predictions, zero_division=0) * 100,
            precision_score(y_test, predictions, zero_division=0) * 100,
            100.0
        ],
        "Loss recall (%)": [
            recall_score(y_test, baseline_predictions, zero_division=0) * 100,
            recall_score(y_test, predictions, zero_division=0) * 100,
            100.0
        ]
    },
    index=[
        "Baseline",
        "Decision tree",
        "Perfect reference (not a model)"
    ]
)

display(comparison.round(1))

fig, axes = plt.subplots(1, 3, figsize=(15, 4))

ConfusionMatrixDisplay.from_predictions(
    y_test,
    baseline_predictions,
    display_labels=["No loss", "Loss"],
    values_format="d",
    cmap="Blues",
    colorbar=False,
    ax=axes[0]
)
axes[0].set_title("Baseline\n(always predicts no loss)")

ConfusionMatrixDisplay.from_predictions(
    y_test,
    predictions,
    display_labels=["No loss", "Loss"],
    values_format="d",
    cmap="Blues",
    colorbar=False,
    ax=axes[1]
)
axes[1].set_title("Decision tree")

ConfusionMatrixDisplay.from_predictions(
    y_test,
    y_test,
    display_labels=["No loss", "Loss"],
    values_format="d",
    cmap="Greens",
    colorbar=False,
    ax=axes[2]
)
axes[2].set_title("Perfect result\n(ideal reference only)")

plt.tight_layout()
plt.show()
# The baseline reached 81.3% accuracy without issuing a warning. Its displayed zero for precision is a code setting, and the teaching version shows it as undefined because there were no warnings to judge.

# %% 26 · Which score answers which question?
# Precision asks how often a warning was right. Recall asks how many real losses the tree caught, and F1 combines both measures in one score.
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

predictions_by_model = {
    "Baseline": baseline_predictions,
    "Decision tree": predictions,
    "Ideal (not a model)": y_test
}

rows = []
for name, predicted in predictions_by_model.items():
    rows.append({
        "Model": name,
        "Accuracy (%)": accuracy_score(y_test, predicted) * 100,
        "Loss precision (%)": precision_score(
            y_test, predicted, zero_division=0
        ) * 100,
        "Loss recall (%)": recall_score(
            y_test, predicted, zero_division=0
        ) * 100,
        "Loss F1 (%)": f1_score(
            y_test, predicted, zero_division=0
        ) * 100
    })

metric_summary = pd.DataFrame(rows).set_index("Model")
display(metric_summary.round(1))

colors = ["gray", "steelblue", "seagreen"]

charts = [
    ("Accuracy (%)", "Overall predictions that were correct"),
    ("Loss precision (%)", "When flagged as a loss, how often was it right?"),
    ("Loss recall (%)", "Of all actual losses, how many were caught?"),
    ("Loss F1 (%)", "Balance between loss precision and recall")
]

fig, axes = plt.subplots(2, 2, figsize=(13, 8))

for ax, (metric, title) in zip(axes.flat, charts):
    values = metric_summary[metric]
    bars = ax.barh(metric_summary.index, values, color=colors)

    for bar, value in zip(bars, values):
        ax.text(
            value + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{value:.1f}%",
            va="center"
        )

    ax.set_title(title)
    ax.set_xlim(0, 115)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Percent")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

fig.suptitle("How well did each approach identify losses?", fontsize=14)
plt.tight_layout()
plt.show()
# The tree got 483 of 516 warnings right, giving 93.6% precision. It caught 483 of 620 losses, giving 77.9% recall and an F1 score of 85.0%.

# %% 27 · Find the costliest missed losses
# Match every prediction to the recorded profit. Group the errors by product and discount, then compare dollars lost on missed lines with counts of unnecessary warnings.
import numpy as np

test_results = df.loc[
    X_test.index, ["Sub-Category", "Discount", "Profit"]
].copy()

test_results["Actual loss"] = y_test.to_numpy()
test_results["Predicted loss"] = predictions

test_results["Missed loss"] = (
    (test_results["Actual loss"] == 1) &
    (test_results["Predicted loss"] == 0)
).astype(int)

test_results["False alarm"] = (
    (test_results["Actual loss"] == 0) &
    (test_results["Predicted loss"] == 1)
).astype(int)

test_results["Missed loss dollars"] = np.where(
    test_results["Missed loss"] == 1,
    -test_results["Profit"],
    0
)

error_summary = test_results.groupby(
    ["Sub-Category", "Discount"]
).agg(
    missed_lines=("Missed loss", "sum"),
    missed_loss_dollars=("Missed loss dollars", "sum"),
    false_alarms=("False alarm", "sum")
)

display(
    error_summary
    .sort_values("missed_loss_dollars", ascending=False)
    .head(10)
    .round(1)
)

top_missed = error_summary.nlargest(8, "missed_loss_dollars")
top_false_alarms = error_summary.nlargest(8, "false_alarms")

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

missed_labels = [
    f"{subcat} | {discount:.0%}"
    for subcat, discount in top_missed.index
]
bars = axes[0].barh(missed_labels, top_missed["missed_loss_dollars"])
axes[0].invert_yaxis()
axes[0].set_title("Largest losses the model missed")
axes[0].set_xlabel("Dollars lost on missed lines")

for bar, value in zip(bars, top_missed["missed_loss_dollars"]):
    axes[0].text(value, bar.get_y() + bar.get_height() / 2,
                 f" ${value:,.0f}", va="center")

false_labels = [
    f"{subcat} | {discount:.0%}"
    for subcat, discount in top_false_alarms.index
]
bars = axes[1].barh(false_labels, top_false_alarms["false_alarms"])
axes[1].invert_yaxis()
axes[1].set_title("Most false alarms")
axes[1].set_xlabel("Profitable lines incorrectly flagged")

for bar, value in zip(bars, top_false_alarms["false_alarms"]):
    axes[1].text(value, bar.get_y() + bar.get_height() / 2,
                 f" {value:.0f}", va="center")

plt.tight_layout()
plt.show()
# At 20% off, nine missed Supplies losses totalled about $1,479, more than the $1,106 from 33 missed Chairs losses. The false alarm chart includes zero bars because it asks for eight groups.

# %% 28 · Remove empty groups from the chart
# Keep only groups with at least one error of the kind being plotted. Add counts to the missed dollars so we can see how many lines each bar represents.
# Keep only groups where an error actually happened.
groups = error_summary.reset_index()

missed = (
    groups[groups["missed_lines"] > 0]
    .nlargest(8, "missed_loss_dollars")
)

false_alarms = (
    groups[groups["false_alarms"] > 0]
    .sort_values("false_alarms", ascending=False)
)

# Calculate the overall model results.
actual_losses = int(test_results["Actual loss"].sum())
losses_caught = int(
    (
        (test_results["Actual loss"] == 1) &
        (test_results["Predicted loss"] == 1)
    ).sum()
)
missed_count = int(test_results["Missed loss"].sum())

total_loss_alerts = int(test_results["Predicted loss"].sum())
correct_loss_alerts = losses_caught
false_alarm_count = int(test_results["False alarm"].sum())

recall = losses_caught / actual_losses
precision = correct_loss_alerts / total_loss_alerts

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Where the decision tree made mistakes on 2017 sales", fontsize=15)

fig.text(
    0.5, 0.92,
    f"Actual losses caught: {losses_caught}/{actual_losses} ({recall:.0%})"
    f"   |   Missed: {missed_count}"
    f"   |   Loss warnings correct: {correct_loss_alerts}/{total_loss_alerts}"
    f" ({precision:.0%})"
    f"   |   False alarms: {false_alarm_count}",
    ha="center",
    fontsize=10
)

# Left: financial impact of losses the model missed.
missed_labels = [
    f"{row['Sub-Category']} | {row['Discount']:.0%}"
    for _, row in missed.iterrows()
]

bars = axes[0].barh(
    missed_labels,
    missed["missed_loss_dollars"],
    color="firebrick"
)
axes[0].invert_yaxis()
axes[0].set_title("Costliest missed-loss groups")
axes[0].set_xlabel("Dollars lost on missed lines")

for bar, (_, row) in zip(bars, missed.iterrows()):
    axes[0].text(
        row["missed_loss_dollars"],
        bar.get_y() + bar.get_height() / 2,
        f"  ${row['missed_loss_dollars']:,.0f}"
        f" ({int(row['missed_lines'])} lines)",
        va="center",
        fontsize=8
    )

axes[0].set_xlim(0, missed["missed_loss_dollars"].max() * 1.35)

# Right: counts of profitable lines the model incorrectly flagged as losses.
false_labels = [
    f"{row['Sub-Category']} | {row['Discount']:.0%}"
    for _, row in false_alarms.iterrows()
]

bars = axes[1].barh(
    false_labels,
    false_alarms["false_alarms"],
    color="darkorange"
)
axes[1].invert_yaxis()
axes[1].set_title("False alarms")
axes[1].set_xlabel("Profitable lines incorrectly flagged as losses")

for bar, value in zip(bars, false_alarms["false_alarms"]):
    axes[1].text(
        value,
        bar.get_y() + bar.get_height() / 2,
        f"  {int(value)}",
        va="center"
    )

axes[1].set_xlim(0, false_alarms["false_alarms"].max() * 1.25)

plt.tight_layout(rect=[0, 0, 1, 0.88])
plt.show()
# Just four groups account for all 33 false alarms. Storage at 20% off accounts for 24 of them, making it the first group to investigate.

# %% 29 · Put mistakes in context
# For each group with an error, show correct decisions as well as misses and false alarms. The totals below the chart include every 2017 line.
model_results = test_results.copy()

actual_loss = model_results["Actual loss"].eq(1)
predicted_loss = model_results["Predicted loss"].eq(1)

model_results["Caught loss"] = (actual_loss & predicted_loss).astype(int)
model_results["Missed loss"] = (actual_loss & ~predicted_loss).astype(int)
model_results["False alarm"] = (~actual_loss & predicted_loss).astype(int)
model_results["Correct no-loss"] = (~actual_loss & ~predicted_loss).astype(int)

outcomes = (
    model_results
    .groupby(["Sub-Category", "Discount"])[
        ["Caught loss", "Missed loss", "False alarm", "Correct no-loss"]
    ]
    .sum()
)

# Show groups with at least one mistake.
has_error = (outcomes["Missed loss"] > 0) | (outcomes["False alarm"] > 0)
plot_data = outcomes.loc[has_error].copy()
plot_data["Total errors"] = plot_data["Missed loss"] + plot_data["False alarm"]
plot_data = plot_data.sort_values("Total errors", ascending=True)

labels = [
    f"{sub_category} | {discount:.0%}"
    for sub_category, discount in plot_data.index
]

colors = {
    "Caught loss": "seagreen",
    "Missed loss": "firebrick",
    "False alarm": "darkorange",
    "Correct no-loss": "lightgray"
}

fig, ax = plt.subplots(figsize=(12, max(6, len(plot_data) * 0.4)))

left = [0] * len(plot_data)

for outcome_name, color in colors.items():
    values = plot_data[outcome_name].to_numpy()
    bars = ax.barh(
        labels,
        values,
        left=left,
        label=outcome_name,
        color=color
    )

    for bar, value, start in zip(bars, values, left):
        if value >= 3:
            ax.text(
                start + value / 2,
                bar.get_y() + bar.get_height() / 2,
                f"{int(value)}",
                ha="center",
                va="center",
                fontsize=8
            )

    left = [start + value for start, value in zip(left, values)]

totals = outcomes.sum()
ax.set_title("2017 model results by sub-category and discount")
ax.set_xlabel("Number of product lines")
ax.set_ylabel("Groups where the model made at least one mistake")
ax.legend(title="Compared with actual profit", bbox_to_anchor=(1.02, 1), loc="upper left")

fig.text(
    0.5,
    0.01,
    f"Overall: {int(totals['Caught loss'])} losses caught | "
    f"{int(totals['Missed loss'])} losses missed | "
    f"{int(totals['False alarm'])} false alarms | "
    f"{int(totals['Correct no-loss'])} profitable lines correctly left unflagged",
    ha="center"
)

plt.tight_layout(rect=[0, 0.04, 0.82, 1])
plt.show()
# At 20% off, the tree caught 39 Storage losses, missed 14 and raised 24 false alarms. The chart’s correct no-loss count includes lines that broke even.

# %% 30 · Inspect the Storage false alarms
# Look only at the 24 Storage lines flagged incorrectly at 20% off. Each bar shows the profit the store actually recorded.
from textwrap import shorten

false_alarm_rows = df.loc[
    test_results.index[test_results["False alarm"] == 1]
]

storage_false_alarms = false_alarm_rows.loc[
    (false_alarm_rows["Sub-Category"] == "Storage") &
    (false_alarm_rows["Discount"] == 0.2)
]

false_alarm_plot = storage_false_alarms.sort_values("Profit")

labels = [
    f"{number}. {shorten(name, width=42, placeholder='...')}"
    for number, name in enumerate(false_alarm_plot["Product Name"], start=1)
]

fig, ax = plt.subplots(figsize=(12, 10))

bars = ax.barh(
    labels,
    false_alarm_plot["Profit"],
    color="seagreen"
)

ax.set_title(
    "False alarms: model predicted a loss, but actual profit was positive"
)
ax.set_xlabel("Actual recorded profit ($)")
ax.set_ylabel("Storage product sales (all at 20% discount)")
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlim(0, false_alarm_plot["Profit"].max() * 1.2)

for bar, profit in zip(bars, false_alarm_plot["Profit"]):
    ax.text(
        profit + 0.5,
        bar.get_y() + bar.get_height() / 2,
        f"+${profit:.2f}",
        va="center",
        fontsize=8
    )

plt.tight_layout()
plt.show()
# These lines earned between $7.55 and $84.22 each. Why would the tree warn about a sale that made money?

# %% 31 · Read the tree’s questions
# Start at the top and follow one branch at a time. Each box shows how many earlier lines reached it and how they split between no loss and loss.
from sklearn.tree import plot_tree
from textwrap import wrap

tree = model.named_steps["decisiontreeclassifier"]

feature_names = model.named_steps[
    "columntransformer"
].get_feature_names_out()

# Simplify the encoded feature names so they’re easier to read in the chart.
feature_names = [
    "\n".join(wrap(
        name.replace("onehotencoder__", "")
            .replace("remainder__", "")
            .replace("_", " "),
        width=22
    ))
    for name in feature_names
]

fig, ax = plt.subplots(figsize=(24, 12))

plot_tree(
    tree,
    feature_names=feature_names,
    class_names=["No loss", "Loss"],
    filled=True,
    rounded=True,
    impurity=False,
    fontsize=8,
    ax=ax
)

ax.set_title(
    "Decision tree: questions used to predict loss",
    fontsize=16
)
plt.tight_layout()
plt.show()
# The first question splits discounts at 25%. A Storage line at 20% off still has another question to answer about its sales amount. The interactive tree in the teaching version lets you trace four sales one question at a time.

# %% 32 · Trace one incorrect warning
# Follow row 44 through the questions. The original label rounds a split near 12.5% to 13%. The later diagram shows 12.5%. The model used the stored threshold in both versions.
import numpy as np

# Pick one Storage sale that the model wrongly flagged as a loss.
false_alarm_rows = df.loc[
    test_results.index[test_results["False alarm"] == 1]
]
storage_false_alarms = false_alarm_rows.loc[
    (false_alarm_rows["Sub-Category"] == "Storage") &
    (false_alarm_rows["Discount"] == 0.2)
]
example_index = storage_false_alarms.index[0]

example = df.loc[example_index]
example_X = X.loc[[example_index]]

preprocessor = model.named_steps["columntransformer"]
tree_model = model.named_steps["decisiontreeclassifier"]
feature_names = preprocessor.get_feature_names_out()
transformed_example = preprocessor.transform(example_X)

display(example[
    [
        "Row ID", "Order ID", "Order Date", "Product Name",
        "Sub-Category", "Sales", "Quantity", "Discount", "Profit"
    ]
].to_frame("Recorded value"))

def get_training_counts(node_id):
    rows = int(tree_model.tree_.n_node_samples[node_id])
    proportions = np.asarray(
        tree_model.tree_.value[node_id][0],
        dtype=float
    )

    # Some scikit-learn versions store proportions; others store counts.
    if not np.isclose(proportions.sum(), rows):
        proportions = proportions * rows

    no_loss, loss = np.rint(proportions).astype(int)
    return rows, no_loss, loss


steps = []
node_id = 0

while True:
    rows, no_loss, loss = get_training_counts(node_id)
    left_child = tree_model.tree_.children_left[node_id]
    right_child = tree_model.tree_.children_right[node_id]

    if left_child == -1:
        prediction = "LOSS" if loss > no_loss else "NO LOSS"
        steps.append({
            "Step": "Final",
            "Tree question": "Model's prediction",
            "This sale": f"Predicts {prediction}",
            "Training data here": (
                f"{rows} sales: {no_loss} no-loss, {loss} loss"
            )
        })
        break

    feature_index = tree_model.tree_.feature[node_id]
    threshold = tree_model.tree_.threshold[node_id]
    feature_name = feature_names[feature_index]
    feature_value = float(transformed_example[0, feature_index])

    category_match = None
    for column in categorical_features:
        prefix = f"onehotencoder__{column}_"
        if feature_name.startswith(prefix):
            category = feature_name[len(prefix):]
            category_match = (column, category)
            break

    if category_match is not None:
        column, category = category_match
        question = f"Is {column} '{category}'?"
        answer_is_yes = feature_value > threshold
        route = "YES -> RIGHT" if answer_is_yes else "NO -> LEFT"
    else:
        column = feature_name.replace("remainder__", "")

        if column == "Discount":
            question = f"Is discount <= {threshold:.0%}?"
            sale_value = f"{example['Discount']:.0%}"
        elif column == "Sales":
            question = f"Are sales <= ${threshold:,.2f}?"
            sale_value = f"${example['Sales']:,.2f}"
        elif column == "Quantity":
            question = f"Is quantity <= {threshold:.1f}?"
            sale_value = f"{example['Quantity']}"
        else:
            question = f"Is {column} <= {threshold:.2f}?"
            sale_value = f"{feature_value:.2f}"

        goes_left = feature_value <= threshold
        answer = "YES" if goes_left else "NO"
        direction = "LEFT" if goes_left else "RIGHT"
        route = f"{sale_value} -> {answer} -> {direction}"

    steps.append({
        "Step": f"Question {len(steps) + 1}",
        "Tree question": question,
        "This sale": route,
        "Training data here": (
            f"{rows} sales: {no_loss} no-loss, {loss} loss"
        )
    })

    node_id = left_child if feature_value <= threshold else right_child

display(pd.DataFrame(steps))

_, leaf_no_loss, leaf_loss = get_training_counts(node_id)
leaf_total = leaf_no_loss + leaf_loss

fig, ax = plt.subplots(figsize=(8, 4))
labels = ["No-loss sales", "Loss sales"]
counts = [leaf_no_loss, leaf_loss]
colors = ["seagreen", "firebrick"]

bars = ax.barh(labels, counts, color=colors)
ax.set_title("Training sales in the model's final decision group")
ax.set_xlabel("Number of training sales")
ax.set_xlim(0, max(counts) * 1.35)

for bar, count in zip(bars, counts):
    share = count / leaf_total
    ax.text(
        count + max(counts) * 0.02,
        bar.get_y() + bar.get_height() / 2,
        f"{count} ({share:.0%})",
        va="center"
    )

fig.text(
    0.5,
    0.01,
    f"This 2017 sale actually made +${example['Profit']:.2f}, "
    "but the model flagged it as a loss.",
    ha="center"
)

plt.tight_layout(rect=[0, 0.06, 1, 1])
plt.show()
# The $95.62 sale reached a group where 84 of 131 earlier lines lost money. That 64.1% score triggered a warning, yet this sale earned $9.56.

# %% 33 · Check the other Storage examples
# Find the row marked YES and compare it with the other 23 false alarms in this group. Which conditions do all 24 lines share?
# Use the same first matching sale as the tree walkthrough.
example_index = storage_false_alarms.index[0]

all_false_alarm_details = storage_false_alarms[
    ["Row ID", "Order ID", "Product Name", "Sales",
     "Quantity", "Discount", "Profit"]
].copy()

all_false_alarm_details.insert(
    0,
    "Tree example?",
    ["YES" if index == example_index else ""
     for index in all_false_alarm_details.index]
)

all_false_alarm_details = all_false_alarm_details.sort_values("Row ID")

all_false_alarm_details["Sales"] = all_false_alarm_details["Sales"].map(
    lambda value: f"${value:,.2f}"
)
all_false_alarm_details["Discount"] = all_false_alarm_details["Discount"].map(
    lambda value: f"{value:.0%}"
)
all_false_alarm_details["Profit"] = all_false_alarm_details["Profit"].map(
    lambda value: f"+${value:,.2f}" if value >= 0 else f"-${abs(value):,.2f}"
)

print("All 24 Storage false alarms: the model predicted LOSS, but actual profit was not negative.")
display(all_false_alarm_details.reset_index(drop=True))
# The products and quantities vary, but every line had 20% off and sales above about $63.29. We have now examined 2017 closely, so we need earlier years to investigate model settings.

# %% 34 · Test on two earlier years
# After examining 2017, I went back to two earlier periods. Train on 2014 and check 2015. Then train on 2014–2015 and check 2016. This is called walk-forward validation.
from sklearn.base import clone
from sklearn.metrics import precision_score, recall_score

years = df["Order Date"].dt.year

folds = [
    ("2014 -> 2015", 2014, 2015),
    ("2014-2015 -> 2016", 2015, 2016),
]

results = []

for fold_name, train_through, validation_year in folds:
    train_mask = years <= train_through
    validation_mask = years == validation_year

    X_fold_train = X.loc[train_mask]
    y_fold_train = y.loc[train_mask]
    X_fold_valid = X.loc[validation_mask]
    y_fold_valid = y.loc[validation_mask]

    for model_name, original_model in [
        ("Always predict no loss", baseline),
        ("Decision tree", model),
    ]:
        fold_model = clone(original_model)
        fold_model.fit(X_fold_train, y_fold_train)
        fold_predictions = fold_model.predict(X_fold_valid)

        actual = y_fold_valid.to_numpy()

        results.append({
            "Validation period": fold_name,
            "Model": model_name,
            "Validation lines": len(actual),
            "Actual losses": int(actual.sum()),
            "Losses caught": int(((actual == 1) & (fold_predictions == 1)).sum()),
            "Losses missed": int(((actual == 1) & (fold_predictions == 0)).sum()),
            "False alarms": int(((actual == 0) & (fold_predictions == 1)).sum()),
            "Precision": precision_score(
                actual, fold_predictions, zero_division=0
            ),
            "Recall": recall_score(
                actual, fold_predictions, zero_division=0
            ),
        })

cv_results = pd.DataFrame(results)
cv_results["Precision"] = cv_results["Precision"].map("{:.1%}".format)
cv_results["Recall"] = cv_results["Recall"].map("{:.1%}".format)

display(cv_results)
# The tree caught 311 of 397 losses in 2015 and 374 of 477 in 2016. Two similar years are encouraging, but future sales could follow a different pattern.

# %% 35 · Compare warnings with actual losses
# Read the bars on the left as shares of all actual losses. The bars on the right start with all the warnings instead.
import numpy as np
import matplotlib.pyplot as plt

tree_cv = (
    cv_results[cv_results["Model"] == "Decision tree"]
    .reset_index(drop=True)
)

period_labels = [
    "Validate " + period.split("->")[-1].strip()
    for period in tree_cv["Validation period"]
]

caught = tree_cv["Losses caught"].to_numpy()
missed = tree_cv["Losses missed"].to_numpy()
false_alarms = tree_cv["False alarms"].to_numpy()

actual_losses = caught + missed
loss_warnings = caught + false_alarms

recall = caught / actual_losses
missed_share = missed / actual_losses
precision = caught / loss_warnings
false_alarm_share = false_alarms / loss_warnings

positions = np.arange(len(tree_cv))

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Decision tree: validation results at a glance", fontsize=16)

# Left: Of all actual losses, how many did the tree catch?
axes[0].barh(
    positions, recall, color="seagreen", label="Losses caught"
)
axes[0].barh(
    positions, missed_share, left=recall,
    color="firebrick", label="Losses missed"
)

for i in range(len(tree_cv)):
    axes[0].text(
        recall[i] / 2, i,
        f"Caught {caught[i]} ({recall[i]:.0%})",
        ha="center", va="center", color="white", fontweight="bold"
    )
    axes[0].text(
        recall[i] + missed_share[i] / 2, i,
        f"Missed {missed[i]} ({missed_share[i]:.0%})",
        ha="center", va="center", color="white", fontweight="bold"
    )

axes[0].set_title("Among actual loss lines")
axes[0].set_xlabel("Share of actual losses")
axes[0].set_yticks(positions)
axes[0].set_yticklabels(period_labels)
axes[0].set_xlim(0, 1)
axes[0].set_xticks(np.linspace(0, 1, 5))
axes[0].set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
axes[0].invert_yaxis()

# Right: Of all loss warnings, how many were correct?
axes[1].barh(
    positions, precision, color="seagreen", label="Correct warnings"
)
axes[1].barh(
    positions, false_alarm_share, left=precision,
    color="darkorange", label="False alarms"
)

for i in range(len(tree_cv)):
    axes[1].text(
        precision[i] / 2, i,
        f"Correct {caught[i]} ({precision[i]:.0%})",
        ha="center", va="center", color="white", fontweight="bold"
    )
    axes[1].text(
        1.02, i,
        f"{false_alarms[i]} false alarms ({false_alarm_share[i]:.1%})",
        ha="left", va="center"
    )

axes[1].set_title("Among loss warnings")
axes[1].set_xlabel("Share of loss warnings")
axes[1].set_yticks(positions)
axes[1].set_yticklabels(period_labels)
axes[1].set_xlim(0, 1.45)
axes[1].set_xticks(np.linspace(0, 1, 5))
axes[1].set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
axes[1].invert_yaxis()

baseline_cv = cv_results[
    cv_results["Model"] == "Always predict no loss"
]
baseline_note = "Baseline: " + " | ".join(
    f"{period.split('->')[-1].strip()}: caught 0, "
    f"missed {int(row['Losses missed'])} losses, 0 false alarms"
    for period, (_, row) in zip(
        baseline_cv["Validation period"],
        baseline_cv.iterrows()
    )
)

fig.text(0.5, 0.03, baseline_note, ha="center", fontsize=10)
fig.text(
    0.5, 0.08,
    "Bar labels show counts and percentages. The baseline avoids false alarms "
    "by never warning about a loss.",
    ha="center", fontsize=10
)

plt.tight_layout(rect=[0, 0.13, 1, 0.92])
plt.show()
# In both years the tree caught about 78% of losses and about 93% of warnings were correct. Could a lower warning cutoff catch more losses at an acceptable cost?

# %% 36 · Change the warning cutoff
# Try five cutoffs on the 2015 and 2016 checks. A warning appears when the tree’s loss score exceeds the cutoff, while the customer’s discount stays the same.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.base import clone
from sklearn.metrics import precision_score, recall_score

years = df["Order Date"].dt.year

folds = [
    ("2014 -> 2015", 2014, 2015),
    ("2014-2015 -> 2016", 2015, 2016),
]

thresholds = [0.25, 0.35, 0.50, 0.65, 0.75]
threshold_rows = []

for fold_name, train_through, validation_year in folds:
    train_mask = years <= train_through
    validation_mask = years == validation_year

    X_train_fold = X.loc[train_mask]
    y_train_fold = y.loc[train_mask]
    X_valid_fold = X.loc[validation_mask]
    y_valid_fold = y.loc[validation_mask].to_numpy()

    # Fit a fresh copy using only the earlier years.
    fold_model = clone(model)
    fold_model.fit(X_train_fold, y_train_fold)

    tree = fold_model.named_steps["decisiontreeclassifier"]
    loss_class_index = list(tree.classes_).index(1)

    loss_probabilities = fold_model.predict_proba(
        X_valid_fold
    )[:, loss_class_index]

    for threshold in thresholds:
        # A tie at 50% predicts no loss, matching the tree's default behavior.
        predicted = (loss_probabilities > threshold).astype(int)

        caught = int(((y_valid_fold == 1) & (predicted == 1)).sum())
        missed = int(((y_valid_fold == 1) & (predicted == 0)).sum())
        false_alarms = int(((y_valid_fold == 0) & (predicted == 1)).sum())

        threshold_rows.append({
            "Validation period": fold_name,
            "Validation year": validation_year,
            "Threshold": threshold,
            "Actual losses": int(y_valid_fold.sum()),
            "Loss warnings": int(predicted.sum()),
            "Losses caught": caught,
            "Losses missed": missed,
            "False alarms": false_alarms,
            "Precision": precision_score(
                y_valid_fold, predicted, zero_division=0
            ),
            "Recall": recall_score(
                y_valid_fold, predicted, zero_division=0
            ),
        })

threshold_results = pd.DataFrame(threshold_rows)

# Show exact counts and percentages in a readable table.
threshold_display = threshold_results[
    [
        "Validation period",
        "Threshold",
        "Actual losses",
        "Loss warnings",
        "Losses caught",
        "Losses missed",
        "False alarms",
        "Precision",
        "Recall",
    ]
].copy()

threshold_display["Threshold"] = threshold_display["Threshold"].map(
    "{:.0%}".format
)
threshold_display["Precision"] = threshold_display["Precision"].map(
    "{:.1%}".format
)
threshold_display["Recall"] = threshold_display["Recall"].map(
    "{:.1%}".format
)

display(threshold_display)

# Plot each metric separately so counts and percentages are not mixed.
plot_data = threshold_results.copy()
plot_data["Threshold (%)"] = plot_data["Threshold"] * 100
plot_data["Precision (%)"] = plot_data["Precision"] * 100
plot_data["Recall (%)"] = plot_data["Recall"] * 100

metrics = [
    ("Precision (%)", "Precision: how many warnings were right?", "percent"),
    ("Recall (%)", "Recall: how many losses were caught?", "percent"),
    ("False alarms", "False alarms: profitable lines flagged", "count"),
    ("Losses missed", "Missed losses: loss lines not flagged", "count"),
]

colors = {2015: "teal", 2016: "darkorange"}
markers = {2015: "o", 2016: "s"}

fig, axes = plt.subplots(2, 2, figsize=(14, 9))
fig.suptitle(
    "How the loss-warning threshold changes results",
    fontsize=16,
    y=0.99
)

for ax, (metric, title, value_type) in zip(axes.flat, metrics):
    for validation_year, group in plot_data.groupby("Validation year"):
        group = group.sort_values("Threshold (%)")
        x = group["Threshold (%)"].to_numpy()
        values = group[metric].to_numpy()

        ax.plot(
            x,
            values,
            marker=markers.get(validation_year, "o"),
            color=colors.get(validation_year, "gray"),
            linewidth=2,
            label=str(validation_year)
        )

        for x_value, value in zip(x, values):
            label = f"{value:.0f}%" if value_type == "percent" else f"{int(value)}"
            offset = 7 if validation_year == 2015 else -13

            ax.annotate(
                label,
                (x_value, value),
                textcoords="offset points",
                xytext=(0, offset),
                ha="center",
                fontsize=8,
                color=colors.get(validation_year, "gray")
            )

    ax.set_title(title)
    ax.set_xlabel("Threshold for predicting a loss")
    ax.set_xticks([value * 100 for value in thresholds])
    ax.set_xticklabels([f"{value:.0%}" for value in thresholds])
    ax.grid(axis="y", alpha=0.25)

    if value_type == "percent":
        ax.set_ylabel("Percent")
        ax.set_ylim(0, 105)
    else:
        ax.set_ylabel("Number of product lines")
        ax.set_ylim(bottom=0)

handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(
    handles,
    labels,
    title="Validation year",
    loc="upper center",
    ncol=2,
    bbox_to_anchor=(0.5, 0.94)
)

fig.text(
    0.5,
    0.02,
    "A lower threshold usually creates more warnings: it may catch more losses, "
    "but can also create more false alarms.",
    ha="center",
    fontsize=10
)

plt.tight_layout(rect=[0, 0.06, 1, 0.88])
plt.show()
# Across both years, dropping from 50% to 25% caught 16 more losses and added 41 false alarms. Whether those extra reviews are worthwhile depends on their cost and how much loss staff could prevent.
