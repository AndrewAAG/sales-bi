# Multi-Branch Sales Business Intelligence & Data Warehouse System

End-to-end Business Intelligence solution that integrates two structurally different sales data sources (a single full-service branch and a 104-branch multi-country retail network) into a unified dimensional data warehouse, powering an interactive Power BI dashboard for sales, profitability, customer, and discount strategy analysis.

> Academic project — *Fundamentals and Applications of Business Intelligence*, Universitas Katolik Parahyangan (Team of 3)

---

## Business Problem

The company operates two branches with completely different operational maturity and data structures:

- **Branch 1 (Main Branch)** — a full-service branch with complete operational data: registered customers, sales person assignments, shipment tracking, and full product cost (HPP) data.
- **Branch 2 Network** — 104 branches spread across the United Kingdom, Germany, and France, but with minimal data (no customer details, no cost data, no operational tracking).

Leadership had no centralized view of business performance and could not answer fundamental questions:

- Where does revenue actually come from, and which products/regions drive it?
- Which products are best-sellers — and are the best-sellers actually the most *profitable*?
- Which branches/regions perform best, to guide expansion strategy?
- Are current discount strategies effective, or just eroding margin?
- Who are the most loyal customers, and how can retention be improved?

This project builds the data infrastructure and dashboard needed to answer these questions reliably, despite the two source systems being structurally inconsistent.

---

## Tech Stack

| Layer | Tools |
|---|---|
| Source Systems | SQL Server, CSV exports |
| ETL / Transformation | Python (Pandas) |
| Data Warehouse | SQL Server (Star Schema) |
| Visualization | Power BI |
| Version Control | Git / GitHub |

---

## Architecture & ETL Workflow

```
[Branch 1 - SQL Server/CSV]     [Branch 2 - CSV]
   Customer, Address,              SalesHeader,
   Product, ProductCategory,       SalesDetail
   SalesOrderHeader/Detail
            \                          /
             \                        /
              v                      v
        ┌─────────────────────────────────┐
        │   Python (Pandas) Staging Layer  │
        │  Cleansing → Standardization →   │
        │  Business Rule Validation →      │
        │  Dimensional Transformation      │
        └─────────────────────────────────┘
                        │
                        v
        ┌─────────────────────────────────┐
        │  SQL Server Data Warehouse       │
        │  (Star Schema: Fact_Sales +      │
        │   6 Dimension Tables)            │
        └─────────────────────────────────┘
                        │
                        v
        ┌─────────────────────────────────┐
        │     Power BI Dashboard           │
        │  (5 analytical pages)            │
        └─────────────────────────────────┘
```

**Process:**
1. Profile both source systems independently (row counts, null checks, duplicate keys, referential integrity, business rule validation).
2. Cross-source mapping to reconcile naming, format, and structural differences between the two schemas.
3. Build dimension tables in Python, load into SQL Server, retrieve auto-generated surrogate keys.
4. Build the fact table by joining transactional data, then look up surrogate keys from each dimension.
5. Load the completed fact table into the warehouse and connect Power BI for analysis.

---

## Data Quality & Profiling Highlights

Rather than assuming the data was analysis-ready, a structured data quality investigation was performed on both schemas, including:

- **Null & completeness checks** across all source tables (e.g. discovering `SalesPerson` and `CompanyName` were 100% null and unusable for analysis)
- **Duplicate primary key checks** (none found)
- **Referential integrity checks** — uncovered 6,282 orphaned `CustomerID` records and 2,481 orphaned `AddressID` records in the `CustomerAddress` table, which were excluded from the warehouse
- **Business rule validation** — e.g. validating that `TotalDue = SubTotal + TaxAmt + Freight − Discount` held true for all 12,041 transactions (0 violations)
- **Anomaly detection** — identified 200 products with `StandardCost` and `ListPrice` of 0, traced to internal-use products never appearing in any transaction, and excluded them from analysis
- **Date logic correction** — found that `SellStartDate`/`SellEndDate` were placeholder values (`1900-01-01`) for the entire table, making them unusable, and excluded them from the model

This investigation directly shaped key modeling decisions (e.g. why `CostAmount` and `GrossProfitAmount` are `NULL` for Branch 2 transactions — the source data simply doesn't capture cost).

---

## Dimensional Model

**Grain:** One row represents the sale of a single product line item within a single transaction.

**Star Schema:**

```
                    Dim_Branch
                        │
Dim_Channel ─────  Fact_Sales  ───── Dim_Discount
                    │       │
              Dim_Product  Dim_Date
                    │
              Dim_Customer
```

| Dimension | Purpose |
|---|---|
| `Dim_Product` | Product, sub-category, category analysis |
| `Dim_Customer` | Customer loyalty & repeat-purchase analysis |
| `Dim_Date` | Time-based trends (month, quarter, year, weekend/weekday) |
| `Dim_Branch` | Branch & region performance comparison |
| `Dim_Channel` | Online vs. offline sales analysis |
| `Dim_Discount` | Discount rate/band effectiveness analysis |

**Key measures in `Fact_Sales`:** `GrossSalesAmount`, `DiscountAmount`, `NetSalesAmount`, `CostAmount`, `GrossProfitAmount` — all fully additive, flow-type measures.

A core modeling challenge was reconciling two schemas with fundamentally different grains and available attributes (e.g. Branch 1 has customer names and cost data; Branch 2 only has customer IDs and no cost data). This was resolved with `SourceSystem`/`SourceCustomerID` tracking and `NULL`-safe measure calculation per source.

---

## Dashboard & Key Insights

The Power BI report is organized into 5 analytical pages, each answering a specific business question defined above.

### 1. Sales & Channel Performance Overview
![Sales Overview](assets/screenshots/01-sales-overview.png)

- **$41.87M** total gross sales across **10,037 orders** and **127K units sold**
- **85.45%** of net sales come through offline channels vs. **14.55%** online
- **United States accounts for 78.68%** of net sales, with United Kingdom, Germany, and France making up the remainder

### 2. Profitability & Cost Efficiency Analysis
![Profitability Analysis](assets/screenshots/02-profitability.png)

- Gross profit margin is only measurable for the Main Branch (cost data is unavailable for the 104-branch network), revealing a **3.75% gross profit margin** despite **$63M** in net sales — a much thinner margin than gross sales figures alone would suggest
- **Product-level profitability quadrant analysis** (Order Quantity vs. Gross Profit Margin) was the most actionable insight of the project, segmenting products into four strategic groups:
  - **High volume, high margin** → core products to protect and promote
  - **High volume, low/negative margin** → high-selling but margin-eroding products, flagged as candidates to discontinue or reprice
  - **Low volume, high margin** → strong margin but underexposed products, recommended for bundling or targeted discount campaigns to boost volume
  - **Low volume, low margin** → lowest-priority products for the catalog

### 3. Regional & Branch Efficiency Performance
![Regional Performance](assets/screenshots/03-regional.png)

- Clear performance disparity by state/region (e.g. California and Washington significantly outperform other US states in net sales)
- Non-US branches (UK, Germany) contribute **14.76%** of total net sales, providing a data-backed view for expansion prioritization discussions

### 4. Customer Loyalty & Behaviour Analysis
![Customer Loyalty](assets/screenshots/04-customer-loyalty.png)

- **8,000 unique customers** with a **26.57% repeat buyer rate** and an average purchase frequency of **1.51 orders per customer**, highlighting a clear opportunity area for customer retention strategy

### 5. Discount Strategy Analysis
![Discount Strategy](assets/screenshots/05-discount-strategy.png)

- Only **2.66%** of orders include any discount, yet discounted orders show a visibly different margin profile by discount band — providing early evidence on whether the existing discount strategy is calibrated effectively

---

## Repository Structure

```
sales-bi-project/
├── README.md
├── etl_scripts/            # Python ETL scripts 
├── sql/                    # Data warehouse DDL (dimensional model scripts)
├── dashboard/
│   └── dashboard.pbix      # Power BI dashboard file
│   └── PowerBI_Result.pdf  # Dashboard result 
├── data_sources/           # Operational data source
└── assets/
    └── screenshots/        # Dashboard page screenshots used in this README
```


