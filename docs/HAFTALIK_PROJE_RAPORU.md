# AhmOrganizasyon — Mesleki Çözümleme I (14 Haftalık Teknik Dokümantasyon)

- **Üniversite / Birim:** Tokat Gaziosmanpaşa Üniversitesi — Niksar Meslek Yüksekokulu
- **Ders:** Mesleki Çözümleme I
- **Hazırlayan:** Ali Hamza Mutlu (`254309253`)
- **Ders Sorumlusu:** Öğr. Gör. Muhammet Esat Özdağ
- **Temel Referans:** *Clean Code: A Handbook of Agile Software Craftsmanship* — Robert C. Martin

---

## Hafta 1: Proje Seçimi ve Gereksinim Analizi (`PY1, PY5`)

### Gerçek Dünya Problemi (Kazanım 1.1)
Organizasyon ve etkinlik planlama süreçlerinde paket fiyatlarının kişi sayısına göre şeffaf hesaplanamaması, dijital düğün/etkinlik davetiyelerinin paylaşım zorluğu, QR bilet ve LCV (katılım) listelerinin dağınık tutulması hem organizasyon sahipleri hem de işletmeler için zaman kaybına yol açmaktadır.

### Fonksiyonel Gereksinimler
1. **9 Ana Etkinlik Kategorisi ve 28 Konsept Paketi:** Düğün & Nişan, Mezuniyet, Doğum Günü, Yemek & Gala, Evlilik Teklifi/Sünnet/Açılış, Kurumsal, Akademik, Kültür & Sanat, Spor & Dijital Yayın.
2. **Algoritmik Bütçe, Masa ve Servis Ekibi Hesaplama Motoru:** Kişi sayısına göre maliyet, `300+` kişide `%10` ölçek indirimi, ilk giriş çark kuponu (`%10 – %50`) ve gerekli masa/garson/koordinatör sayısının otomatik hesaplanması.
3. **Kırmızı Kurdeleli Dijital Düğün Davetiyesi & Tek Link Paylaşımı:** Canlı isim/söz tasarımı, kurdelesi çözülüp beyaz ışık parıltılarıyla zarftan çıkan davetiye animasyonu ve `/?davet=DUGUN-XXX` adresi üzerinden doğrudan açılan sade paylaşım modu.
4. **Kimlik Doğrulama, Kişisel Sipariş/QR Bilet Paneli ve Kurucu Yönetimi:** Üye kaydı, güvenli şifreleme (`Werkzeug`), ilk girişe özel üst bölge şans çarkı, profile tıklayınca iletişim ve alınan hizmetlerin alt alta listelenmesi, genel ziyaretçilere kapalı tam yetkili Kurucu CRUD Yönetim Paneli (`/yonetim`).
5. **Açık / Koyu Mod Tema Desteği:** Kırık beyaz–bordo açık tema ile kadife siyah–bordo koyu tema arasında kalıcı geçiş.

---

## Hafta 2: Yabancı Kaynak Araştırması ve İSG (`PY2, PY10`)

### Yabancı Kaynak & Clean Code Mimari İncelemesi
- Küresel etkinlik platformları (*Eventbrite*, *Cvent*, *Paperless Post*) incelenerek katalog, anlık teklif hesaplama, dijital zarflı davetiye ve QR biletleme modülleri tek çatı altında birleştirilmiştir.
- Robert C. Martin'in **Clean Code** prensipleri doğrultusunda **Tek Sorumluluk İlkesi (SRP)** uygulanmış; veri erişim katmanı (`backend/database.py`), iş mantığı ve algoritmalar (`backend/services.py`), yönlendirme/API katmanı (`app.py`) ve görünüm şablonları (`templates/`, `static/`) birbirinden ayrılmıştır.

### İş Sağlığı ve Güvenliği (İSG) Standartları (`/kurumsal`)
- **Sahne & Elektrik Güvenliği:** Truss, LED ekran ve ses sistemlerinde statik yük kontrolü ve kaçak akım korumalı enerji hatları.
- **Kapasite & Acil Tahliye:** Salon kapasite limitlerinin (`min_guests` – `max_guests`) yazılım üzerinden denetlenmesi ve acil çıkış koridorlarının açık tutulması.
- **Gıda Hijyeni & Efekt Güvenliği:** İkramlarda ISO 22000 soğuk zincir takibi; iç mekanlarda sıcak piroteknik yerine soğuk kıvılcım (*cold spark*) kullanımı.

---

## Hafta 3: Algoritma ve İş Akış Tasarımı (`PY6, PY11`)

```mermaid
flowchart TD
    A["Kullanıcı Siteye Girer / Üye Olur"] --> B{"İlk Giriş mi?"}
    B -- "Evet" --> C["Üst Bölgede Şans Çarkı Uyarısı Açılır (%10 - %50 İndirim Kuponu)"]
    B -- "Hayır" --> D["9 Kategoriden ve 28 Paketten Konsept Seçer"]
    C --> D
    D --> E["Kişi Sayısı ve Ek Hizmetleri Belirler"]
    E --> F{"Kişi Sayısı >= 300 mü?"}
    F -- "Evet" --> G["Kişi Başı Maliyete %10 Ölçek İndirimi Uygula"]
    F -- "Hayır" --> H["Standart Kişi Başı Maliyet Hesapla"]
    G --> I{"Aktif İlk Giriş Kuponu Var mı?"}
    H --> I
    I -- "Evet" --> J["Toplamdan Çark İndirimini Düş ve İlk Siparişte Kuponu Kapat"]
    I -- "Hayır" --> K["Masa, Garson, Koordinatör ve Net Bütçeyi Üret"]
    J --> K
    K --> L["SQLite Veri Tabanına Kaydet (AHM-XXX) & Kişisel Profile Ekle"]
```

---

## Hafta 4 & 5: Veri Tabanı Tasarımı (ER Diyagramları) ve CRUD (`PY7, PY8, PY13`)

```mermaid
erDiagram
    USERS ||--o{ EVENTS : "siparis_olusturur"
    USERS ||--o{ USER_TICKETS : "bilet_alir"
    USERS ||--o{ WEDDING_INVITATIONS : "davetiye_tasarlar"
    USERS ||--o{ RSVP_GUESTS : "katilim_bildirir"
    CATEGORIES ||--o{ PACKAGES : "kapsar"
    CATEGORIES ||--o{ EVENTS : "siniflandirir"
    PACKAGES ||--o{ EVENTS : "temel_olusturur"
    EVENTS ||--o{ RSVP_GUESTS : "lcv_icerir"
    EVENTS ||--o{ USER_TICKETS : "bilet_kesilir"
    WEDDING_INVITATIONS ||--o{ WEDDING_RSVPS : "yanit_alir"

    USERS {
        int id PK
        string username UK
        string full_name
        string email UK
        string phone
        string password_hash
        string role
        int wheel_spun
        int discount_percent
        int discount_used
    }
    CATEGORIES {
        int id PK
        string slug UK
        string title
        string badge_text
    }
    PACKAGES {
        int id PK
        int category_id FK
        string name
        int min_guests
        int max_guests
        int base_price
        int per_guest_price
    }
    EVENTS {
        int id PK
        string event_code UK
        string title
        int category_id FK
        int package_id FK
        int created_by_user_id FK
        string event_date
        string venue_name
        int guest_capacity
        int rsvp_confirmed
        int estimated_budget
        string status
    }
    USER_TICKETS {
        int id PK
        string ticket_code UK
        int user_id FK
        int event_id FK
        string ticket_tier
        int seat_count
        int total_price
        string status
    }
    WEDDING_INVITATIONS {
        int id PK
        string invite_code UK
        int created_by_user_id FK
        string bride_name
        string groom_name
        string wedding_date_text
        string venue_name
        string message_text
        string theme_key
    }
    RSVP_GUESTS {
        int id PK
        int event_id FK
        int user_id FK
        string full_name
        int attendee_count
        string attendance_status
    }
    WEDDING_RSVPS {
        int id PK
        int invitation_id FK
        string guest_name
        int attendee_count
    }
```

---

## Hafta 6, 7, 8 & 9: Backend, Frontend ve Entegrasyon (`PY1, PY3, PY4, PY9, PY11, PY12`)

| HTTP Metodu | Uç Nokta (Endpoint) | İşlev | Açıklama |
| :--- | :--- | :--- | :--- |
| `GET` | `/`, `/kategoriler`, `/paketler`, `/planla`, `/davetiye` | **Frontend** | Çok sayfalı kullanıcı arayüzleri ve `/?davet=KOD` sade davetiye görünümü |
| `POST` | `/api/auth/register`, `/api/auth/login` | **Auth** | Yeni üye kaydı ve kurucu/üye oturum açma |
| `POST` | `/api/my/spin-wheel` | **Algorithm** | İlk girişe özel tek seferlik `%10 – %50` indirim çarkı çevirme |
| `POST` | `/api/calculate-quote` | **Algorithm** | Paket + kişi sayısı + ölçek indirimi + ilk sipariş kuponu hesaplama |
| `GET / POST` | `/api/events` | **Read / Create** | Organizasyon listeleme/filtreleme ve yeni sipariş oluşturma (`AHM-XXX`) |
| `PUT / DELETE` | `/api/events/<id>` ve `/api/my/orders/<id>` | **Update / Delete** | Kurucu ve üye bazlı sipariş güncelleme / iptal / silme |
| `POST / PUT / DELETE` | `/api/my/tickets` | **CRUD** | QR kodlu dijital etkinlik bileti (`BLT-XXXX`) oluşturma, düzenleme ve silme |
| `GET / POST / PUT / DELETE` | `/api/wedding-invitations` | **CRUD** | Dijital düğün davetiyesi (`DUGUN-XXX`) oluşturma, görüntüleme ve düzenleme |
| `GET` | `/api/qr` | **Utility** | Paylaşılan davetiyeler için dinamik PNG QR kod üretimi |

---

## Hafta 10: Sürüm Kontrol Sistemleri — Git (`PY3, PY10`)

Proje kök dizininde `.gitignore` dosyası yapılandırılmış olup sanal ortam (`.venv/`), önbellek (`__pycache__/`, `.pytest_cache/`) ve yerel çalışma dosyaları sürüm kontrolü dışında tutulmuştur.

---

## Hafta 11 & 12: Yazılım Test Süreçleri, Hata Ayıklama ve Optimizasyon (`PY6, PY14`)

`tests/test_app.py` içerisinde **9 kapsamlı otomatik birim ve entegrasyon testi (`pytest`)** yer almakta ve tamamı hatasız geçmektedir:
1. Ana sayfa, SVG logo, kategori vitrini ve misafirlerde çark gizliliği testi
2. Tüm ayrı sekme ve alt kategori rotalarının HTTP `200` / `404` ve yetkisiz `/yonetim` erişim engeli (`302`) testi
3. 9 kategori ve 28 paketin REST API bütünlük testi
4. Bütçe hesaplama algoritmasının `<300` ve `>=300` katılımcı sınır değer testi
5. Tam etkinlik CRUD (`Create -> Read -> RSVP -> Update -> Delete`) yaşam döngüsü testi
6. Kurucu yönetici girişi, yetki rozeti ve yeni üye kayıt testi
7. Dijital düğün davetiyesi oluşturma ve yükleme testi
8. Giriş yapan üyenin kişisel sipariş, QR bilet, davetiye düzenleme, profil altı liste ve Koyu Mod testi
9. İlk girişe özel üst bölge şans çarkı (`<= %50`, tek seferlik kullanım) ve `/?davet=KOD` sade otomatik davetiye görünümü testi

---

## Hafta 13 & 14: Dokümantasyon, Kalite Kontrol, Proje Sunumu ve Değerlendirme (`PY2, PY5, PY7, PY8, PY9`)

- **Güvenlik & Kalite Kontrol:** Parametreli SQL sorguları (`?`) ile SQL Enjeksiyon koruması, `Werkzeug` kriptografik şifre özetleme, rol tabanlı erişim kontrolü (`RBAC`) ve XSS kaçış fonksiyonları uygulanmıştır.
- **Sunum Materyalleri:**
  - Baskıya hazır **Proje Afişi** (`docs/AhmOrganizasyon_Proje_Afisi.pdf` & `.png`) — üzerinde gerçek site ekran görüntüleri ve YouTube tanıtım videosuna (`https://www.youtube.com/watch?v=rmgFBe1W-D0`) giden çalışan QR kod yer almaktadır.
  - Tek tıkla çalıştırılabilir sunum kısayolu (`baslat.bat`).
