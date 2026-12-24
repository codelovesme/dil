// Bitig — kurallı çeviri motorunun tarayıcı sürümü.
// Başvuru uygulaması Python'dadır: araclar/yazim.py, terim.py, cevir.py. Tablolar
// (yazı, ses kuralları, ek desenleri) oradan varlik/ceviri.json'a yazılır; burada
// yalnız işlemler vardır. İkisinin aynı sonucu verdiğini araclar/site_sinama.py denetler.
(function (kok, fabrika) {
  if (typeof module === 'object' && module.exports) module.exports = fabrika();
  else kok.BitigMotor = fabrika();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function Motor(veri) {
    this.v = veri;
    this.t = veri.tablo;
    this._taban = {};
    this._ek = {};
  }
  var P = Motor.prototype;

  // ---------------------------------------------------------------- yazim.py
  function degistir(s, ciftler) {
    (ciftler || []).forEach(function (c) { s = s.split(c[0]).join(c[1]); });
    return s;
  }
  function harfHarf(s, tablo) {
    return Array.from(s, function (ch) { return ch in tablo ? tablo[ch] : ch; }).join('');
  }
  P.calisma = function (kod, metin) {
    var t = this.t, s = metin.normalize('NFC');
    if (t.noktali_i.indexOf(kod) >= 0) s = s.replace(/I/g, 'ı');
    s = s.toLowerCase().replace(/i̇/g, 'i');
    if (/[؀-ۿ]/.test(s)) {
      if (kod !== 'uig') return s;
      s = harfHarf(s, t.uygur);
    } else if (/[Ѐ-ӿ]/.test(s)) {
      if (kod === 'kum' || kod === 'krc' || kod === 'nog') {   // ünsüzden sonra ё = ö, ю = ü (yazim.py ile aynı)
        s = s.replace(/([бвгджзклмнпрстфхцчшщ])ё/g, '$1ö').replace(/([бвгджзклмнпрстфхцчшщ])ю/g, '$1ü');
      }
      s = degistir(s, t.kiril_ozel[kod]).replace(/(^|[\s\-])е/g, '$1ye');
      s = harfHarf(s, t.kiril);
    } else {
      s = degistir(s, t.latin_ozel[kod]);
    }
    return s.replace(/[’'ʼ]/g, '').replace(/[^\p{L}\p{N}_\s]/gu, ' ').replace(/\s+/g, ' ').trim();
  };
  P.sade = function (bicim) { return this.calisma('', bicim); };

  // ---------------------------------------------------------------- terim.py
  P._ekBicimleri = function (bicim) {
    var t = this.t;
    bicim = bicim.replace(/^-+|-+$/g, '');
    if (!bicim) return [];
    if (bicim.length > 6) return [bicim];
    var sonuc = [''];
    Array.from(bicim).forEach(function (ch, i) {
      var secenek = t.unlu[ch] || (i === 0 && t.bas[ch]) || ch;
      var yeni = [];
      sonuc.forEach(function (o) { Array.from(secenek).forEach(function (c) { yeni.push(o + c); }); });
      sonuc = yeni;
    });
    if (t.tampon.indexOf(bicim[0]) >= 0 && bicim.length > 1)
      sonuc = sonuc.concat(sonuc.map(function (s) { return s.slice(1); }));
    if (!(bicim[0] in t.unlu) && bicim.length <= 3) {
      var ek = [];
      sonuc.forEach(function (s) { Array.from('ıiuü').forEach(function (u) { ek.push(u + s); }); });
      sonuc = sonuc.concat(ek);
    }
    return Array.from(new Set(sonuc));
  };

  function ekleListe(harita, anahtar, deger) {
    var l = harita.get(anahtar);
    if (l) l.push(deger); else harita.set(anahtar, [deger]);
  }
  P._tabanlar = function (dil) {
    if (this._taban[dil]) return this._taban[dil];
    var m = new Map(), self = this, kv = this.v.kavramlar;
    Object.keys(kv).forEach(function (kimlik) {
      kv[kimlik].kokler.forEach(function (k) {
        (k.b[dil] || []).forEach(function (b) {
          var bc = self.sade(b.bicim).replace(/ /g, '');
          if (bc.length >= 2) ekleListe(m, bc, [kimlik, k.kok]);
        });
      });
    });
    return (this._taban[dil] = m);
  };
  P._ekler = function (dil) {
    if (this._ek[dil]) return this._ek[dil];
    var m = new Map(), self = this, ekler = this.v.ekler;
    Object.keys(ekler).forEach(function (kimlik) {
      (ekler[kimlik].b[dil] || []).forEach(function (bicim) {
        self._ekBicimleri(self.sade(bicim).replace(/ /g, '')).forEach(function (e) {
          var l = m.get(e);
          if (!l) m.set(e, [kimlik]); else if (l.indexOf(kimlik) < 0) l.push(kimlik);
        });
      });
    });
    return (this._ek[dil] = m);
  };

  P._ayir = function (dil, kalan, taban, derinlik) {
    if (!kalan) return [];
    if (!derinlik) return null;
    var ekler = this._ekler(dil), tur = this.v.ekler;
    for (var n = Math.min(kalan.length, 7); n > 0; n--) {
      var adaylar = ekler.get(kalan.slice(0, n));
      if (!adaylar) continue;
      var uygun = adaylar.filter(function (e) {
        return taban === null || tur[e].taban === taban || tur[e].taban === 'ikisi';
      });
      if (!uygun.length) continue;
      var r = this._ayir(dil, kalan.slice(n), null, derinlik - 1);
      if (r) return [uygun[0]].concat(r);
    }
    return null;
  };

  // kelime → {taban, eslesmeler: [[kavram, kök]], ekler} ya da null
  P.cozumle = function (dil, kelime) {
    var tab = this._tabanlar(dil), kv = this.v.kavramlar, son = this.t.son, self = this;
    for (var n = kelime.length; n > 1; n--) {
      var bas = kelime.slice(0, n), kalan = kelime.slice(n), adaylar = [bas], sh = bas[n - 1];
      if (kalan && 'aeäıiuüoö'.indexOf(kalan[0]) >= 0 && 'ğgbdc'.indexOf(sh) >= 0)
        son.forEach(function (c) { if (c[1].indexOf(sh) >= 0) adaylar.push(bas.slice(0, -1) + c[0]); });
      for (var i = 0; i < adaylar.length; i++) {
        var hepsi = tab.get(adaylar[i]);
        if (!hepsi) continue;
        var sonuc = [];
        ['isim', 'fiil'].forEach(function (tur) {
          var es = hepsi.filter(function (x) { return kv[x[0]].tur === tur; });
          var ekler = es.length ? self._ayir(dil, kalan, tur, 4) : null;
          if (ekler) sonuc.push([es, ekler]);
        });
        if (!sonuc.length) continue;
        if (sonuc.length === 2 && sonuc[0][1].join() === sonuc[1][1].join())
          return { taban: adaylar[i], eslesmeler: sonuc[0][0].concat(sonuc[1][0]), ekler: sonuc[0][1] };
        var en = sonuc.length === 2 && sonuc[1][1].length <= sonuc[0][1].length ? sonuc[1] : sonuc[0];
        return { taban: adaylar[i], eslesmeler: en[0], ekler: en[1] };
      }
    }
    return null;
  };

  // ---------------------------------------------------------------- cevir.py
  P._sonUnlu = function (s) {
    for (var i = s.length - 1; i >= 0; i--) if (this.t.unluler.indexOf(s[i]) >= 0) return s[i];
    return null;
  };
  P.ekle = function (dil, govde, parcalar) {
    var t = this.t, k = t.kurallar[dil] || t.varsayilan, s = govde, ilk = true;
    function var_(dizi, ch) { return ch !== '' && dizi.indexOf(ch) >= 0; }
    for (var i = 0; i < parcalar.length; i++) {
      var p = parcalar[i], son = s ? s[s.length - 1] : '', unluSonra = var_(t.unluler, son);
      var u = this._sonUnlu(s), on = u !== null && t.on.indexOf(u) >= 0, su = u || 'a';
      var otumsuz = var_(t.otumsuz, son), genizsi = var_(t.genizsi, son);
      if (p === '{A}' || p === '{a}' || p === '{E}') {
        if ((ilk || p === '{a}') && unluSonra) continue;
        s += k.uyumsuz ? 'a' : k.a_yuv && 'oö'.indexOf(su) >= 0 ? su : on ? k.on_a : 'a';
      } else if (p === '{I}' || p === '{i}' || p === '{U}' || p === '{u}') {
        if ((ilk || p === '{i}' || p === '{u}') && unluSonra) continue;
        if (k.uyumsuz || k.i_sabit) s += 'i';
        else if (k.dortlu && 'ouöü'.indexOf(su) >= 0) s += on ? 'ü' : 'u';
        else s += on ? k.on_i : 'ı';
      } else if (p === '{y}' || p === '{s}' || p === '{n}' || p === '{h}') {
        if (unluSonra) s += p[1];
      } else if (p === '{L}') {
        if (k.L === 'kipcak' && otumsuz) s += 't';
        else if (k.L === 'kipcak' && (genizsi || var_('lzj', son))) s += 'd';
        else if (k.L === 'genizsi' && genizsi) s += 'n';
        else s += 'l';
      } else if (p === '{D}') {
        var sonraki = parcalar.slice(i + 1, i + 3);
        if (k.D_n && genizsi && sonraki.length === 2 && sonraki[1] === 'n') s += 'n';
        else s += otumsuz ? 't' : 'd';
      } else if (p === '{N}') {
        // Python'da `'' in "ui"` doğrudur; boş gövde yalnız orada oluşabilir, burada gövde hep dolu
        if (k.N === 'kipcak' && var_('ui', son)) s += 'd';
        else if (unluSonra) s += 'n';
        else if (k.N === 'oguz') { /* düşer */ }
        else if (k.N === 'kipcak') s += otumsuz ? 't' : 'd';
        else s += 'n';
      } else if (p === '{G}' || p === '{K}') {
        s += otumsuz ? 'k' : dil === 'uzb' ? 'g' : on ? 'g' : 'ğ';
      } else if (p === '{M}') {
        if (unluSonra || k.L !== 'kipcak') s += 'm';
        else s += otumsuz ? 'p' : genizsi || son === 'z' ? 'b' : 'm';
      } else if (p[0] === '{') {
        continue;
      } else {
        s += p;
      }
      ilk = false;
    }
    return s;
  };

  // hedef dildeki karşılıklar, tercih sırasıyla: [{bicim, kok, yazi?, durum?}]
  P.karsiliklar = function (kimlik, kok, hedef) {
    var kv = this.v.kavramlar[kimlik];
    if (hedef === 'ortak') return kv.ortak ? [{ bicim: kv.ortak[0], kok: kv.ortak[1], soydas: kv.ortak[1] === kok }] : [];
    var l = [];
    kv.kokler.forEach(function (k) {
      (k.b[hedef] || []).forEach(function (b) {
        l.push({ bicim: b.bicim, yazi: b.yazi, durum: b.durum, tercih: b.tercih === undefined ? 1 : b.tercih,
          kok: k.kok, soydas: k.kok === kok });
      });
    });
    return l.sort(function (a, b) { return b.tercih - a.tercih || b.soydas - a.soydas; });
  };

  // kelime çalışma yazımında olmalı. durum: 'sozluk' | 'hedefsiz' | 'yok'
  P.kelime = function (kaynak, hedef, kelime) {
    var c = this.cozumle(kaynak, kelime), self = this;
    if (!c) return { kaynak: kelime, cikti: kelime, durum: 'yok', ekler: [] };
    var kimlik = c.eslesmeler[0][0], kok = c.eslesmeler[0][1];
    var kars = this.karsiliklar(kimlik, kok, hedef), yeni = kars.length ? this.sade(kars[0].bicim) : '';
    var cikti = yeni || c.taban;
    c.ekler.forEach(function (e) {
      var d = self.v.ekler[e].d, p = d[hedef] || d[kaynak];
      if (p) cikti = self.ekle(hedef, cikti, p);
    });
    return { kaynak: kelime, cikti: cikti, durum: yeni ? 'sozluk' : 'hedefsiz', taban: c.taban, ekler: c.ekler,
      kavram: kimlik, kok: kok, karsiliklar: kars, eslesmeler: c.eslesmeler };
  };

  // cevir.py'nin Motor.cevir'i: bütün cümle küçük harfli ve noktalamasız
  P.cevir = function (kaynak, hedef, cumle) {
    var self = this;
    return this.calisma(kaynak, cumle).split(' ').filter(Boolean)
      .map(function (w) { return self.kelime(kaynak, hedef, w).cikti; }).join(' ');
  };

  // Sayfa için: noktalama, satır sonu ve büyük harf korunur.
  // → [{metin} | {metin, k: kelime sonucu}]
  P.metin = function (kaynak, hedef, metin) {
    var self = this, parcalar = [];
    // Kesme işareti söz içinde kalır (Ankara'da); söz ucunda yalnız Özbekçede harftir (o‘, g‘).
    var uc = kaynak === 'uzb' ? /^[’'ʼ]+/ : /^[‘’'ʻʼ]+|[‘’'ʻʼ]+$/g;
    metin.normalize('NFC').split(/([\p{L}\p{N}‘’'ʻʼ]+)/u).forEach(function (oge, i) {
      if (!oge) return;
      var oz = i % 2 ? oge.replace(uc, '') : '';
      if (!oz) { parcalar.push({ metin: oge }); return; }
      var bas = oge.indexOf(oz), son = oge.slice(bas + oz.length);
      if (bas) parcalar.push({ metin: oge.slice(0, bas) });
      self.calisma(kaynak, oz).split(' ').filter(Boolean).forEach(function (w, j) {
        var k = self.kelime(kaynak, hedef, w), c = k.cikti;
        if (oz.length > 1 && /\p{Lu}/u.test(oz) && !/\p{Ll}/u.test(oz)) c = c.toLocaleUpperCase('tr');
        else if (!j && /^\p{Lu}/u.test(oz)) c = c.charAt(0).toLocaleUpperCase('tr') + c.slice(1);
        if (j) parcalar.push({ metin: ' ' });
        parcalar.push({ metin: c, k: k });
      });
      if (son) parcalar.push({ metin: son });
    });
    return parcalar;
  };

  return Motor;
});
