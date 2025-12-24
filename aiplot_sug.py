#!/usr/bin/env python3

 

"""
Analyze a CSV file and print possible 2D / 3D graphs that can be generated.

 

Requirements:
    pip install pandas numpy

 

Usage:
    python suggest_plots.py yourfile.csv
"""

 

import sys
import pandas as pd
import numpy as np

 

def analyze_columns(df: pd.DataFrame):
    """
    Classify columns into numeric, categorical, and datetime.
    """
    numeric_cols = []
    categorical_cols = []
    datetime_cols = []
    for col in df.columns:
        series = df[col]
        # Try to detect datetime
        if pd.api.types.is_datetime64_any_dtype(series):
            datetime_cols.append(col)
        else:
            # Try to parse as datetime if object-like
            if series.dtype == "object":
                try:
                    parsed = pd.to_datetime(series, errors="raise")
                    datetime_cols.append(col)
                    df[col] = parsed
                    continue
                except Exception:
                    pass
        # Now detect numeric vs categorical
        if pd.api.types.is_numeric_dtype(series):
            numeric_cols.append(col)
        else:
            categorical_cols.append(col)
    return numeric_cols, categorical_cols, datetime_cols

 

 

def print_2d_suggestions(numeric_cols, categorical_cols, datetime_cols):
    print("\n=== Possible 2D Graphs ===")
    if not numeric_cols:
        print("No numeric columns found ’ very limited plotting options.")
        return

    # 1. Single numeric vs index / time
    print("\n1) Single numeric column plots:")
    for col in numeric_cols:
        print(f"   - Line plot: {col} vs row index")
        print(f"   - Histogram: distribution of {col}")
        print(f"   - Box plot: distribution of {col}")
    # 2. Numeric vs numeric (scatter, line)
    if len(numeric_cols) >= 2:
        print("\n2) Numeric vs numeric plots (pairs of numeric columns):")
        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                x = numeric_cols[i]
                y = numeric_cols[j]
                print(f"   - Scatter plot: {x} vs {y}")
                print(f"   - Line plot: {y} vs {x}")

    # 3. Categorical vs numeric (bar, box)
    if categorical_cols:
        print("\n3) Categorical vs numeric plots:")
        for cat in categorical_cols:
            for num in numeric_cols:
                print(f"   - Bar plot: average {num} per {cat}")
                print(f"   - Box plot: {num} grouped by {cat}")

    # 4. Time series (datetime vs numeric)
    if datetime_cols:
        print("\n4) Time series plots (datetime vs numeric):")
        for dt in datetime_cols:
            for num in numeric_cols:
                print(f"   - Line plot: {num} vs {dt}")
                print(f"   - Scatter plot: {num} vs {dt}")

 

 

def print_3d_suggestions(numeric_cols, categorical_cols, datetime_cols):
    print("\n=== Possible 3D Graphs ===")

 

    if len(numeric_cols) < 3:
        print("Fewer than 3 numeric columns ’ limited 3D options.")
    else:
        print("\n1) 3D scatter plots (triplets of numeric columns):")
        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                for k in range(j + 1, len(numeric_cols)):
                    x = numeric_cols[i]
                    y = numeric_cols[j]
                    z = numeric_cols[k]
                    print(f"   - 3D scatter: {x} vs {y} vs {z}")

 

    # Optional: 3D with time as one axis, if datetime present
    if datetime_cols and len(numeric_cols) >= 2:
        print("\n2) 3D plots with time axis (datetime + 2 numeric):")
        for dt in datetime_cols:
            for i in range(len(numeric_cols)):
                for j in range(i + 1, len(numeric_cols)):
                    x = dt
                    y = numeric_cols[i]
                    z = numeric_cols[j]
                    print(f"   - 3D line/scatter: {x} (time) vs {y} vs {z}")

 

 

def main():
    if len(sys.argv) != 2:
        print("Usage: python suggest_plots.py <csv_file>")
        sys.exit(1)
    csv_file = sys.argv[1]
    
    try:
        df = pd.read_csv(csv_file)
    except Exception as e:
        print(f"Error reading CSV file '{csv_file}': {e}")
        sys.exit(1)
        
    print(f"Loaded CSV file: {csv_file}")
    print(f"Columns: {list(df.columns)}")
    numeric_cols, categorical_cols, datetime_cols = analyze_columns(df)
    print("\nDetected column types:")
    print(f"  Numeric     : {numeric_cols}")
    print(f"  Categorical : {categorical_cols}")
    print(f"  Datetime    : {datetime_cols}")
    print_2d_suggestions(numeric_cols, categorical_cols, datetime_cols)
    print_3d_suggestions(numeric_cols, categorical_cols, datetime_cols)

if __name__ == "__main__":
    main()

 

