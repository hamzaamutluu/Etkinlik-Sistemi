# Hafta 6 — Arka Plan (Backend) Geliştirme - I (`PY1, PY11`)

![Hafta 6 Backend Servis Katmanı ve Algoritmik Teklif](./hafta06-backend-servis-katmani.png)

## 1. Servis Katmanı ve İş Mantığı Soyutlaması
Robert C. Martin'in *Clean Code* kitabındaki **"Fonksiyonlar tek bir iş yapmalıdır"** ilkesine uygun olarak HTTP isteklerinden tamamen bağımsız `backend/services.py` modülü geliştirilmiştir:
- Kategori ve paket filtreleme servisleri (`list_categories`, `list_packages`)
- Algoritmik bütçe ve ölçek/çark indirimi servisi (`calculate_event_quote`)
- Benzersiz `AHM-XXX` ve `DUGUN-XXX` kod üreteçleri
- Etkinlik, QR bilet (`BLT-XXXX`), LCV ve dijital düğün davetiyesi CRUD servisleri

## 2. Bu Haftanın Kod Dosyaları
- `backend/services.py` (Projenin tüm iş mantığı ve servis katmanı)
- [`servis_katmani_testi.py`](./servis_katmani_testi.py): Servis fonksiyonlarının Flask sunucusu olmadan doğrudan çağrılabilirliğini gösteren modülerlik testi.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Rastgele üretilen `AHM-XXX` etkinlik kodlarının çakışma (`UNIQUE constraint failed`) ihtimali. | `_generate_unique_code` fonksiyonunda kod üretildikten sonra veri tabanında varlık kontrolü yapan döngü ve `4` haneli yedek aralık eklendi. |
| **S2** | Üyenin siparişinde kişi sayısını sonradan güncellediğinde tahmini bütçenin eski değerde kalması. | `update_user_order` servisine kapasite değişimini algılayıp seçili pakete göre bütçeyi otomatik yeniden hesaplayan kural eklendi. |
