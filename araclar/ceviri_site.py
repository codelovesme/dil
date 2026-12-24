"""Sitenin çeviri sayfası için veri: varlik/ceviri.json (araclar/site.py yazar).

Tarayıcı motoru (araclar/site/motor.js) tablo tutmaz; yazı, ses ve ek tablolarının
hepsi buradan, Python motorundan gelir. Kalite değerleri ceviri/MOTOR.md'den okunur.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cevir as C  # noqa: E402
import terim as T  # noqa: E402
import yazim  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
EN_AZ_KAVRAM = 100      # daha az kavramı olan dil ve ağızlar sayfada seçilemez
EN_AZ_EK = 10           # daha az eki olan dilde "ekleri eksik" uyarısı çıkar
SATIR = re.compile(r"^\| (\S+) → (\S+) \| (\d+) \| ([\d.]+) \| ([\d.]+) \|", re.M)


def kalite() -> dict[str, list]:
    """'tur-kaz' → [cümle sayısı, kopya chrF, motor chrF]"""
    md = (KOK / "ceviri" / "MOTOR.md").read_text(encoding="utf-8")
    return {f"{k}-{h}": [int(n), float(c), float(m)] for k, h, n, c, m in SATIR.findall(md)}


def veri(motor: C.Motor | None = None) -> dict:
    m = motor or C.Motor()
    v = m.sz.v
    sayi = {d: [0, 0] for d in v["diller"]}
    for i, bolum in enumerate(("kavramlar", "ekler")):
        for kv in v[bolum].values():
            for d in {d for k in kv["kokler"] for d in k["bicimler"]}:
                sayi.setdefault(d, [0, 0])[i] += 1
    diller = {d: {"ad": ad, "kavram": sayi[d][0], "ek": sayi[d][1], "ek_eksik": sayi[d][1] < EN_AZ_EK}
              for d, ad in v["diller"].items() if sayi[d][0] >= EN_AZ_KAVRAM}

    def bicim(b: dict) -> dict:
        return {a: b[a] for a in ("bicim", "tercih", "yazi", "durum") if a in b}

    kavramlar = {}
    for kimlik, kv in v["kavramlar"].items():
        o = kv["ortak"].get(C.ORTAK)
        kavramlar[kimlik] = {
            "ad": kv["kavram"], "tur": kv["tur"], "ortak": [o["bicim"], o["kok"]] if o else None,
            "kokler": [{"kok": k["kok"], "b": {d: [bicim(b) for b in liste]
                                               for d, liste in k["bicimler"].items() if d in diller}}
                       for k in kv["kokler"]]}
    ekler = {}
    for kimlik, kv in v["ekler"].items():
        b: dict[str, list] = {}
        for k in kv["kokler"]:
            for d, liste in k["bicimler"].items():
                if d in diller:
                    b.setdefault(d, []).extend(x["bicim"] for x in liste)
        ekler[kimlik] = {"ad": kv["kavram"], "taban": T.ek_tabani(kimlik), "b": b,
                         "d": {d: p for (e, d), p in m._ek_desen.items()
                               if e == kimlik and (d in diller or d == C.ORTAK)}}
    return {
        "diller": diller, "kalite": kalite(), "kavramlar": kavramlar, "ekler": ekler,
        "tablo": {
            "noktali_i": sorted(yazim.NOKTALI_I), "kiril": yazim.KIRIL, "kiril_ozel": yazim.KIRIL_OZEL,
            "latin_ozel": yazim.LATIN_OZEL, "uygur": yazim.UYGUR,
            "unlu": T.UNLU, "bas": T.BAS, "tampon": T.TAMPON, "son": list(T.SON.items()),
            "unluler": "".join(sorted(C.UNLULER)), "on": "".join(sorted(C.ON)),
            "otumsuz": "".join(sorted(C.OTUMSUZ)), "genizsi": "".join(sorted(C.GENIZSI)),
            "kurallar": C.DIL, "varsayilan": C.VARSAYILAN,
        },
    }
