# harunylc.github.io

GitHub Pages kişisel site + CV.

## Yapı

- `index.html` — sitenin tamamı (tek dosya, inline CSS/JS). Kökte başka HTML olmayacak.
- `src/cv.json` — **TEK GERÇEK KAYNAK.** Tüm CV metni, EN + TR, burada.
- `src/cv-template.html` — CV tasarımı (print CSS + Jinja2).
- `src/build.py` — üretici.
- `cv/cv-*.html`, `cv/cv-*.pdf` — **üretilen dosyalar, elle düzenlenmez.**

## CV güncelleme akışı

```bash
pip install jinja2 weasyprint
python src/build.py          # HTML + PDF + site + sürüm
python src/build.py --no-pdf # hızlı önizleme
```

Metin sadece `src/cv.json`'da değişir. Eskiden `cv/cv-en.html` ve `cv/cv-tr.html`
ayrı ayrı elle düzenleniyordu; TR ve EN sürekli birbirinden ayrışıyordu.

`apply-cv.ps1` (veya `apply-cv.bat`) tam yayın sarmalayıcısı: build.py'ı çalıştırır,
sonra commit + push eder. Eski "İndirilenler'den HTML kopyala + Chrome'la elle PDF al"
akışı 2026-08'de kaldırıldı; elle kopyalanan cv/*.html bir sonraki build'de ezilirdi.

Windows notları (2026-08 kurulumu):
- `python` PATH'te değil; gerçek kurulum `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`
  (PATH'teki `python` Windows Store stub'ı, "Python bulunamadı" der).
- WeasyPrint GTK3 ister: `tschoonj.GTKForWindows` (winget) kuruldu ve kullanıcı düzeyinde
  `WEASYPRINT_DLL_DIRECTORIES=C:\Program Files\GTK3-Runtime Win64\bin` ayarlandı.
  apply-cv.ps1 bu değişken yoksa kendisi ayarlar. GtkD.GtkPlusRuntime KULLANMA —
  Pango'su eski, `pango_context_set_round_glyph_positions` sembolü yok.

## Neden bu yapı (2026-08 kararı)

Eski akışta aynı içerik 4 yerde elle tutuluyordu: EN CV, TR CV, site EN, site TR.
Kayma teorik değildi, ölçüldü:

- HTML'lerde ünvan `Game Developer`, PDF'lerde hâlâ `Game Designer & Developer`
- HTML'lerde 6 etkinlik; EN PDF'de 3, TR PDF'de 4 — PDF'ler hem eski hem birbiriyle tutarsız
- `apply-cv.ps1` PDF adımını insana bırakıyordu (Chrome → Ctrl+P), atlanınca sessizce eskiyordu

Kök sebep: 4 kopya vardı, "doğru" olan yoktu. Artık `cv.json` doğru olan.

## ⚠️ Sessiz kırpılma tuzağı

CV tasarımında `.body { overflow: hidden }` var. İçerik A4'ü aşarsa ikinci sayfaya
**geçmez, uyarısız silinir.** PDF yine "1 sayfa" görünür, fark etmek imkânsızdır.
Kurulum sırasında Etkinlikler bölümü ve Other Work satırı bu şekilde kayboldu.

`build.py` her çalıştığında en alttaki metnin konumunu ölçer:

```
(265mm / 292mm, 27mm bos)
```

Sınır aşılırsa uyarır ve exit 1 verir.

Korumanın ilk sürümü A4 sayfada ölçüm yapıyordu ve **delikti**: kırpılma layout
aşamasında olduğu için taşan metin kutuları hiç üretilmiyor, en derin metin 12 projede
bile 283mm'de doyuyordu — uyarı asla tetiklenmiyordu. 2026-08'de düzeltildi: ölçüm artık
ayrı bir geçişte, 1000mm'lik sayfa + `overflow:visible` ile yapılıyor (üretilen PDF'e bu
stiller yazılmaz). Gerçek taşmayla doğrulandı: ilk proje kopyalanıp 5 projeye çıkınca
296mm ölçülüp uyarı veriyor; mevcut içerik 265mm (EN) / 269mm (TR) ile geçiyor.

## index.html enjeksiyonu

`build.py` şu işaretçileri arar ve aralarını cv.json'dan doldurur:

```html
<!-- BUILD:projects -->   ... <!-- /BUILD:projects -->
<!-- BUILD:experience --> ... <!-- /BUILD:experience -->
```

İşaretçiler 2026-08'de yerleştirildi ve enjeksiyon çalışıyor: projeler
`.projects-list` içinde, deneyim `.exp-list` içinde. Üretilen markup'ın istediği
`ptag-status` ve `exp-row*` / `exp-list` CSS'leri index.html'e eklendi.
Eski elle yazılmış proje kartları ve tekil `exp-card` bloğu üretilen içerikle
değiştirildi (içerikleri cv.json'da yaşıyor). İşaretçi yoksa build uyarı verip
atlar, siteye zarar vermez.

⚠️ **Sadece Projeler ve Deneyim otomatik senkronlanır.** Hero, About, Skills,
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
- [ ] Blattodea ve LazCar çıkınca `cv.json` → `status`: `closed_testing` → `released`,
      Carry On Together Steam'e çıkınca `steam_ready` → store linkli yayın durumu **+ sitenin
      elle yazılan bölümlerindeki "kapalı test / yayına hazır" ifadelerini de güncelle**
- [ ] CrosswordBattle'a Firebase + GameAnalytics; **canlıda çalıştıktan sonra** CV'ye ekle
- [ ] ⚠️ **ACİL: Kelime veritabanının kaynağını/lisansını kontrol et** — oyun artık
      ticari olarak yayında (2026-08), bu kontrol "yayın öncesi" yapılacaktı

## İçerik kuralları

- Ünvan **Game Developer**, ama tüm içerik mobile bakar (özet, proje sırası, beceri sırası).
  Hedef rol: Unity Mobile Game Developer.
- **"Shipped/published" sadece gerçekten yayındaysa yazılır.** Kapalı test "yayınlandı"
  değildir; store aşamalarını dürüst yazmak daha güçlü okunuyor.
- SDK'lar CV'ye ancak **canlı bir build'de çalışıyorsa** yazılır. Teorik bilgi yazılmaz —
  mülakatta detay sorulur.
- Tasarım becerileri (Mechanic Design, GDD, Level Design) "Design Thinking" başlığı altında,
  developer bantlarının altında durur. Amaç tasarımcı görünmek değil, sistemlerin neden
  öyle kurulduğunu açıklayabilmek.
- Proje sırası teknik ağırlığa göre: CrosswordBattle (solo online multiplayer) → Carry On
  Together (fizik + Netcode) → Blattodea (mobil opt.) → LazCar. Zayıf projeler `other_work`
  satırında tek satır.
- Sığdırma için sol kolon çip etiketleri kısa tutulur; uzun etiketler dar kolonda satır
  başına tek düşüp ~45mm boşa yer harcıyor.

## Sürüm / cache

`cv.json` içindeki `version`, `index.html`'deki `cv/cv-*.pdf?v=N` bağlantılarına yazılır.
PDF içeriği değiştiğinde artır, yoksa tarayıcı cache'inden eski PDF iner.

## Genel kurallar

- Dosya kopyası oluşturma. Aynı içeriğin iki yerde durması geçmişte karışıklık yarattı.
- CV tasarımı iki sütunlu; ATS okuma sırasını bozabiliyor. Portal başvuruları için
  aynı `cv.json`'dan tek sütunlu bir ATS sürümü üretilebilir (henüz yapılmadı).
