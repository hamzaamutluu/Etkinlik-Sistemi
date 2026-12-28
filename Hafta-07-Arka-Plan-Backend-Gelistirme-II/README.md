# Hafta 7 — Arka Plan (Backend) Geliştirme - II (`PY3, PY9`)

![Hafta 7 Flask REST API ve Güvenli Giriş](./hafta07-rest-api-ve-yetkilendirme.png)

## 1. Flask Uygulama Fabrikası, REST API ve Kimlik Doğrulama
`app.py` içerisinde **Application Factory (`create_app`)** tasarım deseni kullanılarak:
- Çok sayfalı HTML rotaları (`/`, `/kategoriler`, `/paketler`, `/planla`, `/davetiye`, `/giris`, `/kayit`, `/hesabim`, `/yonetim`)
- `20+` JSON REST API uç noktası (`/api/events`, `/api/calculate-quote`, `/api/auth/*`, `/api/my/*`, `/api/wedding-invitations`, `/api/qr`)
- `Werkzeug` kriptografik şifre özetleme (`generate_password_hash` / `check_password_hash`) ve **Rol Tabanlı Erişim Kontrolü (RBAC)** inşa edilmiştir.

## 2. Bu Haftanın Kod Dosyaları
- `app.py`, `requirements.txt`, `pyproject.toml`
- [`api_uc_nokta_haritasi.py`](./api_uc_nokta_haritasi.py): Flask uygulamasındaki tüm aktif HTTP rotalarını otomatik tarayıp raporlayan denetim betiği.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Genel ziyaretçilerin veya standart üyelerin `/yonetim` adresine URL yazarak erişebilmesi riski. | Hem arayüz menüsünden genel Yönetim bağlantısı kaldırıldı hem de `/yonetim` rotasına sunucu taraflı `if not user or not user.get("is_admin"): redirect(...)` güvenlik duvarı eklendi. |
| **S2** | Türkçe karakterlerin JSON çıktılarında Unicode kaçış dizisi (`\u011f`) olarak görünmesi. | `app.config["JSON_AS_ASCII"] = False` yapılandırmasıyla doğal UTF-8 Türkçe JSON çıktısı sağlandı. |
