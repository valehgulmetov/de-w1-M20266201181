# AI istifadəsi

**Alət:** Claude (Anthropic), Claude Code tətbiqi vasitəsilə.

**Harada istifadə olunub:**
- Python, Git, virtual mühit və paketlərin quraşdırılması.
- `src/` qovluğundakı bütün skriptlərin ilk versiyası: generator funksiyası, format benchmark-ı, pandas chunksize və DuckDB sorğusu, Windows-da pik RSS ölçümü.
- `REPORT.md` və `DECISIONS.md` mətninin qaralaması. Rəqəmlərin hamısı skriptlərin bu kompüterdəki real nəticəsidir, AI tərəfindən uydurulmayıb.
- Ekran görüntülərinin çəkilməsi: skriptlər real PowerShell pəncərəsində işlədilib və pəncərənin şəkli çəkilib.

**Necə yoxladım:** hər skripti işlədib nəticələri müqayisə etdim. Üç üsulun nəticəsi 24 qrupun hamısında eyni çıxdı. Vergüllü sətirlərin sayı (3 500) `grep` ilə ayrıca yoxlandı.

**Özüm izah edə bilməli olduğum əsas yerlər:** generator funksiyası (`yield`), `csv.reader` dırnaqları necə emal edir, `parse_amount` funksiyası, pandas-da chunk-ların aqreqasiyası (`groupby(level=[0,1]).sum()`) və float fərqinin səbəbi.
