#!/usr/bin/env python3
"""Ses kuralları: üç hedefin seçtiği kelimeler kendi içinde tek bir ses düzenine
uysaydı nasıl okunurdu? (ILKELER §9)

Kullanım:
    python3 araclar/ses.py            # SES.md içeriğini ekrana yazar

Seçilen (tanıklı) biçim değişmez; bu araç onun YANINA ikinci bir okunuş yazar.
Her kural iki seçenekli bir sorudur ("u'dan sonra u mu, ı mı?"). Cevabı her hedef
için ayrı, o hedefin kendi seçtiği kelimelerdeki açık çoğunluk verir (EN_AZ, ORAN);
az örnekte ya da kararsız sayıda kural işlemez. Hedefin amacıyla çelişen sorular o
hedefte hiç uygulanmaz (MUAF). Okunuşlar hiçbir zaman tanık olmaz; sözlük
sayfalarında kelimenin yanında ayrı gösterilir.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cevir as C  # noqa: E402
import puanla as P  # noqa: E402

ARKA, ON = "aıouă", "eäiöüĕ"
UNLU = ARKA + ON
YUVARLAK = "ouöü"
ONE = str.maketrans("aıouă", "eiöüĕ")
ARKAYA = str.maketrans("eäiöüĕ", "aaıouă")

# Birleşik kelimeler: içinde ayrı bir kelime yaşar (bu+gün, kara+kuş, kan+ki > hangi), ünlü uyumu bölmez.
BIRLESIK = {"bazi", "bugun", "dun", "hangi", "kartal"}
# Kendinden önceki kelimeye yaslananlar: kelime başı kuralı işlemez.
YASLANAN = {"dahi"}


def ek_mi(kv) -> bool:
    return kv.yol.parent.name == "ek"


def hece(s: str) -> int:
    return sum(c in UNLU for c in s)


def unlu_sirasi(s: str) -> list[int]:
    return [i for i, c in enumerate(s) if c in UNLU]


def eski_g(kv, kok) -> bool:
    """Kökün tarihî bir tanığı ya da kök kimliği çok heceli ve -ğ/-g ile mi bitiyor?"""
    return any(hece(x) > 1 and x[-1] in "ğg" for x in [*map(str, kok.tarihi.values()), kok.kimlik] if x)


class Kural:
    """ad, iki seçeneğin yazısı, sayım (kelime → (birinci, ikinci)) ve uygulama."""
    def __init__(self, ad, a, b, say, uygula):
        self.ad, self.a, self.b, self.say, self.uygula = ad, a, b, say, uygula


def _basta(x: str, y: str, kosul=lambda kv, kok: True) -> Kural:
    return Kural(f"Kelime başında {x}- / {y}-", f"{x}-", f"{y}-",
                 lambda w, kv, kok: (w[0] == x, w[0] == y) if kosul(kv, kok) else (0, 0),
                 lambda w, kv, kok, yon: (x if yon == 0 else y) + w[1:]
                 if kosul(kv, kok) and w[0] in (x, y) else w)


def _harf(ad: str, x: str, y: str) -> Kural:
    return Kural(ad, x, y, lambda w, kv, kok: (w.count(x), w.count(y)),
                 lambda w, kv, kok, yon: w.replace(y, x) if yon == 0 else w.replace(x, y))


def _unlu_yani(w: str, i: int) -> str:
    """i konumundaki ünsüzün hecesindeki ünlü: önce sonraki, yoksa önceki."""
    if i + 1 < len(w) and w[i + 1] in UNLU:
        return w[i + 1]
    return next((c for c in reversed(w[:i]) if c in UNLU), "a")


def _g_say(w, kv, kok):
    n = [0, 0]
    for i, c in enumerate(w):
        if c in "ğg" and i:
            n[(c == "ğ") != (_unlu_yani(w, i) in ARKA)] += 1
    return tuple(n)


def _g_uygula(w, kv, kok, yon):
    if yon:
        return w
    return "".join(("ğ" if _unlu_yani(w, i) in ARKA else "g") if c in "ğg" and i else c for i, c in enumerate(w))


def _uyum_say(w, kv, kok):
    v = [w[i] for i in unlu_sirasi(w)]
    if len(v) < 2 or kv.yol.stem in BIRLESIK:
        return 0, 0
    tek = len({c in ARKA for c in v}) == 1
    return tek, not tek


def _uyum_uygula(w, kv, kok, yon):
    v = unlu_sirasi(w)
    if yon or len(v) < 2 or kv.yol.stem in BIRLESIK:
        return w
    t = ONE if w[v[0]] in ON else ARKAYA
    return w if not _uyum_say(w, kv, kok)[1] else w[:v[0] + 1] + w[v[0] + 1:].translate(t)


def _yuvarlak(sonra_yuvarlak: bool, dudak: bool = False) -> Kural:
    """Yuvarlak (ya da düz) ünlüden sonraki dar ünlü: önceki gibi mi, tersi mi?

    dudak: a ile dar ünlü arasında b, p, m, v var (yağmur, kabuk); bu durum ayrı sorudur."""
    def yerler(w, kv):
        if kv.yol.stem in BIRLESIK:
            return
        v = unlu_sirasi(w)
        for a, b in zip(v, v[1:]):
            dudakli = w[a] == "a" and any(c in "bpmvw" for c in w[a + 1:b])
            if (w[b] in "ıiuü" and b - a > 1 and (w[a] in YUVARLAK) == sonra_yuvarlak
                    and dudakli == dudak):
                yield a, b

    def say(w, kv, kok):
        n = [0, 0]
        for a, b in yerler(w, kv):
            n[(w[b] in YUVARLAK) != sonra_yuvarlak] += 1
        return tuple(n)

    def uygula(w, kv, kok, yon):
        s = list(w)
        if yon:
            if dudak:                                     # u çoğunluktaysa hepsi u
                for _, b in yerler(w, kv):
                    s[b] = "u"
            return "".join(s)
        for a, b in yerler(w, kv):
            if (s[a] in YUVARLAK) == sonra_yuvarlak:
                s[b] = s[b].translate(str.maketrans("ıi", "uü") if sonra_yuvarlak else str.maketrans("uü", "ıi"))
        return "".join(s)
    if dudak:
        return Kural("a'dan sonra, arada b, p, m, v varsa", "ı", "u", say, uygula)
    if sonra_yuvarlak:
        return Kural("o, u, ö, ü'den sonraki dar ünlü", "u/ü", "ı/i", say, uygula)
    return Kural("a, ı, e, i'den sonraki dar ünlü", "ı/i", "u/ü", say, uygula)


def _bitisik_uygula(w, kv, kok, yon):
    if yon:
        return w
    w = re.sub(rf"([{UNLU}])\1", r"\1", w)                 # böörek → börek
    return re.sub(rf"(?<=[{UNLU}])[uü]", "v", w)             # buzau → buzav


def _son_g_say(w, kv, kok):
    if hece(w) < 2 or not eski_g(kv, kok):
        return 0, 0
    return w[-1] in "ğg", w[-1] in UNLU


def _son_g_uygula(w, kv, kok, yon):
    if hece(w) < 2 or not eski_g(kv, kok):
        return w
    if yon == 0 and w[-1] in UNLU:
        return w + ("ğ" if w[-1] in ARKA else "g")
    return w[:-1] if yon == 1 and w[-1] in "ğg" else w


KURALLAR = [
    _harf("Geniş ön ünlü", "e", "ä"),
    _harf("Kısa ĕ (Çuvaşça biçimlerde)", "e", "ĕ"),
    _harf("Kısa ă (Çuvaşça biçimlerde)", "a", "ă"),
    _harf("Hırıltılı x", "k", "x"),
    _harf("Dudak ünsüzü v / w", "v", "w"),
    Kural("Kelime başında k- / h-", "k-", "h-", lambda w, kv, kok: (w[0] == "k", w[0] == "h"),
          lambda w, kv, kok, yon: "k" + w[1:] if yon == 0 and w[0] == "h" else w),
    _basta("t", "d", lambda kv, kok: kv.yol.stem not in YASLANAN),
    _basta("k", "g"),
    _basta("b", "p"),
    _basta("y", "j", lambda kv, kok: kok.kimlik[0] == "y"),
    _basta("ç", "j", lambda kv, kok: kok.kimlik[0] == "ç"),
    Kural("Yan yana iki ünlü", "yok", "var",
          lambda w, kv, kok: (not re.search(rf"[{UNLU}]{{2}}", w), bool(re.search(rf"[{UNLU}]{{2}}", w))), _bitisik_uygula),
    Kural("Kalınlık-incelik uyumu", "uyar", "uymaz", _uyum_say, _uyum_uygula),
    _yuvarlak(True),
    _yuvarlak(False),
    _yuvarlak(False, dudak=True),
    Kural("Çok heceli kelimede eski sondaki -ğ/-g", "korunur", "düşer", _son_g_say, _son_g_uygula),
    Kural("Kalın ünlüyle ğ, ince ünlüyle g", "uyar", "uymaz", _g_say, _g_uygula),
]


# Kural için en az örnek sayısı ve kazananın en az payı
EN_AZ, ORAN = 8, 2 / 3

# Hedef → (kural adlarının başı, neden). Çoğunluk burada yanlış cevap verir.
MUAF = {
    "ana": (("Geniş ön ünlü", "o, u, ö, ü'den", "a, ı, e, i'den", "a'dan sonra"),
            "Bu dil en eski biçimi arar. *Altun, kaşuk, bulıt, kuzı, okı-* Eski Türkçede böyledir; "
            "*altın, kaşık, bulut* sonraki gelişmedir. *ä* ile *e* de eskiden iki ayrı ses olabilir. "
            "Çoğunluğa uydurmak eski sesi siler."),
    "nufus": (("Kelime başında t- / d-", "Kelime başında k- / g-", "Kelime başında k- / h-"),
              "Bu dil en çok kişinin anladığı biçimi arar. *Deniz, düşün-, gece, hangi* kelimelerini t-/k- ile "
              "başlatmak düzeni artırır ama anlayan kişiyi azaltır."),
}


def karar(hedef_kod: str, kural: Kural, a: int, b: int) -> int | None:
    """Kazanan seçenek (0, 1) ya da None: kural işlemez."""
    if any(kural.ad.startswith(x) for x in MUAF.get(hedef_kod, ((), ""))[0]):
        return None
    if a + b < EN_AZ or max(a, b) < ORAN * (a + b):
        return None
    return int(b > a)


class Dil:
    """Bir hedefin seçtiği kelimelerin bütünü ve ondan çıkan kurallar."""
    def __init__(self, hedef, secimler):
        self.hedef = hedef
        self.secimler = list(secimler)            # ekler dahil
        self.kelimeler = [(kv, s) for kv, s in secimler if not ek_mi(kv)]
        self.kararlar = []                       # (kural, sayı1, sayı2, yön ya da None)
        for k in KURALLAR:
            n = [0, 0]
            for kv, s in self.kelimeler:
                x = k.say(s.bicim, kv, s.kok)
                n[0] += x[0]
                n[1] += x[1]
            self.kararlar.append((k, *n, karar(hedef.kod, k, *n)))

    def adimlar(self, kv, secim) -> tuple[str, list[int]]:
        w, iz = secim.bicim, []
        for i, (k, _, _, yon) in enumerate(self.kararlar):
            if yon is None:
                continue
            y = k.uygula(w, kv, secim.kok, yon)
            if y != w:
                iz.append(i)
                w = y
        return w, iz

    def yeni_esler(self) -> list[tuple[str, list[str]]]:
        """Seçilen biçimleri ayrı, okunuşları aynı olan farklı kökler."""
        g: dict[str, list] = {}
        for kv, s in self.kelimeler:
            g.setdefault(self.oku(kv, s), []).append((kv.ad, s))
        return [(w, [ad for ad, _ in l]) for w, l in sorted(g.items())
                if len({s.kok.kimlik for _, s in l}) > 1 and len({s.bicim for _, s in l}) > 1]

    def oku(self, kv, secim) -> str:
        return " / ".join(ek_okunuslari(secim.bicim)) if ek_mi(kv) else self.adimlar(kv, secim)[0]


# Ekler tek başına okunmaz; geldiği kelimeye uyar. Örnek gövdeler: kalın/ince,
# düz/yuvarlak ünlü ve ötümlü/ötümsüz son ses. Uyum çeviri motorunun kurallarıyla kurulur.
GOVDELER = ("kal", "kel", "kol", "köl", "at", "et", "ot", "öt")


def ek_okunuslari(bicim: str) -> list[str]:
    C.DIL.setdefault("_ses", dict(on_a="e", on_i="i", dortlu=True, L="sabit", N="sabit"))
    p = C.desenden_cikar(bicim, "_ses")
    return list(dict.fromkeys(C.ekle("_ses", g, p)[len(g):] for g in GOVDELER))


_onbellek: dict = {}


def diller(kavramlar, agac, hedefler) -> dict[str, Dil]:
    """Hedef kodu → Dil. Kurallar bütün kelimelerden çıkar: `kavramlar` tam liste olmalı."""
    a = id(hedefler)
    if a not in _onbellek:
        s = [(kv, P.hedef_secimleri(kv, agac, hedefler)) for kv in kavramlar]
        _onbellek[a] = {h.kod: Dil(h, [(kv, x[h.kod]) for kv, x in s]) for h in hedefler.values()}
    return _onbellek[a]


def kok_okunuslari(diller: dict[str, Dil]) -> dict[str, list]:
    """Kök → [(kavram, hedef, seçilen biçim, okunuş)]; yalnız üç dilden birinin seçtiği kökler."""
    c: dict[str, list] = {}
    for d in diller.values():
        for kv, s in d.secimler:
            c.setdefault(s.kok.kimlik, []).append((kv, d.hedef, s.bicim, d.oku(kv, s)))
    return c


def ses_md(kavramlar, agac, hedefler) -> str:
    d = list(diller(kavramlar, agac, hedefler).values())
    y = ["# Ses kuralları\n",
         "> Bu dosya `python3 araclar/yayinla.py` ile üretilir; elle düzenlemeyin.\n",
         "Üç hedefin her biri kelimeleri tanıklı biçimiyle seçer; seçim değişmez, okunuş yanına yazılır. Bu sayfa, her dil "
         "**kendi içinde** tek bir ses düzenine uysaydı kelimelerin nasıl okunacağını gösterir. Kural elle "
         "konmaz: her soruda o dilin kendi kelimelerinde açık çoğunlukta olan seçenek kazanır (ILKELER §9). "
         "Okunuşlar tanık değildir. Her kelimenin okunuşu kelimenin yanında yazılıdır: "
         "[Sözlük](sozluk/SOZLUK.md), [Kavramlar](sozluk/KAVRAMLAR.md), [Karşılaştırma](KARSILASTIRMA.md).\n",
         "## Kurallar ve sayımlar\n",
         f"Parantezde o dildeki örnek sayısı var. Kural için en az {EN_AZ} örnek ve üçte iki çoğunluk gerekir; "
         "yoksa seçilen biçim olduğu gibi okunur.\n",
         "| Soru | " + " | ".join(x.hedef.ad for x in d) + " |", "|---|" + "---|" * len(d)]
    for i, k in enumerate(KURALLAR):
        h = []
        for x in d:
            _, a, b, yon = x.kararlar[i]
            h.append(f"kural yok: {k.a} ({a}), {k.b} ({b})" if yon is None else
                     f"**{(k.a, k.b)[yon]}** ({(a, b)[yon]}), {(k.b, k.a)[yon]} ({(b, a)[yon]})")
        y.append(f"| {k.ad} | " + " | ".join(h) + " |")
    y.append("\nBirleşik kelimelerde (bugün, hangi, karakuş…) ünlü uyumu aranmaz. Ekler geldikleri kelimeye uyar; "
             "karşılaştırma tablosunda bütün okunuşları yazılıdır.\n")
    y.append("## Uygulanmayan kurallar\n")
    for x in d:
        if x.hedef.kod in MUAF:
            bas, neden = MUAF[x.hedef.kod]
            adlar = "; ".join(k.ad for k in KURALLAR if any(k.ad.startswith(b) for b in bas))
            y.append(f"- **{x.hedef.ad}:** {adlar}. {neden}")
    y.append("")
    for x in d:
        fark = sum(x.oku(kv, s) != s.bicim for kv, s in x.kelimeler)
        y += [f"## {x.hedef.ad}\n", f"{len(x.kelimeler)} kelimenin {fark} tanesinde okunuş seçilen biçimden farklı; "
              "kalanlarda ikisi aynı. Seçilen biçimler yerinde durur."]
        es = x.yeni_esler()
        if es:
            y.append("\nBu okunuşla yeni eş sesli olanlar: " + "; ".join(
                f"*{w}* ({', '.join(a)})" for w, a in es) + ".")
        y.append("")
    return "\n".join(y)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    agac = P.agac_yukle()
    ag, taniklar = P.Ag(agac), P.taniklari_yukle(agac)
    hedefler = P.hedefleri_yukle(taniklar, agac, ag)
    print(ses_md(P.kavramlari_yukle([], agac, taniklar), agac, hedefler))


if __name__ == "__main__":
    main()
