# Terim listesi ölçümü (Hedef 5, Aşama 3)

> `python3 araclar/terim.py --olc --md > ceviri/TERIM.md` ile üretilir.

Tatoeba ölçüm setinde (`ceviri/olcu/tatoeba/`) her kaynak cümlenin terim listesi `cikti/sozluk.json`'dan çıkarılır.

- **Kapsam:** kaynak kelimelerin kaçı sözlükteki bir kavrama eşlendi.
- **Hedefli:** eşlenen kelimelerin kaçının hedef dilde sözlükte karşılığı var.
- **İsabet:** hedef karşılığı, hedef dildeki çeviri cümlesinde (çekimli olarak) geçiyor mu? Kesin bir doğruluk ölçüsü değildir: çevirmen başka bir kelime seçmiş olabilir. Ama düşük isabet yanlış eşleşmeye işaret eder.

Sözlük henüz temel söz varlığı (Swadesh benzeri) kavramlarla sınırlı olduğu için kapsam düşüktür; amaç aracın çalıştığını ve eşleşmelerin isabetini göstermektir.

| Kaynak → Hedef | Kelime | Eşlenen | Kapsam | Hedefli | İsabet |
|---|---:|---:|---:|---:|---:|
| aze → kaz | 431 | 262 | %61 | 259 | %58 |
| kaz → aze | 446 | 236 | %53 | 236 | %63 |
| aze → tat | 816 | 405 | %50 | 402 | %52 |
| tat → aze | 855 | 397 | %46 | 395 | %53 |
| aze → uig | 648 | 374 | %58 | 373 | %44 |
| uig → aze | 665 | 300 | %45 | 300 | %51 |
| aze → uzb | 394 | 221 | %56 | 218 | %65 |
| uzb → aze | 395 | 189 | %48 | 189 | %69 |
| kaz → chv | 589 | 301 | %51 | 295 | %61 |
| chv → kaz | 586 | 284 | %48 | 277 | %63 |
| kaz → tat | 1097 | 487 | %44 | 480 | %66 |
| tat → kaz | 1100 | 459 | %42 | 459 | %65 |
| kaz → uig | 441 | 258 | %59 | 258 | %50 |
| uig → kaz | 426 | 218 | %51 | 218 | %63 |
| kaz → uzb | 418 | 208 | %50 | 208 | %67 |
| uzb → kaz | 393 | 190 | %48 | 189 | %68 |
| tat → alt | 129 | 77 | %60 | 76 | %57 |
| alt → tat | 138 | 50 | %36 | 50 | %94 |
| tat → bak | 1063 | 482 | %45 | 477 | %88 |
| bak → tat | 1065 | 491 | %46 | 489 | %87 |
| tat → chv | 563 | 274 | %49 | 266 | %56 |
| chv → tat | 556 | 253 | %46 | 249 | %62 |
| tat → crh | 1039 | 438 | %42 | 434 | %56 |
| crh → tat | 1037 | 538 | %52 | 533 | %53 |
| tat → kir | 768 | 401 | %52 | 401 | %65 |
| kir → tat | 773 | 373 | %48 | 372 | %69 |
| tat → krc | 883 | 444 | %50 | 438 | %57 |
| krc → tat | 870 | 417 | %48 | 416 | %64 |
| tat → kum | 676 | 312 | %46 | 311 | %78 |
| kum → tat | 672 | 333 | %50 | 332 | %77 |
| tat → nog | 800 | 405 | %51 | 403 | %70 |
| nog → tat | 824 | 414 | %50 | 414 | %73 |
| tat → sah | 874 | 397 | %45 | 387 | %32 |
| sah → tat | 769 | 276 | %36 | 273 | %45 |
| tat → tuk | 1042 | 489 | %47 | 474 | %51 |
| tuk → tat | 1044 | 490 | %47 | 488 | %62 |
| tat → uig | 938 | 445 | %47 | 444 | %48 |
| uig → tat | 881 | 378 | %43 | 378 | %52 |
| tuk → crh | 363 | 177 | %49 | 176 | %57 |
| crh → tuk | 356 | 178 | %50 | 173 | %55 |
| tur → aze | 794 | 409 | %52 | 406 | %75 |
| aze → tur | 808 | 408 | %50 | 408 | %77 |
| tur → bak | 521 | 313 | %60 | 311 | %69 |
| bak → tur | 537 | 263 | %49 | 263 | %80 |
| tur → chv | 775 | 436 | %56 | 411 | %49 |
| chv → tur | 776 | 327 | %42 | 327 | %55 |
| tur → crh | 772 | 499 | %65 | 497 | %81 |
| crh → tur | 803 | 476 | %59 | 476 | %84 |
| tur → kaz | 768 | 394 | %51 | 392 | %65 |
| kaz → tur | 835 | 399 | %48 | 399 | %63 |
| tur → kir | 679 | 410 | %60 | 408 | %61 |
| kir → tur | 743 | 355 | %48 | 355 | %62 |
| tur → nog | 191 | 114 | %60 | 114 | %75 |
| nog → tur | 201 | 109 | %54 | 109 | %77 |
| tur → sah | 156 | 98 | %63 | 89 | %54 |
| sah → tur | 170 | 67 | %39 | 67 | %60 |
| tur → tat | 861 | 421 | %49 | 421 | %55 |
| tat → tur | 962 | 430 | %45 | 430 | %49 |
| tur → tuk | 753 | 391 | %52 | 369 | %66 |
| tuk → tur | 813 | 404 | %50 | 404 | %65 |
| tur → uig | 895 | 463 | %52 | 462 | %49 |
| uig → tur | 885 | 352 | %40 | 352 | %58 |
| tur → uzb | 723 | 391 | %54 | 381 | %72 |
| uzb → tur | 723 | 362 | %50 | 362 | %74 |
| uzb → tat | 818 | 384 | %47 | 383 | %62 |
| tat → uzb | 853 | 438 | %51 | 433 | %57 |
| uzb → uig | 666 | 290 | %44 | 290 | %58 |
| uig → uzb | 665 | 275 | %41 | 274 | %76 |
| **Toplam** | 46969 | 22999 | %49 | 22803 | %63 |
