"""
a) Open the CSV data file

b) Get data set information

c) Identify columns

d) Identify data types

e) Identify relations between data types

f) Find out best statistical methods to analyze based on data types and columns

g) Compute Statistics run the analysis

h) Generate Plots

i) Write PDF

Format properly for readability

Compose each graph on the page layout properly

print it
 
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

#(a)

file=input("enter name of csv file: ").strip()
df=pd.read_csv(file)

#(b,c,d)

print(f"shape of csv: \n {df.shape} \n")
print(f"data types of columns in csv:\n {df.dtypes} \n")
print(f"missing values in csv:\n {df.isna().sum()} \n")
print(f"unique values in each col:\n {df.nunique()} \n")
print(f"statistical summary of csv:\n {df.describe()} \n")

#(h)
num_df = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
cat_df =df.select_dtypes(include=["object","bool","category"]).columns.tolist()

print(f"Numerical columns: \n {num_df} \n")
print(f"Catagorical columns: \n {cat_df} \n")

#plots between all numerical columns
if len(num_df)>=2:
    for i in range(len(num_df)):
        for j in range(i+1,len(num_df)):
            x=num_df[i]
            y=num_df[j]
            plt.figure(figsize=(8,5))
            sns.scatterplot(x=df[x],y=df[y])
            plt.title(f"{x} Vs {y}")
            plt.xlabel(x)
            plt.ylabel(y)
            plt.show()
            
#box plots for all numeric columns
for col in num_df:
    plt.figure(figsize=(8,5))
    sns.boxplot(x=df[col])
    plt.title(f"Box plot: {col}")
    plt.xlabel(col)
    plt.show()
    
#pie chats for bool columns
for col in cat_df:
    if df[col].dtype == "bool":
        plt.figure(figsize=(7,7))
        df[col].value_counts().plot(kind="pie", autopct="%1.1f%%")
        plt.title(f"Pie Chart: {col}")
        plt.show()
        

#correlation plots between all numerical columns
if len(num_df)>=2:
    for i in range(len(num_df)):
        for j in range(i+1,len(num_df)):
            x=num_df[i]
            y=num_df[j]
            r = x.corr(y)
            print("Pearson r =", r)
            if abs(r) >= 0.7:
                print("Strong correlation.")
                plt.figure(figsize=(8,5))
                sns.heatmap(corr, annot=True, cmap="coolwarm")
                plt.show()
                
            elif abs(r) >= 0.4:
                print("Moderate correlation.")
                plt.figure(figsize=(8,5))
                sns.heatmap(corr, annot=True, cmap="coolwarm")
                plt.show()
            else:
                print("Weak/no correlation.")
            print()
