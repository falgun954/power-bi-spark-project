from pyspark.sql import SparkSession
from pyspark.sql.functions import sum as spark_sum, expr

spark = SparkSession.builder.master("local[*]").appName("SuperstoreTest").getOrCreate()

df = spark.read.csv(r"C:\Users\bsiva\Downloads\archive\Sample - Superstore.csv", header=True, inferSchema=True)

# try_cast returns null on failure instead of raising an error
df = df.withColumn("Sales", expr("try_cast(Sales as double)"))

print("Total rows loaded:", df.count())

result = df.groupBy("Region").agg(spark_sum("Sales").alias("TotalSales"))
result.show()

spark.stop()