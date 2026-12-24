#!/usr/bin/env python3
"""Kelime araştırmasında kullanılan kaynakları _kaynak/ altına indirir (git'e girmez).

    python3 araclar/kaynak_indir.py            # eksikleri indir (yaklaşık 1-3 dakika, 200 MB)
    python3 araclar/kaynak_indir.py --liste    # neler var, neler eksik

Düzen: lexc/ dix/ (Apertium), nel/ (NorthEuraLex), sav/ (Savelyev & Robbeets),
tarihi/ (Clauson, Dankoff-Kelly, Wilkens, Grønbech, Tarama, Şeyh Süleyman, Abuşka; düz metin),
onbellek/ (kelime_ara.py'nin çektiği web sayfaları). Kimlikler kaynaklar/kaynaklar.yaml'dadır.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DEPO = KOK / "_kaynak"
HAM = "https://raw.githubusercontent.com"

LEXC = "alt aze bak chv crh gag kaa kaz kir kjh krc kum nog sah tat tuk tur tyv uig uzb".split()
DIX = ("chv-rus chv-tat chv-tur crh-tur eng-kaz kaz-kaa kaz-kir kaz-rus kaz-sah kaz-tat kaz-uig kir-uzb "
       "tat-bak tat-eng tat-rus tur-aze tur-kir tur-tat tur-uzb uig-tur uzb-kaa").split()
# archive.org: tam metin /stream/ yolundan okunur (/download/ izinli olmayan bir adrese yönlendirir)
ARSIV = {
    "clauson": "sir-gerard-clauson-an-etymological-dictionary-of-pre-thirteenth-century-turkish-",
    "dankoff-kelly": "CompendiumOfTheTurkicDialectsPartIII-MahmudAl-Kashghari",
    "gronbech-tr": "k.-gronbech-kuman-lehcesi-sozlugu",
    "gronbech-de": "gronbech-k.-komanisches-worterbuch.-turkischer-wortindex-zu-codex-cumanicus.-kop",
    "tarama": "YeniTaramaSozlugu",
    "seyh-suleyman": "seyh-suleyman-efendi-i-buhari-lugat-i-cagatay-ve-turki-i-osmani-cild-i-evvel-adl",
    "abuska": "AbukaLgatVeyaaataySzl",
}
WILKENS = ("https://univerlag.uni-goettingen.de/bitstream/handle/3/isbn-978-3-86395-481-9/"
           "Wilkens_handwoerterbuch.pdf")


def curl(adres: str, sure: int = 110) -> bytes:
    r = subprocess.run(["curl", "-sfL", "--retry", "3", "--retry-delay", "3", "-A", "dil-arastirma/1.0",
                        "-m", str(sure), adres], capture_output=True)
    return r.stdout if r.returncode == 0 else b""


def _yaz(yol: Path, veri: bytes, en_az: int) -> str:
    if len(veri) < en_az:
        return f"✗ {yol.relative_to(DEPO)} indirilemedi ({len(veri)} bayt)"
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(yol.suffix + ".gecici")
    gecici.write_bytes(veri)
    gecici.replace(yol)
    return f"✓ {yol.relative_to(DEPO)} ({len(veri) // 1024} KB)"


def _apertium(yol: Path, depo: str, dosya: str) -> str:
    v = b""
    for dal in ("master", "main"):
        if v := curl(f"{HAM}/apertium/{depo}/{dal}/{dosya}"):
            break
    return _yaz(yol, v, 5000)


def _arsiv(yol: Path, kimlik: str) -> str:
    try:
        dosyalar = json.loads(curl(f"https://archive.org/metadata/{kimlik}/files", 40))["result"]
        ad = next(f["name"] for f in dosyalar if f["name"].endswith("_djvu.txt"))
    except (ValueError, KeyError, StopIteration):
        return f"✗ {yol.relative_to(DEPO)} archive.org kaydı okunamadı"
    return _yaz(yol, curl(f"https://archive.org/stream/{kimlik}/{urllib.parse.quote(ad)}"), 50_000)


def _wilkens(yol: Path) -> str:
    pdf = yol.with_suffix(".pdf")
    sonuc = _yaz(pdf, curl(WILKENS, 170), 5_000_000)
    if sonuc.startswith("✓"):
        subprocess.run(["pdftotext", "-layout", str(pdf), str(yol)], check=True)
    return sonuc


def isler() -> dict[Path, tuple]:
    o: dict[Path, tuple] = {}
    for d in LEXC:
        o[DEPO / "lexc" / f"{d}.lexc"] = (_apertium, f"apertium-{d}", f"apertium-{d}.{d}.lexc")
    for d in DIX:
        o[DEPO / "dix" / f"{d}.dix"] = (_apertium, f"apertium-{d}", f"apertium-{d}.{d}.dix")
    for ad, depo in (("nel", "northeuralex"), ("sav", "savelyevturkic")):
        for f in ("forms", "languages", "parameters") + (("cognates",) if ad == "sav" else ()):
            adres = f"{HAM}/lexibank/{depo}/master/cldf/{f}.csv"
            o[DEPO / ad / f"{f}.csv"] = (lambda yol, a: _yaz(yol, curl(a), 1000), adres)
    for ad, kimlik in ARSIV.items():
        o[DEPO / "tarihi" / f"{ad}.txt"] = (_arsiv, kimlik)
    o[DEPO / "tarihi" / "wilkens.txt"] = (_wilkens,)
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--liste", action="store_true")
    a = ap.parse_args()
    tum = isler()
    eksik = {y: i for y, i in tum.items() if not y.exists()}
    print(f"{len(tum) - len(eksik)}/{len(tum)} kaynak dosyası hazır ({DEPO})")
    if a.liste:
        for y in eksik:
            print("  eksik:", y.relative_to(DEPO))
        return
    with ThreadPoolExecutor(8) as ex:
        sonuc = list(ex.map(lambda x: x[1][0](x[0], *x[1][1:]), eksik.items()))
    print("\n".join(sonuc))
    raise SystemExit(any(s.startswith("✗") for s in sonuc))


if __name__ == "__main__":
    main()
