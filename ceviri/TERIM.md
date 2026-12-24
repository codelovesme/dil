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
| kaz → aze | 446 | 233 | %52 | 233 | %62 |
| aze → tat | 816 | 403 | %49 | 400 | %52 |
| tat → aze | 855 | 397 | %46 | 395 | %52 |
| aze → uig | 648 | 374 | %58 | 373 | %44 |
| uig → aze | 665 | 299 | %45 | 299 | %51 |
| aze → uzb | 394 | 221 | %56 | 218 | %64 |
| uzb → aze | 395 | 187 | %47 | 187 | %70 |
| kaz → chv | 589 | 299 | %51 | 293 | %60 |
| chv → kaz | 586 | 280 | %48 | 273 | %63 |
| kaz → tat | 1097 | 484 | %44 | 477 | %66 |
| tat → kaz | 1100 | 456 | %41 | 456 | %65 |
| kaz → uig | 441 | 254 | %58 | 254 | %51 |
| uig → kaz | 426 | 217 | %51 | 217 | %63 |
| kaz → uzb | 418 | 208 | %50 | 208 | %67 |
| uzb → kaz | 393 | 190 | %48 | 189 | %68 |
| tat → alt | 129 | 77 | %60 | 76 | %57 |
| alt → tat | 138 | 50 | %36 | 50 | %94 |
| tat → bak | 1063 | 477 | %45 | 472 | %89 |
| bak → tat | 1065 | 488 | %46 | 486 | %87 |
| tat → chv | 563 | 273 | %48 | 265 | %56 |
| chv → tat | 556 | 249 | %45 | 245 | %64 |
| tat → crh | 1039 | 433 | %42 | 429 | %55 |
| crh → tat | 1037 | 534 | %51 | 529 | %53 |
| tat → kir | 768 | 398 | %52 | 398 | %65 |
| kir → tat | 773 | 373 | %48 | 372 | %72 |
| tat → krc | 883 | 431 | %49 | 425 | %57 |
| krc → tat | 870 | 404 | %46 | 403 | %65 |
| tat → kum | 676 | 309 | %46 | 309 | %79 |
| kum → tat | 672 | 332 | %49 | 331 | %77 |
| tat → nog | 800 | 389 | %49 | 388 | %70 |
| nog → tat | 824 | 407 | %49 | 407 | %73 |
| tat → sah | 874 | 396 | %45 | 386 | %32 |
| sah → tat | 769 | 276 | %36 | 273 | %45 |
| tat → tuk | 1042 | 488 | %47 | 473 | %51 |
| tuk → tat | 1044 | 489 | %47 | 487 | %62 |
| tat → uig | 938 | 438 | %47 | 437 | %49 |
| uig → tat | 881 | 376 | %43 | 376 | %52 |
| tuk → crh | 363 | 173 | %48 | 172 | %58 |
| crh → tuk | 356 | 178 | %50 | 173 | %55 |
| tur → aze | 794 | 407 | %51 | 404 | %75 |
| aze → tur | 808 | 407 | %50 | 407 | %77 |
| tur → bak | 521 | 312 | %60 | 310 | %70 |
| bak → tur | 537 | 260 | %48 | 260 | %81 |
| tur → chv | 775 | 430 | %55 | 405 | %50 |
| chv → tur | 776 | 324 | %42 | 324 | %56 |
| tur → crh | 772 | 494 | %64 | 492 | %82 |
| crh → tur | 803 | 473 | %59 | 473 | %84 |
| tur → kaz | 768 | 392 | %51 | 390 | %65 |
| kaz → tur | 835 | 396 | %47 | 396 | %63 |
| tur → kir | 679 | 408 | %60 | 406 | %62 |
| kir → tur | 743 | 355 | %48 | 355 | %65 |
| tur → nog | 191 | 113 | %59 | 113 | %74 |
| nog → tur | 201 | 107 | %53 | 107 | %78 |
| tur → sah | 156 | 98 | %63 | 89 | %55 |
| sah → tur | 170 | 67 | %39 | 67 | %60 |
| tur → tat | 861 | 419 | %49 | 419 | %55 |
| tat → tur | 962 | 427 | %44 | 427 | %49 |
| tur → tuk | 753 | 390 | %52 | 368 | %66 |
| tuk → tur | 813 | 403 | %50 | 403 | %65 |
| tur → uig | 895 | 455 | %51 | 454 | %49 |
| uig → tur | 885 | 348 | %39 | 348 | %57 |
| tur → uzb | 723 | 389 | %54 | 379 | %72 |
| uzb → tur | 723 | 360 | %50 | 360 | %74 |
| uzb → tat | 818 | 381 | %47 | 380 | %62 |
| tat → uzb | 853 | 434 | %51 | 429 | %58 |
| uzb → uig | 666 | 288 | %43 | 288 | %58 |
| uig → uzb | 665 | 273 | %41 | 272 | %76 |
| **Toplam** | 46969 | 22812 | %49 | 22618 | %63 |
