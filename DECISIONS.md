# Qərar jurnalı · M20266201181

## Q1. Generatora hansı ID verilir
- **Seçim:** `python gen_w1.py 20266201181`. Bu, tələbə ID-sinin rəqəm hissəsidir, fayl `sales_20266201181.csv` alınır.
- **Rədd edilən:** `python gen_w1.py M20266201181`. `gen_w1.py` ID-ni `int(sys.argv[1])` ilə oxuyur, bu çağırış `ValueError` verir və data yaranmır.
- **Niyə:** generatoru dəyişməmək üçün. Müəllim eyni əmrlə eyni datanı (1 152 339 sətir) yenidən yarada bilər.

## Q2. Vergüllü `amount` dəyərləri ilə nə edilir
- **Seçim:** `","` → `"."` əvəzləyib saxlamaq.
- **Rədd edilən:** sətirləri atmaq və ya `NaN` saymaq (`pd.to_numeric(errors="coerce")`).
- **Niyə:** mənim datamda 3 500 belə sətir var və hamısı düzgün ədəddir (məs. `"19,47"`). Atsaydım, ümumi məbləğ 116 725.30 (0.306%) az çıxardı və bəzi qruplar sistematik olaraq səhv olardı. Bu, xəta deyil, format fərqidir.

## Q3. Əsas saxlama formatı
- **Seçim:** Parquet zstd.
- **Rədd edilən:** Parquet snappy və JSON Lines.
- **Niyə:** zstd 5.6 MB-dır, snappy 9.0 MB. Yazma (0.41 s və 0.40 s) və tam oxuma (hər ikisi 0.06 s) demək olar eynidir. Snappy yalnız tək sütunu oxumada 2 ms öndədir. Deməli, zstd heç bir sürət itirmədən 38% az yer tutur. JSONL 112.5 MB-dır və yazılması 6.84 s çəkir, ona görə ancaq başqa sistemlərə ötürmək üçün yararlıdır.

## Q4. pandas üçün `chunksize`
- **Seçim:** 100 000 sətir (12 chunk).
- **Rədd edilən:** faylı bütöv `read_csv` ilə oxumaq.
- **Niyə:** chunk-larla pik RSS 109.6 MB oldu və bu rəqəm faylın ölçüsündən asılı olmayaraq təxminən sabit qalır. Bütöv `read_csv` isə yaddaşı faylla birlikdə böyüdür. Tapşırığın məqsədi böyük fayllarla yaddaşa nəzarət etməkdir.

## Q5. Yaddaşı necə ölçmək
- **Seçim:** həm `tracemalloc`, həm də prosesin pik RSS-i (`GetProcessMemoryInfo`), hər üsul ayrı prosesdə.
- **Rədd edilən:** yalnız `tracemalloc`.
- **Niyə:** DuckDB üçün `tracemalloc` 3.4 MB göstərdi, real pik isə 157.5 MB idi. `tracemalloc` C kitabxanalarının yaddaşını görmür.
