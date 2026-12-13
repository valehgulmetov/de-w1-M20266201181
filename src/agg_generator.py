"""Addım 3: pandas olmadan, generator ilə sətir-sətir aqreqasiya.

kateqoriya x mağaza üzrə ümumi məbləğ + tracemalloc ilə pik yaddaş.
"""
import csv
import time
import tracemalloc
from collections import defaultdict

from common import CSV_PATH, RESULTS, parse_amount


def read_rows(path):
    """Generator: faylı bir-bir sətir oxuyur, yaddaşa bütöv yükləmir.

    csv.reader dırnaq içindəki vergülü ("Bakı, Nərimanov", "12,34")
    ayırıcı saymır, ona görə sütunlar sürüşmür.
    """
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)  # başlıq
        for row in reader:
            yield row


def aggregate(path):
    totals = defaultdict(float)
    stats = {"rows": 0, "fixed": 0, "fixed_sum": 0.0, "examples": []}
    for _id, category, store, amount, _sold_at in read_rows(path):
        value, fixed = parse_amount(amount)
        if fixed:
            stats["fixed"] += 1
            stats["fixed_sum"] += value
            if len(stats["examples"]) < 3:
                stats["examples"].append((_id, amount))
        totals[(category, store)] += value
        stats["rows"] += 1
    return totals, stats


def main():
    tracemalloc.start()
    t0 = time.perf_counter()
    totals, stats = aggregate(CSV_PATH)
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    out = RESULTS / "agg_generator.csv"
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category", "store", "total_amount"])
        for (c, s), v in sorted(totals.items()):
            w.writerow([c, s, f"{v:.2f}"])

    print(f"{'category':<12} {'store':<17} {'total_amount':>14}")
    for (c, s), v in sorted(totals.items()):
        print(f"{c:<12} {s:<17} {v:>14,.2f}")
    grand = sum(totals.values())
    print("-" * 45)
    print(f"Emal olunan sətir     : {stats['rows']:,}")
    print(f"Ədədə çevrilməyən     : {stats['fixed']:,} "
          f"({stats['fixed'] / stats['rows']:.3%}) — vergüllü onluq, düzəldildi")
    print(f"Nümunələr (id, amount): {stats['examples']}")
    print(f"Onların cəmi          : {stats['fixed_sum']:,.2f} "
          f"(ümuminin {stats['fixed_sum'] / grand:.3%})")
    print(f"Ümumi məbləğ          : {grand:,.2f}")
    print(f"Müddət                : {elapsed:.2f} s")
    print(f"tracemalloc pik yaddaş: {peak / 1024:.1f} KB")


if __name__ == "__main__":
    main()
