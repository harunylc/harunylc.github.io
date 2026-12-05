# harunylc.github.io

GitHub Pages kişisel site + CV.

## Yapı

- `index.html` — sitenin tamamı (tek dosya, inline CSS/JS). Kökte başka HTML olmayacak.
- `src/cv.json` — **TEK GERÇEK KAYNAK.** Tüm CV metni, EN + TR, burada.
- `src/cv-template.html` — CV tasarımı (print CSS + Jinja2). **Tek sütun, ATS uyumlu** (2026-12).
- `src/build.py` — üretici.
- `cv/cv-*.html`, `cv/cv-*.pdf` — **üretilen dosyalar, elle düzenlenmez.**

## CV güncelleme akışı

```bash
pip install jinja2            # (+ pypdf, sayfa sayımı için; yoksa yedek sayım kullanılır)
python src/build.py          # HTML + PDF + site + sürüm
python src/build.py --no-pdf # hızlı önizleme
```

PDF'i **Chrome/Edge headless** (`--print-to-pdf`) üretir; makinede zaten var.
Bulunamazsa `CV_BROWSER=<chrome.exe yolu>` ayarla.

Metin sadece `src/cv.json`'da değişir. Eskiden `cv/cv-en.html` ve `cv/cv-tr.html`
ayrı ayrı elle düzenleniyordu; TR ve EN sürekli birbirinden ayrışıyordu.

`apply-cv.ps1` (veya `apply-cv.bat`) tam yayın sarmalayıcısı: build.py'ı çalıştırır,
sonra commit + push eder. Eski "İndirilenler'den HTML kopyala + Chrome'la elle PDF al"
akışı 2026-08'de kaldırıldı; elle kopyalanan cv/*.html bir sonraki build'de ezilirdi.

Windows notları:
- PATH'teki `python` Windows Store sürümü olabilir; `pip install --user jinja2` yeterli.
- 2026-12'de WeasyPrint + GTK3 bağımlılığı kaldırıldı (kurulumu kırılgandı, yeni makinede
  yoktu). PDF artık Chrome/Edge ile üretiliyor.

## Neden bu yapı (2026-08 kararı)

Eski akışta aynı içerik 4 yerde elle tutuluyordu: EN CV, TR CV, site EN, site TR.
Kayma teorik değildi, ölçüldü:

- HTML'lerde ünvan `Game Developer`, PDF'lerde hâlâ `Game Designer & Developer`
- HTML'lerde 6 etkinlik; EN PDF'de 3, TR PDF'de 4 — PDF'ler hem eski hem birbiriyle tutarsız
- `apply-cv.ps1` PDF adımını insana bırakıyordu (Chrome → Ctrl+P), atlanınca sessizce eskiyordu

Kök sebep: 4 kopya vardı, "doğru" olan yoktu. Artık `cv.json` doğru olan.

## Sayfa sınırı (eski "sessiz kırpılma" sorunu çözüldü)

Eski iki sütunlu tasarımda `.body { overflow: hidden }` vardı; A4'ü aşan içerik
uyarısız siliniyordu. 2026-12 tek sütunlu tasarımda `overflow:hidden` yok: içerik
taşarsa **gerçekten 2. sayfaya geçer**. `build.py` üretilen PDF'in sayfa sayısını
sayar; `cv.json`'daki `max_pages` (şu an 1) aşılırsa uyarır ve exit 1 verir.
Tek sayfaya sığdırmak için önce metni kısalt; 2 sayfa kabul edilecekse `max_pages: 2`.

## ATS kuralları (cv-template.html)

2026-12'de eski iki sütunlu tasarımın PDF metni çıkarılarak kontrol edildi ve bozuk çıktı:
özet isimden önce geliyor, sol/sağ sütunlar karışıyor, `letter-spacing`'li başlıklar
"C O R E S K I L L S" diye harf harf çıkıyordu. Yeni şablonda:
- Tek sütun; float/grid/tablo yok.
- Tarih/durum başlığın İÇİNDE, aynı metin satırında: `Rol | Kurum | Ağu 2026 – Devam`.
  Sağa yaslı ayrı kutu (flex space-between) KULLANMA: 2026-12'de 5 çıkarıcıyla test edildi,
  pypdf/pdfium doğru okurken pdfminer ve pdftotext tarihleri başlıktan koparıp başka
  girdinin altına düşürüyordu ("Google Play · Early Access" yanlış projede görünüyordu).
- Test: pypdf, pypdfium2, pdfminer.six, pdftotext (ham + -layout) — hepsinde başlık+tarih
  aynı satırda olmalı. Tek çıkarıcıyla test yetmez.
- Başlıklarda letter-spacing yok; standart bölüm adları (Summary, Skills, Work Experience…).
- Çip/ikon yok; beceriler "Kategori: a, b, c" düz metin satırları.
- Linkler görünür metin (linkedin.com/in/…, github.com/…), sadece "LinkedIn" etiketi değil.
- `fi`/`fl` ligatürleri kapalı: Calibri'de "Proﬁciency" (U+FB01) çıkıp anahtar kelime
  eşleşmesini bozuyordu.
- Kontrol: `pypdf` ile `extract_text()` alıp okuma sırasına bak.

## index.html enjeksiyonu

`build.py` şu işaretçileri arar ve aralarını cv.json'dan doldurur:

```html
<!-- BUILD:projects -->   ... <!-- /BUILD:projects -->
<!-- BUILD:experience --> ... <!-- /BUILD:experience -->   (experience + leadership)
<!-- BUILD:skills -->     ... <!-- /BUILD:skills -->       (skills + languages, 2026-12)
```

Proje/deneyim açıklamaları `bullets: {en: [...], tr: [...]}` listeleridir; sitede `<ul>`,
CV'de madde işareti olarak çıkar. Linki olmayan proje kartı `<div>` olur (eskiden
`href="#projects" target="_blank"` ile aynı sayfayı yeni sekmede açıyordu).

İşaretçiler 2026-08'de yerleştirildi ve enjeksiyon çalışıyor: projeler
`.projects-list` içinde, deneyim `.exp-list` içinde. Üretilen markup'ın istediği
`ptag-status` ve `exp-row*` / `exp-list` CSS'leri index.html'e eklendi.
Eski elle yazılmış proje kartları ve tekil `exp-card` bloğu üretilen içerikle
değiştirildi (içerikleri cv.json'da yaşıyor). İşaretçi yoksa build uyarı verip
atlar, siteye zarar vermez.

⚠️ **Projeler, Deneyim ve Beceriler otomatik senkronlanır.** Hero, About,
Etkinlikler ve `<meta>`/OG açıklamaları elle yazılmıştır — cv.json'da özet, beceri
veya oyun durumu değişince bu bölümleri elle güncelle. 2026-08'de bu bölümler
cv.json'la hizalandı (mobil odak, kapalı test durumu, UDO stajı); "shipped/3
yayımlanmış oyun" iddiaları kaldırıldı çünkü içerik kuralı gereği kapalı test
"yayınlandı" değildir.

## Kalan işler

- [x] `index.html`'e BUILD işaretçilerini yerleştir + `ptag-status` CSS'i ekle (2026-08)
- [x] `apply-cv.ps1`'deki elle Chrome adımını `python src/build.py` ile değiştir (2026-08)
- [x] Taşma korumasını gerçek taşmayla test et — delik çıktı, düzeltildi (2026-08)
- [x] WeasyPrint GTK3 sorunu — GTK3 runtime kuruldu, lokal build çalışıyor (2026-08)
- [x] Sitenin elle yazılan bölümlerini (hero/about/skills/meta) cv.json'la uyumla (2026-08)
- [x] CrosswordBattle yayınlandı → `released` + Play linki + özet/hero/meta güncellendi (2026-08)
- [x] Carry On Together Steam'de çıktı (27 Kasım 2026, app 4776500, geliştirici Butiq Games,
      yayıncı Red Axe Games) → `steam_released` + store linki + özet/hero/meta (2026-12)
- [x] LazCar GP Google Play'de yayında → `released` (2026-12). Store adı "LazCar GP"
      (com.butiqgames.lazcargp, ButikGames hesabı).
- [x] Blattodea Google Play'de **Erken Erişim** → `early_access` (2026-12). Erken erişim
      "yayında" sayılmaz: özet/site "3 yayında + 1 erken erişim" der.
- [ ] Blattodea tam sürüme geçince → `released` + özet/hero/meta/istatistikte sayıyı 4 yap
- [ ] Blattodea'nın Google Play linkini ekle — erken erişim web aramasında çıkmıyor; telefonda
      Paylaş → Bağlantıyı kopyala ile alınabilir. Şimdilik itch.io linki duruyor
- [ ] CrosswordBattle'a Firebase + GameAnalytics; **canlıda çalıştıktan sonra** CV'ye ekle
- [x] Tek sütunlu ATS sürümü — ayrı kopya yerine ana tasarım ATS uyumlu yapıldı (2026-12)
- [x] UDO: yayımlanmamış mobil oyunun temel mekanikleri + seviye editörü eklendi (2026-12)
- [ ] ⚠️ **ACİL: Kelime veritabanının kaynağını/lisansını kontrol et** — oyun artık
      ticari olarak yayında (2026-08), bu kontrol "yayın öncesi" yapılacaktı

## İçerik kuralları

- Ünvan **Game Developer**; tüm başvurular bu ünvanla (2026-12 kararı). İçerik genel oyun
  geliştirmeye bakar: oynanış programlama + çevrimiçi çok oyunculu + mobil & PC. (Eskiden
  sadece mobil odaklıydı; Carry On Together Steam'e çıkınca genişletildi.)
- Stajlar (UDO, HiFive, Locpick) 1'er aylıktı ve bitti: geçmiş zaman, "Devam" yok.
- **"Shipped/published" sadece gerçekten yayındaysa yazılır.** Kapalı test "yayınlandı"
  değildir; store aşamalarını dürüst yazmak daha güçlü okunuyor.
- SDK'lar CV'ye ancak **canlı bir build'de çalışıyorsa** yazılır. Teorik bilgi yazılmaz —
  mülakatta detay sorulur.
- Tasarım becerileri (Mechanic Design, GDD, Level Design) "Game Design" başlığı altında,
  developer satırlarının altında durur. Amaç tasarımcı görünmek değil, sistemlerin neden
  öyle kurulduğunu açıklayabilmek.
- Proje sırası teknik ağırlığa göre: CrosswordBattle (solo online multiplayer) → Carry On
  Together (fizik + Netcode) → Blattodea (mobil opt.) → LazCar. Zayıf projeler `other_work`
  satırında tek satır.
- Maddeler eylem fiiliyle başlar (Built, Led, Programmed / geliştirdim, kurdum, yönettim),
  mümkünse sayı içerir (10.000+ kelime, 60 FPS, 50+ oyun).
- Beceri adları kısaltılmaz ("Gameplay Prog." değil "Gameplay Programming"): ATS tam
  kelimeyi arar. TR'de terimin İngilizcesi parantezde kalır (ör. "Eşleştirme (Matchmaking)").
- Kulüp başkanlığı "Work Experience"ta değil "Leadership & Activities"te; lise, üniversite
  mezunu olduğu için CV'den çıkarıldı (2026-12).

## Sürüm / cache

`cv.json` içindeki `version`, `index.html`'deki `cv/cv-*.pdf?v=N` bağlantılarına yazılır.
PDF içeriği değiştiğinde artır, yoksa tarayıcı cache'inden eski PDF iner.

## Genel kurallar

- Dosya kopyası oluşturma. Aynı içeriğin iki yerde durması geçmişte karışıklık yarattı.
- CV tasarımı tek sütun ve ATS uyumlu tutulur; iki sütuna geri dönme (bkz. ATS kuralları).
