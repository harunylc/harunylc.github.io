# harunylc.github.io

GitHub Pages kişisel site + CV.

## Yapı
- `index.html` — sitenin tamamı (tek dosya, inline CSS/JS). Kökte başka HTML olmayacak.
- `cv/cv-en.html`, `cv/cv-tr.html` — CV **kaynak** dosyaları. Metin burada düzenlenir.
- `cv/cv-en.pdf`, `cv/cv-tr.pdf` — HTML'den üretilen çıktılar. Elle düzenlenmez.

## CV güncelleme akışı
CV kaynağı `cv/cv-en.html` ve `cv/cv-tr.html` olarak kalıyor. Dosyaların içinde gömülü bir
düzenleme modu var (üstteki araç çubuğu); yapıştırmalar otomatik düz metne çevrilir.

1. `cv/cv-XX.html` dosyasını tarayıcıda aç → "Düzenle"yi aç → metinleri doğrudan sayfada düzenle.
   TR ve EN'i senkron tut.
2. "Kaydet" → indirilen `cv-XX.html` dosyasını `cv/` içindeki aynı adlı dosyanın üzerine yaz.
3. Ctrl/Cmd+P → A4, Kenar boşluğu: Yok, Arka plan grafikleri: AÇIK → PDF olarak `cv/` içine kaydet.
   (Araç çubuğu ve düzenleme öğeleri print'te otomatik gizlenir; çıktı tasarımla birebir aynıdır.)
4. `index.html` içindeki `cv/cv-en.pdf?v=N` ve `cv/cv-tr.pdf?v=N` bağlantılarında N'yi artır (cache bust).

## Kurallar
- Dosya kopyası oluşturma. Aynı içeriğin iki yerde durması geçmişte karışıklık yarattı.
- CV tasarımı iki sütunlu; ATS okuma sırasını bozuyor. Portal başvuruları için ayrı tek sütunlu sürüm tutulur.
