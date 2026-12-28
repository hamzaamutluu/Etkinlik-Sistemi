# AhmOrganizasyon — Etkinlik, Bütçe ve Dijital Davetiye Yönetim Platformu

**AhmOrganizasyon**, *Tokat Gaziosmanpaşa Üniversitesi — Niksar MYO, Mesleki Çözümleme I* dersinin **14 haftalık müfredatına** ve *Clean Code* (Robert C. Martin) prensiplerine tam uyumlu olarak geliştirilmiş (Python / Flask + SQLite + HTML5 / CSS3 / Vanilla JS) tam yığın web uygulamasıdır.

- **Hazırlayan:** Ali Hamza Mutlu (`254309253`)
- **Ders Sorumlusu:** Öğr. Gör. Muhammet Esat Özdağ

---

## Öne Çıkan Özellikler
1. **9 Uzmanlık Kategorisi & 28 Hazır Konsept Paketi:** Düğün & Nişan, Mezuniyet Kutlamaları, Doğum Günü & Parti, Yemek & Gala, Evlilik Teklifi / Sünnet / Açılış, Kurumsal Etkinlikler, Eğitim & Akademik, Kültür & Sanat, Spor & Dijital Yayın.
2. **Algoritmik Bütçe, Masa & Ekip Hesaplama Motoru (`/planla`):** Kişi sayısı, masa kapasitesi, servis ekibi, `300+` kişide otomatik `%10` ölçek indirimi ve ilk giriş şans çarkı indirimi (`%10 – %50`) hesaplaması.
3. **Kırmızı Kurdeleli & Beyaz Parıltılı Dijital Düğün Davetiyesi (`/davetiye` ve `/?davet=KOD`):** Canlı gelin/damat ismi, tarih, mekan ve söz yazımı; kurdelesi çözülüp beyaz ışık parıltılarıyla zarftan çıkan davetiye animasyonu ve WhatsApp tek link paylaşımı.
4. **Üyelik, Kişisel Sipariş/QR Bilet Yönetimi & Kurucu Yönetici Paneli:**
   - Giriş Yap / Kayıt Ol sistemi (`Werkzeug` şifre özetleme).
   - Yalnızca ilk girişte üst bölgede açılan **Hoş Geldin İndirim Çarkı** (maksimum `%50`, tek seferlik).
   - Üst menüde **Profile** tıklayınca iletişim bilgileri ve alınan tüm hizmetlerin (*Düğün Davetiyesi, Paket Siparişi, QR Bilet, LCV*) **alt alta** listelenmesi.
   - Genel ziyaretçilere gizli, yalnızca **Kurucu & Yönetici** hesabından erişilen tam yetkili CRUD Yönetim Merkezi (`/yonetim`).
5. **Açık Mod & Koyu Mod (Kadife Siyah & Bordo):** Tüm sayfalarda kalıcı tema geçişi.

---

## Çalıştırma

Proje klasöründeki **`baslat.bat`** dosyasına (veya masaüstü kısayoluna) çift tıklamanız yeterlidir; ya da terminalden:

```powershell
cd C:\Users\Hamza\.gemini\antigravity\scratch\ahm-organizasyon
.\.venv\Scripts\python.exe app.py
```
Tarayıcıdan `http://127.0.0.1:5000` adresini açın.

## Otomatik Yazılım Testlerini Çalıştırma (Hafta 11)

```powershell
.\.venv\Scripts\pytest.exe -v
```

## Teknik Dokümantasyon & Sunum Materyalleri (Hafta 1–14)
- **14 Haftalık Teknik Rapor, Algoritma Akış Şeması & ER Diyagramı:** `docs/HAFTALIK_PROJE_RAPORU.md`
- **Baskıya Hazır Proje Afişi (YouTube Tanıtım Videosu QR Kodlu):** `docs/AhmOrganizasyon_Proje_Afisi.pdf` ve `docs/AhmOrganizasyon_Proje_Afisi.png`
- **Tanıtım Videosu:** `static/video/tanitim.mp4` (`https://www.youtube.com/watch?v=rmgFBe1W-D0`)

## İleride Yapılacaklar (Notlar)
- **Ücretsiz Bulut Sunucuya Yayınlama (7/24 Erişim):** İlerleyen aşamada proje Render veya PythonAnywhere gibi ücretsiz bir sunucuya taşınarak bilgisayar kapalıyken de tüm cihazlardan erişilebilir hale getirilecek.

---

## 📅 14 Haftalık Geliştirme Klasörleri (Mesleki Çözümleme I)

Her haftanın kendi klasöründe o haftaya ait **kod modülü**, **karşılaşılan sorunlar & çözümleri raporu** ve **özel diyagram/ekran görüntüsü** yer almaktadır:

| Hafta | Klasör ve Rapor Bağlantısı | İlgili PY | İçerik Özeti |
| :--- | :--- | :--- | :--- |
| **1. Hafta** | [Hafta-01-Proje-Secimi-ve-Gereksinim-Analizi](./Hafta-01-Proje-Secimi-ve-Gereksinim-Analizi) | `PY1, PY5` | Gerçek dünya problemi, kapsam doğrulama kodu ve gereksinim görseli |
| **2. Hafta** | [Hafta-02-Yabanci-Kaynak-Arastirmasi-ve-ISG](./Hafta-02-Yabanci-Kaynak-Arastirmasi-ve-ISG) | `PY2, PY10` | Küresel platform analizi, İSG kapasite denetleyici kodu ve canlı İSG ekranı |
| **3. Hafta** | [Hafta-03-Algoritma-ve-Is-Akis-Tasarimi](./Hafta-03-Algoritma-ve-Is-Akis-Tasarimi) | `PY6, PY11` | Bütçe, `%10` ölçek indirimi ve `%10–%50` şans çarkı algoritması + akış diyagramı |
| **4. Hafta** | [Hafta-04-Veri-Tabani-Tasarimi-ER-Diyagrami](./Hafta-04-Veri-Tabani-Tasarimi-ER-Diyagrami) | `PY7, PY13` | 8 tabloluk ilişkisel DDL SQL şeması ve görsel ER Diyagramı |
| **5. Hafta** | [Hafta-05-Veri-Tabani-Uygulamasi-ve-CRUD](./Hafta-05-Veri-Tabani-Uygulamasi-ve-CRUD) | `PY8, PY13` | `backend/database.py`, 9 kategori & 28 paket tohumlama ve canlı CRUD ekranı |
| **6. Hafta** | [Hafta-06-Arka-Plan-Backend-Gelistirme-I](./Hafta-06-Arka-Plan-Backend-Gelistirme-I) | `PY1, PY11` | `backend/services.py` iş mantığı katmanı ve canlı bütçe hesaplama ekranı |
| **7. Hafta** | [Hafta-07-Arka-Plan-Backend-Gelistirme-II](./Hafta-07-Arka-Plan-Backend-Gelistirme-II) | `PY3, PY9` | `app.py` Flask REST API, şifreleme, RBAC kurucu yetkisi ve QR üretimi |
| **8. Hafta** | [Hafta-08-On-Yuz-Frontend-Tasarimi](./Hafta-08-On-Yuz-Frontend-Tasarimi) | `PY12` | Açık Mod (Kırık Beyaz & Bordo) ve Koyu Mod (Kadife Siyah & Bordo) şablonları |
| **9. Hafta** | [Hafta-09-On-Yuz-ve-Arka-Plan-Entegrasyonu](./Hafta-09-On-Yuz-ve-Arka-Plan-Entegrasyonu) | `PY4, PY12` | `app.js`, kırmızı kurdeleli & beyaz parıltılı davetiye, şans çarkı ve QR biletler |
| **10. Hafta** | [Hafta-10-Surum-Kontrol-Sistemleri-Git](./Hafta-10-Surum-Kontrol-Sistemleri-Git) | `PY3, PY10` | `.gitignore` izolasyonu ve Git depo hijyen denetim kodu |
| **11. Hafta** | [Hafta-11-Yazilim-Test-Surecleri](./Hafta-11-Yazilim-Test-Surecleri) | `PY14` | `tests/test_app.py` — 9 otomatik `pytest` testi (`9/9 PASSED`) ve terminal raporu |
| **12. Hafta** | [Hafta-12-Hata-Ayiklama-ve-Optimizasyon](./Hafta-12-Hata-Ayiklama-ve-Optimizasyon) | `PY6, PY14` | SQL Injection/XSS güvenlik denetimi, şema göçü ve hata ayıklama kayıtları |
| **13. Hafta** | [Hafta-13-Dokumantasyon-ve-Kalite-Kontrol](./Hafta-13-Dokumantasyon-ve-Kalite-Kontrol) | `PY2, PY7` | Robert C. Martin *Clean Code* statik kalite ölçümü ve 14 haftalık teknik rapor |
| **14. Hafta** | [Hafta-14-Proje-Sunumu-ve-Degerlendirme](./Hafta-14-Proje-Sunumu-ve-Degerlendirme) | `PY5, PY8, PY9` | Tek tıkla sunum başlatıcı, tanıtım videosu ve YouTube QR kodlu Proje Afişi |
