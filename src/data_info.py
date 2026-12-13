"""Addım 2: faylın sətir sayı və ölçüsü."""
from common import CSV_PATH

size_mb = CSV_PATH.stat().st_size / 1024 / 1024
with open(CSV_PATH, encoding="utf-8") as f:
    lines = sum(1 for _ in f)

print(f"Fayl        : {CSV_PATH.name}")
print(f"Sətir (cəmi): {lines:,}  (başlıq daxil)")
print(f"Data sətri  : {lines - 1:,}")
print(f"Ölçü        : {size_mb:.2f} MB")
