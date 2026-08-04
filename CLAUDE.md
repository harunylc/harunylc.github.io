# harunylc.github.io

GitHub Pages kişisel site + CV.

## Yapı
- `index.html` — sitenin tamamı (tek dosya, inline CSS/JS). Kökte başka HTML olmayacak.
- `cv/cv-en.html`, `cv/cv-tr.html` — CV **kaynak** dosyaları. Metin burada düzenlenir.
- `cv/cv-en.pdf`, `cv/cv-tr.pdf` — HTML'den üretilen çıktılar. Elle düzenlenmez.

## CV güncelleme akışı
1. `cv/cv-XX.html` içindeki metni düzenle. TR ve EN'i senkron tut.
2. Chrome'da aç → Ctrl/Cmd+P → A4, Kenar boşluğu: Yok, Arka plan grafikleri: AÇIK → PDF kaydet.
3. `index.html` içindeki `cv/cv-en.pdf?v=N` ve `cv/cv-tr.pdf?v=N` bağlantılarında N'yi artır (cache bust).

## Kurallar
- Dosya kopyası oluşturma. Aynı içeriğin iki yerde durması geçmişte karışıklık yarattı.
- CV tasarımı iki sütunlu; ATS okuma sırasını bozuyor. Portal başvuruları için ayrı tek sütunlu sürüm tutulur.
