# Vole Makinesi Simülatörü

İstanbul Sağlık ve Teknoloji Üniversitesi · BIL101 Bilgisayar Mühendisliğine Giriş · 2026–2027 Güz Dönemi

Bu Python programı, ders kitabının Ek C bölümündeki Vole makine dilini ve projeye eklenen D, E ve F komutlarını çalıştırır. Program ve veriler aynı 256 baytlık bellekte tutulur. Simülatör 16 yazmaç kullanır ve komutları getir, çöz ve yürüt sırasıyla işler.

## Ekip ve roller

| Rol | Öğrenci | Sorumluluk |
| --- | --- | --- |
| A | Yusuf Başak | Bellek, program yükleyici ve komut satırı çıktısı |
| B | Ömer Serhat Atlı | CPU çekirdeği, komut döngüsü ve izleme |
| C | Hüseyin Polater | 8 bitlik kayan nokta işlemleri ve test çalıştırıcısı |



## Dosyalar

| Yol | İçerik |
| --- | --- |
| `memory.py` | Bellek, program dosyasının okunması ve satır hatalarının toplanması |
| `cpu.py` | Yazmaçlar, PC, IR, komutların yürütülmesi ve izleme |
| `float8.py` | 8 bitlik kayan nokta çözümleme, toplama ve çıktı için dönüştürme |
| `vole.py` | Komut satırı seçenekleri ve çıktı biçimi |
| `samples/` | Yönergede belirtilen üç ortak örnek |
| `tests/` | Test programları, referans çıktı dosyaları ve otomatik çalıştırıcı |

