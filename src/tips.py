"""Maraqlı məsləhətlərdən ikisi + düzəlişsiz oxumanın nəticəsi."""
import duckdb
import pandas as pd
import pyarrow.parquet as pq

from common import CSV_PATH, DATA

print("1) DuckDB tip təxmini (DESCRIBE):")
print(duckdb.sql(f"DESCRIBE SELECT * FROM '{CSV_PATH.as_posix()}'").df()[["column_name", "column_type"]].to_string(index=False))

print("\n2) pandas tip təxmini (dtype müdaxiləsiz):")
df = pd.read_csv(CSV_PATH)
print(df.dtypes.to_string())
print(f"   amount sütununda ədəd olmayan dəyər: {pd.to_numeric(df['amount'], errors='coerce').isna().sum()}")

print("\n3) Parquet metadata (zstd):")
md = pq.ParquetFile(DATA / "sales_zstd.parquet").metadata
print(f"   sətir: {md.num_rows:,}, row group: {md.num_row_groups}, sütun: {md.num_columns}")
col = md.row_group(0).column(3)
print(f"   amount: sıxışdırma={col.compression}, min={col.statistics.min}, max={col.statistics.max}")
