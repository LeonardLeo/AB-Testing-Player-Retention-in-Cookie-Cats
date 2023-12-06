# -*- coding: utf-8 -*-
"""
Created on Tue Dec  5 13:13:48 2023

@author: lEO
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import warnings

warnings.filterwarnings("ignore")




from scipy.stats import chi2_contingency

# Load your dataset
# Replace 'your_dataset.csv' with the actual file path or URL of your dataset
df = pd.read_csv('cookie_cats.csv')

# Display the first few rows of the dataset to understand its structure
print(df.head())

# Explore the data
print(df['version'].value_counts())  # Check the distribution of versions

# Calculate retention rates
retention_1_cross = pd.crosstab(df['version'], df['retention_1'], normalize='index')
retention_7_cross = pd.crosstab(df['version'], df['retention_7'], normalize='index')

print("Retention Rate after 1 day:\n", retention_1_cross)
print("\nRetention Rate after 7 days:\n", retention_7_cross)

# Perform chi-square test for retention_1
chi2_retention_1, p_retention_1, _, _ = chi2_contingency(retention_1_cross)

# Perform chi-square test for retention_7
chi2_retention_7, p_retention_7, _, _ = chi2_contingency(retention_7_cross)

# Print the results
print("\nChi-square test results for retention_1:")
print(f"Chi2 Value: {chi2_retention_1}")
print(f"P-value: {p_retention_1}")

print("\nChi-square test results for retention_7:")
print(f"Chi2 Value: {chi2_retention_7}")
print(f"P-value: {p_retention_7}")

# Check significance level (commonly set at 0.05)
alpha = 0.05

# Draw conclusions
if p_retention_1 < alpha:
    print("\nThere is a significant difference in retention after 1 day between the two groups.")
else:
    print("\nThere is no significant difference in retention after 1 day between the two groups.")

if p_retention_7 < alpha:
    print("There is a significant difference in retention after 7 days between the two groups.")
else:
    print("There is no significant difference in retention after 7 days between the two groups.")
