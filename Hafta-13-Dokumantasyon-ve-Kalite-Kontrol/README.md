# Hafta 13 — Dokümantasyon ve Kalite Kontrol (`PY2, PY7`)

![Hafta 13 Clean Code ve Kalite Kontrol Matrisi](./hafta13-clean-code-kalite-denetimi.png)

## 1. Clean Code (Robert C. Martin) Kalite Kontrol Denetimi (Kazanım 1.5)
Dersin temel kaynak kitabı olan *Clean Code: A Handbook of Agile Software Craftsmanship* ilkelerine göre kod tabanı denetlenmiştir:
- **Anlamlı İsimlendirme (Meaningful Names):** `calculate_event_quote`, `spin_first_login_wheel`, `get_wedding_invitation_by_code` gibi amacı doğrudan anlatan fonksiyon ve değişken adları.
- **Küçük ve Tek Sorumluluklu Fonksiyonlar (SRP):** Veri tabanı şeması (`database.py`), iş kuralları (`services.py`) ve HTTP denetleyicisi (`app.py`) kesin sınırlarla ayrılmıştır.
- **Tip İpuçları (Type Hints):** Tüm servis ve veri tabanı fonksiyonlarında `Optional`, `Dict`, `List`, `Path` tip bildirimleri kullanılmıştır.

## 2. Bu Haftanın Kod ve Doküman Dosyaları
- `docs/HAFTALIK_PROJE_RAPORU.md` (14 haftalık birleştirilmiş teknik dokümantasyon)
- [`clean_code_kalite_analizi.py`](./clean_code_kalite_analizi.py): Projedeki Python dosyalarının fonksiyon sayısını, satır ortalamasını ve tip bildirimi kullanımını ölçen kalite kontrol betiği.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Projeye üyelik, QR bilet ve şans çarkı eklendikten sonra ilk haftalardaki ER diyagramı ve API tablosunun eski kalması. | Dokümantasyon ve kod tabanı senkronize edilerek 8 tabloluk yeni ER diyagramı ve güncel API uç noktaları teknik rapora işlendi. |
