"""Addım 5: eyni aqreqasiya üç üsulla — generator, pandas chunksize, DuckDB.

Hər üsul ayrı prosesdə işləyir ki, pik yaddaş (Peak Working Set / RSS)
bir-birinə qarışmasın. tracemalloc yalnız Python obyektlərini görür,
pandas/DuckDB-nin C yaddaşını görmür — ona görə ikisini də göstəririk.
"""
import ctypes
import ctypes.wintypes
import subprocess
import sys
import time
import tracemalloc

import pandas as pd

from common import CSV_PATH, RESULTS


def peak_rss_mb() -> float:
    class PMC(ctypes.Structure):
        _fields_ = [("cb", ctypes.wintypes.DWORD), ("PageFaultCount", ctypes.wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    k32 = ctypes.WinDLL("kernel32")
    k32.GetCurrentProcess.restype = ctypes.wintypes.HANDLE
    psapi = ctypes.WinDLL("psapi")
    psapi.GetProcessMemoryInfo.argtypes = [ctypes.wintypes.HANDLE, ctypes.POINTER(PMC), ctypes.wintypes.DWORD]
    psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb)
    return pmc.PeakWorkingSetSize / 1024 / 1024


def run_generator() -> pd.DataFrame:
    from agg_generator import aggregate
    totals, _ = aggregate(CSV_PATH)
    return pd.DataFrame([(c, s, v) for (c, s), v in totals.items()],
                        columns=["category", "store", "total_amount"])


def run_pandas(chunksize=100_000) -> pd.DataFrame:
    parts = []
    for chunk in pd.read_csv(CSV_PATH, usecols=["category", "store", "amount"],
                             dtype={"amount": "string"}, chunksize=chunksize):
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype("float64")
        parts.append(chunk.groupby(["category", "store"])["amount"].sum())
    total = pd.concat(parts).groupby(level=[0, 1]).sum()
    return total.rename("total_amount").reset_index()


def run_duckdb() -> pd.DataFrame:
    import duckdb
    q = f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS total_amount
        FROM read_csv('{CSV_PATH.as_posix()}', header=true,
                      columns={{'id':'BIGINT','category':'VARCHAR','store':'VARCHAR',
                                'amount':'VARCHAR','sold_at':'DATE'}})
        GROUP BY category, store
    """
    return duckdb.sql(q).df()


METHODS = {"generator": run_generator, "pandas": run_pandas, "duckdb": run_duckdb}


def child(name):
    tracemalloc.start()
    t0 = time.perf_counter()
    df = METHODS[name]()
    elapsed = time.perf_counter() - t0
    _, py_peak = tracemalloc.get_traced_memory()
    df.sort_values(["category", "store"]).to_csv(RESULTS / f"agg_{name}_full.csv", index=False)
    print(f"{elapsed}|{py_peak / 1024 / 1024}|{peak_rss_mb()}")


def main():
    stats = {}
    for name in METHODS:
        out = subprocess.run([sys.executable, __file__, name], capture_output=True,
                             text=True, check=True).stdout.strip().splitlines()[-1]
        t, py, rss = map(float, out.split("|"))
        stats[name] = (t, py, rss)
        print(f"  {name} hazırdır", flush=True)

    dfs = {n: pd.read_csv(RESULTS / f"agg_{n}_full.csv").set_index(["category", "store"])["total_amount"]
           for n in METHODS}
    cmp = pd.DataFrame(dfs)
    cmp["max_fərq"] = cmp.max(axis=1) - cmp.min(axis=1)
    pd.set_option("display.float_format", "{:,.6f}".format)
    pd.set_option("display.width", 140)
    print("\nNəticələrin müqayisəsi (24 qrup):")
    print(cmp.head(6).to_string())
    print(f"... maksimal mütləq fərq bütün qruplarda: {cmp['max_fərq'].max():.3e}")
    same = all((cmp[n].round(2) == cmp['generator'].round(2)).all() for n in METHODS)
    print(f"2 onluğa yuvarlaqlaşdırılmış nəticələr eynidir: {same}")

    print(f"\n{'Üsul':<11}{'Müddət s':>10}{'tracemalloc MB':>16}{'Pik RSS MB':>12}")
    for n, (t, py, rss) in stats.items():
        print(f"{n:<11}{t:>10.2f}{py:>16.1f}{rss:>12.1f}")
    pd.DataFrame(stats, index=["time_s", "tracemalloc_mb", "peak_rss_mb"]).T.to_csv(
        RESULTS / "three_methods.csv")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        child(sys.argv[1])
    else:
        main()
