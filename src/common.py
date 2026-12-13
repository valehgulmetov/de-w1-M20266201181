"""Bütün skriptlər üçün ortaq parametrlər."""
from pathlib import Path

STUDENT_ID = "M20266201181"
# gen_w1.py ID-ni int() ilə oxuyur, "M" hərfi qəbul olunmur -> rəqəm hissəsi (DECISIONS.md, Q1)
SEED_ID = 20266201181

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CSV_PATH = DATA / f"sales_{SEED_ID}.csv"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)


def parse_amount(raw: str) -> tuple[float, bool]:
    """amount mətnini float-a çevirir.

    Qaytarır: (dəyər, düzəldildi_mi). Generator ~0.3% sətirdə onluq nöqtəni
    vergüllə yazır ("12,34"). Bu, Avropa/AZ onluq formatıdır, ona görə
    vergülü nöqtə ilə əvəz edib saxlayırıq (atmırıq).
    """
    try:
        return float(raw), False
    except ValueError:
        return float(raw.replace(",", ".")), True
