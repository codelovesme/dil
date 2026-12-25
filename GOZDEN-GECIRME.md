# Büyük gözden geçirme 2 (477 kayıt)

Tarih: 2026-12-25. Birincisi: [GOZDEN-GECIRME-1.md](GOZDEN-GECIRME-1.md) (197 kavram).
Yöntem bununla **sürüm 2** oldu ([ILKELER.md §15](ILKELER.md)). İnceleme listesi
[`araclar/gozden.py`](araclar/gozden.py) ile çıkarıldı, düzeltmeler
[`araclar/kelime_onar.py`](araclar/kelime_onar.py) ile kaynağına karşı sınanarak yazıldı.

## 1. Sonuç

| | Önce | Sonra |
|---|---|---|
| Üç hedefin ayrıştığı kavram | 94 | 78 |
| Kökü değişen seçim: en çok topluluğun kullandığı | — | 8 |
| Kökü değişen seçim: Ana Türkçe tahmini | — | 51 |
| Kökü değişen seçim: en çok kişinin anladığı | — | 9 |
| Kökeni belirsiz aday (kavram başına) | 365 | 348 |

## 2. Örgü

- 477 kavramdan yeniden hesaplandı. Ölçü ile elle verilen tahminlerin uyumu 0,88;
  ilk gözden geçirmedeki bağıntının neredeyse aynısı çıktı.
- 40–60 kelimelik verisi olan küçük diller (Duhaca, Fuyu Kırgızcası, İli Türkçesi) uydurmayı bozuyordu.
  Uydurmaya artık en az 150 ortak kavramı olan çiftler katılır; küçük dillerin elle verilmiş tahminleri korunur.
- İki tahmin düzeltildi: Altayca–Kuzey Altayca 0,50 → 0,58; Türkmence–Salarca 0,30 → 0,37.
- Örgü tek başına Hedef 1'de hiçbir kökü değiştirmedi, Hedef 3'te 6 kökü değiştirdi.

## 3. Hedef 2'nin yeni kuralı

İlk gözden geçirmenin 2. açık sorusuydu. Çuvaşçada yaşamadığı için geride kalan eski kökler artık,
bilim insanları onları Ana Türkçeye kadar kuruyorsa, Ana Türkçe düzeyinde sayılır. Eşitlikte önce
kavramı gösteren en eski metne bakılır.

| Kavram | Önce | Sonra |
|---|---|---|
| iyi | yakşı | edgü |
| çok | köp | üküş |
| gece | gece | tün |
| kök | tamır | yıltız |
| başka | başka | adın |
| parmak | barmak | erñek |
| vur- | şap | ur |
| at- | părax | at |
| kaç- | täz | kaç |
| ısır- | tişle | ısır |
| göğüs | kökräk | kögüz |
| ırmak | su | ögüz |
| şehir | tura | balık |

## 4. Eksik veri

Savelyev ve Robbeets listesinde olduğu hâlde eski kavram dosyalarına geçmemiş biçimler tarandı ve eklendi.
Hedef 1'deki tuhaf seçimlerin çoğu yanlış kuraldan değil, bu boşluklardan geliyordu:

| Kavram | Önce | Sonra | Neden |
|---|---|---|---|
| odun | ağaç | otun | 22 dilde yakacak odun sözü yerine 'ağaç' yazılmıştı |
| em- | sor | em | 9 dil yazılmıştı, 27 oldu |
| karın | iç | karın | 10'dan çok dil eksikti |
| düş- | yığıl | tüş | Barabaca, Karaçayca, Karayca eksikti |
| de- | ayt | de | te-/de- 14 dilde eksikti |
| at- | taşla | at | eski tanıklar ve 6 dil eksikti |
| bak- | kara | bak | eski tanıklar eksikti |
| yap- | yasa | kıl | yasa- artık belirsiz (aşağıda) |

Birkaç yanlış kayıt da düzeldi: Dîvân'da olmayan *yoldaş* tanığı silindi; İdrâk'teki *bul-* Kıpçakça değil
Türkmence; Uygurca *kañu* 'hangi' *kayu*'nun eski biçimi; Çuvaşça *pır* ayrı kök değil, *boğaz*.

Ses kurallarında (SES.md) tek değişiklik: Ana Türkçe tahmininde dudak ünsüzü için artık bir çoğunluk var (v).

## 5. Kökeni belirsiz kökler

Bunların yalnız 15'i bir seçimi değiştirebiliyordu. Başlıcaları aşağıda: kaynaklar **kök
dilinde** ayrıldığı için belirsiz kaldılar (ILKELER §6):

| Kök | Türkçe diyen | Yabancı diyen |
|---|---|---|
| aga (ağabey, amca) | StarLing, Räsänen; ESTJa alıntıyı kanıtsız bulur | Clauson, Wilkens, Doerfer: Moğolca |
| çak (zaman) | Räsänen, StarLing, Wiktionary | Clauson: Moğolca |
| kabırga | Brockelmann, StarLing, Wiktionary | Clauson, Doerfer, Poppe, Şçerbak: Moğolca |
| yardım | Vámbéry, Eren | ESTJa'nın aktardığı çoğunluk, Clauson, Räsänen: Farsça |
| tez (çabuk) | StarLing | Grønbech, Räsänen, Wiktionary: Farsça |
| ülke | Wiktionary | Räsänen, Doerfer (soru işaretiyle), Sevortyan ('belki'): Moğolca |
| sayla- (seç-) | Räsänen, Yegorov, Fedotov: say- fiilinden | ESTJa bu bağı inandırıcı bulmaz, Moğolca ile karşılaştırır |
| çeküç | Clauson, Räsänen, StarLing | Nişanyan, Doerfer: İran dilleri |
| serçe | ESTJa, StarLing, Clauson ('olabilir') | Wiktionary, Nişanyan: Soğdca |
| torun | Wiktionary | Pedersen: Ermenice; StarLing: belki İran dilleri |
| yasa- (yap-) | Räsänen, StarLing | Clauson, Doerfer, Menges: Moğolca |

Kökeni kesinleşenlerden bazıları: *kıran* 'kartal', *üör-* 'sevin-', *almaş* 'değiş-', *jönät-* 'gönder-' Türkçe;
*bolja-* 'tahmin et-', *çamça* 'gömlek', *kalbak* 'kaşık', *nancı* 'arkadaş', *öbögön* 'koca' Moğolca.

## 6. Tek kaynağa dayanan tanıklar

Yaklaşık 7.000 biçim tek kaynağa dayanıyor, ama bir seçimi tek başına belirleyen yalnız 58 taneydi.
Çoğu Clauson, Wilkens, Dîvân ya da StarLing'deki maddesinden doğrulandı; açılamayanlar aşağıda.

## 7. Kararlar

1. **Biçim düzenleme yok.** Seçilen biçim tanıklı kalır, düzenli okunuş ayrı sütundadır.
2. **Bilimsel kuruluş sayılır** (Hedef 2, yukarıda).
3. **Çakışma cezası yok.** Aynı kökün iki kavramda seçilmesi 14, eş sesli iki kökün çakışması 21 biçimde var;
   ikisi de yaşayan dillerde olağan.
4. **el:** Eski Türkçe *kol* 'kol' demektir, 'el' *elig*'dir; eski kol tanığı el kavramında sayılmaz.
5. **şehir:** Sarı Uygurca *balık* nadir sayıldı, çünkü Clauson sözün yalnız yer adlarında kaldığını yazar.

## 8. Zayıf kalanlar

- **Yaşayan Türkçe kelimesi az olan kavramlar:** şehir, zaman, hasta, torun, çabuk. Günlük kelimeleri alıntı ya da
  kökeni tartışmalı; seçilen kökler az yaşar.
- **Dayanağı ince seçimler:** arkadaş (yoldaş; Azerbaycanca biçim tek kaynaklı), sor- (Eski Türkçede asıl söz *ayıt-*,
  *sor-* seyrek), öksür- (*yötel* belki alıntı), kartal (*karakuş* eski metinlerde daha yaygın, ama Ana Türkçe kuruluşu yok).
- **Tek dilde yaşayan belirsiz kökler** (yaklaşık 270): seçimi değiştirmedikleri için çoğuna bakılmadı.
- **Kök dosyası olmayan 16 aday** (ör. *sen*, *ülken*, *zur*, *katta*): yalnız kavram dosyasında duruyor.
- **Ekler** tarihî dilbilgisi kaynaklarıyla denetlenmedi; -mış, -ğan ve şimdiki zaman eki için Eski Türkçe tanık yok.
- **Açılamayan kaynaklar:** ESTJa IV–V'in bir kısmı, Doerfer II–IV (başka kaynaktan aktarıldı), WOLD, Belleten.

Sonraki büyük gözden geçirme yaklaşık 800 kavramda.
