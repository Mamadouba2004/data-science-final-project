# CSC 245 Final Project: Supply Chain Resilience and Retail Logistics
## Mamadou Ba

---

## Project Overview

This project analyzes the intersection of retail operations and supply chain vulnerability, with **data cleaning as the central narrative**. Unlike typical projects that treat cleaning as a footnote, this analysis demonstrates how real-world data imperfections cost businesses money and how sophisticated remediation techniques recover valuable insights.

### Key Research Questions
1. What is the "Cost of Poor Data" in retail operations?
2. Which product categories are most vulnerable to data entry errors?
3. How do transaction patterns reveal operational bottlenecks?
4. What data-driven strategies can improve supply chain resilience?

---

## Datasets

### Primary Dataset: Retail Store Sales - Dirty for Data Cleaning
**Link:** https://www.kaggle.com/datasets/ahmedmohamed2003/retail-store-sales-dirty-for-data-cleaning

This dataset is specifically designed with intentional data quality issues:
- Missing values in critical columns
- "ERROR" and "UNKNOWN" placeholder values
- Inconsistent categorical entries (e.g., "Credit Card" vs "CC" vs "credit card")
- Negative quantities (mixing returns with data errors)
- Numerical outliers

### Secondary Dataset: US Supply Chain Risk Analysis (Optional)
**Link:** https://www.kaggle.com/datasets/yuanchunhong/us-supply-chain-risk-analysis-dataset

For extended analysis of supply chain risk factors.

---

## Project Structure

```
supply_chain_project/
├── Supply_Chain_Retail_Analysis.ipynb   # Main Jupyter notebook
├── analysis_script.py                    # Python script version
├── README.md                             # This file
├── data/                                 # Place downloaded datasets here
│   ├── dirty_store_sales.csv
│   └── supply_chain_risk.csv (optional)
└── outputs/                              # Generated files
    ├── cleaned_retail_data.csv
    ├── cleaning_log.csv
    ├── data_quality_assessment.png
    ├── outlier_analysis.png
    ├── cleaning_improvement.png
    ├── pareto_analysis.png
    ├── transaction_heatmap.png
    ├── payment_analysis.png
    └── velocity_error_correlation.png
```

---

## Installation

```bash
# Required packages
pip install pandas numpy matplotlib seaborn scikit-learn

# Optional (for fuzzy string matching)
pip install fuzzywuzzy python-Levenshtein
```

---

## Data Cleaning Techniques Demonstrated

### 1. Probabilistic Imputation
- **Item Name Recovery**: Uses Category + Price lookup to recover missing product names
- **Category Imputation**: Maps Item → Category using complete data reference

### 2. Categorical Standardization (Fuzzy Matching)
- Applies Levenshtein distance to match "CC", "Credit Card", "credit_card" → "Credit Card"
- Documents cardinality reduction (before/after unique values)

### 3. Anomaly Classification
- Distinguishes product **returns** from data entry **errors** using logic:
  - Negative quantity + negative total = Return
  - Negative quantity + positive total = Data Error

### 4. Outlier Detection (IQR Method)
- Identifies statistical outliers using Q1 - 1.5×IQR and Q3 + 1.5×IQR
- Segments customers into "Standard Retail" vs "Bulk/Wholesale"

### 5. Revenue Leakage Calculation
- Quantifies the **"Cost of Poor Data"**: unrecoverable records × average transaction value

---

## Visualizations Produced

| Visualization | Purpose |
|--------------|---------|
| **Data Quality Assessment** | Bar chart showing problematic % by column |
| **Outlier Analysis** | Box plots and customer segmentation |
| **Cleaning Improvement** | Before/after comparison |
| **Pareto Chart** | 80/20 rule - which categories drive revenue |
| **Transaction Heatmap** | Day × Hour traffic patterns |
| **Payment Analysis** | Revenue and count by payment method |
| **Velocity-Error Correlation** | Tests hypothesis: high-volume = more errors |

---

## Key Deliverables (CSC 245 Requirements)

- [x] **Find and explore a dataset** - Kaggle dirty retail data
- [x] **Clean and prepare data** - Comprehensive cleaning with logging
- [x] **Perform meaningful analysis** - Pareto, segmentation, correlation
- [x] **Create clear visualizations** - 8+ publication-quality charts
- [x] **Communicate insights** - Summary statistics and recommendations

---

## Running the Analysis

### Jupyter Notebook:
```bash
jupyter notebook Supply_Chain_Retail_Analysis.ipynb
```

### Python Script:
```bash
python analysis_script.py
```

---

## Sample Output: Cost of Poor Data

```
💰 COST OF POOR DATA:
   Unrecoverable Records: 245
   Average Transaction Value: $127.84
   Estimated Lost/Untracked Revenue: $31,320.80
```

---

## Presentation Tips

Based on the evaluation criteria:

1. **The Hook (Slide 1)**: "Lost inventory costs retailers $X billion annually. This analysis quantifies that gap."

2. **The Data Reality (Slide 2)**: Show a screenshot of raw dirty data with errors highlighted

3. **Cleaning Narrative (Slides 3-4)**: Walk through the transformation process with before/after metrics

4. **Key Insights (Slides 5-7)**: One visualization per slide, minimal text

5. **The "So What?" (Slide 8)**: Actionable recommendations for data governance

---

## References

1. Kaggle Dataset: Retail Store Sales - Dirty for Data Cleaning
2. Pappalardo et al. (2019) on data quality in retail analytics
3. IQR Method for outlier detection (Tukey, 1977)
