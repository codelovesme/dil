#!/usr/bin/env python3
"""Terim sözlüğü (Hedef 5, Aşama 3): cikti/sozluk.json üretir ve okur.

Kullanım:
    python3 araclar/terim.py --kaynak kaz --hedef tur "Жаңа компьютер сатып алдым."
    python3 araclar/terim.py --olc              # ölçüm setlerinde kapsam ve isabet
    python3 araclar/terim.py --olc --md > ceviri/TERIM.md

`cikti/sozluk.json` araclar/yayinla.py ile üretilir (sozluk_json()). Bu araç
çeviri işçisinin yapacağı işin başvuru uygulamasıdır: yalnız JSON'u okur.

Terim çıkarma şöyle çalışır:
  1. Cümle çalışma yazımına aktarılır (araclar/yazim.py).
  2. Her kelime için kaynak dilin sözlük biçimleri arasında kelimenin başı olan
     en uzun biçim (çekim tabanı) aranır. Kalan kısım o dilin eklerine
     ayrılabilmelidir (en çok 4 ek). Ayrılamıyorsa kelime eşleşmez.
  3. Ek biçimleri sözlükte tek biçimle tutulur (ILKELER §12, SIRA §12). Burada
     ünlü uyumu ve ek başı ünsüz değişimiyle yaklaşık olarak genişletilir. Bu
     genişletme tanık değildir; yalnız eşleştirme içindir (ILKELER §16).
  4. Eşleşen kavramın hedef dildeki biçimleri listelenir: önce aynı kökten
     gelen biçim (soydaş), sonra tercih sırası.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yazim  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "cikti" / "sozluk.json"
OLCU = KOK / "ceviri" / "olcu" / "tatoeba"
DESEN_RX = re.compile(r"Apertium: (-[^\s.;,]+)")


# =========================================================== üretim (yayinla)

def _tanik_bilgisi(maddeler) -> dict:
    """(kök, dil, biçim) → {yazi, durum}; biçim eşleşmezse (kök, dil, None).
    Yalnız günümüz tanıkları: Osmanlıca gibi tarihî tanıklar dilin bugünkü
    yazısını vermez."""
    t = {}
    for m in maddeler:
        for x in m.taniklar:
            if not x.gunumuz:
                continue
            bilgi = {"durum": x.denetim.get("durum")}
            if x.alan.get("yazi"):
                bilgi["yazi"] = str(x.alan["yazi"])
            t.setdefault((m.kok, x.dil, x.bicim), bilgi)
            t.setdefault((m.kok, x.dil, None), bilgi)
            if x.alan.get("not") and (d := DESEN_RX.search(str(x.alan["not"]))):
                t.setdefault((m.kok, x.dil, "desen"), d.group(1))
    return t


def sozluk_json(kavramlar, maddeler, agac, hedefler, secimler_fn) -> str:
    """kavram → kök → dil → biçimler. Ekler ayrı bölümde, aynı yapıda."""
    tb = _tanik_bilgisi(maddeler)
    diller = {}
    for d in agac.tum_dugumler():
        if d.yaprak_mi:
            dil = next(x for x in [d, *d.ustler()] if x.dil_mi)
            diller[d.kod] = dil.ad if d is dil or d.yazi_dili else f"{dil.ad}: {d.ad}"
    bolum = {"kelime": {}, "ek": {}}
    for kv in kavramlar:
        ek = kv.yol.parent.name == "ek"
        kimlik = kv.yol.stem
        s = secimler_fn(kv, agac, hedefler)
        kokler = []
        for k in kv.kokler:
            bic: dict[str, list] = {}
            for dil, b in k.bicimler.items():
                o = {"bicim": b.bicim}
                if b.tercih != 1.0:
                    o["tercih"] = b.tercih
                if b.odunc:
                    o["odunc"] = b.odunc
                bilgi = tb.get((k.kimlik, dil, b.bicim)) or tb.get((k.kimlik, dil, None))
                o.update(bilgi or {"durum": "maddesiz"})
                if ek and (desen := tb.get((k.kimlik, dil, "desen"))):
                    o["desen"] = desen
                bic.setdefault(dil, []).append(o)
            ko = {"kok": k.kimlik, "koken": k.koken}
            if any(b.get("durum") == "maddesiz" for liste in bic.values() for b in liste):
                ko["kaynak"] = k.kaynak
            if k.ana_turkce:
                ko["ana_turkce"] = k.ana_turkce
            ko["bicimler"] = dict(sorted(bic.items()))
            kokler.append(ko)
        bolum["ek" if ek else "kelime"][kimlik] = {
            "kavram": kv.ad, "ingilizce": kv.ingilizce,
            "tur": "ek" if ek else ("fiil" if kv.ad.endswith("-") else "isim"),
            "ortak": {h: {"kok": x.kok.kimlik, "bicim": x.bicim} for h, x in s.items()},
            "kokler": kokler}
    veri = {
        "ad": "Bitig terim sözlüğü",
        "aciklama": "Kavram → kök → dil → biçimler. Biçimler çalışma yazımındadır (ILKELER §11); "
                    "'yazi' dilin kendi yazısıdır (tanıkta varsa). 'durum' tanığın denetim sonucudur "
                    "(dogrulandi, tek-kaynak, kismen, dogrulanmadi, celiski); 'maddesiz' biçimin kökü için "
                    "sözlük maddesi yok demektir (çoğu alıntı ya da kökeni belirsiz), kaynağı kökün "
                    "'kaynak' alanındadır. 'ortak' üç hedefin "
                    "seçtiği kök ve biçimdir. Ek biçimleri arka ünlülü tabana gelen biçimdir; "
                    "'desen' Apertium'un arka ses (archiphoneme) yazımıdır.",
        "uretim": "python3 araclar/yayinla.py",
        "lisans": "Biçimler tanıklarının kaynaklarından gelir; künyeler sozluk/kok/ maddelerinde.",
        "diller": diller,
        "kavramlar": bolum["kelime"],
        "ekler": bolum["ek"],
    }
    return json.dumps(veri, ensure_ascii=False, indent=1, sort_keys=False) + "\n"


# ============================================================ okuma (işçi)

UNLU = {"a": "aeä", "e": "aeä", "ä": "aeä", "ı": "ıiuü", "i": "ıiuü", "u": "ıiuü", "ü": "ıiuü",
        "o": "oö", "ö": "oö", "ă": "ăĕ", "ĕ": "ăĕ"}
BAS = {"l": "ldtnz", "d": "dtlnz", "t": "tdlnz", "n": "nldtz", "z": "zldtn",
       "g": "gkğxh", "k": "kgğxh", "ğ": "ğgkxh", "x": "xgkğh", "h": "hgkğx"}
TAMPON = "nys"          # ek başında ünlüden sonra gelen kaynaştırma ünsüzleri
SON = {"k": "ğg", "p": "b", "t": "d", "ç": "c", "g": "ğ"}   # taban sonu yumuşaması
# Ekin hangi tabana geldiği (terim çıkarmada ilk ekin seçimi için). Kişi ekleri
# isim cümlesinde de kullanıldığı için ikisine de gelir.
FIIL_EKLERI = {"gecmis", "ogrenilen-gecmis", "genis-zaman", "gelecek", "simdiki-zaman", "sart",
               "olumsuzluk", "emir-3", "istek-1t", "istek-1c", "zarf-fiil-ip", "zarf-fiil-a"}
IKISI = {"kisi-1t", "kisi-2t", "kisi-1c", "kisi-2c", "soru"}


def ek_tabani(kimlik: str) -> str:
    return "fiil" if kimlik in FIIL_EKLERI else "ikisi" if kimlik in IKISI else "isim"


def ek_bicimleri(bicim: str) -> set[str]:
    """Bir ek biçiminin yaklaşık uyum biçimleri (tanık değil)."""
    bicim = bicim.strip("-")
    if not bicim:
        return set()
    if len(bicim) > 6:
        return {bicim}
    secenek = []
    for i, ch in enumerate(bicim):
        if ch in UNLU:
            secenek.append(UNLU[ch])
        elif i == 0 and ch in BAS:
            secenek.append(BAS[ch])
        else:
            secenek.append(ch)
    sonuc = {"".join(p) for p in product(*secenek)}
    if bicim[0] in TAMPON and len(bicim) > 1:
        sonuc |= {s[1:] for s in sonuc}
    if bicim[0] not in UNLU and len(bicim) <= 3:     # ünsüzle biten tabanda bağlantı ünlüsü
        sonuc |= {u + s for s in list(sonuc) for u in "ıiuü"}
    return sonuc


class Sozluk:
    def __init__(self, yol: Path = CIKTI):
        self.v = json.loads(yol.read_text(encoding="utf-8"))
        self.tabanlar: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
        self.ekler: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
        for kimlik, kv in self.v["kavramlar"].items():
            for k in kv["kokler"]:
                for dil, liste in k["bicimler"].items():
                    for b in liste:
                        bc = yazim.sade(b["bicim"]).replace(" ", "")
                        if len(bc) >= 2:
                            self.tabanlar[dil][bc].append((kimlik, k["kok"]))
        for kimlik, kv in self.v["ekler"].items():
            for k in kv["kokler"]:
                for dil, liste in k["bicimler"].items():
                    for b in liste:
                        for e in ek_bicimleri(yazim.sade(b["bicim"]).replace(" ", "")):
                            if kimlik not in self.ekler[dil][e]:
                                self.ekler[dil][e].append(kimlik)

    def _ayir(self, dil: str, kalan: str, taban: str | None, derinlik: int = 4):
        """Kalanı eklere ayır; ek kavramları listesi ya da None.
        taban: ilk ekin geleceği taban türü (isim/fiil); sonraki eklerde serbest."""
        if not kalan:
            return []
        if derinlik == 0:
            return None
        ekler = self.ekler.get(dil, {})
        for n in range(min(len(kalan), 7), 0, -1):
            adaylar = ekler.get(kalan[:n])
            if not adaylar:
                continue
            uygun = [e for e in adaylar if taban is None or ek_tabani(e) in (taban, "ikisi")]
            if not uygun:
                continue
            if (r := self._ayir(dil, kalan[n:], None, derinlik - 1)) is not None:
                return [uygun[0]] + r
        return None

    def cozumle(self, dil: str, kelime: str):
        """Kelime → (taban, [(kavram, kök)], [ek kavramları]) ya da None.
        En uzun taban seçilir; aynı tabanda isim ve fiil kavramları varsa ekler
        hangisine uyuyorsa o kavramlar döner."""
        tab = self.tabanlar.get(dil, {})
        tur = {k: v["tur"] for k, v in self.v["kavramlar"].items()}
        for n in range(len(kelime), 1, -1):
            bas, kalan = kelime[:n], kelime[n:]
            adaylar = [bas]
            if kalan and kalan[0] in "aeäıiuüoö" and bas[-1] in "ğgbdc":
                adaylar += [bas[:-1] + s for s, y in SON.items() if bas[-1] in y]
            for a in adaylar:
                if a not in tab:
                    continue
                sonuc = []
                for taban in ("isim", "fiil"):
                    es = [x for x in tab[a] if tur[x[0]] == taban]
                    if es and (ekler := self._ayir(dil, kalan, taban)) is not None:
                        sonuc.append((es, ekler))
                if sonuc:
                    if len(sonuc) == 2 and sonuc[0][1] == sonuc[1][1]:   # ek ayırt etmiyor: ikisi de
                        return a, sonuc[0][0] + sonuc[1][0], sonuc[0][1]
                    # az ekli çözüm; eşitse fiil ("içti": iç- + geçmiş, iç + belirtme değil)
                    es, ekler = min(reversed(sonuc), key=lambda x: len(x[1]))
                    return a, es, ekler
        return None

    def hedef_bicimleri(self, kimlik: str, kok: str, hedef: str) -> list[dict]:
        kv = self.v["kavramlar"][kimlik]
        sonuc = []
        for k in kv["kokler"]:
            for b in k["bicimler"].get(hedef, []):
                sonuc.append({"kok": k["kok"], "koken": k["koken"], **b,
                              "soydas": k["kok"] == kok})
        sonuc.sort(key=lambda b: (not b["soydas"], -b.get("tercih", 1.0)))
        return sonuc

    def terimler(self, kaynak: str, hedef: str, cumle: str) -> list[dict]:
        liste = []
        for kelime in yazim.calisma(kaynak, cumle).split():
            c = self.cozumle(kaynak, kelime)
            if not c:
                continue
            taban, eslesmeler, ekler = c
            for kimlik, kok in dict.fromkeys(eslesmeler):
                liste.append({"kelime": kelime, "taban": taban, "kavram": kimlik,
                              "anlam": self.v["kavramlar"][kimlik]["kavram"], "kok": kok, "ekler": ekler,
                              "hedef": self.hedef_bicimleri(kimlik, kok, hedef)})
        return liste


# ================================================================ ölçüm

def _isabet(sz: Sozluk, hedef: str, terim: dict, ref_kelimeler: list[str]) -> bool:
    for b in terim["hedef"]:
        bc = yazim.sade(b["bicim"]).replace(" ", "")
        for r in ref_kelimeler:
            if r == bc or (len(bc) >= 3 and r.startswith(bc)):
                return True
            c = sz.cozumle(hedef, r)
            if c and c[0] == bc:
                return True
    return False


def olc(sz: Sozluk) -> list[dict]:
    satirlar = []
    for p in sorted(OLCU.glob("*-*.tsv")):
        a, b = p.stem.split("-")
        if "ota" in (a, b):     # Osmanlıca Arap yazısı çalışma yazımına aktarılamıyor (yazim.py)
            continue
        for kaynak, hedef in ((a, b), (b, a)):
            kelime = eslesen = hedefli = isabet = 0
            for s in p.read_text(encoding="utf-8").splitlines()[1:]:
                x = s.split("\t")
                cumle = {a: x[1], b: x[3]}
                kelime += len(yazim.calisma(kaynak, cumle[kaynak]).split())
                ref = yazim.calisma(hedef, cumle[hedef]).split()
                goruldu = set()
                for t in sz.terimler(kaynak, hedef, cumle[kaynak]):
                    if t["kelime"] in goruldu:
                        continue
                    goruldu.add(t["kelime"])
                    eslesen += 1
                    if t["hedef"]:
                        hedefli += 1
                        isabet += _isabet(sz, hedef, t, ref)
            satirlar.append({"kaynak": kaynak, "hedef": hedef, "kelime": kelime, "eslesen": eslesen,
                             "hedefli": hedefli, "isabet": isabet})
    return satirlar


def _y(a, b):
    return f"%{100 * a / b:.0f}" if b else "–"


def olc_md(satirlar) -> str:
    y = ["# Terim listesi ölçümü (Hedef 5, Aşama 3)", "",
         "> `python3 araclar/terim.py --olc --md > ceviri/TERIM.md` ile üretilir.", "",
         "Tatoeba ölçüm setinde (`ceviri/olcu/tatoeba/`) her kaynak cümlenin terim listesi "
         "`cikti/sozluk.json`'dan çıkarılır.", "",
         "- **Kapsam:** kaynak kelimelerin kaçı sözlükteki bir kavrama eşlendi.",
         "- **Hedefli:** eşlenen kelimelerin kaçının hedef dilde sözlükte karşılığı var.",
         "- **İsabet:** hedef karşılığı, hedef dildeki çeviri cümlesinde (çekimli olarak) "
         "geçiyor mu? Kesin bir doğruluk ölçüsü değildir: çevirmen başka bir kelime seçmiş "
         "olabilir. Ama düşük isabet yanlış eşleşmeye işaret eder.", "",
         "Sözlük henüz temel söz varlığı (Swadesh benzeri) kavramlarla sınırlı olduğu için "
         "kapsam düşüktür; amaç aracın çalıştığını ve eşleşmelerin isabetini göstermektir.", "",
         "| Kaynak → Hedef | Kelime | Eşlenen | Kapsam | Hedefli | İsabet |",
         "|---|---:|---:|---:|---:|---:|"]
    top = defaultdict(int)
    for r in satirlar:
        y.append(f"| {r['kaynak']} → {r['hedef']} | {r['kelime']} | {r['eslesen']} | "
                 f"{_y(r['eslesen'], r['kelime'])} | {r['hedefli']} | {_y(r['isabet'], r['hedefli'])} |")
        for k in ("kelime", "eslesen", "hedefli", "isabet"):
            top[k] += r[k]
    y.append(f"| **Toplam** | {top['kelime']} | {top['eslesen']} | {_y(top['eslesen'], top['kelime'])} | "
             f"{top['hedefli']} | {_y(top['isabet'], top['hedefli'])} |")
    return "\n".join(y) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cumle", nargs="?")
    ap.add_argument("--kaynak")
    ap.add_argument("--hedef")
    ap.add_argument("--olc", action="store_true")
    ap.add_argument("--md", action="store_true")
    a = ap.parse_args()
    sz = Sozluk()
    if a.olc:
        s = olc(sz)
        if a.md:
            print(olc_md(s), end="")
        else:
            for r in s:
                print(f"{r['kaynak']}→{r['hedef']}: kapsam {_y(r['eslesen'], r['kelime'])}, "
                      f"isabet {_y(r['isabet'], r['hedefli'])} ({r['isabet']}/{r['hedefli']})")
        return
    if not (a.cumle and a.kaynak and a.hedef):
        ap.error("cümle, --kaynak ve --hedef gerekli (ya da --olc)")
    for t in sz.terimler(a.kaynak, a.hedef, a.cumle):
        hb = ", ".join(f"{b['bicim']}" + (f" ({b['yazi']})" if b.get("yazi") else "")
                       + ("" if b["soydas"] else f" [{b['kok']}]") for b in t["hedef"][:3]) or "—"
        ek = "+".join(t["ekler"])
        print(f"{t['kelime']:<18} {t['taban']}{'+' + ek if ek else ''} → {t['anlam']} → {hb}")


if __name__ == "__main__":
    main()
