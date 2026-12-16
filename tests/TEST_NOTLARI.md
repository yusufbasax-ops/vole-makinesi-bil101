# Beklenen sonuçların türetilmesi

Aşağıdaki hesaplar ChatGPT tarafından kontrol amaçlı hazırlandı. Yönergedeki bağımsız el hesabı için her üye kendi iki dosyasını, bu sonuçlara ve simülatöre bakmadan kâğıt üzerinde çözmeli ve kendi hesaplarını kaydetmelidir. `expected/` dosyaları otomatik karşılaştırma için sabit referanslardır.

| Test | Rol | Çıktının ve son durumun hesabı |
| --- | --- | --- |
| `a01_memory.txt` | A | M[90]=41 olduğu için R1=41. F komutu 41, A ve 1/16=0.0625 verir. R2=90 bellekte A0 adresine yazılır. R3=91, M[91]=F6 ve F6−256=−10. 90 adresine aynı 41 geri yazıldığından tek fark [A0]=90. |
| `a02_self_modify.txt` | A | Başlangıç 20. R1=C0 ile doğrudan STORE 2A'yı, dolaylı STORE 28'i değiştirir. Önceden B0 olan 28 adresi C0 olur. İkinci bayt 2A kalsa bile C02A komutu durdurur. R3=00 kalır, finalde [28]=C0 ve [2A]=C0. |
| `b01_loop.txt` | B | R1=3 ve R2=FF (−1). Her tur önce R1 yazdırılır, sonra 1 eksilir. 3, 2, 1 yazdırılır. R1=R0=0 olunca 0C'ye atlar. 2 kurulum, 2×4 tam tur, 3 son tur ve 1 HALT ile 14 adım. |
| `b02_integer_bits.txt` | B | 7F+01=80 (−128). MOVE ile R4=80. 80 OR 01=81. 81 AND 80=80. 81 XOR 80=01. 80 sağa 1 dönerse 40. İkinci işaretli taşma −128−128=−256, düşük bayt 00. CFED durdurur. |
| `c01_float_precision.txt` | C | 6A=2.5 ve 28=0.125. Toplam 2.625 kesilince 2.5 ve 6A. EA=−2.5, 6A+EA=00. 09 (9/256) + 88 (−8/256) = 1/256. Normalleştirilmiş üs −7 olduğu için sonuç 00. |
| `c02_float_overflow.txt` | C | 7F=7.5, 58=1.0. Toplam 8.5 için normalleştirilmiş üs 4 gerekir. FLOAT OVERFLOW 06'da gerçekleşir. Hedef yazmaç R3=5A kalır ve F komutuna ulaşılmaz. |

Ek testler adım sınırını, FE ve FF çevrimini, birden fazla satır hatasını, işlem kodu 0'ı, geçersiz F modunu ve değişip başlangıç değerine dönen belleği sınar.

