# Terim listesi ölçümü (Hedef 5, Aşama 3)

> `python3 araclar/terim.py --olc --md > ceviri/TERIM.md` ile üretilir.

Tatoeba ölçüm setinde (`ceviri/olcu/tatoeba/`) her kaynak cümlenin terim listesi `cikti/sozluk.json`'dan çıkarılır.

- **Kapsam:** kaynak kelimelerin kaçı sözlükteki bir kavrama eşlendi.
- **Hedefli:** eşlenen kelimelerin kaçının hedef dilde sözlükte karşılığı var.
- **İsabet:** hedef karşılığı, hedef dildeki çeviri cümlesinde (çekimli olarak) geçiyor mu? Kesin bir doğruluk ölçüsü değildir: çevirmen başka bir kelime seçmiş olabilir. Ama düşük isabet yanlış eşleşmeye işaret eder.

Sözlük henüz temel söz varlığı (Swadesh benzeri) kavramlarla sınırlı olduğu için kapsam düşüktür; amaç aracın çalıştığını ve eşleşmelerin isabetini göstermektir.

| Kaynak → Hedef | Kelime | Eşlenen | Kapsam | Hedefli | İsabet |
|---|---:|---:|---:|---:|---:|
| aze → kaz | 431 | 248 | %58 | 245 | %58 |
| kaz → aze | 446 | 223 | %50 | 223 | %61 |
| aze → tat | 816 | 385 | %47 | 382 | %52 |
| tat → aze | 855 | 379 | %44 | 377 | %52 |
| aze → uig | 648 | 359 | %55 | 358 | %42 |
| uig → aze | 665 | 285 | %43 | 285 | %52 |
| aze → uzb | 394 | 210 | %53 | 207 | %63 |
| uzb → aze | 395 | 179 | %45 | 179 | %70 |
| kaz → chv | 589 | 291 | %49 | 283 | %59 |
| chv → kaz | 586 | 267 | %46 | 260 | %62 |
| kaz → tat | 1097 | 459 | %42 | 452 | %66 |
| tat → kaz | 1100 | 439 | %40 | 439 | %65 |
| kaz → uig | 441 | 249 | %56 | 249 | %51 |
| uig → kaz | 426 | 210 | %49 | 210 | %63 |
| kaz → uzb | 418 | 198 | %47 | 198 | %67 |
| uzb → kaz | 393 | 183 | %47 | 182 | %70 |
| tat → alt | 129 | 70 | %54 | 69 | %61 |
| alt → tat | 138 | 50 | %36 | 50 | %96 |
| tat → bak | 1063 | 448 | %42 | 443 | %89 |
| bak → tat | 1065 | 456 | %43 | 454 | %87 |
| tat → chv | 563 | 265 | %47 | 257 | %56 |
| chv → tat | 556 | 236 | %42 | 232 | %65 |
| tat → crh | 1039 | 418 | %40 | 414 | %56 |
| crh → tat | 1037 | 507 | %49 | 502 | %54 |
| tat → kir | 768 | 380 | %49 | 380 | %64 |
| kir → tat | 773 | 345 | %45 | 344 | %74 |
| tat → krc | 883 | 415 | %47 | 409 | %54 |
| krc → tat | 870 | 368 | %42 | 367 | %63 |
| tat → kum | 676 | 288 | %43 | 288 | %71 |
| kum → tat | 672 | 276 | %41 | 276 | %76 |
| tat → nog | 800 | 371 | %46 | 370 | %71 |
| nog → tat | 824 | 396 | %48 | 396 | %73 |
| tat → sah | 874 | 376 | %43 | 361 | %32 |
| sah → tat | 769 | 259 | %34 | 256 | %45 |
| tat → tuk | 1042 | 466 | %45 | 451 | %51 |
| tuk → tat | 1044 | 462 | %44 | 460 | %63 |
| tat → uig | 938 | 410 | %44 | 409 | %50 |
| uig → tat | 881 | 355 | %40 | 355 | %51 |
| tuk → crh | 363 | 165 | %45 | 165 | %58 |
| crh → tuk | 356 | 166 | %47 | 161 | %58 |
| tur → aze | 794 | 373 | %47 | 370 | %77 |
| aze → tur | 808 | 382 | %47 | 382 | %76 |
| tur → bak | 521 | 292 | %56 | 290 | %70 |
| bak → tur | 537 | 243 | %45 | 243 | %81 |
| tur → chv | 775 | 394 | %51 | 369 | %50 |
| chv → tur | 776 | 303 | %39 | 303 | %55 |
| tur → crh | 772 | 474 | %61 | 469 | %81 |
| crh → tur | 803 | 447 | %56 | 447 | %84 |
| tur → kaz | 768 | 369 | %48 | 367 | %65 |
| kaz → tur | 835 | 379 | %45 | 379 | %64 |
| tur → kir | 679 | 381 | %56 | 379 | %61 |
| kir → tur | 743 | 330 | %44 | 330 | %65 |
| tur → nog | 191 | 106 | %55 | 106 | %74 |
| nog → tur | 201 | 102 | %51 | 102 | %76 |
| tur → sah | 156 | 91 | %58 | 82 | %56 |
| sah → tur | 170 | 65 | %38 | 65 | %60 |
| tur → tat | 861 | 390 | %45 | 390 | %56 |
| tat → tur | 962 | 410 | %43 | 410 | %49 |
| tur → tuk | 753 | 362 | %48 | 340 | %68 |
| tuk → tur | 813 | 379 | %47 | 379 | %65 |
| tur → uig | 895 | 424 | %47 | 423 | %50 |
| uig → tur | 885 | 332 | %38 | 332 | %58 |
| tur → uzb | 723 | 371 | %51 | 361 | %74 |
| uzb → tur | 723 | 344 | %48 | 344 | %75 |
| uzb → tat | 818 | 367 | %45 | 366 | %64 |
| tat → uzb | 853 | 410 | %48 | 405 | %59 |
| uzb → uig | 666 | 277 | %42 | 277 | %62 |
| uig → uzb | 665 | 255 | %38 | 254 | %78 |
| **Toplam** | 46969 | 21564 | %46 | 21362 | %63 |
