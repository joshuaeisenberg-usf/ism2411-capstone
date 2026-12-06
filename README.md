# ISM2411 Capstone Project: Supply Chain Shipment and Freight Cost Analysis

**Author:** Joshua Eisenberg  
**Course:** ISM2411  

## Project Overview
For the ISM2411 capstone project, I looked at the company's shipping dataset (`capstone_shipments.csv`) to see where we are overspending on shipping and where our deliveries are running late. After cleaning the raw file in Python using pandas—getting rid of duplicate rows, invalid ship dates, negative shipping charges, fake unit numbers, and carrier typos—I had **4,585 valid shipments** left to work with. Using that clean dataset, I answered three business questions looking at carrier cost vs. on-time delivery, product category shipping costs, and warehouse shipping efficiency.

## Repository Structure
```text
ism2411-capstone/
├── capstone_eisenberg.py               # Main Python script for cleaning, analysis, and charts
├── report_eisenberg.pdf                # 2-page project report with findings and recommendations
├── README.md                           # Project overview, run instructions, and AI disclosure
├── data/
│   ├── capstone_shipments.csv          # Raw shipping dataset
│   └── clean_data.csv                  # Cleaned dataset (4,585 rows)
└── charts/
    ├── q1_carrier_performance.png      # Carrier on-time delivery rate and average freight cost
    ├── q2_category_freight_pct.png     # Freight cost as a percentage of order value by category
    └── q3_warehouse_performance.png    # Shipment volume and on-time delivery rate by warehouse
```

## How to Run the Code
1. Make sure Python 3 is installed along with `pandas`, `matplotlib`, and `seaborn`:
   ```bash
   pip install pandas matplotlib seaborn
   ```
2. Open a terminal inside the `ism2411-capstone` folder and run:
   ```bash
   python capstone_eisenberg.py
   ```
3. The script will clean the raw dataset, print the summary tables and findings, save the three charts into the `charts/` folder, and save the cleaned dataset as `data/clean_data.csv`.

## Key Findings
* **Shipping Carrier Performance:** I found that paying the most money does not actually mean you're getting better delivery performance all of the time. Swift Line Freight delivers on time **99.5%** of the time at an average freight cost of **$66.19** per shipment, which is the same as Coastal Express's **99.5%** on-time rate while saving **$22.72 per order** ($88.91 versus $66.19). Gulf Parcel is the cheapest at **$50.40** per shipment, but it has the lowest on-time rate at **61.9%**.
* **Product Category Shipping Costs:** I found that shipping costs take up a much bigger part of the order total for lower-priced, heavier items than for more expensive ones. Groceries spend an average of **15.22%** of their order value on shipping, while Electronics only spend **3.36%** ($62.79 average freight across 733 orders totaling $2,789,857.19), which is over 4.5 times lower than Groceries.
* **Warehouse Performance and Shipping Volume:** I found that handling more shipments does not actually mean a warehouse is going to fall behind on deliveries. Tampa has the most volume with **1,396 shipments** while still keeping an **85.6%** on-time delivery rate (and Atlanta has the highest rate overall at **86.4%** with **1,153 shipments**), whereas Dallas has **23.9% fewer shipments** than Tampa (**1,063 shipments**), but has the lowest on-time delivery rate at **80.2%**.

## AI Disclosure
I used Google Gemini during this project to help troubleshoot pandas and matplotlib syntax, double-check my data cleaning steps, and edit the wording of my report and documentation so everything read clearly. I ran and verified all the code myself, and all of the analysis and final recommendations are my own.
