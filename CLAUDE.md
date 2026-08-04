# harunylc.github.io

GitHub Pages kişisel site + CV.

## Yapı
- `index.html` — sitenin tamamı (tek dosya, inline CSS/JS). Kökte başka HTML olmayacak.
- `cv/cv-en.html`, `cv/cv-tr.html` — CV **kaynak** dosyaları. Metin burada düzenlenir.
- `cv/cv-en.pdf`, `cv/cv-tr.pdf` — HTML'den üretilen çıktılar. Elle düzenlenmez.

## CV güncelleme akışı
CV kaynağı `cv/cv-en.html` ve `cv/cv-tr.html` olarak kalıyor. Dosyaların içinde gömülü bir
düzenleme modu var (üstteki araç çubuğu); yapıştırmalar otomatik düz metne çevrilir.
Aynı editör Claude artifact'i olarak da yayında: https://claude.ai/code/artifact/20f7dc7f-3900-497d-9eca-9684b58ae145

1. `cv/cv-XX.html` dosyasını (veya artifact'i) tarayıcıda aç → "Düzenle" → metinleri sayfada düzenle.
   TR ve EN'i senkron tut. "Kaydet" tam `cv-XX.html` dosyasını İndirilenler'e indirir.
2. Repo kökündeki **`apply-cv.bat`**'a çift tıkla — gerisini o yapar:
   İndirilenler'deki en yeni `cv-XX*.html`'i doğrulayıp `cv/` üzerine kopyalar, PDF dışa aktarımı
   için Chrome'u açar (Ctrl+P → A4, Kenar boşluğu: Yok, Arka plan grafikleri: AÇIK → `cv/cv-XX.pdf`
   üzerine kaydet), `index.html`'deki `?v=N`'yi artırır ve commit + push eder.
   (El ile akış hâlâ mümkün: kopyala → Ctrl+P → `?v=N` artır → commit.)

## Kurallar
- Dosya kopyası oluşturma. Aynı içeriğin iki yerde durması geçmişte karışıklık yarattı.
- CV tasarımı iki sütunlu; ATS okuma sırasını bozuyor. Portal başvuruları için ayrı tek sütunlu sürüm tutulur.
