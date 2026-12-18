# Çeviri (Hedef 5)

Plan: [uygulama/CEVIRI.md](../uygulama/CEVIRI.md). İlke: [ILKELER.md §16](../ILKELER.md).

## Ölçüm setleri

`olcu/tatoeba/<dil1>-<dil2>.tsv`: Tatoeba'dan seçilmiş paralel cümleler. Sütunlar
şunlardır: iki dilin cümle kimliği ve cümlesi, `yol` (`dogrudan`: iki cümle Tatoeba'da
doğrudan birbirinin çevirisi; `eng`: İngilizce bir cümle üzerinden bağlı, daha gevşek).
Özet: [`olcu/tatoeba/OZET.tsv`](olcu/tatoeba/OZET.tsv).

- **Kaynak ve lisans:** [Tatoeba](https://tatoeba.org), CC BY 2.0 FR. Her cümle
  kimliğiyle tutulur; yazarı ve geçmişi `https://tatoeba.org/sentences/show/<kimlik>`
  adresindedir.
- **Seçim:** `python3 araclar/ceviri_veri.py <indirme_klasörü>`. Kurallar aracın
  başında yazılıdır (kısa/uzun cümleler ve tekrarlar atılır, çift başına en çok
  200 cümle, seçim belirlenimci).
- **Sınırlar:** Tatoeba cümleleri kısa ve günlüktür; çoğu Türkiye Türkçesi ya da
  İngilizceden çevrilmiştir. Bu yüzden diller arası benzerliği olduğundan yüksek
  gösterebilir. Uzun metin ölçümü için ikinci bir set (FLORES+) gerekir.

## Ölçüm

`python3 araclar/ceviri_olc.py`: chrF (karakter 1–6 gram, β = 2). İki taraf önce
çalışma yazımına aktarılır (`araclar/yazim.py`), böylece Kiril ve Latin yazılı aynı
metin aynı sayılır.

- **Kopya taban çizgisi:** [KOPYA.md](KOPYA.md). Kaynak cümle hiç çevrilmeden
  hedefin referansıyla karşılaştırılır. Bir çeviri motoru bu değerin belirgin
  üstünde olmalıdır.

## Terim sözlüğü (Aşama 3)

`cikti/sozluk.json` (`araclar/yayinla.py` üretir): kavram → kök → dil → biçimler;
ekler ayrı bölümde. Her biçimde tanığın denetim durumu (`durum`), varsa dilin kendi
yazısı (`yazi`) ve eklerde Apertium deseni (`desen`) vardır. `ortak`, üç hedefin
seçtiği kök ve biçimdir.

`araclar/terim.py` çeviri işçisinin yapacağı terim çıkarmanın başvuru uygulamasıdır.
Yalnız JSON'u okur:

```bash
python3 araclar/terim.py --kaynak kaz --hedef tur "Жаңа компьютер сатып алдым."
```

Her kelime için en uzun sözlük biçimi (çekim tabanı) aranır. Kalan kısım o dilin
eklerine ayrılabilmelidir. Ek biçimleri ünlü uyumu ve ek başı ünsüz değişimiyle
**yaklaşık** genişletilir. Bu genişletme tanık değildir, yalnız eşleştirme içindir
(ILKELER §16). Ölçüm: [TERIM.md](TERIM.md).

Bilinen sınırlar:

- Sözlük temel söz varlığıyla sınırlı; kapsam düşük.
- Eş sesliler ayrılmaz (Kazakça *men* hem "ben" hem "ile"); ikisi de listelenir.
- Kapalı sınıf kelimeler (edat, bağlaç) sözlükte yok; *için* yanlışlıkla *iç-* fiiline
  eşlenebilir.

## Kurallı motor (Aşama 4, ilk sürüm)

`araclar/cevir.py`: kelime kelime çeviri. Sözlükteki kelimenin tabanı hedef dildeki
karşılığıyla değiştirilir; ekleri hedef dilin ekleriyle değiştirilip hedef dilin ses
kurallarıyla (ünlü uyumu, ek başı ünsüz benzeşmesi, kaynaştırma) yeniden kurulur. Ses
kuralları Apertium twol dosyalarından alınmıştır; twol'u okunmamış diller tabloda
`yaklasik` diye işaretlidir. Sözlükte olmayan kelime olduğu gibi kalır.

```bash
python3 araclar/cevir.py --kaynak tur --hedef kir "Kollarımız."     # koldorubuz
```

Ölçüm: [MOTOR.md](MOTOR.md). Çıktı çalışma yazımındadır; dilin kendi yazısına geri
aktarım henüz yok. En büyük sınır sözlüğün küçüklüğüdür.
