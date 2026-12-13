"""Addım 4: CSV -> JSON Lines, Parquet (snappy), Parquet (zstd).

Hər format üçün: fayl ölçüsü, yazma müddəti, tam oxuma müddəti,
yalnız amount sütununun oxuma müddəti. Hər müddət 3 ölçmənin ortasıdır.
"""
import json
import statistics
import time

import pandas as pd
import pyarrow as pa
import pyarrow.json as pajson
import pyarrow.parquet as pq

from common import CSV_PATH, DATA, RESULTS

REPEAT = 3


def load_clean_table() -> pa.Table:
    df = pd.read_csv(CSV_PATH, dtype={"amount": "string"})
    df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype("float64")
    return pa.Table.from_pandas(df, preserve_index=False)


def timeit(fn):
    times = []
    for _ in range(REPEAT):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.mean(times)


def write_jsonl(table, path):
    with open(path, "w", encoding="utf-8") as f:
        for rec in table.to_pylist():
            f.write(json.dumps(rec, ensure_ascii=False))
            f.write("\n")


def main():
    table = load_clean_table()
    targets = {
        "CSV (mənbə)": (CSV_PATH, None),
        "JSON Lines": (DATA / "sales.jsonl", lambda p: write_jsonl(table, p)),
        "Parquet snappy": (DATA / "sales_snappy.parquet",
                           lambda p: pq.write_table(table, p, compression="snappy")),
        "Parquet zstd": (DATA / "sales_zstd.parquet",
                         lambda p: pq.write_table(table, p, compression="zstd")),
    }
    readers = {
        "CSV (mənbə)": (lambda p: pd.read_csv(p, dtype={"amount": "string"}),
                        lambda p: pd.read_csv(p, usecols=["amount"], dtype={"amount": "string"})),
        "JSON Lines": (lambda p: pajson.read_json(p),
                       lambda p: pajson.read_json(p).select(["amount"])),
        "Parquet snappy": (lambda p: pq.read_table(p),
                           lambda p: pq.read_table(p, columns=["amount"])),
        "Parquet zstd": (lambda p: pq.read_table(p),
                         lambda p: pq.read_table(p, columns=["amount"])),
    }

    rows = []
    for name, (path, writer) in targets.items():
        w = timeit(lambda: writer(path)) if writer else float("nan")
        full_fn, col_fn = readers[name]
        r_full = timeit(lambda: full_fn(path))
        r_col = timeit(lambda: col_fn(path))
        size = path.stat().st_size / 1024 / 1024
        rows.append((name, size, w, r_full, r_col))
        print(f"  {name} hazırdır", flush=True)

    res = pd.DataFrame(rows, columns=["format", "size_mb", "write_s", "read_full_s", "read_amount_s"])
    res.to_csv(RESULTS / "formats.csv", index=False)
    print()
    print(f"{'Format':<16}{'Ölçü MB':>9}{'Yazma s':>9}{'Tam oxu s':>11}{'amount s':>10}")
    for name, size, w, rf, rc in rows:
        ws = "-" if w != w else f"{w:.2f}"
        print(f"{name:<16}{size:>9.1f}{ws:>9}{rf:>11.2f}{rc:>10.3f}")
    print(f"\n(hər müddət {REPEAT} ölçmənin ortası)")


if __name__ == "__main__":
    main()
