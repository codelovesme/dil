#!/usr/bin/env python3
"""Bir kavramı ya da biçimi bütün indirilmiş kaynaklarda birden arar (önce kaynak_indir.py).

    # 1. Kavram: hangi dil ne diyor?
    python3 araclar/kelime_ara.py anlam understand --rus понимать --tur anla --kaz түсін --tat аңла
    # 2. Biçim: bu kelime hangi dilin Apertium sözlüğünde var, açıklaması ne? (çalışma yazımıyla)
    python3 araclar/kelime_ara.py bicim uk uğ ukh
    # 3. Tarihî sözlüklerin metni (düzenli ifade; OCR bozuk olabilir, birkaç yazım dene)
    python3 araclar/kelime_ara.py metin 'to understand' --yer clauson dankoff-kelly
    # 4. Wiktionary ham sayfası (Ana Türkçe sayfaları için ad: ana:uk-)
    python3 araclar/kelime_ara.py sayfa ana:uk-
    # 5. StarLing Türkçe etimoloji veritabanı
    python3 araclar/kelime_ara.py starling understand
    # 6. Bizim sözlükte bu kök ya da anlam zaten var mı?
    python3 araclar/kelime_ara.py bizde uk anlamak

Bulunan şey kanıt adayıdır: eş sesli kelimelere dikkat, açıklama aranan anlamı vermiyorsa kullanma.
Ağ istekleri _kaynak/onbellek/ altında saklanır ve sıraya konur (Wikimedia 429 vermesin).
"""
from __future__ import annotations

import argparse
import collections
import csv
import fcntl
import hashlib
import html
import pickle
import re
import subprocess
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kaynak_indir import DEPO, KOK  # noqa: E402
from yazim import calisma  # noqa: E402

ONBELLEK = DEPO / "onbellek"
NEL = {"tur": "tur", "azj": "aze", "uzn": "uzb", "kaz": "kaz", "bak": "bak", "tat": "tat", "sah": "sah", "chv": "chv"}
WK = {"tr": "tur", "az": "aze", "tk": "tuk", "uz": "uzb", "ug": "uig", "ba": "bak", "tt": "tat", "kk": "kaz",
      "ky": "kir", "cv": "chv", "ota": "ota (Osmanlıca)", "ili": "ili (İli)"}
WK.update({k: k for k in "gag slr crh kum krc kdr uum kaa nog alt sah dlg tyv kim kjh cjs clw atv ybe klj qxq "
                         "sty jct chg otk xqa qwm xbo".split()})


# ------------------------------------------------------------------ ağ

def cek(adres: str, gecerli=lambda t: len(t) > 600, deneme: int = 5) -> str:
    """Önbellekli istek. Bütün süreçler aynı kilidi kullanır: aynı siteye aynı anda tek istek."""
    ONBELLEK.mkdir(parents=True, exist_ok=True)
    yol = ONBELLEK / (hashlib.sha1(adres.encode()).hexdigest()[:20] + ".txt")
    if yol.exists():
        return yol.read_text(encoding="utf-8")
    site = urllib.parse.urlsplit(adres).netloc
    for i in range(deneme):
        with open(ONBELLEK / f"{site}.kilit", "w") as k:
            fcntl.flock(k, fcntl.LOCK_EX)
            if yol.exists():
                return yol.read_text(encoding="utf-8")
            r = subprocess.run(["curl", "-sL", "-m", "45", "-A", "dil-arastirma/1.0", "-w", "\n%{http_code}", adres],
                               capture_output=True)
            t, _, kod = r.stdout.decode("utf-8", "replace").rpartition("\n")
            time.sleep(1.0)
            if kod == "404":
                return ""
            if kod == "200" and gecerli(t):
                yol.write_text(t, encoding="utf-8")
                return t
        time.sleep(3 * (i + 1))
    print(f"  (ulaşılamadı: {site}, HTTP {kod}; biraz sonra yeniden dene)")
    return ""


def wk_ham(sayfa: str) -> str:
    if sayfa.startswith("ana:"):
        sayfa = "Reconstruction:Proto-Turkic/" + sayfa[4:]
    t = cek("https://en.wiktionary.org/w/index.php?action=raw&title=" + urllib.parse.quote(sayfa),
            lambda t: bool(t) and "<!DOCTYPE" not in t[:200])
    if m := re.match(r"#REDIRECT \[\[([^\]]+)\]\]", t, re.I):
        return wk_ham(m[1])
    return t


def starling_ham(anlam: str) -> str:
    q = urllib.parse.urlencode({"root": "config", "morpho": 0, "basename": r"\data\alt\turcet", "first": 1,
                                "text_meaning": anlam, "method_meaning": "substring"})
    t = cek("https://starlingdb.org/cgi-bin/response.cgi?" + q)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


# ------------------------------------------------------------- Apertium

def lexc() -> dict[str, dict[str, list[tuple[str, str, str]]]]:
    """dil → çalışma yazımıyla biçim → [(özgün yazı, sınıf, açıklama)]"""
    p = DEPO / "lexc.pkl"
    if p.exists():
        return pickle.loads(p.read_bytes())
    o: dict = {}
    for f in sorted((DEPO / "lexc").glob("*.lexc")):
        d = collections.defaultdict(list)
        for s in open(f, encoding="utf-8", errors="replace"):
            m = re.match(r"^((?:%.|[^\s!:%<>;])+?)(?:%<\w+%>)*(?::((?:%.|[^\s!:%<>;])*)\S*)?\s+([\w-]+)\s*;(.*)$", s)
            if not m:
                continue
            for x in {re.sub(r"%(.)", r"\1", y) for y in (m[1], m[2]) if y}:
                x = re.split(r"[{<>]", x)[0]
                if b := calisma(f.stem, x):
                    d[b].append((x, m[3], m[4].strip(" !")[:70]))
        o[f.stem] = dict(d)
    g = p.with_suffix(".gecici")
    g.write_bytes(pickle.dumps(o))
    g.replace(p)
    return o


def _metin(e) -> str:
    o = e.text or ""
    for c in e:
        if c.tag == "b":
            o += " "
        elif c.tag == "g":
            o += _metin(c)
        if c.tag != "s":
            o += c.tail or ""
    return o.strip()


def dix() -> dict[tuple[str, str], dict[str, list[str]]]:
    """(dil, öbür dil) → kelime → [karşılık/tür]"""
    p = DEPO / "dix.pkl"
    if p.exists():
        return pickle.loads(p.read_bytes())
    o: dict = {}
    for f in sorted((DEPO / "dix").glob("*.dix")):
        a, b = f.stem.split("-")
        ab, ba = collections.defaultdict(set), collections.defaultdict(set)
        for q in ET.parse(f).getroot().iter("p"):
            l, r = q.find("l"), q.find("r")
            if l is None or r is None:
                continue
            s = l.find(".//s")
            tur = "/" + s.get("n") if s is not None else ""
            L, R = _metin(l), _metin(r)
            ab[L.lower()].add(R + tur)
            ba[R.lower()].add(L + tur)
        o[a, b], o[b, a] = ({k: sorted(v) for k, v in x.items()} for x in (ab, ba))
    g = p.with_suffix(".gecici")
    g.write_bytes(pickle.dumps(o))
    g.replace(p)
    return o


# ------------------------------------------------------------- komutlar

def _csv(yol):
    return csv.DictReader(open(DEPO / yol, encoding="utf-8"))


def anlam(a):
    rx = re.compile(r"\b" + re.escape(a.ingilizce.lower()) + r"\b")
    print("## NorthEuraLex (kaynak: northeuralex; atıf: NorthEuraLex <kimlik>)")
    P = {r["ID"]: r for r in _csv("nel/parameters.csv")}
    sec = [k for k, r in P.items() if rx.search(" ".join(map(str, r.values())).lower().replace("_", " "))]
    F = collections.defaultdict(list)
    for r in _csv("nel/forms.csv"):
        if r["Language_ID"] in NEL and r["Parameter_ID"] in sec:
            F[r["Parameter_ID"]].append(f"{NEL[r['Language_ID']]} {r['Value']}")
    for k in sec[:12]:
        print(f"  {k}: " + ", ".join(F[k]))

    print("\n## Savelyev & Robbeets (kaynak: savelyev-turkic; atıf: köşeli ayraçtaki özgün sözlük). Aynı # = aynı kök")
    P = {r["ID"]: r["Name"] for r in _csv("sav/parameters.csv") if rx.search(r["Name"].lower())}
    C = {r["Form_ID"]: r["Cognateset_ID"] for r in _csv("sav/cognates.csv")}
    G = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in _csv("sav/forms.csv"):
        if r["Parameter_ID"] in P:
            G[P[r["Parameter_ID"]]][C.get(r["ID"], "?")].append(f"{r['Language_ID']} {r['Value']} [{r['Source']}]")
    for ad, kume in G.items():
        print(f"  {ad}")
        for c, l in sorted(kume.items(), key=lambda x: -len(x[1])):
            print(f"    #{c}: " + "; ".join(l))

    print(f"\n## Wiktionary çeviri tablosu (kaynak: wiktionary-sozluk; atıf: Wiktionary, '{a.ingilizce}' "
          "maddesinin çeviri tablosu)")
    t = wk_ham(a.ingilizce)
    if "{{see translation subpage" in t:
        t += wk_ham(a.ingilizce + "/translations")
    for b in re.split(r"\{\{trans-top", t)[1:]:
        bas, govde = b.split("\n")[0].strip("|}")[:100], b.split("{{trans-bottom")[0]
        o = [f"{WK[m[1]]}: {m[2]}" for m in re.finditer(r"\{\{tt?\+?\|([^|}]+)\|([^|}]+)[^}]*\}\}", govde) if m[1] in WK]
        if o:
            print(f"  «{bas}» " + ", ".join(o))

    print("\n## Apertium iki dilli sözlükler (kaynak: apertium; atıf: apertium-<çift>: <karşılık>)")
    tohum = {"eng": [a.ingilizce], "rus": a.rus, "tur": a.tur, "kaz": a.kaz, "tat": a.tat}
    for (x, y), d in sorted(dix().items()):
        for w in tohum.get(x, []):
            if w.lower() in d:
                print(f"  {x}→{y}  {w}: " + ", ".join(d[w.lower()][:10]))

    print('\n## Apertium tek dilli sözlük açıklamaları (atıf: apertium-<dil>.<dil>.lexc: anlamı "…")')
    ax = re.compile("|".join([r"\b" + re.escape(a.ingilizce) + r"\b"] + [r"\b" + re.escape(w) + r"\b" for w in a.rus]), re.I)
    for dil, d in lexc().items():
        o = sorted({f"{b} ({y}) “{g[:40]}”" for b, l in d.items() for y, s, g in l if ax.search(g)}, key=len)
        if o:
            print(f"  {dil}: " + "; ".join(o[:12]))


def bicim(a):
    L = lexc()
    for w in a.bicimler:
        print(f"## {w}")
        for dil, d in L.items():
            if w in d:
                print(f"  {dil}: " + "; ".join(dict.fromkeys(f"{y} {s} {g}".strip() for y, s, g in d[w][:5])))


def metin(a):
    rx = re.compile(a.desen, re.I)
    for f in sorted((DEPO / "tarihi").glob("*.txt")):
        if a.yer and f.stem not in a.yer:
            continue
        s = open(f, encoding="utf-8", errors="replace").read().split("\n")
        n, son = 0, -99
        toplam = sum(1 for x in s if rx.search(x))
        print(f"## {f.stem}: {toplam} satır")
        for i, x in enumerate(s):
            if not rx.search(x) or i < son:
                continue
            n += 1
            if n > a.en_cok:
                break
            son = i + a.satir
            print(f"  [{i + 1}] " + re.sub(r"\s+", " ", " ".join(s[max(0, i - a.satir // 2):i + a.satir]))[:a.genislik])


def sayfa(a):
    for ad in a.adlar:
        t = wk_ham(ad)
        print(f"##### {ad}" + ("" if t else ": sayfa yok") + "\n" + t[:a.genislik])


def starling(a):
    parcalar = starling_ham(a.anlam).split("Proto-Turkic: ")[1:]
    print(f"## StarLing turcet, anlam '{a.anlam}': {len(parcalar)} madde (kaynak: starling; atıf: StarLing turcet, *<kök>)")
    for p in parcalar[:a.en_cok]:
        print("* " + p.split(" Turkic etymology")[0][:a.genislik] + "\n")


def bizde(a):
    """Aynı kökü iki kez açmamak için: kök kimliği, Ana Türkçe biçimi, anlamı ya da tanık biçimi."""
    for w in a.sozler:
        print(f"## {w}")
        for f in sorted((KOK / "sozluk" / "kok").glob("*.yaml")):
            s = f.read_text(encoding="utf-8")
            bas = s.split("\ntaniklar:")[0]
            neden = ("kök adı" if f.stem.split("-")[0] == w else
                     "anlam/etimoloji" if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", bas) else
                     "tanık biçimi" if re.search(r"bicim: '?" + re.escape(w) + r"[,'}]", s) else None)
            if neden:
                al = {m[1]: m[2] for m in re.finditer(r"(?m)^(anlam|koken): (.*)$", bas)}
                kav = re.search(r"kavramlar:(.*?)(?=\n\w)", bas, re.S)
                print(f"  {f.stem} [{neden}] {al.get('anlam', '')[:70]} · {al.get('koken', '')} · "
                      f"kavram: {' '.join(kav[1].replace('-', ' ').split()) if kav else ''}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    p = alt.add_parser("anlam")
    p.add_argument("ingilizce")
    for d in ("rus", "tur", "kaz", "tat"):
        p.add_argument(f"--{d}", nargs="*", default=[])
    p = alt.add_parser("bicim")
    p.add_argument("bicimler", nargs="+")
    p = alt.add_parser("metin")
    p.add_argument("desen")
    p.add_argument("--yer", nargs="*")
    p.add_argument("--satir", type=int, default=6)
    p.add_argument("--en-cok", type=int, default=6)
    p.add_argument("--genislik", type=int, default=600)
    p = alt.add_parser("sayfa")
    p.add_argument("adlar", nargs="+")
    p.add_argument("--genislik", type=int, default=5000)
    p = alt.add_parser("starling")
    p.add_argument("anlam")
    p.add_argument("--en-cok", type=int, default=6)
    p.add_argument("--genislik", type=int, default=900)
    p = alt.add_parser("bizde")
    p.add_argument("sozler", nargs="+")
    a = ap.parse_args()
    if not (DEPO / "tarihi" / "clauson.txt").exists() and a.komut != "bizde":
        sys.exit("Kaynaklar yok. Önce: python3 araclar/kaynak_indir.py")
    globals()[a.komut](a)


if __name__ == "__main__":
    main()
