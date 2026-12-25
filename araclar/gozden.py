#!/usr/bin/env python3
"""Büyük gözden geçirmede (ILKELER §15) nereye bakılacağını bulur. Hiçbir dosyayı değiştirmez.

    python3 araclar/gozden.py --belirsiz      # kökeni belirsiz kökler: türkçe sayılsa hangi seçimi değiştirir?
    python3 araclar/gozden.py --duyarli       # tek kaynaklı biçimler: hangisi bir seçimi tek başına belirliyor? (~30 sn)
    python3 araclar/gozden.py --al once.json  # bütün seçimlerin görüntüsü
    python3 araclar/gozden.py --fark once.json sonra.json   # iki görüntü arasında değişen seçimler
"""
from __future__ import annotations

import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import puanla as P

KOK = Path(__file__).resolve().parent.parent
HEDEFLER = ("ortak", "ana", "nufus")


def _yukle(adlar):
    agac = P.agac_yukle()
    ag, tanik = P.Ag(agac), P.taniklari_yukle(agac)
    h = P.hedefleri_yukle(tanik, agac, ag)
    return agac, h, P.kavramlari_yukle(adlar, agac, tanik)


def _kokler(kv, agac, h):
    return {g: s.kok.kimlik for g, s in P.hedef_secimleri(kv, agac, h).items()}


def goruntu(adlar):
    agac, h, kvl = _yukle(adlar)
    return [(kv.yol.stem, {g: [s.kok.kimlik, s.bicim] for g, s in P.hedef_secimleri(kv, agac, h).items()}) for kv in kvl]


def belirsiz(adlar):
    agac, h, kvl = _yukle(adlar)
    o = []
    for kv in kvl:
        simdi = _kokler(kv, agac, h)
        for k in (k for k in kv.kokler if k.koken == "belirsiz"):
            k.koken = "türkçe"
            s = _kokler(kv, agac, h)
            k.koken = "belirsiz"
            if etki := [g for g in HEDEFLER if s[g] != simdi[g] and s[g] == k.kimlik]:
                o.append((-len(etki), -len(k.bicimler), kv.yol.stem, k.kimlik, etki))
    return o


def duyarli(adlar):
    agac, h, kvl = _yukle(adlar)
    o = []
    for kv in kvl:
        simdi = _kokler(kv, agac, h)
        for k in (k for k in kv.kokler if k.secilebilir):
            yol = KOK / "sozluk/kok" / f"{k.kimlik}.yaml"
            saglam = {t["dil"] for t in (P.yaml_oku(yol.read_text(encoding="utf-8"))["taniklar"] if yol.exists() else [])
                      if (t.get("denetim") or {}).get("durum") == "dogrulandi"}
            for yer in (k.bicimler, k.tarihi):
                for dil in [d for d in yer if d not in saglam]:
                    eski = dict(yer)
                    x = yer.pop(dil)
                    try:
                        s = _kokler(kv, agac, h)
                    except ValueError:      # başka Türkçe aday kalmadı
                        s = {}
                    yer.clear(), yer.update(eski)
                    if etki := [f"{g} → {s.get(g, '—')}" for g in HEDEFLER if s.get(g) != simdi[g]]:
                        o.append((kv.yol.stem, k.kimlik, dil, getattr(x, "bicim", x), etki))
    return o


def paralel(f):
    adlar = sorted(y.stem for y in (KOK / "sozluk").rglob("*.yaml") if "kok" not in y.relative_to(KOK).parts)
    with Pool() as havuz:
        return sorted(sum(havuz.map(f, [adlar[i::16] for i in range(16)]), []), key=lambda x: x[:4] if len(x) > 2 else x[0])


def fark(once: dict, sonra: dict):
    for g in HEDEFLER:
        d = [(k, once[k][g], v[g]) for k, v in sorted(sonra.items()) if k in once and once[k][g] != v[g]]
        print(f"\n{g}: {sum(a[0] != b[0] for _, a, b in d)} kök, {sum(a[0] == b[0] for _, a, b in d)} yalnız biçim")
        for k, a, b in d:
            print(f"  {k}: {a[1]} ({a[0]}) → {b[1]} ({b[0]})")
    for ad, x in (("önce", once), ("sonra", sonra)):
        print(f"{ad}: {len(x)} kavram, ayrışan {sum(len({v[g][0] for g in HEDEFLER}) > 1 for v in x.values())}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--belirsiz", action="store_true")
    m.add_argument("--duyarli", action="store_true")
    m.add_argument("--al", type=Path)
    m.add_argument("--fark", type=Path, nargs=2)
    a = ap.parse_args()
    if a.al:
        a.al.write_text(json.dumps(dict(paralel(goruntu)), ensure_ascii=False, indent=0), encoding="utf-8")
    elif a.fark:
        fark(*(json.loads(y.read_text(encoding="utf-8")) for y in a.fark))
    else:
        for x in paralel(belirsiz if a.belirsiz else duyarli):
            print(*(x[2:] if a.belirsiz else x))


if __name__ == "__main__":
    main()
