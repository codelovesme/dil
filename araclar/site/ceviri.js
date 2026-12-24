// Bitig — çeviri sayfası (ceviri.html). Motor: motor.js, veri: varlik/ceviri.json.
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var kaynak = $('cv-kaynak'), hedef = $('cv-hedef'), girdi = $('cv-girdi'), cikti = $('cv-cikti');
  var motor, veri, bekleyen = 0;
  var DURUM = { dogrulandi: 'doğrulandı', kismen: 'kısmen doğrulandı', 'tek-kaynak': 'tek kaynak',
    dogrulanmadi: 'doğrulanmadı', celiski: 'çelişkili', maddesiz: 'maddesi yok' };
  var ORNEK = {
    tur: 'Babam evde su içti. Kızım büyük bir balık gördü.', aze: 'Atam evdə su içdi. Balıq suda yaşayır.',
    kaz: 'Әкем үйде су ішті. Балық суда жүзеді.', kir: 'Атам үйдө суу ичти. Балык сууда жүрөт.',
    tat: 'Әтием өйдә су эчте. Балык суда йөзә.', uzb: 'Otam uyda suv ichdi. Baliq suvda yashaydi.',
    uig: 'دادام ئۆيدە سۇ ئىچتى.'
  };

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
  }
  function sakla(a, d) { try { localStorage.setItem(a, d); } catch (e) {} }
  function oku(a) { try { return localStorage.getItem(a); } catch (e) { return null; } }
  function sayi(x) { return x.toFixed(1).replace('.', ','); }
  function dilAdi(k) { return k === 'ortak' ? 'Ortak dil' : veri.diller[k].ad; }

  function secenekler() {
    var h = Object.keys(veri.diller).sort(function (a, b) { return dilAdi(a).localeCompare(dilAdi(b), 'tr'); })
      .map(function (k) { return '<option value="' + k + '">' + esc(dilAdi(k)) + '</option>'; }).join('');
    kaynak.innerHTML = h;
    hedef.innerHTML = '<option value="ortak">Ortak dil: en çok topluluğun kullandığı (taslak)</option>' + h;
    var k = oku('bitig-cv-kaynak'), d = oku('bitig-cv-hedef');
    kaynak.value = veri.diller[k] ? k : 'tur';
    hedef.value = d === 'ortak' || veri.diller[d] ? d : 'kaz';
  }

  function kalite() {
    var k = kaynak.value, h = hedef.value, s, etiket, uyari = [];
    if (k === h) { etiket = ''; s = 'Kaynak ve hedef dil aynı.'; }
    else if (h === 'ortak') {
      etiket = 'Taslak';
      s = 'Kökler ve ekler "En çok topluluğun kullandığı" hedefinin seçimidir; ses ve yazım kuralları henüz kesinleşmedi.';
    } else {
      var q = veri.kalite[k + '-' + h];
      etiket = q ? 'Deneysel' : 'Ölçülmedi';
      s = q ? 'chrF ' + sayi(q[2]) + ' / 100; hiç çevrilmeden ' + sayi(q[1]) + ' (' + q[0] + ' cümle).'
        : 'Bu yön için ölçüm seti yok, kalitesi bilinmiyor.';
    }
    [k, h].forEach(function (d) {
      if (veri.diller[d] && veri.diller[d].ek_eksik && uyari.indexOf(dilAdi(d)) < 0) uyari.push(dilAdi(d));
    });
    if (uyari.length) s += ' Ekleri veride eksik: ' + uyari.join(', ') + '.';
    $('cv-kalite').innerHTML = (etiket ? '<b>' + etiket + '</b> ' : '') + esc(s);
  }

  function tablo(kelimeler) {
    if (!kelimeler.length) return '';
    var goruldu = {}, h = hedef.value;
    var satir = kelimeler.filter(function (k) {
      if (goruldu['_' + k.kaynak]) return false;
      return (goruldu['_' + k.kaynak] = true);
    }).map(function (k) {
      if (k.durum === 'yok') return '<tr><td>' + esc(k.kaynak) + '</td><td colspan="3" class="cv-soluk">sözlükte yok</td></tr>';
      var kv = veri.kavramlar[k.kavram];
      var cozum = esc(k.taban) + k.ekler.map(function (e) { return ' <small>+ ' + esc(veri.ekler[e].ad) + '</small>'; }).join('');
      var kars = k.karsiliklar.slice(0, 4).map(function (b) {
        return '<li><b>' + esc(b.bicim) + '</b>' + (b.yazi && b.yazi !== b.bicim ? ' <bdi>' + esc(b.yazi) + '</bdi>' : '') +
          (b.soydas ? ' <small class="cv-soydas">aynı kök</small>' : '') +
          (b.durum ? ' <small>' + esc(DURUM[b.durum] || b.durum) + '</small>' : '') + '</li>';
      }).join('');
      return '<tr><td>' + esc(k.kaynak) + '</td><td>' + cozum + '</td><td><a href="sozluk/temel/' +
        encodeURIComponent(k.kavram) + '.html">' + esc(kv.ad) + '</a></td><td>' +
        (kars ? '<ul>' + kars + '</ul>' : '<span class="cv-soluk">' + esc(dilAdi(h)) + ' karşılığı yok</span>') + '</td></tr>';
    }).join('');
    return '<h2>Kelime kelime</h2><div class="tablo"><table><thead><tr><th>Kelime</th><th>Taban ve ekler</th>' +
      '<th>Kavram</th><th>Karşılık</th></tr></thead><tbody>' + satir + '</tbody></table></div>';
  }

  function cevir() {
    kalite();
    var p = motor.metin(kaynak.value, hedef.value, girdi.value);
    var kelimeler = p.filter(function (x) { return x.k; }).map(function (x) { return x.k; });
    cikti.innerHTML = p.map(function (x) {
      if (!x.k || x.k.durum === 'sozluk') return esc(x.metin);
      return '<span class="cv-yok" title="' + (x.k.durum === 'yok' ? 'Sözlükte yok' : 'Hedef dilde karşılığı yok') + '">' +
        esc(x.metin) + '</span>';
    }).join('');
    var bulunan = kelimeler.filter(function (k) { return k.durum === 'sozluk'; }).length;
    $('cv-kapsam').textContent = kelimeler.length ? kelimeler.length + ' kelimeden ' + bulunan + ' tanesi çevrildi' : '';
    $('cv-kopyala').disabled = !kelimeler.length;
    $('cv-kelimeler').innerHTML = tablo(kelimeler);
  }
  function dilDegisti() {
    sakla('bitig-cv-kaynak', kaynak.value); sakla('bitig-cv-hedef', hedef.value);
    $('cv-degis').disabled = hedef.value === 'ortak';
    $('cv-ornek').hidden = !ORNEK[kaynak.value];
    cevir();
  }

  fetch('varlik/ceviri.json').then(function (r) {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).then(function (d) {
    veri = d; motor = new window.BitigMotor(d);
    secenekler();
    girdi.addEventListener('input', function () { clearTimeout(bekleyen); bekleyen = setTimeout(cevir, 120); });
    kaynak.addEventListener('change', dilDegisti);
    hedef.addEventListener('change', dilDegisti);
    $('cv-degis').addEventListener('click', function () {
      var k = kaynak.value, metin = cikti.textContent;
      kaynak.value = hedef.value; hedef.value = k;
      if (metin) girdi.value = metin;
      dilDegisti();
    });
    $('cv-ornek').addEventListener('click', function () { girdi.value = ORNEK[kaynak.value]; cevir(); });
    $('cv-sil').addEventListener('click', function () { girdi.value = ''; cevir(); girdi.focus(); });
    $('cv-kopyala').addEventListener('click', function () {
      var b = this, soyle = function (s) { b.textContent = s; setTimeout(function () { b.textContent = 'Kopyala'; }, 1500); };
      if (!navigator.clipboard) { soyle('Kopyalanamadı'); return; }
      navigator.clipboard.writeText(cikti.textContent)
        .then(function () { soyle('Kopyalandı'); }, function () { soyle('Kopyalanamadı'); });
    });
    $('cv').hidden = false; $('cv-durum').hidden = true;
    dilDegisti();
  }).catch(function () {
    $('cv-durum').textContent = 'Sözlük yüklenemedi. Sayfayı yenileyip yeniden deneyin.';
  });
})();
