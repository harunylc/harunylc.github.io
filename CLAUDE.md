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

**Bu koruma henüz gerçek bir taşmada doğrulanmadı.** Metin 3-4 katına çıkarıldığında
sınır aşılmadı, çünkü uzayan metin sağ kolonda kalıyor ve sol kolon daha kısa.
Bir projeyi kopyalayıp 5-6 projeye çıkararak tetiklendiğini doğrula.

## ⚠️ index.html enjeksiyonu — HİÇ ÇALIŞTIRILMADI

`build.py` şu işaretçileri arar:

```html
<!-- BUILD:projects -->   ... <!-- /BUILD:projects -->
<!-- BUILD:experience --> ... <!-- /BUILD:experience -->
```

İşaretçiler index.html'de **henüz yok**, bu yüzden bu kod yolu hiç çalışmadı.
İşaretçi yoksa build uyarı verip atlar, siteye zarar vermez.

Yerleştirirken: üretilen kart markup'ı `ptag-status` sınıfı kullanıyor,
index.html'in CSS'inde karşılığı yok, eklenmesi gerekiyor.

## Kalan işler

- [ ] `index.html`'e BUILD işaretçilerini yerleştir + `ptag-status` CSS'i ekle
- [ ] `apply-cv.ps1`'deki elle Chrome adımını `python src/build.py` ile değiştir
- [ ] Taşma korumasını gerçek taşmayla test et
- [ ] Oyunlar çıkınca `cv.json` → `status`: `closed_testing` → `released`
- [ ] CrosswordBattle'a Firebase + GameAnalytics; **canlıda çalıştıktan sonra** CV'ye ekle
- [ ] Kelime veritabanının kaynağını/lisansını kontrol et (ticari yayın öncesi)
- [ ] WeasyPrint Windows'ta GTK3 istiyor; zorlanırsan build'i GitHub Actions'a taşı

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
