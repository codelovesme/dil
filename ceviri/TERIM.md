# Terim listesi ölçümü (Hedef 5, Aşama 3)

> `python3 araclar/terim.py --olc --md > ceviri/TERIM.md` ile üretilir.

Tatoeba ölçüm setinde (`ceviri/olcu/tatoeba/`) her kaynak cümlenin terim listesi `cikti/sozluk.json`'dan çıkarılır.

- **Kapsam:** kaynak kelimelerin kaçı sözlükteki bir kavrama eşlendi.
- **Hedefli:** eşlenen kelimelerin kaçının hedef dilde sözlükte karşılığı var.
- **İsabet:** hedef karşılığı, hedef dildeki çeviri cümlesinde (çekimli olarak) geçiyor mu? Kesin bir doğruluk ölçüsü değildir: çevirmen başka bir kelime seçmiş olabilir. Ama düşük isabet yanlış eşleşmeye işaret eder.

Sözlük henüz temel söz varlığı (Swadesh benzeri) kavramlarla sınırlı olduğu için kapsam düşüktür; amaç aracın çalıştığını ve eşleşmelerin isabetini göstermektir.

| Kaynak → Hedef | Kelime | Eşlenen | Kapsam | Hedefli | İsabet |
|---|---:|---:|---:|---:|---:|
| aze → kaz | 431 | 191 | %44 | 187 | %59 |
| kaz → aze | 446 | 166 | %37 | 166 | %67 |
| aze → tat | 816 | 298 | %37 | 295 | %52 |
| tat → aze | 855 | 281 | %33 | 279 | %54 |
| aze → uig | 648 | 278 | %43 | 277 | %42 |
| uig → aze | 665 | 205 | %31 | 205 | %55 |
| aze → uzb | 394 | 155 | %39 | 151 | %64 |
| uzb → aze | 395 | 122 | %31 | 122 | %75 |
| kaz → chv | 589 | 235 | %40 | 231 | %60 |
| chv → kaz | 586 | 195 | %33 | 188 | %70 |
| kaz → tat | 1097 | 349 | %32 | 342 | %69 |
| tat → kaz | 1100 | 315 | %29 | 315 | %69 |
| kaz → uig | 441 | 194 | %44 | 194 | %55 |
| uig → kaz | 426 | 160 | %38 | 160 | %66 |
| kaz → uzb | 418 | 150 | %36 | 150 | %65 |
| uzb → kaz | 393 | 126 | %32 | 125 | %78 |
| tat → alt | 129 | 61 | %47 | 61 | %62 |
| alt → tat | 138 | 45 | %33 | 45 | %96 |
| tat → bak | 1063 | 298 | %28 | 293 | %94 |
| bak → tat | 1065 | 328 | %31 | 326 | %85 |
| tat → chv | 563 | 181 | %32 | 173 | %55 |
| chv → tat | 556 | 152 | %27 | 148 | %67 |
| tat → crh | 1039 | 277 | %27 | 274 | %61 |
| crh → tat | 1037 | 377 | %36 | 372 | %54 |
| tat → kir | 768 | 277 | %36 | 277 | %62 |
| kir → tat | 773 | 257 | %33 | 256 | %74 |
| tat → krc | 883 | 289 | %33 | 286 | %57 |
| krc → tat | 870 | 268 | %31 | 267 | %64 |
| tat → kum | 676 | 187 | %28 | 187 | %67 |
| kum → tat | 672 | 173 | %26 | 173 | %77 |
| tat → nog | 800 | 269 | %34 | 269 | %79 |
| nog → tat | 824 | 317 | %38 | 317 | %74 |
| tat → sah | 874 | 267 | %31 | 258 | %33 |
| sah → tat | 769 | 183 | %24 | 180 | %47 |
| tat → tuk | 1042 | 323 | %31 | 309 | %51 |
| tuk → tat | 1044 | 293 | %28 | 293 | %66 |
| tat → uig | 938 | 280 | %30 | 278 | %57 |
| uig → tat | 881 | 233 | %26 | 233 | %58 |
| tuk → crh | 363 | 109 | %30 | 109 | %53 |
| crh → tuk | 356 | 138 | %39 | 134 | %46 |
| tur → aze | 794 | 282 | %36 | 279 | %77 |
| aze → tur | 808 | 294 | %36 | 294 | %77 |
| tur → bak | 521 | 199 | %38 | 197 | %69 |
| bak → tur | 537 | 172 | %32 | 172 | %78 |
| tur → chv | 775 | 283 | %37 | 268 | %47 |
| chv → tur | 776 | 206 | %27 | 206 | %58 |
| tur → crh | 772 | 369 | %48 | 369 | %84 |
| crh → tur | 803 | 357 | %44 | 357 | %85 |
| tur → kaz | 768 | 274 | %36 | 272 | %69 |
| kaz → tur | 835 | 304 | %36 | 304 | %65 |
| tur → kir | 679 | 299 | %44 | 297 | %61 |
| kir → tur | 743 | 261 | %35 | 261 | %66 |
| tur → nog | 191 | 74 | %39 | 74 | %74 |
| nog → tur | 201 | 81 | %40 | 81 | %73 |
| tur → sah | 156 | 72 | %46 | 63 | %57 |
| sah → tur | 170 | 49 | %29 | 49 | %61 |
| tur → tat | 861 | 289 | %34 | 289 | %56 |
| tat → tur | 962 | 286 | %30 | 286 | %55 |
| tur → tuk | 753 | 256 | %34 | 240 | %62 |
| tuk → tur | 813 | 242 | %30 | 242 | %62 |
| tur → uig | 895 | 318 | %36 | 317 | %53 |
| uig → tur | 885 | 230 | %26 | 230 | %67 |
| tur → uzb | 723 | 278 | %38 | 268 | %76 |
| uzb → tur | 723 | 264 | %37 | 264 | %75 |
| uzb → tat | 818 | 260 | %32 | 259 | %65 |
| tat → uzb | 853 | 280 | %33 | 275 | %60 |
| uzb → uig | 666 | 212 | %32 | 212 | %61 |
| uig → uzb | 665 | 162 | %24 | 161 | %83 |
| **Toplam** | 46969 | 15655 | %33 | 15491 | %65 |
