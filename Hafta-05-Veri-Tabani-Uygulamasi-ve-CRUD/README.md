# Hafta 5 — Veri Tabanı Uygulaması ve CRUD (`PY8, PY13`)

![Hafta 5 Veri Tabanı ve CRUD Yönetim Ekranı](./hafta05-veritabani-ve-crud.png)

## 1. Veri Tabanı Uygulaması ve Tohumlama (Seeding)
Bu haftada `backend/database.py` katmanı kodlanarak:
- Bağlantı yöneticisi (`get_connection`) ve `sqlite3.Row` sözlük tabanlı satır erişimi kuruldu.
- Veri tabanı ilk çalıştırıldığında 9 uzmanlık kategorisi, **28 detaylı konsept paketi**, örnek organizasyon kayıtları, örnek QR bilet (`BLT-2027`), örnek dijital düğün davetiyesi (`DUGUN-204`) ve Kurucu Yönetici hesabı otomatik olarak oluşturulmaktadır.

## 2. Bu Haftanın Kod Dosyaları
- `backend/database.py` (Ana veri tabanı şema, göç ve başlangıç verisi modülü)
- [`crud_ornek_sorgular.py`](./crud_ornek_sorgular.py): Geçici bellek içi SQLite üzerinde `Create`, `Read`, `Update` ve `Delete` işlemlerini doğrulayan bağımsız gösterim betiği.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Uygulama her yeniden başlatıldığında başlangıç verilerinin (`seed`) mükerrer eklenmesi sorunu. | `SELECT COUNT(*) FROM categories` kontrolüyle tohumlama işleminin yalnızca boş veri tabanında tek sefer çalışması sağlandı (*idempotency*). |
| **S2** | Yeni özellikler (şans çarkı sütunları vb.) eklendiğinde mevcut `.db` dosyasının silinmeden güncellenmesi ihtiyacı. | `PRAGMA table_info` okuyan `_ensure_column` şema göç fonksiyonu yazılarak kullanıcı verisi kaybolmadan canlı sütun ekleme desteği kazandırıldı. |
