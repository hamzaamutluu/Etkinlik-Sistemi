# Hafta 11 — Yazılım Test Süreçleri (`PY14`)

![Hafta 11 Pytest Otomatik Test Sonuçları](./hafta11-pytest-test-raporu.png)

## 1. Birim ve Entegrasyon Test Stratejisi (Kazanım 1.4)
Canlı veri tabanını etkilemeden her test için `tmp_path` üzerinde sıfırdan geçici SQLite veri tabanı kuran `client` test fikstürü (`tests/test_app.py`) geliştirilmiş ve **9 kapsamlı testin tamamı `%100` başarıyla (`9 passed`)** geçmiştir:
1. `test_home_page_logo_categories_and_wedding_envelope_studio`: Logo, vitrin ve ziyaretçide çark gizliliği.
2. `test_all_separate_tab_pages_render_cleanly`: 17 sayfa rotası ve genel ziyaretçiye `/yonetim` erişim engeli (`302`).
3. `test_nine_categories_and_twenty_eight_packages_api`: 9 kategori ve 28 paket JSON doğrulaması.
4. `test_quote_algorithm_with_and_without_volume_discount`: `<300` ve `>=300` katılımcı sınır değer testi.
5. `test_full_event_crud_and_rsvp_flow`: Etkinlik oluşturma, okuma, LCV ekleme, güncelleme ve silme.
6. `test_hamza_admin_login_badge_and_member_registration`: Kurucu girişi ve üye kayıt akışı.
7. `test_digital_wedding_invitation_save_and_load`: Düğün davetiyesi kayıt ve sorgulama.
8. `test_logged_in_user_personal_orders_tickets_rsvps_and_dark_mode`: Kişisel sipariş, QR bilet düzenleme ve Koyu Mod.
9. `test_first_login_top_wheel_discount_and_shared_wedding_page`: İlk giriş şans çarkı (`<= %50`, tek hakkın korunması) ve `/?davet=KOD` sade otomatik davetiye ekranı.

## 2. Bu Haftanın Kod Dosyaları
- `tests/test_app.py`
- [`test_kosucu.py`](./test_kosucu.py): Test paketini programatik olarak tetikleyen yardımcı betik.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Testlerin gerçek `ahm_organizasyon.db` dosyasına yazarak deneme kayıtları bırakması. | `create_app(db_path=tmp_path / "test.db")` parametresiyle her test fonksiyonuna tamamen izole geçici veri tabanı verildi. |
| **S2** | Şans çarkının rastgele indirim döndürmesi nedeniyle bütçe testinde sabit sayı beklenememesi. | Çarktan dönen `pct` değeri dinamik yakalanarak `int(round(150000 * pct / 100.0))` matematiksel eşitliği ve ikinci siparişte kuponun `0`'lanması doğrulandı. |
