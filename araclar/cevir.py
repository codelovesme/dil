#!/usr/bin/env python3
"""Kurallı çeviri motoru, ilk sürüm (Hedef 5, Aşama 4 ve 6'nın kural katmanı).

Kullanım:
    python3 araclar/cevir.py --kaynak tur --hedef kaz "Babam evde suyu içti."
    python3 araclar/cevir.py --kaynak tur --hedef ortak "Babam evde suyu içti."   # taslak
    python3 araclar/cevir.py --olc              # bütün ölçüm setlerinde chrF, kopyayla karşılaştırma
    python3 araclar/cevir.py --olc --md > ceviri/MOTOR.md

Yöntem (kelime kelime, Apertium'un yakın diller için kullandığı yolun sade hâli):
  1. Kelime terim sözlüğüyle (cikti/sozluk.json, araclar/terim.py) çekim tabanı
     ve eklerine ayrılır.
  2. Taban hedef dildeki karşılığıyla değiştirilir (en yüksek tercih; eşitse
     aynı kökten gelen biçim).
  3. Her ek, hedef dildeki ekle değiştirilir ve hedef dilin ses kurallarına göre
     yeniden kurulur: ünlü uyumu, ek başı ünsüz benzeşmesi, kaynaştırma ünsüzleri.
     Ek yazımı tanığın Apertium desenidir ('desen'); yoksa kayıtlı biçimden
     çıkarılır. Ses kuralları Apertium'un iki düzeyli kurallarından (twol)
     alınmıştır; her kuralın yanında hangi twol kuralına dayandığı yazılıdır.
  4. Sözlükte olmayan kelime olduğu gibi bırakılır. --ek-cevir ile yalnız ekleri
     çevrilir (tabanı bilinmese de eki tanınan kelimeler).

Çıktı çalışma yazımındadır (ILKELER §11); dilin kendi yazısına geri aktarım
sonraki iş. Motorun ürettiği hiçbir biçim sözlüğe tanık olarak girmez (ILKELER §16).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ceviri_olc as O  # noqa: E402
import terim as T  # noqa: E402
import yazim  # noqa: E402

KOK = Path(__file__).resolve().parent.parent

ARKA = set("aıouă")
ON = set("eiäöüĕ")
UNLULER = ARKA | ON
OTUMSUZ = set("ptkçşsfhxc")          # ötümsüz ünsüzler (çalışma yazımı)
GENIZSI = set("mnñ")
TWOL = "https://github.com/apertium/apertium-<dil>/blob/master/apertium-<dil>.<dil>.twol"

# ---------------------------------------------------------------- dil kuralları
# Kaynak: Apertium twol dosyaları (2026-12-18'de okundu). Kuralı verilmeyen
# diller en yakın kola göre yaklaşık işlenir ve bu tabloda 'yaklasik' diye işaretlidir.
#   on_a   : ön ünlülü {A}  ("Vowel harmony for archiphoneme {A}")
#   on_i   : ön düz {I}     ("I Vowel Harmony")
#   dortlu : {I} yuvarlaklaşır mı (ı/i/u/ü)
#   a_yuv  : {A} yuvarlaklaşır mı (Kırgızca -lor/-lör)
#   uyumsuz: ek ünlüleri uyuma girmez (Özbekçe, Uygurca {I}=i)
#   L      : {L} kuralı: "sabit" l; "kipcak" akıcı/genizsi/ötümlüden sonra d,
#            ötümsüzden sonra t ("L Desonorisation", "Forward voicing assimilation");
#            "genizsi" genizsiden sonra n ("Plural alternation after nasal")
#   N      : {N} kuralı: "oguz" ünlüden sonra n, ünsüzden sonra düşer ("Buffer N");
#            "kipcak" ünlüden sonra n, ötümsüzden sonra t, öbürlerinde d
#            ("N Desonorisation"); "sabit" hep n
#   D_n    : genizsiden sonra {D}{A}n → nAn ("D nasal harmony",
#            "ablative D to н between nasal codas")
DIL = {
    "tur": dict(on_a="e", on_i="i", dortlu=True, L="sabit", N="oguz"),
    "aze": dict(on_a="ä", on_i="i", dortlu=True, L="sabit", N="oguz"),
    "crh": dict(on_a="e", on_i="i", dortlu=True, L="sabit", N="oguz"),
    "gag": dict(on_a="e", on_i="i", dortlu=True, L="sabit", N="oguz", yaklasik=True),
    "tuk": dict(on_a="e", on_i="i", dortlu=True, L="sabit", N="oguz"),
    "kaz": dict(on_a="e", on_i="i", L="kipcak", N="kipcak", D_n=True),
    "kaa": dict(on_a="e", on_i="i", L="kipcak", N="kipcak", D_n=True, yaklasik=True),
    "nog": dict(on_a="e", on_i="i", L="kipcak", N="kipcak", D_n=True, yaklasik=True),
    "kir": dict(on_a="e", on_i="i", dortlu=True, a_yuv=True, L="kipcak", N="kipcak", D_n=True),
    "alt": dict(on_a="e", on_i="i", dortlu=True, a_yuv=True, L="kipcak", N="kipcak", yaklasik=True),
    "tat": dict(on_a="ä", on_i="e", L="genizsi", N="sabit", D_n=True),
    "bak": dict(on_a="ä", on_i="e", L="kipcak", N="kipcak", D_n=True),
    "krc": dict(on_a="e", on_i="i", dortlu=True, L="sabit", N="kipcak", yaklasik=True),
    "kum": dict(on_a="e", on_i="i", dortlu=True, L="sabit", N="sabit", yaklasik=True),
    "uzb": dict(uyumsuz=True, L="sabit", N="sabit"),
    "uig": dict(on_a="ä", on_i="i", i_sabit=True, L="sabit", N="sabit"),
    "sah": dict(on_a="e", on_i="i", dortlu=True, a_yuv=True, L="kipcak", N="kipcak", yaklasik=True),
}
VARSAYILAN = dict(on_a="e", on_i="i", L="sabit", N="oguz", yaklasik=True)
# Hedef 1'in seçtiği kök ve ekler. Ses ve yazım kuralları henüz karara bağlanmadı
# (ILKELER §9, §11); burada VARSAYILAN uyum kullanılır, sonuç taslaktır.
ORTAK = "ortak"


def _son_unlu(s: str) -> str | None:
    for ch in reversed(s):
        if ch in UNLULER:
            return ch
    return None


def _on_mu(s: str) -> bool:
    u = _son_unlu(s)
    return u in ON if u else False


def desen_coz(desen: str) -> list[str] | None:
    """'-{L}{A}r' → ['{L}', '{A}', 'r']. Seçenekli desen (a/b) çözülmez."""
    d = desen.strip().lstrip("-")
    if "/" in d or not d:
        return None
    return re.findall(r"\{[^}]+\}|.", d)


def desenden_cikar(bicim: str, dil: str) -> list[str]:
    """Deseni olmayan ek: kayıtlı (arka ünlülü) biçimden yaklaşık desen."""
    k = DIL.get(dil, VARSAYILAN)
    p = []
    for i, ch in enumerate(bicim):
        if ch in "aeä":
            p.append("{A}")
        elif ch in "ıi" or (ch in "uü" and k.get("dortlu")):
            p.append("{I}")
        elif i == 0 and ch == "y":
            p.append("{y}")
        elif i == 0 and ch in "dt":
            p.append("{D}")
        elif i == 0 and ch in "gğ":
            p.append("{G}")
        elif i == 0 and ch == "l":
            p.append("{L}")
        else:
            p.append(ch)
    return p


def ekle(dil: str, govde: str, parcalar: list[str]) -> str:
    """Gövdeye bir eki hedef dilin ses kurallarıyla ekler."""
    k = DIL.get(dil, VARSAYILAN)
    s = govde
    ilk = True
    for i, p in enumerate(parcalar):
        son = s[-1] if s else ""
        unlu_sonra = son in UNLULER
        on = _on_mu(s)
        su = _son_unlu(s) or "a"
        if p in ("{A}", "{a}", "{E}"):
            if (ilk or p == "{a}") and unlu_sonra:      # "Deletion of {A} after vowels"
                continue
            if k.get("uyumsuz"):
                s += "a"
            elif k.get("a_yuv") and su in "oö":       # Kırgızca: "Abstract vowel harmony for {А} after {о}"
                s += su
            else:
                s += k["on_a"] if on else "a"
        elif p in ("{I}", "{i}", "{U}", "{u}"):
            if (ilk or p in ("{i}", "{u}")) and unlu_sonra:   # "Deletion of {I} after vowels"
                continue
            if k.get("uyumsuz") or k.get("i_sabit"):
                s += "i"
            elif k.get("dortlu") and su in "ouöü":
                s += "ü" if on else "u"
            else:
                s += k["on_i"] if on else "ı"
        elif p in ("{y}", "{s}", "{n}", "{h}"):
            if unlu_sonra:                            # kaynaştırma: "Deletion of {s} after a consonant"
                s += p[1]
        elif p == "{L}":
            if k["L"] == "kipcak" and son in OTUMSUZ:
                s += "t"
            elif k["L"] == "kipcak" and son in GENIZSI | set("lzj"):
                s += "d"
            elif k["L"] == "genizsi" and son in GENIZSI:
                s += "n"
            else:
                s += "l"
        elif p == "{D}":
            sonraki = parcalar[i + 1:i + 3]
            if (k.get("D_n") and son in GENIZSI and len(sonraki) == 2 and sonraki[1] == "n"):
                s += "n"                              # "D nasal harmony" (çıkma hâli)
            else:
                s += "t" if son in OTUMSUZ else "d"   # "Devoicing of {D}"
        elif p == "{N}":
            if k["N"] == "kipcak" and son in "ui":      # у, и yarı ünlü: "N Desonorisation" (HighSonCns)
                s += "d"
            elif unlu_sonra:
                s += "n"
            elif k["N"] == "oguz":
                pass
            elif k["N"] == "kipcak":
                s += "t" if son in OTUMSUZ else "d"
            else:
                s += "n"
        elif p in ("{G}", "{K}"):
            if son in OTUMSUZ:
                s += "k"
            elif dil == "uzb":                        # "{G} is g everywhere but after k/q"
                s += "g"
            else:
                s += "g" if on else "ğ"
        elif p == "{M}":
            if unlu_sonra or k["L"] != "kipcak":
                s += "m"
            else:
                s += "p" if son in OTUMSUZ else "b" if son in GENIZSI | set("z") else "m"
        elif p.startswith("{"):
            continue                                  # bilinmeyen soyut ses: yazılmaz
        else:
            s += p
        ilk = False
    return s


class Motor:
    def __init__(self, sz: T.Sozluk | None = None):
        self.sz = sz or T.Sozluk()
        self._ek_desen: dict = {}
        for kimlik, kv in self.sz.v["ekler"].items():
            for k in kv["kokler"]:
                for dil, liste in k["bicimler"].items():
                    b = liste[0]
                    bc = yazim.sade(b["bicim"]).replace(" ", "")
                    d = desen_coz(b["desen"]) if b.get("desen") else None
                    self._ek_desen.setdefault((kimlik, dil), d or desenden_cikar(bc, dil))
            if (o := kv["ortak"].get(ORTAK)):
                self._ek_desen[(kimlik, ORTAK)] = self._ortak_desen(kv, o)

    @staticmethod
    def _ortak_desen(kv: dict, o: dict) -> list[str]:
        """Seçilen ekin deseni: aynı kökten aynı biçimi taşıyan ilk dilin deseni,
        yoksa biçimden yaklaşık."""
        for k in kv["kokler"]:
            if k["kok"] != o["kok"]:
                continue
            for liste in k["bicimler"].values():
                for b in liste:
                    if b["bicim"] == o["bicim"] and b.get("desen") and (d := desen_coz(b["desen"])):
                        return d
        return desenden_cikar(yazim.sade(o["bicim"]).replace(" ", ""), ORTAK)

    def taban(self, kimlik: str, kok: str, hedef: str) -> str | None:
        if hedef == ORTAK:
            o = self.sz.v["kavramlar"][kimlik]["ortak"].get(ORTAK)
            return yazim.sade(o["bicim"]) if o else None
        b = self.sz.hedef_bicimleri(kimlik, kok, hedef)
        if not b:
            return None
        b.sort(key=lambda x: (-x.get("tercih", 1.0), not x["soydas"]))
        return yazim.sade(b[0]["bicim"])

    def kelime(self, kaynak: str, hedef: str, kelime: str, ek_cevir: bool = False) -> str:
        c = self.sz.cozumle(kaynak, kelime)
        if c:
            taban, eslesmeler, ekler = c
            kimlik, kok = eslesmeler[0]
            yeni = self.taban(kimlik, kok, hedef) or taban
        elif ek_cevir:
            yeni, ekler = None, None
            for n in range(len(kelime) - 1, 2, -1):
                r = self.sz._ayir(kaynak, kelime[n:], None)
                if r:
                    yeni, ekler = kelime[:n], r
                    break
            if not yeni:
                return kelime
        else:
            return kelime
        for e in ekler:
            d = self._ek_desen.get((e, hedef)) or self._ek_desen.get((e, kaynak))
            if d:
                yeni = ekle(hedef, yeni, d)
        return yeni

    def cevir(self, kaynak: str, hedef: str, cumle: str, ek_cevir: bool = False) -> str:
        return " ".join(self.kelime(kaynak, hedef, w, ek_cevir)
                        for w in yazim.calisma(kaynak, cumle).split())


def olc(m: Motor) -> list[tuple]:
    satirlar = []
    for a, b in O.ciftler():
        if "ota" in (a, b):
            continue
        for k, h in ((a, b), (b, a)):
            s = O.set_oku(k, h)
            ref = [yazim.calisma(h, x[2]) for x in s]
            kopya = [yazim.calisma(k, x[1]) for x in s]
            motor = [m.cevir(k, h, x[1]) for x in s]
            ekli = [m.cevir(k, h, x[1], ek_cevir=True) for x in s]
            satirlar.append((k, h, len(s), O.chrf(kopya, ref), O.chrf(motor, ref), O.chrf(ekli, ref)))
    return satirlar


def olc_md(satirlar) -> str:
    y = ["# Kurallı motor ölçümü (Hedef 5)", "",
         "> `python3 araclar/cevir.py --olc --md > ceviri/MOTOR.md` ile üretilir.", "",
         "Tatoeba ölçüm setinde chrF. **Kopya:** kaynak hiç çevrilmeden "
         "([KOPYA.md](KOPYA.md)). **Motor:** sözlükteki kelimelerin tabanı ve ekleri "
         "çevrilir, öbürleri olduğu gibi kalır. **Motor + ek:** sözlükte olmayan "
         "kelimelerin de ekleri çevrilir. Yöntem: `araclar/cevir.py`.", "",
         "| Kaynak → Hedef | Cümle | Kopya | Motor | Fark | Motor + ek | Fark |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for k, h, n, c, mo, me in sorted(satirlar, key=lambda x: -(x[5] - x[3])):
        y.append(f"| {k} → {h} | {n} | {c:.1f} | {mo:.1f} | {mo - c:+.1f} | {me:.1f} | {me - c:+.1f} |")
    ort = [sum(x[i] for x in satirlar) / len(satirlar) for i in (3, 4, 5)]
    y.append(f"| **Ortalama** | | {ort[0]:.1f} | {ort[1]:.1f} | {ort[1] - ort[0]:+.1f} | "
             f"{ort[2]:.1f} | {ort[2] - ort[0]:+.1f} |")
    return "\n".join(y) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cumle", nargs="?")
    ap.add_argument("--kaynak")
    ap.add_argument("--hedef")
    ap.add_argument("--ek-cevir", action="store_true")
    ap.add_argument("--olc", action="store_true")
    ap.add_argument("--md", action="store_true")
    a = ap.parse_args()
    m = Motor()
    if a.olc:
        s = olc(m)
        if a.md:
            print(olc_md(s), end="")
        else:
            for k, h, n, c, mo, me in s:
                print(f"{k}→{h}\t{n}\tkopya {c:.1f}\tmotor {mo:.1f} ({mo - c:+.1f})\t+ek {me:.1f} ({me - c:+.1f})")
        return
    if not (a.cumle and a.kaynak and a.hedef):
        ap.error("cümle, --kaynak ve --hedef gerekli (ya da --olc)")
    print(m.cevir(a.kaynak, a.hedef, a.cumle, a.ek_cevir))


if __name__ == "__main__":
    main()
