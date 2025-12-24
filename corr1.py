import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

def create_demo_dataset(n=200):
    np.random.seed(42
    # Datetime: daily series
    dates = pd.date_range(start="2024-01-01", periods=n, freq="D")


    # height ~ N(170, 10)
    height = np.random.normal(170, 10, size=n)

 

    # weight correlated with height
    weight = 0.6 * height + np.random.normal(0, 5, size=n)

 

    # income: right-skewed (exponential)
    income = np.random.exponential(scale=50000, size=n)

 

    # category: 3 groups with different income levels
    groups = np.random.choice(["A", "B", "C"], size=n, p=[0.4, 0.3, 0.3])
    income += np.where(groups == "B", 20000, 0)   # group B richer
    income += np.where(groups == "C", -10000, 0)  # group C poorer

 

    # metric with upward time trend
    metric = 10 + 0.05 * np.arange(n) + np.random.normal(0, 0.5, n)

 

    df = pd.DataFrame({
        "date": dates,
        "height": height,
        "weight": weight,
        "income": income,
        "group": groups,
        "metric": metric,
    })

 

    return df

 

 

# 1) Numeric correlation (height vs weight)
def pattern_numeric_correlation(df):
    h = df["height"]
    w = df["weight"]
    r = h.corr(w)
    print("=== 1) Numeric Correlation: height vs weight ===")
    print("Pearson r =", r)
    if abs(r) >= 0.7:
        print("Strong correlation.")
    elif abs(r) >= 0.4:
        print("Moderate correlation.")
    else:
        print("Weak/no correlation.")
    print()

 

 

# 2) Skewness (income)
def pattern_skewness(df):
    inc = df["income"]
    skew = inc.skew()
    print("=== 2) Skewness: income ===")
    print("Skew =", skew)
    if abs(skew) > 1:
        direction = "right" if skew > 0 else "left"
        print(f"Strongly {direction}-skewed distribution.")
    else:
        print("Roughly symmetric / mildly skewed.")
    print()

 

 

# 3) Outliers (height)
def pattern_outliers(df):
    x = df["height"].dropna()
    mean = x.mean()
    std = x.std(ddof=0)
    z = (x - mean) / std
    outliers = x[abs(z) > 3]
    frac = len(outliers) / len(x)

 

    print("=== 3) Outliers: height (|z|>3) ===")
    print("Mean:", mean)
    print("Std :", std)
    print("Outliers:", len(outliers))
    print("Outlier fraction:", frac)
    if frac > 0.01:
        print("This column is outlier-heavy.")
    else:
        print("Few or no extreme outliers.")
    print()

 

 

# 4) Category impact (group -> income)
def pattern_category_impact(df):
    grouped = df.groupby("group")["income"].mean()
    mu_min = grouped.min()
    mu_max = grouped.max()
    cat_min = grouped.idxmin()
    cat_max = grouped.idxmax()

 

    diff = mu_max - mu_min
    ratio = mu_max / mu_min if mu_min != 0 else float("inf")

 

    print("=== 4) Category impact: group -> income ===")
    print("Mean income by group:")
    print(grouped)
    print("\nRange of means:", mu_min, "->", mu_max)
    print("Difference:", diff)
    print("Ratio:", ratio)

 

    if abs(diff) > 0.5 * abs(mu_max) or ratio >= 1.5 or ratio == float("inf"):
        print(
            f"Strong category impact: group '{cat_max}' vs '{cat_min}' "
            f"(means {mu_max:.2f} vs {mu_min:.2f})"
        )
    else:
        print("Category impact on income is not very strong.")
    print()

 

 

# 5) Time trend (date -> metric)
def pattern_time_trend(df):
    time_ord = df["date"].map(lambda d: d.toordinal())
    series = df["metric"]
    r_time = np.corrcoef(time_ord, series)[0, 1]

 

    print("=== 5) Time trend: date -> metric ===")
    print("Correlation between time and metric:", r_time)
    if r_time >= 0.3:
        print("Upward trend over time.")
    elif r_time <= -0.3:
        print("Downward trend over time.")
    else:
        print("No clear monotonic time trend.")
    print()

 

 

# ---------- Plotting helpers ----------

 

def plot_numeric_2d(df):
    """Histogram + boxplot for income."""
    income = df["income"].dropna()

 

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    fig.suptitle("Income distribution (2D)")

 

    # Histogram
    axes[0].hist(income, bins=30)
    axes[0].set_title("Histogram")
    axes[0].set_xlabel("income")
    axes[0].set_ylabel("frequency")

 

    # Boxplot
    axes[1].boxplot(income, vert=True)
    axes[1].set_title("Boxplot")
    axes[1].set_ylabel("income")

 

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.show()

 

 

def plot_scatter_2d(df):
    """Scatter plot for height vs weight."""
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(df["height"], df["weight"], alpha=0.6, s=15)
    ax.set_title("Height vs Weight (2D scatter)")
    ax.set_xlabel("height")
    ax.set_ylabel("weight")
    plt.tight_layout()
    plt.show()

 

 

def plot_bar_2d(df):
    """Bar chart for mean income by group."""
    grouped = df.groupby("group")["income"].mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(6, 4))
    grouped.plot(kind="bar", ax=ax)
    ax.set_title("Mean income by group (2D bar)")
    ax.set_xlabel("group")
    ax.set_ylabel("mean income")
    plt.tight_layout()
    plt.show()

 

 

def plot_time_series_2d(df):
    """Line chart for metric over time."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["date"], df["metric"])
    ax.set_title("Metric over time (2D line)")
    ax.set_xlabel("date")
    ax.set_ylabel("metric")
    plt.tight_layout()
    plt.show()

 

 

def plot_scatter_3d(df):
    """3D scatter: height, weight, income."""
    sub = df[["height", "weight", "income"]].dropna()
    sub = sub.sample(n=min(len(sub), 500), random_state=42)

 

    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection="3d")
    ax.scatter(sub["height"], sub["weight"], sub["income"], s=15, alpha=0.6)

 

    ax.set_title("3D scatter: height, weight, income")
    ax.set_xlabel("height")
    ax.set_ylabel("weight")
    ax.set_zlabel("income")
    plt.tight_layout()
    plt.show()

 

def plot_correlation_matrix(df):
    """Compute and plot a correlation matrix for all numeric columns."""
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.shape[1] < 2:
        print("Not enough numeric columns for correlation matrix.")
        return

 

    corr = numeric_df.corr()
    print("=== Correlation Matrix ===")
    print(corr)
    print()

 

    fig, ax = plt.subplots(figsize=(8, 6))
    cax = ax.matshow(corr, cmap="viridis")
    fig.colorbar(cax)

 

    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.columns)))
    ax.set_xticklabels(corr.columns, rotation=90)
    ax.set_yticklabels(corr.columns)

 

    ax.set_title("Correlation Matrix (2D Heatmap)", pad=20)
    plt.tight_layout()
    plt.show()

 

 

def main():
    df = create_demo_dataset(n=200)

 

    # Show first few rows
    print("=== Demo Dataset Head ===")
    print(df.head())
    print()

 

    # Run pattern checks
    pattern_numeric_correlation(df)
    pattern_skewness(df)
    pattern_outliers(df)
    pattern_category_impact(df)
    pattern_time_trend(df)

 

    # 2D plots
    plot_numeric_2d(df)
    plot_scatter_2d(df)
    plot_bar_2d(df)
    plot_time_series_2d(df)

 

    # 3D plot
    plot_scatter_3d(df)
    plot_correlation_matrix(df)

 

 

if __name__ == "__main__":
    main()

