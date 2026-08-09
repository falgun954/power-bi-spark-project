# Power BI Dashboard & Spark Data Processing — Superstore Sales

A hands-on project covering Power BI dashboard development (Advanced DAX, Query Folding, Incremental Refresh, Row-Level Security) and local Apache Spark data processing, built using the Sample Superstore retail dataset (~10,000 records).

## Overview

This repo contains a working Power BI report and a PySpark script that both operate on the same retail sales dataset — one for interactive dashboarding, the other for data processing at the engine level.

## What's Included

| File | Description |
|---|---|
| `Sales.pbix` | Power BI report — KPI cards, regional breakdown, monthly trend, interactive slicer |
| `spark_test.py` | PySpark script that loads the dataset and aggregates sales by region |
| `Project-Summary-and-Notes.md` | Full write-up of what was built and why, in both technical and plain-language form |
| `screenshots/` | Dashboard preview images |

## Power BI Report

**Dashboard features:**
- KPI cards for Total Sales and Total Profit
- Bar chart: Total Sales by Region
- Line chart: Total Sales by Month (custom `OrderMonth` column, sorted chronologically)
- Interactive Region slicer

**DAX measures:**
```dax
Total Sales = SUM('Sample - Superstore'[Sales])
Total Profit = SUM('Sample - Superstore'[Profit])
OrderMonth = FORMAT('Sample - Superstore'[Order Date], "MMM YYYY")
```

**Query Folding**
Verified via Power Query's "View Native Query" to confirm transformations are pushed to the source rather than processed locally.

**Incremental Refresh**
Configured with `RangeStart` / `RangeEnd` parameters:
```
= Table.SelectRows(#"Removed Errors", each DateTime.From([Order Date]) >= RangeStart and DateTime.From([Order Date]) < RangeEnd)
```
Policy: archive 3 years of history, incrementally refresh the most recent 7 days.

**Row-Level Security**
A `WestManager` role restricts visibility to `Region = "West"`. Verified using Power BI's "View as roles" — all visuals correctly re-filter to show only West region data.

## Spark Script

`spark_test.py` starts a local Spark session, loads the Superstore CSV, and aggregates total sales by region:

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import sum as spark_sum, expr

spark = SparkSession.builder.master("local[*]").appName("SuperstoreTest").getOrCreate()

df = spark.read.csv("Sample - Superstore.csv", header=True, inferSchema=True)
df = df.withColumn("Sales", expr("try_cast(Sales as double)"))

result = df.groupBy("Region").agg(spark_sum("Sales").alias("TotalSales"))
result.show()

spark.stop()
```

**Requirements to run:**
- Python 3.13+
- Java 17 (JDK)
- `pip install pyspark`

**Output:**
```
Region     TotalSales
South      388983.585
Central    497800.873
East       672194.054
West       713471.345
```

## What I Learned / Debugged

This project involved real environment setup and troubleshooting, not just following a tutorial:

- Fixed a broken date-axis grouping in Power BI by building a custom month column and switching the chart to a categorical axis
- Diagnosed a DateTime-vs-Date type mismatch in Power Query's incremental refresh filter
- Resolved a Windows PATH conflict between the Microsoft Store's Python stub and a real Python install
- Installed and configured Java for Spark, including JAVA_HOME
- Hit and fixed a Spark 4.x ANSI-mode casting error by switching from `cast()` to `try_cast()`, which handles malformed data gracefully instead of crashing

## Dataset

[Sample Superstore](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) — a public retail sales dataset commonly used for BI training and portfolio projects.
