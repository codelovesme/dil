#!/usr/bin/env python3
"""Tarayıcı motoru (araclar/site/motor.js) ile Python motorunun aynı sonucu verdiğini denetler.

Kullanım:
    python3 araclar/site_sinama.py      # node gerekir; fark varsa çıkış kodu 1

Tatoeba ölçüm setlerindeki bütün cümleler, her setin iki yönünde ve ortak dile
çevrilir; iki motorun çıktısı satır satır karşılaştırılır. Ayrıca sayfanın kullandığı
metin() yolunun (noktalamayı ve büyük harfi koruyan) aynı kelimeleri verdiği denetlenir;
iki yazının karıştığı cümleler hariç: cevir() yazıyı cümle, metin() kelime başına seçer.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cevir as C  # noqa: E402
import ceviri_olc as O  # noqa: E402
import ceviri_site  # noqa: E402

NODE = r"""
const fs = require('fs'), Motor = require(process.argv[1]);
const g = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), m = new Motor(g.veri);
const s = g.isler.map(([k, h, c]) => {
  const p = m.metin(k, h, c);
  return [m.cevir(k, h, c), p.filter(x => x.k).map(x => x.k.cikti).join(' '), p.map(x => x.metin).join('')];
});
fs.writeFileSync(process.argv[3], JSON.stringify(s));
"""
KARISIK = re.compile("[Ѐ-ӿ].*[a-zA-Z]|[a-zA-Z].*[Ѐ-ӿ]|_", re.S)
# (kaynak, hedef, girdi, beklenen): sayfada noktalama, satır ve büyük harf korunur
METIN = [("tur", "tur", "Su, ev!\n\n(Dağ)", "Su, ev!\n\n(Dağ)"),
         ("tur", "tur", "Isı İç SU 3.", "Isı İç SU 3."),
         ("tur", "tur", "10:30, 3,5; su/ev 'su' <b>", "10:30, 3,5; su/ev 'su' <b>"),
         ("kaz", "tur", "Әкем су ішті.", "Babam su içti."),
         ("tur", "kaz", "", "")]


def main() -> int:
    m = C.Motor()
    isler = []
    for a, b in O.ciftler():
        if "ota" in (a, b):
            continue
        for k, h in ((a, b), (b, a)):
            cumleler = [x[1] for x in O.set_oku(k, h)]
            isler += [(k, h, c) for c in cumleler]
            isler += [(k, C.ORTAK, c) for c in cumleler[:50]]
    beklenen = [m.cevir(*i) for i in isler]
    with tempfile.TemporaryDirectory() as d:
        girdi, cikti = Path(d) / "girdi.json", Path(d) / "cikti.json"
        girdi.write_text(json.dumps({"veri": ceviri_site.veri(m), "isler": isler + [x[:3] for x in METIN]},
                                    ensure_ascii=False), encoding="utf-8")
        js = Path(__file__).resolve().parent / "site" / "motor.js"
        subprocess.run(["node", "-e", NODE, str(js), str(girdi), str(cikti)], check=True)
        sonuc = json.loads(cikti.read_text(encoding="utf-8"))
    hatalar = []
    for i, p, (js_cevir, js_kelimeler, _) in zip(isler, beklenen, sonuc):
        if p != js_cevir:
            hatalar.append(("cevir", *i, p, js_cevir))
        elif p != js_kelimeler and not KARISIK.search(i[2]):
            hatalar.append(("metin", *i, p, js_kelimeler))
    for (k, h, c, b), (_, _, metin) in zip(METIN, sonuc[len(isler):]):
        if metin != b:
            hatalar.append(("biçim", k, h, c, b, metin))
    for t, k, h, c, p, j in hatalar[:15]:
        print(f"{t} {k}→{h}: {c!r}\n  beklenen {p!r}\n  js       {j!r}")
    print(f"{len(isler)} cümle, {len(METIN)} biçim örneği: {len(hatalar)} fark")
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main())
