# ISM2411 Lab 15 - Aggregate & Chart - Capstone Warm-up
# Sebastian Martinez
# AI USE: Generator (ChatGPT drafted the Python code, charts and reflection.)
from calendar import month_abbr, month_name
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

folder = Path(__file__).resolve().parent
charts = folder / "charts"
charts.mkdir(exist_ok=True)
df = pd.read_csv(folder / "data" / "clean_sales.csv", parse_dates=["order_date"])

# Lab 14 kept refunds as negative amounts. All revenue figures include them.
print(f"All {len(df):,} orders generated ${df['revenue'].sum():,.2f} in net revenue.")

# Give all four charts the same type, spacing and colors.
ink, teal, blue = "#152E46", "#00776E", "#527CA6"
plt.rcParams.update({"text.parse_math": False, "font.size": 11,
                     "text.color": ink, "axes.labelcolor": ink,
                     "xtick.color": ink, "ytick.color": ink, "axes.labelpad": 9})


def make_chart(title, finding, note, horizontal=False):
    fig, ax = plt.subplots(figsize=(11, 7.8 if horizontal else 6.2))
    fig.subplots_adjust(left=0.19 if horizontal else 0.14, right=0.96,
                        top=0.79, bottom=0.18)
    fig.text(0.04, 0.90, title, fontsize=21, weight="bold")
    fig.text(0.04, 0.835, finding, fontsize=12)
    fig.text(0.04, 0.04, note, fontsize=10, color="#475F72")
    ax.set_axisbelow(True)
    ax.grid(axis="x" if horizontal else "y", color="#DBE4EB")
    ax.spines[["top", "left", "right"]].set_visible(False)
    ax.spines["bottom"].set_color("#B4C4D0")
    ax.tick_params(length=0, pad=7)
    return fig, ax


# Q1. Revenue by region
# Which region brought in the most revenue, and how far above average was it?
regions = df.groupby("region")["revenue"].sum().reset_index()
regions = regions.sort_values("revenue", ascending=False)
top = regions.iloc[0]
region_avg = regions["revenue"].mean()
lead = top["revenue"] / region_avg - 1
unknown = df["region"].isna()

fig, ax = make_chart(
    "Revenue by region",
    f"The {top['region']} led with ${top['revenue']:,.2f}, {lead:.1%} above the four-region average.",
    f"Based on {(~unknown).sum():,} orders with a region. The other {unknown.sum()} orders "
    f"accounted for ${df.loc[unknown, 'revenue'].sum():,.2f}."
)
bars = ax.bar(regions["region"], regions["revenue"], width=0.62,
              color=[teal] + [blue] * (len(regions) - 1))
ax.bar_label(bars, labels=[f"${v:,.2f}" for v in regions["revenue"]], padding=6, weight="bold")
ax.set(xlabel="Region", ylabel="Net revenue (USD)", ylim=(0, top["revenue"] * 1.16))
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
fig.savefig(charts / "q1_revenue_by_region.png", dpi=160)
plt.close(fig)
# The South generated $605,454.95, which was 28.6% above the regional average of $470,758.98.


# Q2. Monthly revenue trend
# Which month had the most revenue, and how did it compare with an average month?
df["month"] = df["order_date"].dt.month
monthly = df.groupby("month")["revenue"].sum().reindex(range(1, 13))
peak = monthly.idxmax()
average = monthly.mean()
difference = monthly.max() - average
undated = df["order_date"].isna()

fig, ax = make_chart(
    "Monthly revenue in 2025",
    f"Revenue peaked in {month_name[peak]} at ${monthly.max():,.2f}, "
    f"${difference:,.2f} ({difference / average:.1%}) above average.",
    f"Based on {(~undated).sum():,} dated orders. The {undated.sum()} orders without a date "
    f"accounted for ${df.loc[undated, 'revenue'].sum():,.2f}."
)
ax.axhline(average, color=blue, linestyle="--", label=f"Monthly average   ${average:,.2f}")
ax.plot(monthly.index, monthly, color=teal, marker="o", markersize=7, linewidth=2.7)
ax.set_xticks(monthly.index, [month_abbr[m] for m in monthly.index])
ax.set(xlabel="Month", ylabel="Net revenue (USD)", ylim=(100000, 220000))
ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
ax.annotate(f"${monthly.max():,.2f}", (peak, monthly.max()), xytext=(0, 12),
            textcoords="offset points", ha="center", weight="bold")
ax.legend(loc="upper left", frameon=False)
fig.savefig(charts / "q2_monthly_trend.png", dpi=160)
plt.close(fig)
# December led with $199,684.11, or $41,800.68 (26.5%) above the monthly average of $157,883.43.


# Q3. Order size distribution
# Does the mean or the median better describe what a typical order is worth?
median = df["revenue"].median()
mean = df["revenue"].mean()
print(f"Median order value = ${median:,.2f}")
print(f"Mean order value = ${mean:,.2f}")
large = df["revenue"] >= 1000
large_share = df.loc[large, "revenue"].sum() / df["revenue"].sum()

fig, ax = make_chart(
    "Order size distribution",
    f"Large orders pulled the mean up to ${mean:,.2f}. The median order was ${median:,.2f}.",
    f"All {len(df):,} orders, including {(df['revenue'] < 0).sum()} refunds. "
    "Each bar counts orders in one of 20 equal revenue ranges."
)
# Exercise 5. Seaborn labels the count axis automatically. With Matplotlib's
# hist(), I have to add that label myself. Here I made it more specific.
sns.histplot(data=df, x="revenue", bins=20, color=teal, alpha=1, edgecolor="white", ax=ax)
counts = ax.containers[0]
ax.bar_label(counts, labels=[f"{v:,.0f}" if v else "" for v in counts.datavalues],
             padding=4, fontsize=9)
ax.set(xlabel="Net revenue per order (USD)", ylabel="Number of orders")
ax.set_ylim(0, max(counts.datavalues) * 1.14)
ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.xaxis.set_major_formatter(lambda x, _: f"-${-x:,.0f}" if x < 0 else f"${x:,.0f}")
ax.text(0.47, 0.73, "Orders of $1,000 or more", transform=ax.transAxes, weight="bold", fontsize=13)
ax.text(0.47, 0.59, f"{large.sum():,} orders ({large.mean():.1%} of the total) generated\n"
        f"{large_share:.1%} of net revenue.", transform=ax.transAxes, fontsize=12, linespacing=1.5,
        bbox=dict(facecolor="white", edgecolor="none", pad=4))
fig.savefig(charts / "q3_order_distribution.png", dpi=160)
plt.close(fig)
# The distribution is right-skewed, so the median better represents a typical
# order because a few large purchases raise the mean.


# Q4. Revenue share and order share by product category
# Which categories bring in a larger share of revenue than their share of orders?
# Paired horizontal bars show both percentages on one scale and leave room
# for longer category names. The gap shows where each order is worth more.
categories = df.groupby("product_category").agg(
    revenue=("revenue", "sum"), orders=("order_id", "count")
)
categories["Revenue share"] = categories["revenue"] / df["revenue"].sum()
categories["Order share"] = categories["orders"] / len(df)
categories = categories.sort_values("Revenue share", ascending=False)
leader = categories.iloc[0]

fig, ax = make_chart(
    "Revenue share vs. order share by category",
    f"{leader.name} generated {leader['Revenue share']:.1%} of net revenue "
    f"from {leader['Order share']:.1%} of orders.",
    f"Shares are based on ${df['revenue'].sum():,.2f} in net revenue and {len(df):,} orders across all categories.",
    horizontal=True
)
categories[["Revenue share", "Order share"]].plot.barh(ax=ax, width=0.76, color=[teal, blue])
ax.invert_yaxis()
for bars in ax.containers:
    ax.bar_label(bars, labels=[f"{v:.1%}" for v in bars.datavalues], padding=5, fontsize=10)
ax.set(xlabel="Share of total", ylabel="Product category", xlim=(0, 0.37))
ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
ax.legend(loc="lower right", frameon=False)
fig.savefig(charts / "q4_custom.png", dpi=160)
plt.close(fig)
# Electronics had the largest gap at 20.1 percentage points. Furniture,
# Appliances and Software also earned a larger share of revenue than of orders.


# Exercise 6. Multiple aggregations
# Each order ID occurs once, so counting IDs gives the order count.
summary = df.groupby("region").agg(
    total_revenue=("revenue", "sum"), order_count=("order_id", "count")
)
summary["average_order_value"] = summary["total_revenue"] / summary["order_count"]
print("\nRegional totals and average order values (USD)")
print(summary.round(2).to_string())
# The South had the most orders (1,465). The North had the highest average
# order value ($454.00), even though it had 419 fewer orders than the South.


# Self-assessment
# 1. The highlighted bar and the labeled peak make the South and December
#    easy to spot. The histogram takes longer to read, so I labeled the
#    counts and called out how much revenue came from large orders. The
#    paired bars show the gap for Electronics without any calculations.
#
# 2. The South earned $605,454.95, 28.6% above the average for the four regions.
#    December earned $199,684.11, 26.5% above the $157,883.43 monthly average.
#    The mean order was $409.32, which was $264.33 above the $144.99 median
#    because a few large orders pulled the average up.
#
# 3. The trickiest part was figuring out why the regional and monthly totals
#    differed. The regional chart leaves out 108 orders with no region, while
#    the monthly chart leaves out 65 with no date. For the capstone, I would
#    check which rows each calculation uses before comparing the results.
