#!/usr/bin/env python3
"""Sözlükte ZATEN olan kavramları düzeltir (gözden geçirme). Yeni kavram için: kelime_ekle.py.

    python3 araclar/kelime_onar.py --dene onarim/*.yaml    # geçici kopyada: sınama + seçimler önce/sonra
    python3 araclar/kelime_onar.py --yaz onarim/*.yaml     # sözlüğe yaz (yalnız birleştiren kişi)

Bir onarım dosyası bir ya da birkaç kavramı düzeltir:

    - kavram: in-fiil                 # sozluk/temel/<dosya>.yaml
      gerekce: Neden değişiyor (kaynağıyla; kısa).
      kokler:
        - kok: tüş
          kayma: "düşmek (Clauson, madde tüş-; StarLing)."    # yalnız bu kavramda; null: kaldır
        - kok: sayla
          koken: türkçe               # bütün kavramlarda ve kök dosyasında değişir
          ana_turkce: "*..."          # aynı; null: kaldır
          etimoloji: Yeni metin.      # kök dosyasındakinin yerine geçer
          kaynak: estja; clauson      # var olanlara eklenir
          taniklar:                   # EKLENECEK tanıklar; paket-sablon.yaml'daki gibi (sablon da olur)
            - { sablon: dlt, bicim: sayla, atif: DLT 93 }
          bicimler:                   # kavram dosyasındaki günlük biçimi düzeltir (null: siler)
            tuk: { bicim: sayla, tercih: 0.5 }
          tarihi: { otk: null }       # kavram dosyasındaki tarihî biçimi düzeltir (null: siler)
          tanik_sil:                  # kök dosyasından yanlış tanığı siler
            - { dil: chv, bicim: suyla, gerekce: Yanlış kök. }
        - kok: yeni-kök               # sözlükte yoksa: anlam, koken, etimoloji, kaynak, taniklar zorunlu
        - { kok: x, cikar: true }     # adayı bu kavramdan çıkarır (kök dosyası kalır)

Tanıklar kelime_ekle.py'nin sınamasından geçer: gösterilen kaynakta olmayan biçim HATA verir.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kelime_ekle as E  # noqa: E402
import puanla as P  # noqa: E402
import sozluk as S  # noqa: E402

KOK = E.KOK
ALANLAR = E.KOK_ALANLARI | {"kayma", "bicimler", "tarihi", "tanik_sil", "cikar"}


def oku(yol: Path) -> list[dict]:
    v = yaml.safe_load(yol.read_text(encoding="utf-8"))
    v = v if isinstance(v, list) else [v]
    for o in v:
        o["_yol"] = yol
        for k in o.get("kokler") or []:
            k["taniklar"] = [{**E.SABLON.get(t.get("sablon"), {}), **{a: b for a, b in t.items() if a != "sablon"}}
                             if t.get("sablon") in E.SABLON or "sablon" not in t else {**t} for t in k.get("taniklar") or []]
    return v


def sina(o: dict, b: S.Baglam, kanit: E.Kanit, kok: Path, acilan: set[str]) -> tuple[list[str], list[str]]:
    ad, hata, uyari = f"{o['_yol'].name} · {o.get('kavram')}", [], []
    if fazla := set(o) - {"kavram", "gerekce", "kokler", "_yol"}:
        hata.append(f"bilinmeyen alan {sorted(fazla)}")
    if not o.get("gerekce"):
        hata.append("gerekce eksik")
    dosya = kok / "sozluk/temel" / f"{o.get('kavram')}.yaml"
    if not dosya.exists():
        return [f"{ad}: kavram dosyası yok"], []
    var = {k["kok"] for k in P.yaml_oku(dosya.read_text(encoding="utf-8"))["kokler"]}
    for k in o.get("kokler") or []:
        yer = f"kök {k.get('kok')}"
        if fazla := set(k) - ALANLAR:
            hata.append(f"{yer}: bilinmeyen alan {sorted(fazla)}")
        madde = kok / "sozluk/kok" / f"{k['kok']}.yaml"
        if k["kok"] not in var and not k["taniklar"]:
            hata.append(f"{yer}: bu kavramda yok; eklemek için tanık gerekir")
        if not re.fullmatch(r"türkçe|belirsiz|alıntı:(ar|fa|mn|zh|ru|sogd|fr|tunguz|[a-z]{2,8})", str(k.get("koken") or "türkçe")):
            hata.append(f"{yer}: koken geçersiz")
        kod = [*(k.get("bicimler") or {}), *(k.get("tarihi") or {}), *(t["dil"] for t in k.get("tanik_sil") or [])]
        hata += [f"{yer}: bilinmeyen dil kodu {x}" for x in kod if not b.gecerli(x)]
        for t in k.get("tanik_sil") or []:
            if not madde.exists() or not any((x["dil"], str(x["bicim"])) == (t["dil"], str(t["bicim"]))
                                             for x in P.yaml_oku(madde.read_text(encoding="utf-8"))["taniklar"]):
                hata.append(f"{yer}: silinecek tanık yok: {t['dil']} {t['bicim']}")
        if not k["taniklar"] and not (k.get("koken") and not madde.exists()):
            continue
        # tanıkları ekleme aracının kurallarıyla sına; kavram düzeyindeki iletiler burada geçersiz
        p = {"_yol": o["_yol"], "kavram": {"dosya": "yok-boyle-kavram"},
             "kokler": [{a: x for a, x in k.items() if a in E.KOK_ALANLARI and x is not None}]}
        h, u = E.sina(p, b, kanit, lambda x: madde if x not in acilan else dosya)
        hata += [x.split(": ", 1)[1] for x in h if ": kök " in x]
        uyari += [x.split(": ", 1)[1] for x in u if ": kök " in x]
        acilan.add(k["kok"])
    return [f"{ad}: {x}" for x in hata], [f"{ad}: {x}" for x in uyari]


def alan(s: str, ad: str, deger) -> str:
    """Kök dosyasının başındaki alanı değiştirir, siler (None) ya da koken'den sonra ekler."""
    bas, son = s.split("\ntaniklar:", 1)
    kalip = rf"(?m)^{ad}:.*\n(?:[ \t]+\S.*\n|- .*\n)*"
    yeni = "" if deger is None else E.dok({ad: deger})
    if re.search(kalip, bas + "\n"):
        bas = re.sub(kalip, lambda _: yeni, bas + "\n", count=1).rstrip("\n") + "\n"
    elif yeni:
        bas = re.sub(r"(?m)^(koken:.*\n)", lambda m: m[1] + yeni, bas + "\n", count=1).rstrip("\n") + "\n"
    return bas + "\ntaniklar:" + son


def tanik_cikar(s: str, dil: str, bicim: str) -> str:
    """Tanığı kök dosyasından çıkarır; tek satırlık ve çok satırlı yazımın ikisini de tanır."""
    n = len(P.yaml_oku(s)["taniklar"])
    bas, son = s.split("\ntaniklar:\n", 1)
    parca = re.split(r"(?m)^(?=[ ]*- )|^(?=\S)|^(?=\s*$)", son)
    kalan = [x for x in parca if not (
        x.lstrip().startswith("- ") and isinstance(y := yaml.safe_load(x)[0], dict) and y.get("dil") == dil and str(y.get("bicim")) == bicim)]
    s = bas + "\ntaniklar:\n" + "".join(kalan)
    if len(P.yaml_oku(s)["taniklar"]) >= n:
        sys.exit(f"HATA: tanık silinemedi: {dil} {bicim}")
    return s


def uygula(o: dict, b: S.Baglam, kok: Path) -> None:
    kd, dosya = kok / "sozluk/kok", kok / "sozluk/temel" / f"{o['kavram']}.yaml"
    v = P.yaml_oku(dosya.read_text(encoding="utf-8"))
    for k in o["kokler"]:
        madde = kd / f"{k['kok']}.yaml"
        r = next((x for x in v["kokler"] if x["kok"] == k["kok"]), None)
        if k.get("cikar"):
            v["kokler"].remove(r)
            s = madde.read_text(encoding="utf-8")
            kalan = [x for x in P.yaml_oku(s).get("kavramlar") or [] if x != o["kavram"]]
            madde.write_text(alan(s, "kavramlar", kalan), encoding="utf-8")
            continue
        if not madde.exists() or k["taniklar"] or r is None:
            p = {"kavram": {"dosya": o["kavram"]}, "kokler": [k]}
            print(f"  {o['kavram']} · {k['kok']}: " + E.kok_yaz({**k, "koken": k.get("koken")}, p, b, kd))
        s = madde.read_text(encoding="utf-8")
        for t in k.get("tanik_sil") or []:
            s = tanik_cikar(s, t["dil"], str(t["bicim"]))
        for a in ("koken", "ana_turkce", "etimoloji"):
            if a in k:
                s = alan(s, a, " ".join(str(k[a]).split()) if k[a] is not None else None)
        m = P.yaml_oku(s)
        if k.get("kaynak"):
            s = alan(s, "kaynak", "; ".join(dict.fromkeys(S.kaynak_listesi(m.get("kaynak")) + S.kaynak_listesi(k["kaynak"]))))
        madde.write_text(s, encoding="utf-8")
        m = P.yaml_oku(s)
        if r is None:
            r = {"kok": k["kok"], "koken": m["koken"], "kaynak": m.get("kaynak", ""),
                 "not": f"Tanıklar sözlük maddesinde (sozluk/kok/{k['kok']}.yaml).", "bicimler": {}}
            v["kokler"].append(r)
        if "kayma" in k:
            r.pop("kayma", None)
            if k["kayma"]:
                r["kayma"] = " ".join(str(k["kayma"]).split())
        for t in k["taniklar"]:
            if t.get("kavram_disi"):
                continue
            if t["dil"] in b.tarihi:
                r.setdefault("tarihi", {}).setdefault(t["dil"], t["bicim"])
            elif t["dil"] not in (r.get("bicimler") or {}):
                ek = {a: t[a] for a in E.YALNIZ_KAVRAM if t.get(a) not in (None, 1, 1.0) or a == "miras" and t.get(a)}
                r["bicimler"] = {**(r.get("bicimler") or {}), t["dil"]: {"bicim": t["bicim"], **ek} if ek else t["bicim"]}
        for a in ("bicimler", "tarihi"):
            for dil, x in (k.get(a) or {}).items():
                r[a] = {**(r.get(a) or {}), dil: x}
                if x is None:
                    r[a].pop(dil)
        if not r.get("tarihi"):
            r.pop("tarihi", None)
        r.setdefault("bicimler", {})
        dolu = set(r["bicimler"])
        v["yok"] = [x for x in v.get("yok") or [] if x not in dolu]
        # kökün kendi bilgisi her kavram dosyasında aynı durur
        for y in [dosya, *(kok / "sozluk/temel" / f"{x}.yaml" for x in m.get("kavramlar") or [] if x != o["kavram"])]:
            if not y.exists():
                continue
            w = v if y == dosya else P.yaml_oku(y.read_text(encoding="utf-8"))
            for x in w["kokler"]:
                if x["kok"] == k["kok"]:
                    yeni = {"kok": x["kok"], "koken": m["koken"]}
                    if m.get("ana_turkce"):
                        yeni["ana_turkce"] = m["ana_turkce"]
                    yeni |= {a: d for a, d in x.items() if a not in ("kok", "koken", "ana_turkce")}
                    yeni["kaynak"] = m.get("kaynak") or x.get("kaynak", "")
                    if yeni != x:
                        x.clear(), x.update(yeni)
                        if y != dosya:
                            y.write_text(E.dok(w), encoding="utf-8")
    dosya.write_text(E.dok(v), encoding="utf-8")


def secimler(kok: Path, kavramlar: list[str]) -> dict[str, str]:
    p = "import sys;sys.path.insert(0,'araclar');import puanla as P\na=P.agac_yukle();t=P.taniklari_yukle(a);h=P.hedefleri_yukle(t,a,P.Ag(a))\n" \
        "for k in P.kavramlari_yukle(sys.argv[1:],a,t): print(k.yol.stem,' / '.join(f'{s.bicim} ({s.kok.kimlik})' for s in P.hedef_secimleri(k,a,h).values()),sep='\\t')"
    c = subprocess.run([sys.executable, "-c", p, *kavramlar], cwd=kok, capture_output=True, text=True, check=True).stdout
    return dict(x.split("\t") for x in c.splitlines())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dosyalar", nargs="+", type=Path)
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dene", action="store_true", help="geçici kopyada dene, depoya dokunma")
    m.add_argument("--yaz", action="store_true", help="sözlüğe yaz")
    a = ap.parse_args()
    islem = [o for y in a.dosyalar for o in oku(y)]
    b, kanit, acilan, hatalar = S.Baglam(), E.Kanit(), set(), []
    for o in islem:
        h, u = sina(o, b, kanit, KOK, acilan)
        hatalar += h
        for x in u:
            print("UYARI", x)
    if hatalar:
        print("\n".join("HATA " + x for x in hatalar))
        sys.exit(f"{len(hatalar)} hata; hiçbir şey yazılmadı.")
    adlar = list(dict.fromkeys(o["kavram"] for o in islem))
    once = secimler(KOK, adlar)
    with tempfile.TemporaryDirectory() as g:
        k = KOK
        if a.dene:
            k = Path(g) / "dil"
            shutil.copytree(KOK, k, ignore=lambda d, l: [x for x in l if x in (".git", "_kaynak", "cikti", "ceviri", "uygulama", "__pycache__")
                                                         or x.endswith(".md") and x != "SIRA.md"])
        for o in islem:
            uygula(o, b, k)
        subprocess.run([sys.executable, "araclar/sozluk.py", "--denetim-doldur"], cwd=k, check=True)
        kod = subprocess.run([sys.executable, "araclar/sozluk.py", "--denetle"], cwd=k).returncode
        sonra = secimler(k, adlar)
    print("\nSeçimler (en çok topluluk / Ana Türkçe / en çok kişi):")
    for x in adlar:
        print(f"  {x}: {once[x]}" + ("  (aynı)" if once[x] == sonra[x] else f"\n  {'→':>{len(x)}}  {sonra[x]}"))
    sys.exit(kod)


if __name__ == "__main__":
    main()
