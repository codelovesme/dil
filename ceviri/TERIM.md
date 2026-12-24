# Terim listesi ölçümü (Hedef 5, Aşama 3)

> `python3 araclar/terim.py --olc --md > ceviri/TERIM.md` ile üretilir.

Tatoeba ölçüm setinde (`ceviri/olcu/tatoeba/`) her kaynak cümlenin terim listesi `cikti/sozluk.json`'dan çıkarılır.

- **Kapsam:** kaynak kelimelerin kaçı sözlükteki bir kavrama eşlendi.
- **Hedefli:** eşlenen kelimelerin kaçının hedef dilde sözlükte karşılığı var.
- **İsabet:** hedef karşılığı, hedef dildeki çeviri cümlesinde (çekimli olarak) geçiyor mu? Kesin bir doğruluk ölçüsü değildir: çevirmen başka bir kelime seçmiş olabilir. Ama düşük isabet yanlış eşleşmeye işaret eder.

Sözlük henüz temel söz varlığı (Swadesh benzeri) kavramlarla sınırlı olduğu için kapsam düşüktür; amaç aracın çalıştığını ve eşleşmelerin isabetini göstermektir.

| Kaynak → Hedef | Kelime | Eşlenen | Kapsam | Hedefli | İsabet |
|---|---:|---:|---:|---:|---:|
| aze → kaz | 431 | 243 | %56 | 240 | %58 |
| kaz → aze | 446 | 220 | %49 | 220 | %62 |
| aze → tat | 816 | 376 | %46 | 373 | %52 |
| tat → aze | 855 | 374 | %44 | 372 | %52 |
| aze → uig | 648 | 353 | %54 | 352 | %43 |
| uig → aze | 665 | 281 | %42 | 281 | %52 |
| aze → uzb | 394 | 205 | %52 | 202 | %62 |
| uzb → aze | 395 | 176 | %45 | 176 | %69 |
| kaz → chv | 589 | 290 | %49 | 282 | %59 |
| chv → kaz | 586 | 266 | %45 | 259 | %63 |
| kaz → tat | 1097 | 455 | %41 | 448 | %66 |
| tat → kaz | 1100 | 432 | %39 | 432 | %65 |
| kaz → uig | 441 | 245 | %56 | 245 | %51 |
| uig → kaz | 426 | 208 | %49 | 208 | %63 |
| kaz → uzb | 418 | 193 | %46 | 193 | %66 |
| uzb → kaz | 393 | 179 | %46 | 178 | %71 |
| tat → alt | 129 | 69 | %53 | 69 | %59 |
| alt → tat | 138 | 49 | %36 | 49 | %96 |
| tat → bak | 1063 | 441 | %41 | 436 | %89 |
| bak → tat | 1065 | 446 | %42 | 444 | %86 |
| tat → chv | 563 | 258 | %46 | 250 | %54 |
| chv → tat | 556 | 225 | %40 | 221 | %65 |
| tat → crh | 1039 | 415 | %40 | 411 | %55 |
| crh → tat | 1037 | 500 | %48 | 495 | %54 |
| tat → kir | 768 | 378 | %49 | 378 | %64 |
| kir → tat | 773 | 343 | %44 | 342 | %74 |
| tat → krc | 883 | 414 | %47 | 408 | %54 |
| krc → tat | 870 | 368 | %42 | 367 | %63 |
| tat → kum | 676 | 288 | %43 | 288 | %71 |
| kum → tat | 672 | 276 | %41 | 276 | %76 |
| tat → nog | 800 | 370 | %46 | 369 | %70 |
| nog → tat | 824 | 393 | %48 | 393 | %73 |
| tat → sah | 874 | 375 | %43 | 360 | %32 |
| sah → tat | 769 | 257 | %33 | 254 | %46 |
| tat → tuk | 1042 | 462 | %44 | 447 | %51 |
| tuk → tat | 1044 | 460 | %44 | 458 | %62 |
| tat → uig | 938 | 408 | %43 | 407 | %50 |
| uig → tat | 881 | 353 | %40 | 353 | %53 |
| tuk → crh | 363 | 164 | %45 | 164 | %57 |
| crh → tuk | 356 | 166 | %47 | 161 | %58 |
| tur → aze | 794 | 370 | %47 | 367 | %78 |
| aze → tur | 808 | 381 | %47 | 381 | %76 |
| tur → bak | 521 | 287 | %55 | 285 | %70 |
| bak → tur | 537 | 239 | %45 | 239 | %81 |
| tur → chv | 775 | 385 | %50 | 363 | %49 |
| chv → tur | 776 | 297 | %38 | 297 | %56 |
| tur → crh | 772 | 464 | %60 | 459 | %82 |
| crh → tur | 803 | 433 | %54 | 433 | %85 |
| tur → kaz | 768 | 361 | %47 | 359 | %67 |
| kaz → tur | 835 | 376 | %45 | 376 | %64 |
| tur → kir | 679 | 376 | %55 | 374 | %61 |
| kir → tur | 743 | 329 | %44 | 329 | %65 |
| tur → nog | 191 | 106 | %55 | 106 | %74 |
| nog → tur | 201 | 102 | %51 | 102 | %76 |
| tur → sah | 156 | 91 | %58 | 82 | %56 |
| sah → tur | 170 | 65 | %38 | 65 | %60 |
| tur → tat | 861 | 382 | %44 | 382 | %56 |
| tat → tur | 962 | 405 | %42 | 405 | %49 |
| tur → tuk | 753 | 354 | %47 | 336 | %67 |
| tuk → tur | 813 | 373 | %46 | 373 | %65 |
| tur → uig | 895 | 417 | %47 | 416 | %51 |
| uig → tur | 885 | 332 | %38 | 332 | %59 |
| tur → uzb | 723 | 366 | %51 | 356 | %74 |
| uzb → tur | 723 | 342 | %47 | 342 | %75 |
| uzb → tat | 818 | 364 | %44 | 363 | %64 |
| tat → uzb | 853 | 407 | %48 | 402 | %58 |
| uzb → uig | 666 | 273 | %41 | 273 | %62 |
| uig → uzb | 665 | 251 | %38 | 250 | %78 |
| **Toplam** | 46969 | 21302 | %45 | 21108 | %63 |
