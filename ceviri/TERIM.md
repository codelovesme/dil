# Terim listesi ölçümü (Hedef 5, Aşama 3)

> `python3 araclar/terim.py --olc --md > ceviri/TERIM.md` ile üretilir.

Tatoeba ölçüm setinde (`ceviri/olcu/tatoeba/`) her kaynak cümlenin terim listesi `cikti/sozluk.json`'dan çıkarılır.

- **Kapsam:** kaynak kelimelerin kaçı sözlükteki bir kavrama eşlendi.
- **Hedefli:** eşlenen kelimelerin kaçının hedef dilde sözlükte karşılığı var.
- **İsabet:** hedef karşılığı, hedef dildeki çeviri cümlesinde (çekimli olarak) geçiyor mu? Kesin bir doğruluk ölçüsü değildir: çevirmen başka bir kelime seçmiş olabilir. Ama düşük isabet yanlış eşleşmeye işaret eder.

Sözlük henüz temel söz varlığı (Swadesh benzeri) kavramlarla sınırlı olduğu için kapsam düşüktür; amaç aracın çalıştığını ve eşleşmelerin isabetini göstermektir.

| Kaynak → Hedef | Kelime | Eşlenen | Kapsam | Hedefli | İsabet |
|---|---:|---:|---:|---:|---:|
| aze → kaz | 431 | 262 | %61 | 259 | %59 |
| kaz → aze | 446 | 237 | %53 | 237 | %63 |
| aze → tat | 816 | 406 | %50 | 403 | %52 |
| tat → aze | 855 | 398 | %47 | 396 | %53 |
| aze → uig | 648 | 374 | %58 | 373 | %44 |
| uig → aze | 665 | 306 | %46 | 306 | %50 |
| aze → uzb | 394 | 221 | %56 | 218 | %65 |
| uzb → aze | 395 | 189 | %48 | 189 | %69 |
| kaz → chv | 589 | 306 | %52 | 300 | %60 |
| chv → kaz | 586 | 284 | %48 | 277 | %63 |
| kaz → tat | 1097 | 491 | %45 | 484 | %65 |
| tat → kaz | 1100 | 464 | %42 | 464 | %64 |
| kaz → uig | 441 | 258 | %59 | 258 | %50 |
| uig → kaz | 426 | 218 | %51 | 218 | %61 |
| kaz → uzb | 418 | 209 | %50 | 209 | %67 |
| uzb → kaz | 393 | 193 | %49 | 192 | %68 |
| tat → alt | 129 | 77 | %60 | 76 | %57 |
| alt → tat | 138 | 50 | %36 | 50 | %94 |
| tat → bak | 1063 | 487 | %46 | 482 | %89 |
| bak → tat | 1065 | 498 | %47 | 496 | %86 |
| tat → chv | 563 | 278 | %49 | 270 | %56 |
| chv → tat | 556 | 253 | %46 | 249 | %62 |
| tat → crh | 1039 | 441 | %42 | 437 | %57 |
| crh → tat | 1037 | 541 | %52 | 536 | %54 |
| tat → kir | 768 | 402 | %52 | 402 | %65 |
| kir → tat | 773 | 375 | %49 | 374 | %68 |
| tat → krc | 883 | 447 | %51 | 441 | %59 |
| krc → tat | 870 | 427 | %49 | 426 | %65 |
| tat → kum | 676 | 315 | %47 | 314 | %78 |
| kum → tat | 672 | 333 | %50 | 332 | %77 |
| tat → nog | 800 | 408 | %51 | 406 | %69 |
| nog → tat | 824 | 422 | %51 | 422 | %72 |
| tat → sah | 874 | 398 | %46 | 388 | %31 |
| sah → tat | 769 | 279 | %36 | 276 | %45 |
| tat → tuk | 1042 | 491 | %47 | 476 | %51 |
| tuk → tat | 1044 | 498 | %48 | 496 | %61 |
| tat → uig | 938 | 447 | %48 | 446 | %48 |
| uig → tat | 881 | 385 | %44 | 385 | %50 |
| tuk → crh | 363 | 182 | %50 | 181 | %55 |
| crh → tuk | 356 | 178 | %50 | 173 | %56 |
| tur → aze | 794 | 409 | %52 | 406 | %76 |
| aze → tur | 808 | 408 | %50 | 408 | %77 |
| tur → bak | 521 | 313 | %60 | 311 | %69 |
| bak → tur | 537 | 264 | %49 | 264 | %80 |
| tur → chv | 775 | 436 | %56 | 411 | %49 |
| chv → tur | 776 | 327 | %42 | 327 | %55 |
| tur → crh | 772 | 499 | %65 | 497 | %84 |
| crh → tur | 803 | 481 | %60 | 481 | %86 |
| tur → kaz | 768 | 394 | %51 | 392 | %65 |
| kaz → tur | 835 | 402 | %48 | 402 | %63 |
| tur → kir | 679 | 410 | %60 | 408 | %62 |
| kir → tur | 743 | 357 | %48 | 357 | %62 |
| tur → nog | 191 | 114 | %60 | 114 | %75 |
| nog → tur | 201 | 111 | %55 | 111 | %77 |
| tur → sah | 156 | 98 | %63 | 89 | %54 |
| sah → tur | 170 | 67 | %39 | 67 | %60 |
| tur → tat | 861 | 421 | %49 | 421 | %55 |
| tat → tur | 962 | 431 | %45 | 431 | %49 |
| tur → tuk | 753 | 391 | %52 | 369 | %66 |
| tuk → tur | 813 | 411 | %51 | 411 | %64 |
| tur → uig | 895 | 463 | %52 | 462 | %50 |
| uig → tur | 885 | 357 | %40 | 357 | %56 |
| tur → uzb | 723 | 391 | %54 | 381 | %72 |
| uzb → tur | 723 | 367 | %51 | 367 | %73 |
| uzb → tat | 818 | 387 | %47 | 386 | %62 |
| tat → uzb | 853 | 439 | %51 | 434 | %57 |
| uzb → uig | 666 | 291 | %44 | 291 | %60 |
| uig → uzb | 665 | 281 | %42 | 280 | %76 |
| **Toplam** | 46969 | 23148 | %49 | 22952 | %63 |
