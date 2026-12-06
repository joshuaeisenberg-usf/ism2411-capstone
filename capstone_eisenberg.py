"""
ISM2411 Capstone Project - Supply Chain Management Analysis
Author: Joshua Eisenberg
Description: Cleans the outbound shipping dataset (capstone_shipments.csv) and
answers three business questions looking at carrier cost vs. on-time delivery,
product category freight costs, and warehouse shipping efficiency.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Make sure the charts and data folders exist so the script saves files cleanly
os.makedirs("charts", exist_ok=True)
os.makedirs("data", exist_ok=True)

# --- 1. LOAD ---
DATA_FILE = "data/capstone_shipments.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# --- 2. CLEAN ---
# Clean up column names so they are lowercase with underscores
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop exact duplicate rows so orders aren't counted twice
df = df.drop_duplicates()

# Convert ship_date to datetime and turn invalid entries like 'pending' into NaT
df["ship_date"] = pd.to_datetime(df["ship_date"], format="mixed", errors="coerce")

# Remove rows that don't have a valid ship_date
df = df.dropna(subset=["ship_date"])

# Strip '$' and ',' from order_value and freight_cost so we can convert them to floats
df["order_value"] = df["order_value"].str.replace("$", "", regex=False).str.replace(",", "", regex=False).astype(float)
df["freight_cost"] = df["freight_cost"].str.replace("$", "", regex=False).str.replace(",", "", regex=False).astype(float)

# Filter out negative freight costs since those represent carrier credits rather than actual shipping fees
df = df[df["freight_cost"] >= 0]

# Remove rows with 0 units or 9999 placeholder values
df = df[(df["units"] > 0) & (df["units"] != 9999)]

# Label missing warehouse entries as 'Unknown' instead of throwing away the whole order
df["warehouse"] = df["warehouse"].fillna("Unknown")

# Fill missing actual_days using the median delivery time
df["actual_days"] = df["actual_days"].fillna(df["actual_days"].median())

# Clean up extra spaces/capitalization in carrier names and fix spelling typos
df["carrier"] = df["carrier"].str.strip().str.title()
df["carrier"] = df["carrier"].replace({
    "Costal Express": "Coastal Express",
    "Gulf  Parcel": "Gulf Parcel"
})

print("Clean shape:", df.shape)

# --- 3. DERIVED COLUMNS ---
df["month"] = df["ship_date"].dt.month
df["quarter"] = df["ship_date"].dt.quarter
df["days_late"] = df["actual_days"] - df["promised_days"]
df["on_time"] = df["actual_days"] <= df["promised_days"]
df["freight_pct_of_order"] = (df["freight_cost"] / df["order_value"]) * 100

# --- 4. DESCRIPTIVE SUMMARY ---
print("\nDescriptive stats (clean):")
print(df.describe())

print("\nShipments and On-Time Rate by Carrier:")
print(df.groupby("carrier").agg(
    shipments=("shipment_id", "count"),
    avg_freight=("freight_cost", "mean"),
    avg_days_late=("days_late", "mean"),
    on_time_rate=("on_time", "mean")
))

print("\nShipments and Avg Freight by Warehouse:")
print(df.groupby("warehouse").agg(
    shipments=("shipment_id", "count"),
    total_order_value=("order_value", "sum"),
    avg_freight=("freight_cost", "mean"),
    on_time_rate=("on_time", "mean")
))

print("\nShipments and Avg Freight by Product Category:")
print(df.groupby("product_category").agg(
    shipments=("shipment_id", "count"),
    total_order_value=("order_value", "sum"),
    avg_freight=("freight_cost", "mean"),
    on_time_rate=("on_time", "mean")
))

# --- 5. BUSINESS QUESTION 1 ---
# Question 1: Shipping Carrier Performance
# How do the four shipping carriers compare in terms of average freight cost and
# on-time delivery rates? Does paying more for a shipping carrier actually result
# in more reliable deliveries, or are some carriers able to provide better service
# at a lower cost?

q1 = df.groupby("carrier").agg(
    shipments=("shipment_id", "count"),
    avg_freight=("freight_cost", "mean"),
    avg_days_late=("days_late", "mean"),
    on_time_rate=("on_time", "mean")
).reset_index()
q1["on_time_pct"] = (q1["on_time_rate"] * 100).round(1)
q1["avg_freight"] = q1["avg_freight"].round(2)
q1 = q1.sort_values("on_time_pct", ascending=False)
print("\n--- Business Question 1: Carrier Performance ---")
print(q1)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

sns.barplot(data=q1, x="carrier", y="on_time_pct", hue="carrier", palette="Blues_d", legend=False, ax=axes[0])
axes[0].set_title("On-Time Delivery Rate by Carrier (%)")
axes[0].set_xlabel("Shipping Carrier")
axes[0].set_ylabel("On-Time Delivery Rate (%)")
axes[0].set_ylim(0, 110)
axes[0].tick_params(axis="x", rotation=20)

sns.barplot(data=q1, x="carrier", y="avg_freight", hue="carrier", palette="Oranges_d", legend=False, ax=axes[1])
axes[1].set_title("Average Freight Cost by Carrier ($)")
axes[1].set_xlabel("Shipping Carrier")
axes[1].set_ylabel("Average Freight Cost ($)")
axes[1].tick_params(axis="x", rotation=20)

plt.tight_layout()
plt.savefig("charts/q1_carrier_performance.png", dpi=150, bbox_inches="tight")
plt.show()

# Q1 Finding: I found that Swift Line Freight delivers on time 99.5% of the time at an average cost of $66.19 per shipment, matching Coastal Express's 99.5% on-time rate while saving $22.72 per order ($88.91 vs. $66.19). Gulf Parcel is the cheapest at $50.40, but its on-time rate drops to 61.9%.
# --- 6. BUSINESS QUESTION 2 ---
# Question 2: Product Category Shipping Costs
# Which product categories have the highest average shipping costs compared to their
# total order value? Are certain categories spending a larger percentage of their
# order value on shipping, and what does this tell us about their shipping expenses?

q2 = df.groupby("product_category").agg(
    shipments=("shipment_id", "count"),
    total_order_value=("order_value", "sum"),
    total_freight=("freight_cost", "sum"),
    avg_freight=("freight_cost", "mean"),
    avg_freight_pct=("freight_pct_of_order", "mean")
).reset_index()
q2["freight_share_of_total_value"] = ((q2["total_freight"] / q2["total_order_value"]) * 100).round(2)
q2["avg_freight"] = q2["avg_freight"].round(2)
q2["avg_freight_pct"] = q2["avg_freight_pct"].round(2)
q2 = q2.sort_values("avg_freight_pct", ascending=False)
print("\n--- Business Question 2: Product Category Shipping Costs ---")
print(q2)

plt.figure(figsize=(9, 5))
sns.barplot(data=q2, x="product_category", y="avg_freight_pct", hue="product_category", palette="viridis", legend=False)
plt.title("Average Freight Cost as a Percentage of Order Value by Category")
plt.xlabel("Product Category")
plt.ylabel("Average Freight Cost (% of Order Value)")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig("charts/q2_category_freight_pct.png", dpi=150, bbox_inches="tight")
plt.show()

# Q2 Finding: I found that Groceries spend an average of 15.22% of their order value on shipping ($82.81 average freight across 926 orders totaling $723,241.44), which is more than 4.5 times higher than Electronics at 3.36% ($62.79 average freight across 733 orders totaling $2,789,857.19).

# --- 7. BUSINESS QUESTION 3 ---
# Question 3: Warehouse Performance and Shipping Volume
# How do the four warehouses compare in shipment volume and on-time delivery rates?
# Does handling a higher number of shipments affect a warehouse's ability to deliver
# orders on time, or are some warehouses managing higher volumes more efficiently than others?

q3_df = df[df["warehouse"] != "Unknown"]
q3 = q3_df.groupby("warehouse").agg(
    shipments=("shipment_id", "count"),
    total_order_value=("order_value", "sum"),
    avg_freight=("freight_cost", "mean"),
    on_time_rate=("on_time", "mean")
).reset_index()
q3["on_time_pct"] = (q3["on_time_rate"] * 100).round(1)
q3 = q3.sort_values("shipments", ascending=False)
print("\n--- Business Question 3: Warehouse Volume vs. On-Time Rate ---")
print(q3)

fig, axes = plt.subplots(1, 2, figsize=(11, 5))

sns.barplot(data=q3, x="warehouse", y="shipments", hue="warehouse", palette="Greens_d", legend=False, ax=axes[0])
axes[0].set_title("Total Shipment Volume by Warehouse")
axes[0].set_xlabel("Warehouse")
axes[0].set_ylabel("Number of Shipments")

sns.barplot(data=q3, x="warehouse", y="on_time_pct", hue="warehouse", palette="Purples_d", legend=False, ax=axes[1])
axes[1].set_title("On-Time Delivery Rate by Warehouse (%)")
axes[1].set_xlabel("Warehouse")
axes[1].set_ylabel("On-Time Delivery Rate (%)")
axes[1].set_ylim(0, 100)

plt.tight_layout()
plt.savefig("charts/q3_warehouse_performance.png", dpi=150, bbox_inches="tight")
plt.show()

# Q3 Finding: I found that Tampa handles the highest volume with 1,396 shipments while keeping an 85.6% on-time delivery rate, whereas Dallas handles 23.9% fewer shipments (1,063) yet drops to the lowest on-time rate at 80.2%.

# --- 8. SAVE CLEAN DATA ---
df.to_csv("data/clean_data.csv", index=False)