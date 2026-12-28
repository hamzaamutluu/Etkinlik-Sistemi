# Hafta 8 — Ön Yüz (Frontend) Tasarımı (`PY12`)

![Hafta 8 Açık ve Koyu Mod Ön Yüz Tasarımı](./hafta08-acik-ve-koyu-mod-arayuz.png)

## 1. Tasarım Dili: Kırık Beyaz, Bordo ve Kadife Siyah Koyu Mod
Kullanıcıyı yormayan, ferah ve prestijli bir görsel kimlik için CSS özel değişkenleri (`:root` ve `html[data-theme="dark"]`) kullanılmıştır:
- **Açık Mod:** Kırık Beyaz (`#FAF6F0`), Sıcak Krem (`#F2EAE0`), İmza Bordo (`#7A152B`) ve Şampanya Altın (`#DFC3A0`).
- **Koyu Mod:** Kadife Siyah (`#140D10` – `#23151B`) ve Bordo (`#A82342`) geçişleri; sayfa yenilense bile `localStorage` üzerinden anında yüklenir.
- **Tipografi & Duyarlılık:** *Playfair Display* (serif başlıklar) + *Plus Jakarta Sans* (modern okunabilir metinler) ve mobil/masaüstü uyumlu CSS Grid yapısı.

## 2. Bu Haftanın Kod Dosyaları
- `static/css/style.css`, `static/css/multipage.css`, `static/images/*`
- `templates/base.html`, `templates/home.html`, `templates/categories.html`, `templates/category_detail.html`, `templates/packages.html`, `templates/about.html`, `templates/index.html`
- [`tema_paleti_ozeti.css`](./tema_paleti_ozeti.css): Açık ve Koyu mod renk token'larının referans stil özeti.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Koyu mod seçiliyken sayfalar arası geçişte anlık beyaz ekran parlaması (*FOUC*) yaşanması. | `<head>` içerisine CSS yüklenmeden önce çalışan senkron `localStorage.getItem('ahm_theme')` betiği eklenerek parlama tamamen sıfırlandı. |
| **S2** | 28 paketin aynı ekranda listelenmesinin görsel karmaşa yaratması. | Ana sayfada kategori sekme butonlarıyla yalnızca seçili uzmanlık alanına ait paketleri gösteren sade vitrin yapısı uygulandı. |
