# Hafta 14 — Proje Sunumu ve Değerlendirme (`PY5, PY8, PY9`)

![AhmOrganizasyon Final Proje Afişi](./AhmOrganizasyon_Proje_Afisi.png)

## 1. Final Sunumu ve Ders Kazanımları Doğrulaması
**Mesleki Çözümleme I** dersinin 5 temel öğrenme kazanımı (`1.1 – 1.5`) eksiksiz karşılanmıştır:
- **1.1 Gereksinim Belirleme:** 9 etkinlik alanı, 28 paket, dijital davetiye ve QR biletleme gereksinimleri modellendi.
- **1.2 Algoritma, İş Akışı ve VT Tasarımı:** Ölçek ve şans çarkı indirimli bütçe algoritması ile 8 tabloluk ilişkisel SQLite şeması kuruldu.
- **1.3 Güncel Dillerle Arka Plan & Ön Yüz Kodlaması:** Python 3 / Flask, SQLite, HTML5, CSS3 (Açık/Koyu Mod) ve Vanilla JS ile kodlandı.
- **1.4 Test ve Hata Ayıklama:** `pytest` ile 9 kapsamlı birim ve entegrasyon testinin tamamı doğrulandı (`9 passed`).
- **1.5 Raporlama ve Sunum:** 14 haftalık teknik dokümantasyon, tek tıkla başlatıcı (`baslat.bat`), YouTube tanıtım videosu (`https://www.youtube.com/watch?v=rmgFBe1W-D0`) ve QR kodlu akademik proje afişi hazırlandı.

## 2. Bu Haftanın Dosyaları
- [`sunum_kontrol_ve_baslat.py`](./sunum_kontrol_ve_baslat.py): Sunum öncesi veri tabanı sağlığını ve testleri kontrol edip sunucuyu başlatmaya hazır hale getiren Python betiği.
- [`AhmOrganizasyon_Proje_Afisi.png`](./AhmOrganizasyon_Proje_Afisi.png) ve [`AhmOrganizasyon_Proje_Afisi.pdf`](./AhmOrganizasyon_Proje_Afisi.pdf)
- Kök dizin: `README.md`, `baslat.bat`, `docs/AhmOrganizasyon_Proje_Afisi.pdf`, `static/video/tanitim.mp4`

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Sunum yapılacak bilgisayarda terminal komutları yazmadan projenin tek tıkla açılması ihtiyacı. | Eski açık süreci temizleyip güncel Flask sunucusunu ve tarayıcıyı otomatik başlatan `baslat.bat` başlatıcısı geliştirildi. |
| **S2** | Afiş üzerindeki QR kodun düşük kontrastta basıldığında telefon kameralarınca okunamaması riski. | `ERROR_CORRECT_H` yüksek hata düzeltme seviyeli beyaz zeminli QR kod üretilerek doğrudan YouTube tanıtım videosuna (`rmgFBe1W-D0`) bağlandı. |
