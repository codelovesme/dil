---
name: kelime-arastir
description: Ortak Türk dili sözlüğüne yeni kavram (kelime) ekler. Bütün Türk dillerinde ve tarihî metinlerde karşılıkları araştırır, kökleri ve kökenleri belirler, sınanan bir paket yazar, sözlüğe aktarır, üç hedefin seçimini ve ses kurallarıyla okunuşu üretir. Tek kelime için de, birçok alt ajanla aynı anda çok kelime için de kullanılır. Kullanıcı "X'i araştır", "X ekle", "kelime dağarcığını genişlet", "ajanlarla kelime ekle" dediğinde kullan.
---

# Kelime araştırma ve ekleme

İki rol var. Tek başına çalışıyorsan ikisini de sen yaparsın.

| Rol | Yapar | Dokunmaz |
|---|---|---|
| **Araştırmacı** (alt ajan) | Kavramı araştırır, `paket/<kavram>.yaml` yazar, `--dene` ile sınar, rapor verir | `sozluk/`, `kaynaklar/`, git |
| **Birleştiren** (ana oturum) | Kavramları dağıtır, paketleri denetler, sözlüğe yazar, çıktıları üretir, gönderir | — |

Araştırmacının ortak dosyaya dokunmaması, on kolun aynı anda çatışmadan çalışmasını sağlar.

## Bir kelime nerelere yazılır

| Yer | Ne | Kim yazar |
|---|---|---|
| `sozluk/kok/<kök>.yaml` | Kökün bütün tanıkları (dil, biçim, yazı, yüzyıl, kaynak, atıf, `denetim`) | `kelime_ekle.py` |
| `sozluk/temel/<kavram>.yaml` | Kavramın aday kökleri ve her dilin günlük biçimi | `kelime_ekle.py` |
| `sozluk/SIRA.md` | Yapılan kavramların listesi | `kelime_ekle.py` |
| `kaynaklar/wiktionary/`, `wiktionary-sayfalari.yaml` | Okunan Ana Türkçe sayfaları | `kelime_ekle.py` |
| `*.md` sayfaları, `KARSILASTIRMA.md`, `SES.md`, `cikti/` | Üç hedefin seçimi, okunuş, site ve çeviri verisi | `yayinla.py` |
| `ceviri/MOTOR.md`, `ceviri/TERIM.md` | Çeviri ölçümü | `cevir.py`, `terim.py` |

Üretilen dosyaları elle düzenleme. Puanı ve seçimi sen vermezsin; veriden hesaplanır.

---

# A. Araştırmacı

Önce oku: `paket-sablon.yaml` (bu klasörde) ve ILKELER.md §2–§7, §11, §12, §14.

## A1. Bizde ne var?

```bash
python3 araclar/kelime_ara.py bizde <türkçe söz> <aday kökler>
```

Kök zaten varsa yeni kök açma, pakette yalnız adını ve bu kavramdaki tanıklarını yaz.

## A2. Kavramı ara

```bash
python3 araclar/kelime_ara.py anlam understand --rus понимать --tur anla --kaz түсін --tat аңла
```

Tek komut NorthEuraLex, Savelyev & Robbeets, Wiktionary çeviri tablosu ve Apertium
sözlüklerini tarar. Rusça karşılığı mutlaka ver: Kıpçak ve Sibirya sözlüklerinin
açıklamaları çoğunlukla Rusçadır. Eş anlamlıyla da bir kez dene.

## A3. Kökleri ayır ve kökenini bul

Aynı kökten gelenleri ses denkliğiyle birleştir (t/d, k/g, y/c/j/ç/s, ş/s/l, z/r, -ğ/-w/-uu).
Her aday için:

```bash
python3 araclar/kelime_ara.py starling understand          # Ana Türkçe kök, dillerdeki biçimler
python3 araclar/kelime_ara.py sayfa ana:uk-                # Wiktionary Ana Türkçe sayfası
python3 araclar/kelime_ara.py bicim uk ukh añla            # hangi dilde var, açıklaması ne
```

**Köken** alanı üç değerden biridir: `türkçe`, `alıntı:<dil>`, `belirsiz`. Yalnız `türkçe` seçilir.

- Arapça, Farsça, Rusça, Moğolca kelimeleri **alıntı** olarak mutlaka gir: günlük kullanım bilgisidir.
- Moğolcadan geri dönen Türkçe kelime de alıntıdır (*ulus*: Eski Türkçe *uluş* > Moğolca > bugünkü diller).
- Kaynak kökeni açıkça söylemiyorsa `belirsiz` yaz. "Türkçeye benziyor" yetmez.
- Her kavramda en az bir öz Türkçe aday ara; bugün az kullanılsa da tarihî ya da bölgesel biçimi gir.

## A4. Tarihî tanıklar

```bash
python3 araclar/kelime_ara.py metin 'to understand' --yer clauson
python3 araclar/kelime_ara.py metin 'verstehen|anlamak' --yer wilkens gronbech-de gronbech-tr tarama
```

`--yer`: clauson, dankoff-kelly (DLT), wilkens (Eski Uygurca), gronbech-tr / gronbech-de (Codex
Cumanicus), tarama (13.–19. yy Anadolu), seyh-suleyman ve abuska (Çağatayca).

Metinler OCR'dır: ü yerine ii, ä yerine a, ŋ yerine q çıkabilir. Madde başını bulamazsan İngilizce
ya da Almanca anlamı ara. Clauson her maddede sonraki yüzyılların tanıklarını da verir
("Xak.", "Çağ.", "Kom.", "Kip.", "Osm."); her durağı ayrı tanık yap. Okuyamadığın yeri tahminle
doldurma.

## A5. Paketi yaz

Şablondaki alanlarla `paket/<kavram>.yaml`. Kurallar:

- **Uydurma.** Bilmediğin dili boş bırak. Boş dil hesaptan çıkar, yanlış biçim sonucu bozar.
- **Atıf zorunlu.** Kaynağı göstermeyen biçim `kaynak: bilgi` ve notla girer; kanıt sayılmaz. Az kullan.
- **Her dilin asıl günlük kelimesi `tercih` 1'dir** (yazılmaz). Eş anlamlı 0.5, nadir ya da eskimiş 0.25.
  Öz Türkçe olsun diye alıntı kelimenin tercihini düşürme.
- **Fiiller kök hâliyle**, sonunda `-` olmadan. Kaynak mastar verebilir: Kazakça/Kırgızca/Tatarca
  *-у/-уу/-у*, Başkurtça *-ыу*, Özbekçe *-moq*, Uygurca *-maq*, Çuvaşça *-ма*, Sahaca *-аа/-ыы*,
  Tuvaca/Altayca *-ар/-ыр*. Şüphede `bicim` komutuyla kökü denetle.
- **Çalışma yazımı** (ILKELER §11): ä açık e, ñ, ş, ç, ğ, ı, x hırıltılı h; қ/q/ق → k; ғ → ğ; ң/ҥ → ñ.
  Özgün yazıyı `yazi` alanına koy.
- **Eş sesliye dikkat.** Apertium açıklaması aranan anlamı vermiyorsa o satır anlam kanıtı değildir.
- **Anlam kaymışsa** tanıkta `anlam` + `kavram_disi: true`; kök bu kavrama sonradan geldiyse kökte `kayma`.
- **Çuvaşça:** miras mı (z→r, ş→l ses değişmesi, `miras: true`) Tatarcadan ödünç mü (`odunc: tat`)?
  Hedef 2 buna çok duyarlıdır. Kesin değilse `not`'a yaz.
- **Birden çok bağımsız kaynak** biçimi doğrular: aynı tanığa `kaynak: apertium; northeuralex` diye
  yaz, atıfları `; ` ile ayır. Clauson'dan okunan DLT ya da Codex ayrı kaynak sayılmaz.
- **Kaynaklar çelişirse** geçiştirme: üçüncüye bak, kararı ve nedenini `not`'a yaz.

Hedef: 11 büyük dilin (tur aze tuk uzb uig kaz kir tat bak sah chv) hepsi, toplam en az 15 dil,
varsa Eski Türkçe ve Karahanlıca.

## A6. Sına

```bash
python3 araclar/kelime_ekle.py --dene paket/<kavram>.yaml
```

Depoya dokunmaz. Şemayı, dil kodlarını ve **her kaynak iddiasını** sınar: Apertium, NorthEuraLex,
Savelyev, Wiktionary ya da StarLing dediğin biçim orada yoksa HATA verir. Hatayı kaynağa dönerek
düzelt; geçsin diye atfı değiştirme ya da kaynağı `bilgi` yapıp geçme, önce doğru biçimi ara.
UYARI'ları ya düzelt ya raporda açıkla. Sonunda üç hedefin seçimini gösterir: beklenmedik bir
seçim çoğunlukla veri hatasıdır (yanlış köken, unutulan dil, yanlış `tercih`). Veri doğruysa
seçimi değiştirmeye çalışma.

## A7. Rapor (kısa)

Kavram başına: üç hedefin seçimi · kaç dil, kaç tanık, kaçı `bilgi` · en önemli 1–2 şüphe
(köken, Çuvaşça, boş kalan büyük dil). Bulamadığın ve boş bıraktığın her şeyi söyle.

---

# B. Birleştiren

## B1. Hazırlık

```bash
python3 araclar/kaynak_indir.py       # kaynakları _kaynak/ altına indirir (birkaç saniye–dakika)
git status                            # temiz bir çalışma ağacıyla başla
```

Kavramları seç: `sozluk/SIRA.md`'de olmayanlar, sık kullanılanlar önce. Anlamı belirsiz olanı
(yüz: sayı mı, surat mı?) tek cümleyle sabitle. Dosya adı doluysa anlam eki ver (`gec-zaman`).

## B2. Dağıtım (alt ajanlar)

- Ajan başına **konuca yakın 5–6 kavram**, en çok 10 ajan. Yakın kavramlar aynı kökleri paylaşır,
  aynı ajanda olmaları çift kök açılmasını önler.
- Paketler geçici klasöre: `<geçici>/paket/<kavram>.yaml`. Depo içine değil.
- Her ajana şunlar yazılır: bu skill'in yolu ve "yalnız A bölümü"; kavram listesi (dosya adı, ad,
  İngilizce, Rusça, anlam cümlesi, grup); paket klasörünün tam yolu; "`sozluk/`, `kaynaklar/` ve
  git'e dokunma, alt ajan açma"; rapor biçimi (A7).
- Ajanların kullanım sınırına takılması olağandır (on ajan bir saatte sınırı doldurabilir). İşleri
  kaybolmaz: aynı ajana "kaldığın yerden devam et" iletisi gönder. Biten grubu bekletme, hemen yaz ve gönder.
- Ağ istekleri `kelime_ara.py` içinde kilitlidir; ajanlar siteleri kendi `curl`leriyle yormasın.

## B3. Denetim (ajanın sözüne güvenme)

1. Bütün paketleri birlikte sına: `python3 araclar/kelime_ekle.py --dene <geçici>/paket/*.yaml`
2. İki pakette **aynı kök farklı adla** açılmış mı? (*tüz* / *düz*) Birleştir.
3. Tarihî atıflarda araç yalnız biçimin metinde geçip geçmediğine bakar. Her ajandan en az iki tarihî
   atfı ve iki `koken: türkçe` kararını kaynağına bakarak
   doğrula. Var olan kökün kökeni pakettekinden farklıysa ("DİKKAT") kararı sen ver ve kök dosyasını düzelt.
4. Çuvaşça `miras: true` olanların ve Hedef 2'yi tek başına belirleyen tanıkların hepsine bak.
5. `bilgi` tanığı çok olan paketi geri gönder.

## B4. Yaz ve üret

```bash
python3 araclar/kelime_ekle.py --yaz <geçici>/paket/*.yaml      # sözlük + denetim + uyum
python3 araclar/yayinla.py                                      # bütün sayfalar ve cikti/
```

Sonra birlikte çalıştır (her biri 20–60 sn):

```bash
python3 araclar/yayinla.py --denetle
python3 araclar/site_sinama.py
python3 araclar/site.py --cikti <geçici>/site
python3 araclar/cevir.py --olc --md > <geçici>/MOTOR.md         # sonra ceviri/MOTOR.md
python3 araclar/terim.py --olc --md > <geçici>/TERIM.md         # sonra ceviri/TERIM.md
```

Çıktıyı doğrudan `ceviri/MOTOR.md`'ye yönlendirme: komut yarıda kalırsa dosya boş kalır.
Ortalama chrF düştüyse nedenini bul. `SES.md`'de sayımlar değişir; kazanan seçenek değiştiyse
raporda söyle.

## B5. Gönder ve raporla

`sozluk: <kavramlar> eklendi` iletisiyle commit, kullanıcının dalına push, açık PR yoksa PR.

Kullanıcıya: kavram → üç hedefin seçimi tablosu; ayrışanların nedeni bir cümleyle; canlandırma
uyarısı olanlar (bugün az yaşayan kök); zayıf veriler ve doğrulanmamış biçimler; karar gerektiren
en fazla 2–3 nokta.

---

# Var olan kavramı düzeltmek

Sözlükteki bir kavramı elle düzenleme. Düzeltmeyi `onarim/<ad>.yaml` olarak yaz (biçimi
`araclar/kelime_onar.py` başlığında), `--dene` ile sına, birleştiren `--yaz` ile yazar. Büyük gözden
geçirmede bakılacak yerleri `araclar/gozden.py --belirsiz` ve `--duyarli` verir.

# Bilinen tuzaklar

- **StarLing** bazen 502/504 verir; `kelime_ara.py` yeniden dener. Altayca (Altay dil ailesi)
  bağlantılarını alma, yalnız Türkçe kısmı kullan.
- **Wikimedia** art arda istekte 429 verir. **Nişanyan** otomatik erişimi engeller, kullanma.
- **Elegant Lexicon**'da `krc` Kırım Karaycasıdır, Karaçay-Balkarca `kcb`'dir.
- **Apertium** Azerbaycanca dosyasının bir kısmı Türkçeden uyarlanmıştır; şüphede ikinci kaynak.
- **archive.org** `/download/` yolu bu ortamda kapalı, `/stream/` açık.
- Başka kaynak gerekirse: `python3 araclar/kaynaklar.py --ara <dil kodu ya da ihtiyaç>`.
