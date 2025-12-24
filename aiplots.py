import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D


def analyze_columns(df: pd.DataFrame):
    numeric_cols = []
    categorical_cols = []
    datetime_cols = []

    for col in df.columns:
        series = df[col]

        # Detect datetime
        if pd.api.types.is_datetime64_any_dtype(series):
            datetime_cols.append(col)
        else:
            if series.dtype == "object":
                try:
                    parsed = pd.to_datetime(series, errors="raise")
                    datetime_cols.append(col)
                    df[col] = parsed
                    continue
                except:
                    pass

        # Numeric or categorical
        if pd.api.types.is_numeric_dtype(series):
            numeric_cols.append(col)
        else:
            categorical_cols.append(col)

    return numeric_cols, categorical_cols, datetime_cols



# 2D PLOT GENERATION

def generate_2d_plots(df, numeric_cols, categorical_cols, datetime_cols):

    print("\n=== Showing 2D plots ===")

    # 1. Single numeric vs index
    for col in numeric_cols:
        plt.figure(figsize=(10, 6))
        df[col].plot(kind="line")
        plt.title(f"{col} vs index")
        plt.show()

        plt.figure(figsize=(10, 6))
        df[col].plot(kind="hist", bins=30)
        plt.title(f"Histogram of {col}")
        plt.show()

        plt.figure(figsize=(10, 6))
        df[col].plot(kind="box")
        plt.title(f"Boxplot of {col}")
        plt.show()

    # 2. Numeric vs numeric
    for i in range(len(numeric_cols)):
        for j in range(i + 1, len(numeric_cols)):
            x = numeric_cols[i]
            y = numeric_cols[j]

            plt.figure(figsize=(10, 6))
            plt.scatter(df[x], df[y])
            plt.xlabel(x)
            plt.ylabel(y)
            plt.title(f"Scatter: {x} vs {y}")
            plt.show()

            plt.figure(figsize=(10, 6))
            plt.plot(df[x], df[y])
            plt.xlabel(x)
            plt.ylabel(y)
            plt.title(f"Line: {y} vs {x}")
            plt.show()

    # 3. Categorical vs numeric
    for cat in categorical_cols:
        for num in numeric_cols:

            plt.figure(figsize=(10, 6))
            df.groupby(cat)[num].mean().plot(kind="bar")
            plt.title(f"Bar: avg {num} per {cat}")
            plt.show()

            plt.figure(figsize=(10, 6))
            df.boxplot(column=num, by=cat)
            plt.title(f"Boxplot: {num} grouped by {cat}")
            plt.suptitle("")
            plt.show()

    # 4. Datetime vs numeric
    for dt in datetime_cols:
        for num in numeric_cols:
            plt.figure()
            plt.plot(df[dt], df[num])
            plt.xlabel(dt)
            plt.ylabel(num)
            plt.title(f"Time Series: {num} vs {dt}")
            plt.show()


def main():
    if len(sys.argv) != 2:
        print("Usage: python show all plots.py <csv_file>")
        sys.exit(1)

    csv_file = sys.argv[1]

    try:
        df = pd.read_csv(csv_file)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        sys.exit(1)

    numeric_cols, categorical_cols, datetime_cols = analyze_columns(df)

    print("\n=== Detected column types ===")
    print("Numeric     :", numeric_cols)
    print("Categorical :", categorical_cols)
    print("Datetime    :", datetime_cols)

    # Show all plots
    generate_2d_plots(df, numeric_cols, categorical_cols, datetime_cols)
    


if __name__ == "__main__":
    main()

