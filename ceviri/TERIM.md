# Terim listesi ölçümü (Hedef 5, Aşama 3)

> `python3 araclar/terim.py --olc --md > ceviri/TERIM.md` ile üretilir.

Tatoeba ölçüm setinde (`ceviri/olcu/tatoeba/`) her kaynak cümlenin terim listesi `cikti/sozluk.json`'dan çıkarılır.

- **Kapsam:** kaynak kelimelerin kaçı sözlükteki bir kavrama eşlendi.
- **Hedefli:** eşlenen kelimelerin kaçının hedef dilde sözlükte karşılığı var.
- **İsabet:** hedef karşılığı, hedef dildeki çeviri cümlesinde (çekimli olarak) geçiyor mu? Kesin bir doğruluk ölçüsü değildir: çevirmen başka bir kelime seçmiş olabilir. Ama düşük isabet yanlış eşleşmeye işaret eder.

Sözlük henüz temel söz varlığı (Swadesh benzeri) kavramlarla sınırlı olduğu için kapsam düşüktür; amaç aracın çalıştığını ve eşleşmelerin isabetini göstermektir.

| Kaynak → Hedef | Kelime | Eşlenen | Kapsam | Hedefli | İsabet |
|---|---:|---:|---:|---:|---:|
| aze → kaz | 431 | 246 | %57 | 243 | %58 |
| kaz → aze | 446 | 220 | %49 | 220 | %61 |
| aze → tat | 816 | 384 | %47 | 381 | %51 |
| tat → aze | 855 | 378 | %44 | 376 | %52 |
| aze → uig | 648 | 356 | %55 | 355 | %42 |
| uig → aze | 665 | 282 | %42 | 282 | %51 |
| aze → uzb | 394 | 208 | %53 | 205 | %63 |
| uzb → aze | 395 | 177 | %45 | 177 | %69 |
| kaz → chv | 589 | 290 | %49 | 282 | %59 |
| chv → kaz | 586 | 266 | %45 | 259 | %62 |
| kaz → tat | 1097 | 459 | %42 | 452 | %66 |
| tat → kaz | 1100 | 439 | %40 | 439 | %65 |
| kaz → uig | 441 | 247 | %56 | 247 | %51 |
| uig → kaz | 426 | 208 | %49 | 208 | %63 |
| kaz → uzb | 418 | 195 | %47 | 195 | %67 |
| uzb → kaz | 393 | 181 | %46 | 180 | %70 |
| tat → alt | 129 | 70 | %54 | 69 | %61 |
| alt → tat | 138 | 50 | %36 | 50 | %96 |
| tat → bak | 1063 | 445 | %42 | 440 | %89 |
| bak → tat | 1065 | 453 | %43 | 451 | %86 |
| tat → chv | 563 | 264 | %47 | 256 | %55 |
| chv → tat | 556 | 234 | %42 | 230 | %64 |
| tat → crh | 1039 | 415 | %40 | 411 | %55 |
| crh → tat | 1037 | 504 | %49 | 499 | %53 |
| tat → kir | 768 | 379 | %49 | 379 | %64 |
| kir → tat | 773 | 345 | %45 | 344 | %74 |
| tat → krc | 883 | 415 | %47 | 409 | %54 |
| krc → tat | 870 | 368 | %42 | 367 | %63 |
| tat → kum | 676 | 288 | %43 | 288 | %71 |
| kum → tat | 672 | 276 | %41 | 276 | %76 |
| tat → nog | 800 | 371 | %46 | 370 | %71 |
| nog → tat | 824 | 396 | %48 | 396 | %73 |
| tat → sah | 874 | 376 | %43 | 361 | %32 |
| sah → tat | 769 | 259 | %34 | 256 | %45 |
| tat → tuk | 1042 | 464 | %45 | 449 | %52 |
| tuk → tat | 1044 | 462 | %44 | 460 | %63 |
| tat → uig | 938 | 409 | %44 | 408 | %50 |
| uig → tat | 881 | 354 | %40 | 354 | %51 |
| tuk → crh | 363 | 165 | %45 | 165 | %58 |
| crh → tuk | 356 | 166 | %47 | 161 | %58 |
| tur → aze | 794 | 373 | %47 | 370 | %77 |
| aze → tur | 808 | 382 | %47 | 382 | %76 |
| tur → bak | 521 | 292 | %56 | 290 | %70 |
| bak → tur | 537 | 241 | %45 | 241 | %82 |
| tur → chv | 775 | 393 | %51 | 368 | %50 |
| chv → tur | 776 | 302 | %39 | 302 | %56 |
| tur → crh | 772 | 469 | %61 | 464 | %81 |
| crh → tur | 803 | 441 | %55 | 441 | %84 |
| tur → kaz | 768 | 368 | %48 | 366 | %65 |
| kaz → tur | 835 | 376 | %45 | 376 | %64 |
| tur → kir | 679 | 381 | %56 | 379 | %61 |
| kir → tur | 743 | 330 | %44 | 330 | %65 |
| tur → nog | 191 | 106 | %55 | 106 | %74 |
| nog → tur | 201 | 102 | %51 | 102 | %76 |
| tur → sah | 156 | 91 | %58 | 82 | %56 |
| sah → tur | 170 | 65 | %38 | 65 | %60 |
| tur → tat | 861 | 387 | %45 | 387 | %56 |
| tat → tur | 962 | 407 | %42 | 407 | %49 |
| tur → tuk | 753 | 361 | %48 | 339 | %68 |
| tuk → tur | 813 | 378 | %46 | 378 | %65 |
| tur → uig | 895 | 423 | %47 | 422 | %50 |
| uig → tur | 885 | 332 | %38 | 332 | %58 |
| tur → uzb | 723 | 370 | %51 | 360 | %74 |
| uzb → tur | 723 | 343 | %47 | 343 | %75 |
| uzb → tat | 818 | 365 | %45 | 364 | %64 |
| tat → uzb | 853 | 408 | %48 | 403 | %59 |
| uzb → uig | 666 | 275 | %41 | 275 | %62 |
| uig → uzb | 665 | 252 | %38 | 251 | %78 |
| **Toplam** | 46969 | 21477 | %46 | 21275 | %63 |
