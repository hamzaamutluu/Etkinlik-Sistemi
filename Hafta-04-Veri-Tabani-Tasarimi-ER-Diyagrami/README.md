# Hafta 4 — Veri Tabanı Tasarımı ve ER Diyagramları (`PY7, PY13`)

![Hafta 4 ER Diyagramı](./hafta04-er-diyagrami.png)

## 1. İlişkisel Veri Tabanı Mimarisi (3. Normal Form — 3NF)
Veri tekrarını önlemek ve referans bütünlüğünü sağlamak için SQLite üzerinde `PRAGMA foreign_keys = ON` kuralıyla **8 ilişkisel tablo** tasarlanmıştır:
1. **`users`:** Üye ve Kurucu Yönetici hesapları, şifre özetleri (`password_hash`) ve ilk giriş şans çarkı kupon durumları.
2. **`categories`:** 9 ana etkinlik uzmanlık alanı (`slug` benzersiz anahtarlı).
3. **`packages`:** Kategorilere `1:N` bağlı 28 konsept paketi.
4. **`events`:** Oluşturulan organizasyon siparişleri (`event_code` benzersiz, `categories`, `packages` ve `users` tablolarına `FK` bağlı).
5. **`user_tickets`:** Üyelerin etkinliklere aldığı QR kodlu dijital biletler (`BLT-XXXX`).
6. **`wedding_invitations`:** Kırmızı kurdeleli dijital düğün davetiyeleri (`DUGUN-XXX`).
7. **`rsvp_guests`:** Etkinlik LCV katılımcı bildirimleri (`ON DELETE CASCADE`).
8. **`wedding_rsvps`:** Düğün davetiyesi tebrik ve katılım yanıtları.

## 2. Bu Haftanın Kod Dosyaları
- [`sema_tasarimi.sql`](./sema_tasarimi.sql): 8 tablonun tüm `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE` ve `ON DELETE` kısıtlamalarını içeren DDL SQL kodu.
- `backend/__init__.py`: Backend veri ve servis paketinin modül başlangıcı.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | SQLite'ta yabancı anahtar kısıtlamalarının (`FOREIGN KEY`) varsayılan olarak pasif gelmesi nedeniyle yetim kayıt oluşma riski. | Her bağlantıda `PRAGMA foreign_keys = ON;` zorunlu hale getirildi ve silinen etkinliklerin alt bilet/LCV kayıtları için `ON DELETE CASCADE` tanımlandı. |
| **S2** | Paket silindiğinde geçmiş etkinlik siparişlerinin de silinmesi tehlikesi. | `events.package_id` alanında `ON DELETE SET NULL`, `events.category_id` alanında ise `ON DELETE RESTRICT` kullanılarak geçmiş sipariş verisi korundu. |
