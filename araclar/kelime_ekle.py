#!/usr/bin/env python3
"""Araştırma paketini (kavram başına tek YAML) sınar ve sözlüğe yazar.

    python3 araclar/kelime_ekle.py --dene paket/ozur.yaml     # depoya dokunmadan: sınama + üç hedefin seçimi
    python3 araclar/kelime_ekle.py --yaz paket/*.yaml         # sözlüğe yaz (yalnız birleştiren kişi)

Paketin biçimi: .claude/skills/kelime-arastir/paket-sablon.yaml.
--yaz şunları yazar: sozluk/kok/<kök>.yaml (yeni ya da var olana ek tanık), sozluk/temel/<kavram>.yaml,
sozluk/SIRA.md, kaynaklar/wiktionary/ ve wiktionary-sayfalari.yaml. Sonra `denetim` alanlarını doldurur.
Çıktıları (sayfalar, tablolar) üretmez: araclar/yayinla.py.

Kaynak iddiaları sınanır: Apertium, NorthEuraLex, Savelyev, Wiktionary ve StarLing gösterilen her
tanığın biçimi gerçekten o kaynakta mı? Değilse HATA. Clauson gibi OCR metinlerinde biçim aranır;
geçmiyorsa UYARI (anlamı ve doğru maddeyi yine insan ya da birleştiren denetler).
"""
from __future__ import annotations

import argparse
import collections
import csv
import functools
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kelime_ara as A  # noqa: E402
import puanla as P  # noqa: E402
import sozluk as S  # noqa: E402
from yazim import calisma  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
BUYUK = "tur aze tuk uzb uig kaz kir tat bak sah chv".split()   # bunlarda boşluk varsa uyar
# Tarihî tanık şablonları: tanıkta `sablon: clauson-otk` yazılır, alanlar buradan dolar
SABLON = {
    "wilkens": dict(dil="otk", yuzyil="9-14", metin="Eski Uygurca metinler", kaynak="wilkens-eski-uygurca"),
    "clauson-otk": dict(dil="otk", yuzyil="8-14", metin="Göktürk ve Eski Uygurca metinler (Clauson'a göre)", kaynak="clauson"),
    "dlt": dict(dil="xqa", yuzyil="11", metin="Dîvânu Lugâti't-Türk", kaydeden="Kâşgarlı Mahmud", kaynak="dankoff-kelly"),
    "kb": dict(dil="xqa", yuzyil="11", metin="Kutadgu Bilig", kaynak="clauson"),
    "codex": dict(dil="qwm", yer="Kırım ve Deşt-i Kıpçak", yuzyil="14", metin="Codex Cumanicus", yabanci=True,
                  kaydeden="İtalyan tüccarlar ve Alman Fransisken misyonerler (Latin harfli)", kaynak="gronbech-kuman"),
    "memluk": dict(dil="qwm", yer="Memlük Mısırı", yuzyil="14", metin="Kitâbu'l-İdrâk", kaydeden="Ebû Hayyân",
                   yabanci=True, kaynak="clauson"),
    "cagatay": dict(dil="chg", yuzyil="15-19", metin="Çağatayca metinler (Clauson'a göre)", kaynak="clauson"),
    "harezm": dict(dil="chg", yer="Harezm ve Altın Orda", yuzyil="14", metin="Harezm Türkçesi metinleri (Clauson'a göre)",
                   kaynak="clauson"),
    "abuska": dict(dil="chg", yuzyil="16", metin="Abuşka", kaynak="abuska-atalay"),
    "seyh-suleyman": dict(dil="chg", yuzyil="19", metin="Lügat-i Çağatay ve Türkî-i Osmânî",
                          kaydeden="Şeyh Süleyman Efendi", kaynak="seyh-suleyman-durgut"),
    "eski-anadolu": dict(dil="eski-anadolu", yuzyil="14-15", metin="Eski Anadolu Türkçesi metinleri", kaynak="clauson"),
    "tarama": dict(dil="eski-anadolu", yuzyil="13-19", metin="Tanıklarıyla Tarama Sözlüğü metinleri",
                   kaynak="yeni-tarama-sozlugu"),
}
YALNIZ_KAVRAM = ("tercih", "odunc", "miras")      # tanıkta değil kavram dosyasında durur
PAKET_ALANLARI = {"kavram", "kokler", "sayfalar", "yok", "tarihi_yok", "belirsizlik"}
KAVRAM_ALANLARI = {"dosya", "ad", "ingilizce", "anlam", "grup"}
KOK_ALANLARI = {"kok", "anlam", "koken", "ana_turkce", "kayma", "etimoloji", "kaynak", "taniklar", "tarihi_yok"}
SAV = dict(Azeri="aze", Baraba="sty-baraba", Bashkir="bak", Chuvash="chv", CodexCumanicus="qwm", CrimeanTatar="crh",
           Dolgan="dlg", Gagauz="gag", KarachayBalkar="krc", Karaim="kdr", KaraKalpak="kaa", Kazakh="kaz",
           Khakas="kjh", Khalaj="klj", Kirghiz="kir", Kumyk="kum", MiddleChulym="clw", Nogai="nog", NorthAltai="atv",
           OldUyghur="otk", Salar="slr", SarygYugur="ybe", Shor="cjs", SouthAltai="alt", Tatar="tat", Tofa="kim",
           Turkish="tur", Turkmen="tuk", Tuvan="tyv", Uighur="uig", Uzbek="uzb", Yakut="sah")
WK_KAYNAK = {"clauson": "clauson", "estja": "estja", "rasanen": "rasanen", "räsänen": "rasanen", "vewt": "rasanen",
             "dlt": "dlt", "nishanyan": "nisanyan", "nişanyan": "nisanyan", "sigtja": "tenishev", "sigtya": "tenishev",
             "tietze": "tietze", "wilkens": "wilkens-eski-uygurca"}


# Tarihî kaynak → biçimin geçmesi beklenen metin (Clauson DLT, Codex ve TTS'yi de aktarır)
TARIHI_METIN = {"clauson": ["clauson"], "dankoff-kelly": ["dankoff-kelly", "clauson"],
                "gronbech-kuman": ["gronbech-de", "gronbech-tr", "clauson"], "yeni-tarama-sozlugu": ["tarama", "clauson"],
                "wilkens-eski-uygurca": ["wilkens"], "seyh-suleyman-durgut": ["seyh-suleyman"], "abuska-atalay": ["abuska"]}
SADE = str.maketrans("ışšçčğγöüäŋqxżw", "issccggouenkhzv")


def sade(s: str) -> str:
    """Çeviri yazı farklarını ve OCR aksanlarını siler: kaba karşılaştırma için."""
    s = unicodedata.normalize("NFD", s.lower().translate(SADE))
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("ḏ", "d")
    return re.sub(r" +", " ", re.sub(r"[^a-z ]", "", re.sub(r"[-\n]", " ", s)))


@functools.lru_cache(None)
def tarihi_metin(ad: str) -> str:
    return sade((A.DEPO / "tarihi" / f"{ad}.txt").read_text(encoding="utf-8", errors="replace"))


class Yazici(yaml.SafeDumper):
    pass


def dok(o) -> str:
    return yaml.dump(o, Dumper=Yazici, allow_unicode=True, sort_keys=False, width=100)


def tanik_satiri(t: dict) -> str:
    t = {k: v for k, v in t.items() if k not in YALNIZ_KAVRAM and v not in (None, "")}
    if str(t.get("yuzyil", "")).isdigit():
        t["yuzyil"] = int(t["yuzyil"])
    return "  - " + yaml.dump(t, Dumper=Yazici, allow_unicode=True, sort_keys=False, width=10 ** 6,
                              default_flow_style=True).strip() + "\n"


def oku(yol: Path) -> dict:
    v = P.yaml_oku(yol.read_text(encoding="utf-8"))
    v["_yol"] = yol
    for k in v.get("kokler") or []:
        k["taniklar"] = [{**SABLON.get(t.get("sablon"), {}), **{a: b for a, b in t.items() if a != "sablon"}}
                         if t.get("sablon") in SABLON or "sablon" not in t else {**t}
                         for t in k.get("taniklar") or []]
    return v


# ============================================================ kaynak sınaması

class Kanit:
    def __init__(self):
        self.lexc, self.dix = A.lexc(), A.dix()
        self.nel = collections.defaultdict(set)
        for r in A._csv("nel/forms.csv"):
            if r["Language_ID"] in A.NEL:
                self.nel[A.NEL[r["Language_ID"]]].add(r["Value"].lower())
        self.sav = collections.defaultdict(set)
        for r in A._csv("sav/forms.csv"):
            self.sav[SAV.get(r["Language_ID"])] |= {x.strip() for x in r["Source"].split(";")}
        self.starling = unicodedata.normalize("NFC", " ".join(re.sub(r"<[^>]+>", " ", f.read_text(encoding="utf-8"))
                                 for f in A.ONBELLEK.glob("*.txt") if "turcet" in f.read_text(encoding="utf-8")[:6000]))

    def sorun(self, t: dict) -> list[str]:
        """Tanığın gösterdiği kaynaklarda bulunamayan iddialar."""
        dil, yazi, bicim, atif = t["dil"], str(t.get("yazi") or t["bicim"]).lower(), str(t["bicim"]), str(t.get("atif") or "")
        kay, o = S.kaynak_listesi(t.get("kaynak")), []
        govdeler = {yazi, *yazi.split("/")}
        cb = {calisma(dil, x) for x in govdeler} | {bicim}
        if "apertium" in kay:
            var, ap = False, re.findall(r"apertium-([a-z]{3})(?:\.\1\.lexc|-([a-z]{3}))?", atif)
            if not ap:
                o.append("apertium atfı yok (apertium-<dil>.<dil>.lexc ya da apertium-<çift>: …)")
            for a, b in ap:
                if not b:
                    var |= a == dil and bool(cb & set(self.lexc.get(a, {})))
                elif dil in (a, b):
                    x = b if dil == a else a
                    d = self.dix.get((dil, x), {})
                    var |= any(g in d for g in govdeler)
                    var |= any(re.split(r"/", w)[0].lower() in govdeler
                               for l in self.dix.get((x, dil), {}).values() for w in l)
            if ap and not var:
                o.append(f"apertium: '{yazi}' gösterilen dosyada bulunamadı")
        if "northeuralex" in kay and not any(re.search(r"(?<!\w)" + re.escape(g), x) for g in govdeler for x in self.nel[dil]):
            o.append(f"northeuralex: {dil} için '{yazi}' yok")
        if "savelyev-turkic" in kay and not (set(re.findall(r"[a-z][a-z-]*\d{4}[a-z]?|noauthor\d+", atif)) & self.sav[dil]):
            o.append(f"savelyev-turkic: atıfta {dil} için geçerli özgün sözlük anahtarı yok")
        if "wiktionary-sozluk" in kay:
            m = re.search(r"Wiktionary, ['\"‘]([^'\"’]+)['\"’]", atif)
            s = A.wk_ham(m[1]) if m else ""
            if m and "translation subpage" in s:
                s += A.wk_ham(m[1] + "/translations")
            if not m:
                o.append("wiktionary-sozluk atfı biçimi: Wiktionary, '<sayfa>' maddesi…")
            elif m[1].lower() not in govdeler and not any(g in s.lower() for g in govdeler):
                o.append(f"wiktionary-sozluk: '{yazi}' '{m[1]}' sayfasında yok")
        if "wiktionary-ana-turkce" in kay:
            m = re.search(r"Reconstruction:Proto-Turkic/([^\s;,)']+)", atif)
            s = A.wk_ham("ana:" + m[1]) if m else ""
            if not s:
                o.append("wiktionary-ana-turkce atfı: Reconstruction:Proto-Turkic/<sayfa> (var olan sayfa) yazılmalı")
            elif not any(g in s.lower() for g in {*govdeler, bicim}):
                o.append(f"wiktionary-ana-turkce: '{yazi}' {m[1]} sayfasında yok")
        if "starling" in kay:
            m = re.search(r"\*[^\s;,]+", atif)
            if not m or unicodedata.normalize("NFC", m[0].rstrip("-")) not in self.starling:
                o.append("starling atfı: StarLing turcet, *<kök> (kelime_ara.py starling ile okunmuş olmalı)")
        return o


# ============================================================ paket sınaması

def sina(p: dict, b: S.Baglam, kanit: Kanit, kendi_kok=lambda k: S.KOK_DIZIN / f"{k}.yaml") -> tuple[list[str], list[str]]:
    hata, uyari = [], []
    ad = p["_yol"].name
    for fazla, yer in ((set(p) - PAKET_ALANLARI - {"_yol"}, "paket"), (set(p.get("kavram") or {}) - KAVRAM_ALANLARI, "kavram")):
        if fazla:
            hata.append(f"{yer}: bilinmeyen alan {sorted(fazla)}")
    kv = p.get("kavram") or {}
    for a in KAVRAM_ALANLARI:
        if not kv.get(a):
            hata.append(f"kavram.{a} eksik")
    if not re.fullmatch(r"[a-z0-9-]+", str(kv.get("dosya", ""))):
        hata.append("kavram.dosya ASCII küçük harf olmalı")
    if any((KOK / "sozluk").glob(f"*/{kv.get('dosya')}.yaml")) and not (KOK / "sozluk/kok" / f"{kv.get('dosya')}.yaml").exists():
        hata.append(f"kavram dosyası zaten var: {kv.get('dosya')}")
    dolu, wik_disi = collections.defaultdict(list), False
    for k in p.get("kokler") or []:
        yer = f"kök {k.get('kok')}"
        var = kendi_kok(k.get("kok")).exists()
        if fazla := set(k) - KOK_ALANLARI:
            hata.append(f"{yer}: bilinmeyen alan {sorted(fazla)}")
        if not var:
            for a in ("anlam", "koken", "etimoloji", "kaynak"):
                if not k.get(a):
                    hata.append(f"{yer}: '{a}' eksik (yeni kök)")
            if not re.fullmatch(r"türkçe|belirsiz|alıntı:(ar|fa|mn|zh|ru|sogd|fr|tunguz|[a-z]{2,8})", str(k.get("koken", ""))):
                hata.append(f"{yer}: koken 'türkçe', 'belirsiz' ya da 'alıntı:<dil>' olmalı")
        if not k["taniklar"]:
            hata.append(f"{yer}: tanık yok")
        for x in S.kaynak_listesi(k.get("kaynak")):
            if x not in b.kaynaklar:
                hata.append(f"{yer}: kaynaklar.yaml'da olmayan kaynak '{x}'")
        for t in k["taniklar"]:
            ty = f"{yer} · {t.get('dil')} {t.get('bicim')}"
            if fazla := set(t) - S.TANIK_ALANLARI - set(YALNIZ_KAVRAM):
                hata.append(f"{ty}: bilinmeyen alan {sorted(fazla)}")
                continue
            if eksik := [a for a in ("dil", "bicim", "kaynak") if not t.get(a)]:
                hata.append(f"{ty}: eksik {eksik}")
                continue
            if not b.gecerli(t["dil"]):
                hata.append(f"{ty}: bilinmeyen dil kodu")
                continue
            kay = S.kaynak_listesi(t["kaynak"])
            for x in kay:
                if x != "bilgi" and x not in b.kaynaklar:
                    hata.append(f"{ty}: kaynaklar.yaml'da olmayan kaynak '{x}'")
            if kay != ["bilgi"]:
                if not t.get("atif"):
                    hata.append(f"{ty}: kaynak var, atıf yok")
                hata += [f"{ty}: {x}" for x in kanit.sorun(t)]
                w = sade(str(t["bicim"]))
                rx = re.compile(r"\b" + re.escape(w) + (r"\b" if len(w) < 4 else ""))
                uyari += [f"{ty}: '{t['bicim']}' {x} metninde (OCR) geçmiyor; atfı gözle denetle"
                          for x in kay if x in TARIHI_METIN and not any(rx.search(tarihi_metin(m)) for m in TARIHI_METIN[x])]
                wik_disi |= any(not x.startswith("wiktionary") for x in kay)
            if not re.fullmatch(r"[a-zçğıöşüäñăĕâîûəxq'\- /]+", str(t["bicim"])):
                hata.append(f"{ty}: biçim çalışma yazımında değil (ILKELER §11)")
            if b.yasayan_mi(t["dil"]):
                if t["bicim"].endswith("-"):
                    hata.append(f"{ty}: fiil kök hâliyle, sonunda '-' olmadan yazılır")
                if t.get("yazi") and re.search("[Ѐ-ӿ؀-ۿ]", str(t["yazi"])) and \
                        P.benzerlik(calisma(t["dil"], str(t["yazi"])), t["bicim"]) < 0.6:
                    uyari.append(f"{ty}: yazı {t['yazi']} ile biçim birbirine benzemiyor")
                if not t.get("kavram_disi"):
                    dolu[t["dil"]].append((k["kok"], t))
            elif not t.get("yuzyil") and not any(b.kaynaklar.get(x, {}).get("yuzyil") for x in kay):
                hata.append(f"{ty}: tarihî tanıkta yüzyıl yok (sablon kullan)")
            if t.get("odunc") and not b.gecerli(str(t["odunc"])):
                hata.append(f"{ty}: odunc yalnız Türk dili kodu olur; başka dilden alıntıysa ayrı kök aç")
            if t["dil"] == "chv" and k.get("koken", "türkçe") == "türkçe" and not (t.get("odunc") or t.get("miras") or t.get("not")):
                uyari.append(f"{ty}: Çuvaşça miras mı ödünç mü? miras: true / odunc: tat / not yaz")
    for dil, l in dolu.items():
        if not any(float(t.get("tercih", 1)) == 1 for _, t in l):
            uyari.append(f"{dil}: asıl kelime (tercih 1) yok, yalnız ikincil biçimler var")
    if eksik := [d for d in BUYUK if d not in dolu and d not in (p.get("yok") or [])]:
        uyari.append("büyük dillerde veri yok: " + " ".join(eksik))
    if not any(k.get("koken", "türkçe") == "türkçe" for k in p.get("kokler") or []):
        hata.append("seçilebilir (koken: türkçe) kök yok; öz Türkçe bir aday araştır")
    if not wik_disi:
        hata.append("Wiktionary dışından hiç kaynak yok (ILKELER §12)")
    return [f"{ad}: {x}" for x in hata], [f"{ad}: {x}" for x in uyari]


# ================================================================== yazma

def yok_listesi(kok: str, p: dict) -> dict[str, str]:
    """Bu kavramda kökü kullanmayan diller → yerine ne kullanıyorlar."""
    ben = {t["dil"] for k in p["kokler"] if k["kok"] == kok for t in k["taniklar"]}
    o: dict[str, tuple[float, str]] = {}
    for k in p["kokler"]:
        for t in k["taniklar"]:
            if k["kok"] == kok or t["dil"] in ben or t.get("kavram_disi") or t["dil"] in o and o[t["dil"]][0] >= float(t.get("tercih", 1)):
                continue
            if not t.get("yuzyil"):
                o[t["dil"]] = (float(t.get("tercih", 1)), f"yerine {t['bicim']} ({k['kok']})")
    return {d: x for d, (_, x) in o.items()}


def kok_yaz(k: dict, p: dict, b: S.Baglam, kok_dizin: Path) -> str:
    kavram, yol = p["kavram"]["dosya"], kok_dizin / f"{k['kok']}.yaml"
    yok = {d: x for d, x in yok_listesi(k["kok"], p).items() if b.yasayan_mi(d)}
    if not yol.exists():
        bas = {a: k[a] for a in ("kok", "anlam", "koken", "ana_turkce") if k.get(a)}
        bas |= {"kavramlar": [kavram], "etimoloji": " ".join(str(k["etimoloji"]).split()), "kaynak": k["kaynak"]}
        yol.write_text("# Sözlük maddesi (Hedef 4) — bkz. ILKELER.md §14\n" + dok(bas) + "\ntaniklar:\n"
                       + "".join(map(tanik_satiri, k["taniklar"])) + "\n"
                       + dok({"yok": yok, "tarihi_yok": k.get("tarihi_yok") or {}}), encoding="utf-8")
        return "yeni"
    s = yol.read_text(encoding="utf-8")
    m = P.yaml_oku(s)
    not_ = f" (DİKKAT: köken farklı: var olan {m['koken']}, paket {k['koken']})" if k.get("koken") and k["koken"] != m["koken"] else ""
    if kavram not in (m.get("kavramlar") or []):
        s, n = re.subn(r"(?m)^kavramlar:.*\n(?:\s*- .*\n)*", dok({"kavramlar": [*(m.get("kavramlar") or []), kavram]}), s, count=1)
        assert n, yol
    kay = S.kaynak_listesi(m.get("kaynak"))
    yeni_kay = list(dict.fromkeys(kay + S.kaynak_listesi(k.get("kaynak"))))
    if yeni_kay != kay:
        s, n = re.subn(r"(?m)^kaynak:.*\n(?:[ \t]+\S.*\n)*", lambda _: dok({"kaynak": "; ".join(yeni_kay)}), s, count=1)
        assert n, yol
    eski = {(t["dil"], S._norm(str(t["bicim"])), str(t.get("yuzyil", ""))) for t in m["taniklar"]
            if not t.get("anlam") and not t.get("kavram_disi")}
    eski |= {(t["dil"], S._norm(str(t["bicim"])), str(t.get("yuzyil", "")), str(t.get("anlam"))) for t in m["taniklar"]}
    ek = []
    for t in k["taniklar"]:
        a = (t["dil"], S._norm(str(t["bicim"])), str(t.get("yuzyil", "")))
        if (*a, str(t.get("anlam"))) not in eski and not (a in eski and not t.get("anlam")):
            ek.append(t)
    for d in {t["dil"] for t in ek}:
        s = re.sub(rf"(?m)^  {re.escape(d)}: .*\n", "", s)      # artık tanığı var: `yok` kaydı düşer
    s = re.sub(r"(?m)^yok:\n(?=\S|\Z)", "yok: {}\n", s)
    s, n = re.subn(r"\n+yok:", lambda _: "\n" + "".join(map(tanik_satiri, ek)) + "\nyok:", s, count=1)
    assert n, yol
    son = P.yaml_oku(s)
    assert len(son["taniklar"]) == len(m["taniklar"]) + len(ek) and kavram in son["kavramlar"], yol
    yol.write_text(s, encoding="utf-8")
    return f"var olan köke {len(ek)} tanık, {len(k['taniklar']) - len(ek)} zaten vardı{not_}"


def kavram_yaz(p: dict, b: S.Baglam, kok_dizin: Path, temel: Path) -> None:
    kv = p["kavram"]
    o = {"kavram": kv["ad"], "ingilizce": kv["ingilizce"], "anlam": " ".join(str(kv["anlam"]).split()),
         "dogrulandi": False, "kokler": []}
    for k in p["kokler"]:
        m = P.yaml_oku((kok_dizin / f"{k['kok']}.yaml").read_text(encoding="utf-8"))
        r = {"kok": k["kok"], "koken": m["koken"]}
        if m.get("ana_turkce"):
            r["ana_turkce"] = m["ana_turkce"]
        if k.get("kayma"):
            r["kayma"] = " ".join(str(k["kayma"]).split())
        r |= {"kaynak": m.get("kaynak") or k.get("kaynak", ""), "not": f"Tanıklar sözlük maddesinde (sozluk/kok/{k['kok']}.yaml)."}
        tarihi, bicimler = {}, {}
        for t in k["taniklar"]:
            if t.get("kavram_disi"):
                continue
            if t["dil"] in b.tarihi:
                tarihi.setdefault(t["dil"], t["bicim"])
            elif b.yasayan_mi(t["dil"]) and t["dil"] not in bicimler:
                ek = {a: t[a] for a in YALNIZ_KAVRAM if t.get(a) not in (None, 1, 1.0) or a == "miras" and t.get(a)}
                bicimler[t["dil"]] = {"bicim": t["bicim"], **ek} if ek else t["bicim"]
        if tarihi:
            r["tarihi"] = tarihi
        r["bicimler"] = bicimler
        o["kokler"].append(r)
    o |= {"yok": p.get("yok") or [], "tarihi_yok": p.get("tarihi_yok") or []}
    (temel / f"{kv['dosya']}.yaml").write_text(dok(o), encoding="utf-8")


def sayfa_yaz(p: dict, kok: Path) -> None:
    dizin = kok / "kaynaklar" / "wiktionary-sayfalari.yaml"
    v = yaml.safe_load(dizin.read_text(encoding="utf-8"))
    for x in p.get("sayfalar") or []:
        ad = x["sayfa"].split("/", 1)[1]
        ham = A.wk_ham("ana:" + ad)
        if not ham or x["kok"] in v["sayfalar"]:
            continue
        (kok / "kaynaklar" / "wiktionary" / f"{ad.replace('/', '_')}.txt").write_text(ham, encoding="utf-8")
        atiflar = sorted(set(re.findall(r"\{\{R:([^|}]+)", ham)))
        v["sayfalar"][x["kok"]] = {
            "ham": atiflar, "kaynaklar": sorted({k for h in atiflar for a, k in WK_KAYNAK.items() if a in h.lower()}),
            "sayfa": x["sayfa"], "sha256": hashlib.sha256(ham.encode()).hexdigest()}
    v["sayfalar"] = dict(sorted(v["sayfalar"].items()))
    dizin.write_text(yaml.safe_dump(v, allow_unicode=True, width=100), encoding="utf-8")


BASLIK = "## 13. Konu konu genişletme"


def sira_yaz(paketler: list[dict], kok: Path) -> None:
    yol = kok / "sozluk" / "SIRA.md"
    s = yol.read_text(encoding="utf-8")
    if BASLIK not in s:
        s = s.replace("\n> Biçimlerin çoğu", f"\n{BASLIK}\n\n\n> Biçimlerin çoğu", 1)
    g = collections.defaultdict(list)
    for p in paketler:
        g[p["kavram"]["grup"]].append(f"[x] [{p['kavram']['ad']}](temel/{p['kavram']['dosya']}.yaml)")
    bas, son = s.split("\n> Biçimlerin çoğu", 1)
    for grup, l in g.items():
        satir = f"- **{grup}:** "
        if satir in bas:
            bas = re.sub(rf"(?m)^{re.escape(satir)}.*$", lambda m: m[0] + " · " + " · ".join(l), bas, count=1)
        else:
            bas = bas.rstrip("\n") + ("\n\n" if bas.rstrip("\n").endswith(BASLIK) else "\n") + satir + " · ".join(l) + "\n"
    yol.write_text(bas + "\n> Biçimlerin çoğu" + son, encoding="utf-8")


def yaz(paketler: list[dict], kok: Path) -> None:
    b = S.Baglam()
    for p in paketler:
        for k in p["kokler"]:
            print(f"  {p['kavram']['dosya']} · {k['kok']}: " + kok_yaz(k, p, b, kok / "sozluk/kok"))
        kavram_yaz(p, b, kok / "sozluk/kok", kok / "sozluk/temel")
        sayfa_yaz(p, kok)
    sira_yaz(paketler, kok)
    subprocess.run([sys.executable, str(kok / "araclar/sozluk.py"), "--denetim-doldur"], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paketler", nargs="+", type=Path)
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dene", action="store_true", help="geçici kopyada dene, depoya dokunma")
    m.add_argument("--yaz", action="store_true", help="sözlüğe yaz")
    a = ap.parse_args()
    paketler = [oku(y) for y in a.paketler]
    b, kanit = S.Baglam(), Kanit()
    hatalar, uyarilar = [], []
    for p in paketler:
        h, u = sina(p, b, kanit)
        hatalar += h
        uyarilar += u
    adlar = [p["kavram"].get("dosya") for p in paketler]
    hatalar += [f"iki pakette aynı kavram: {x}" for x, n in collections.Counter(adlar).items() if n > 1]
    for x in uyarilar:
        print("UYARI", x)
    if hatalar:
        print("\n".join("HATA " + x for x in hatalar))
        sys.exit(f"{len(hatalar)} hata; hiçbir şey yazılmadı.")
    if a.yaz:
        yaz(paketler, KOK)
        sys.exit(subprocess.run([sys.executable, str(KOK / "araclar/sozluk.py"), "--denetle"]).returncode)
    with tempfile.TemporaryDirectory() as g:
        k = Path(g) / "dil"
        shutil.copytree(KOK, k, ignore=lambda d, l: [x for x in l if x in (".git", "_kaynak", "cikti", "ceviri", "uygulama", "__pycache__")
                                                     or x.endswith(".md") and x != "SIRA.md"])
        yaz(paketler, k)
        subprocess.run([sys.executable, "araclar/sozluk.py", "--denetle"], cwd=k)
        for x in adlar:
            subprocess.run([sys.executable, "araclar/puanla.py", x, "--derinlik", "1"], cwd=k)


if __name__ == "__main__":
    main()
