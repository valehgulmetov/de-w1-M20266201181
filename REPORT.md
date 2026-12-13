# Həftə 1 — Hesabat · Tələbə ID: M20266201181

**Data:** `sales_20266201181.csv` (generator `python gen_w1.py 20266201181` ilə; səbəb: DECISIONS.md, Q1).
1 152 339 data sətri (başlıqla 1 152 340), **47.07 MB**. Kateqoriyalar: aptek, avto, elektronika, geyim, idman, kitab; 4 mağaza → 24 qrup.
Ümumi məbləğ: **38 162 687.62**. Bütün ölçmələr bu kompüterdə (Windows 10, Python 3.12.10) aparılıb.

## (a) Hansı format ən səmərəlidir

| Format | Ölçü, MB | Yazma, s | Tam oxuma, s | Yalnız `amount`, s |
|---|---:|---:|---:|---:|
| CSV (mənbə) | 47.1 | — | 0.26 | 0.297 |
| JSON Lines | 112.5 | 6.84 | 0.42 | 0.407 |
| Parquet snappy | 9.0 | 0.40 | 0.06 | 0.006 |
| **Parquet zstd** | **5.6** | 0.41 | 0.06 | 0.008 |

Hər müddət 3 ölçmənin ortasıdır. Mənim datamda **Parquet zstd** ən səmərəlidir: CSV-dən 8.4 dəfə, JSONL-dən 20 dəfə kiçikdir, tam oxuması CSV-dən 4.4 dəfə sürətlidir. Yazma (0.41 s və 0.40 s) və tam oxuma (hər ikisi 0.06 s) müddəti snappy ilə demək olar eynidir. Yalnız `amount` oxunanda snappy bir az öndədir (0.006 s və 0.008 s), çünki zstd-ni açmaq daha çox CPU tələb edir. Amma fərq 2 ms-dir, ölçüdəki qənaət isə 3.4 MB. Parquet sütunlu formatdır: yalnız `amount` oxunanda 0.006 s çəkir, CSV-də isə yenə bütün faylı parse etmək lazımdır (0.297 s). JSONL ən böyük formatdır, çünki hər sətirdə 5 açar adı təkrarlanır.

## (b) `store` sütunundakı vergül CSV-də necə saxlanılıb

`Bakı, Nərimanov` dəyəri faylda dırnaq içində yazılıb: `2,avto,"Bakı, Nərimanov",6.45,2026-11-09`. Python-un `csv.writer` modulu dəyərdə ayırıcı (vergül) gördükdə onu avtomatik `"..."` içinə alır (RFC 4180, `QUOTE_MINIMAL`). `csv.reader`, pandas və DuckDB dırnaq içindəki vergülü ayırıcı saymır, ona görə sütunlar sürüşmür. Vergüllü `amount` dəyərləri də eyni qaydada saxlanılıb (`"7,8"`). Faylı `line.split(",")` ilə oxusaydım, həmin sətirlərdə 6 sahə alınardı və nəticə səhv olardı.

## (c) Ədədə çevrilməyən sətirlər

**3 500 sətir (0.304%)** `float()` ilə çevrilmədi. Nümunələr: id 158 → `"7,8"`, id 928 → `"6,97"`, id 1456 → `"19,47"`. Səbəb: generator təxminən 0.3% ehtimalla onluq nöqtəni vergüllə yazır (`replace(".", ",")`). Bunlar korlanmış data deyil, Avropa/AZ formatında yazılmış düzgün ədədlərdir. Ona görə sətirləri atmadım, vergülü nöqtə ilə əvəz edib saxladım. Hər üç üsulda eyni qayda tətbiq olunur. Bu sətirlərin cəmi **116 725.30**-dur, yəni ümumi məbləğin **0.306%**-i. Onları atsaydım, ümumi məbləğ 38 045 962.32 olardı. Tipləri yoxlayanda DuckDB `DESCRIBE` sütunu `VARCHAR`, pandas isə `str` olaraq təxmin etdi: məhz bu 3 500 dəyər bütün sütunu mətnə çevirir.

## Üç üsulun müqayisəsi (addım 5)

| Üsul | Müddət, s | tracemalloc, MB | Pik RSS, MB |
|---|---:|---:|---:|
| Generator (`csv`) | 8.86 | 0.3 | 78.1 |
| pandas `chunksize=100 000` | 3.14 | 7.2 | 109.6 |
| DuckDB | 0.61 | 3.4 | 157.5 |

24 qrupun hamısında nəticələr 2 onluğa qədər eynidir. Maksimal mütləq fərq **1.8·10⁻⁸**-dir və float toplamasının ardıcıllığından yaranır: pandas əvvəl hər chunk üzrə, sonra chunk-lar arasında toplayır, DuckDB isə paralel thread-lərdə toplayır. Generator ən az yaddaş istifadə edir, DuckDB isə ən sürətlidir: generatordan 14.5 dəfə sürətli, amma pik RSS 2 dəfə çoxdur. tracemalloc DuckDB və pandas-ın C yaddaşını görmür, ona görə pik RSS də ölçülüb.

**Məsləhətlərdən öyrəndiklərim:** DuckDB `DESCRIBE` `amount`-u `VARCHAR` göstərdi, bu da vergüllü dəyərləri axtarmadan tapmağa kömək etdi. Parquet metadata-sında `amount` üçün min=0.19, max=2610.67 statistikası və 2 row group var. Bu statistika sayəsində filtrli sorğular lazımsız row group-ları ümumiyyətlə oxumur.
