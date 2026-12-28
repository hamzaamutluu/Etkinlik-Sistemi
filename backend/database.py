"""
AhmOrganizasyon - Veri Tabanı Katmanı (9 Uzmanlık Kategorisi ve 28 Detaylı Etkinlik Paketi).
"""

import json
import sqlite3
from pathlib import Path
from typing import Optional
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "ahm_organizasyon.db"


def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    target = Path(db_path) if db_path else DEFAULT_DB_PATH
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    short_tagline TEXT NOT NULL,
    description TEXT NOT NULL,
    examples_json TEXT NOT NULL,
    icon_name TEXT NOT NULL,
    image_url TEXT NOT NULL,
    badge_text TEXT NOT NULL,
    is_home_featured INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    venue_type TEXT NOT NULL,
    min_guests INTEGER NOT NULL,
    max_guests INTEGER NOT NULL,
    base_price INTEGER NOT NULL,
    per_guest_price INTEGER NOT NULL,
    description TEXT NOT NULL,
    features_json TEXT NOT NULL,
    image_url TEXT NOT NULL,
    badge_text TEXT NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    package_id INTEGER,
    organizer_name TEXT NOT NULL,
    organizer_email TEXT NOT NULL,
    organizer_phone TEXT NOT NULL,
    event_date TEXT NOT NULL,
    venue_name TEXT NOT NULL,
    guest_capacity INTEGER NOT NULL,
    rsvp_confirmed INTEGER NOT NULL DEFAULT 0,
    estimated_budget INTEGER NOT NULL DEFAULT 0,
    addons_json TEXT NOT NULL DEFAULT '[]',
    notes TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Planlamada',
    created_by_user_id INTEGER,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
    FOREIGN KEY (package_id) REFERENCES packages(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS rsvp_guests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    attendee_count INTEGER NOT NULL DEFAULT 1,
    attendance_status TEXT NOT NULL DEFAULT 'Katılıyor',
    note TEXT NOT NULL DEFAULT '',
    user_id INTEGER,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL DEFAULT '',
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'member',
    role_title TEXT NOT NULL DEFAULT 'Kayıtlı Üye',
    wheel_spun INTEGER NOT NULL DEFAULT 0,
    discount_percent INTEGER NOT NULL DEFAULT 0,
    discount_code TEXT NOT NULL DEFAULT '',
    discount_used INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS wedding_invitations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invite_code TEXT NOT NULL UNIQUE,
    bride_name TEXT NOT NULL,
    groom_name TEXT NOT NULL,
    wedding_date_text TEXT NOT NULL,
    venue_name TEXT NOT NULL,
    message_text TEXT NOT NULL,
    theme_key TEXT NOT NULL DEFAULT 'ivory',
    visual_key TEXT NOT NULL DEFAULT 'wedding',
    created_by_user_id INTEGER,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS user_tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_code TEXT NOT NULL UNIQUE,
    user_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    holder_name TEXT NOT NULL,
    ticket_tier TEXT NOT NULL DEFAULT 'VIP Protokol & Sahne Önü',
    seat_count INTEGER NOT NULL DEFAULT 2,
    unit_price INTEGER NOT NULL DEFAULT 0,
    total_price INTEGER NOT NULL DEFAULT 0,
    seat_note TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Aktif',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS wedding_rsvps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invitation_id INTEGER NOT NULL,
    guest_name TEXT NOT NULL,
    attendee_count INTEGER NOT NULL DEFAULT 2,
    attendance_status TEXT NOT NULL DEFAULT 'Katılıyor',
    wish_note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (invitation_id) REFERENCES wedding_invitations(id) ON DELETE CASCADE
);
"""


def _ensure_column(conn: sqlite3.Connection, table_name: str, col_name: str, col_def: str) -> None:
    cols = {row["name"] for row in conn.execute(f"PRAGMA table_info({table_name})").fetchall()}
    if col_name not in cols:
        conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}")


def _ensure_admin_and_sample_wedding(conn: sqlite3.Connection) -> None:
    _ensure_column(conn, "events", "created_by_user_id", "INTEGER")
    _ensure_column(conn, "rsvp_guests", "user_id", "INTEGER")
    _ensure_column(conn, "users", "wheel_spun", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(conn, "users", "discount_percent", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(conn, "users", "discount_code", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(conn, "users", "discount_used", "INTEGER NOT NULL DEFAULT 0")

    founder_row = conn.execute(
        "SELECT id FROM users WHERE LOWER(email) = 'hamzamtl29@gmail.com' OR LOWER(username) = 'hamza' ORDER BY id ASC LIMIT 1"
    ).fetchone()
    if not founder_row:
        cur = conn.execute(
            """
            INSERT INTO users (username, full_name, email, phone, password_hash, role, role_title)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "hamza",
                "Ali Hamza Mutlu",
                "hamzamtl29@gmail.com",
                "0532 254 30 92",
                generate_password_hash("Hamza646"),
                "admin",
                "Kurucu & Yönetici",
            ),
        )
        admin_id = cur.lastrowid
    else:
        admin_id = founder_row["id"]
        conn.execute(
            """
            UPDATE users
            SET username = 'hamza',
                full_name = CASE WHEN full_name IN ('', 'Hamza') THEN 'Ali Hamza Mutlu' ELSE full_name END,
                email = 'hamzamtl29@gmail.com',
                password_hash = ?,
                role = 'admin',
                role_title = 'Kurucu & Yönetici'
            WHERE id = ?
            """,
            (generate_password_hash("Hamza646"), admin_id),
        )

    w_count = conn.execute("SELECT COUNT(*) FROM wedding_invitations").fetchone()[0]
    if w_count == 0:
        conn.execute(
            """
            INSERT INTO wedding_invitations (
                invite_code, bride_name, groom_name, wedding_date_text,
                venue_name, message_text, theme_key, visual_key, created_by_user_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "DUGUN-204",
                "Selin",
                "Mert",
                "24 Ağustos 2027 • Saat 19:30",
                "Tarihi Kemerli Bordo Düğün Salonu",
                "Hayatımızın en mutlu gününü sevdiklerimizle paylaşmaktan onur duyarız.",
                "ivory",
                "wedding",
                admin_id,
            ),
        )
    else:
        conn.execute(
            "UPDATE wedding_invitations SET created_by_user_id = ? WHERE invite_code = 'DUGUN-204' AND created_by_user_id IS NULL",
            (admin_id,),
        )

    # Link sample order AHM-204 to admin if no orders linked yet, and seed 1 sample ticket
    user_orders = conn.execute("SELECT COUNT(*) FROM events WHERE created_by_user_id = ?", (admin_id,)).fetchone()[0]
    if user_orders == 0:
        conn.execute("UPDATE events SET created_by_user_id = ? WHERE event_code = 'AHM-204'", (admin_id,))

    t_count = conn.execute("SELECT COUNT(*) FROM user_tickets").fetchone()[0]
    if t_count == 0:
        ev_row = conn.execute("SELECT id FROM events ORDER BY id ASC LIMIT 1").fetchone()
        if ev_row:
            conn.execute(
                """
                INSERT INTO user_tickets (
                    ticket_code, user_id, event_id, holder_name,
                    ticket_tier, seat_count, unit_price, total_price, seat_note, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "BLT-2027",
                    admin_id,
                    ev_row["id"],
                    "Hamza",
                    "VIP Protokol & Sahne Önü",
                    2,
                    1250,
                    2500,
                    "Ön protokol masa 1 • Özel karşılama",
                    "Aktif",
                ),
            )


def init_db(db_path: Optional[Path] = None) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
        if count == 0:
            _seed_initial_data(conn)
        _ensure_admin_and_sample_wedding(conn)
        conn.commit()


def _seed_initial_data(conn: sqlite3.Connection) -> None:
    categories_seed = [
        (
            "dugun-nisan",
            "Düğün & Nişan",
            "Balo salonu, kır düğünü, söz ve kına merasimleri",
            "Kemerli balo salonlarından kır düğünlerine, nişan ve kına gecelerinden nikah kokteyllerine kadar zarif çiçek, masa ve ışık tasarımı.",
            json.dumps([
                "Düğün Salonu Organizasyonu", "Kır & Bahçe Düğünü", "Nişan & Söz Merasimi",
                "Kına Gecesi Konsepti", "Nikah Kokteyli", "Yıl Dönümü Kutlaması"
            ], ensure_ascii=False),
            "rings",
            "/static/images/social_wedding.jpg",
            "Düğün & Nişan",
            1
        ),
        (
            "mezuniyet",
            "Mezuniyet Kutlamaları",
            "Balo, kep atma töreni, tekne ve after-party geceleri",
            "Üniversite, lise ve kolej mezuniyetleri için kırmızı halılı balo gecesi, kampüs kep atma sahnesi, tekne mezuniyeti ve DJ after-party organizasyonları.",
            json.dumps([
                "Üniversite Mezuniyet Balosu", "Lise & Kolej Mezuniyet Gecesi", "Kep Atma Töreni & Sahne",
                "Boğaz'da Tekne Mezuniyeti", "Kampüs Mezuniyet Şenliği", "Rooftop Mezuniyet After-Party"
            ], ensure_ascii=False),
            "cap",
            "/static/images/graduation.jpg",
            "Mezuniyet",
            1
        ),
        (
            "dogum-gunu",
            "Doğum Günü & Parti",
            "Yaş günü, baby shower ve sürpriz kutlamalar",
            "VIP teras doğum günü partileri, sürpriz yaş günü organizasyonları, 1 yaş konsept partiler, baby shower ve cinsiyet öğrenme (gender reveal) kutlamaları.",
            json.dumps([
                "VIP Teras Doğum Günü", "Sürpriz Yaş Günü Partisi", "1 Yaş & Çocuk Konsept Parti",
                "Baby Shower", "Cinsiyet Partisi (Gender Reveal)", "Bekarlığa Veda Partisi"
            ], ensure_ascii=False),
            "cake",
            "/static/images/social_party.jpg",
            "Doğum Günü",
            1
        ),
        (
            "yemek-gala",
            "Yemek & Gala Daveti",
            "Gala yemeği, iftar ziyafeti ve VIP şef sofraları",
            "Kurumsal gala yemekleri, özel aile ve grup yemekleri, VIP şef masası davetleri, şirket iftar sofraları ve şık catering hizmetleri.",
            json.dumps([
                "Gala & Ödül Yemeği", "Özel Grup & Aile Yemeği", "VIP Şef Masası",
                "Kurumsal Akşam Yemeği", "İftar & Bayram Ziyafeti", "Kokteyl & Catering"
            ], ensure_ascii=False),
            "dining",
            "/static/images/gala_dinner.jpg",
            "Yemek & Gala",
            1
        ),
        (
            "teklif-sunnet-acilis",
            "Evlilik Teklifi, Sünnet & Açılış",
            "Sürpriz evlilik teklifi, sünnet düğünü ve mağaza açılışları",
            "Yatta veya tarihi mekanda romantik evlilik teklifi, sünnet tahtı ve geleneksel sünnet düğünü ile mağaza/işletme açılış töreni organizasyonları.",
            json.dumps([
                "Yatta & Terasta Evlilik Teklifi", "Kumsalda & Tarihi Mekanda Teklif",
                "Sünnet Düğünü & Sünnet Tahtı", "Mağaza & İşletme Açılış Töreni",
                "Temel Atma & Kurdele Kesimi", "Tekne & Yat Davetleri"
            ], ensure_ascii=False),
            "sparkle",
            "/static/images/invitation.jpg",
            "Özel Merasim",
            1
        ),
        (
            "kurumsal",
            "Kurumsal Etkinlikler",
            "Konferans, ürün lansmanı, fuar ve bayi toplantıları",
            "Şirketlerin ticari, eğitim ve motivasyon hedefleri için konferanslar, ürün lansmanları, fuar stantları, bayi toplantıları ve açık hava motivasyon (team building) kampları.",
            json.dumps([
                "Konferanslar & Seminerler", "Ürün Lansmanları", "Bayi Toplantıları",
                "Fuarlar & Stant Kurulumu", "Şirket İçi Eğitimler", "Motivasyon & Team Building"
            ], ensure_ascii=False),
            "briefcase",
            "/static/images/corporate.jpg",
            "Kurumsal",
            0
        ),
        (
            "egitim-akademik",
            "Eğitim & Akademik",
            "Çalıştay (Workshop), sempozyum, panel ve kongreler",
            "Üniversiteler, araştırma merkezleri ve meslek kuruluşları için yüksek standartlı çalıştay, sempozyum, panel ve uluslararası kongreler.",
            json.dumps([
                "Çalıştaylar (Workshop)", "Sempozyumlar", "Akademik Paneller",
                "Ulusal & Uluslararası Kongreler", "Kariyer Günleri", "Sertifika Törenleri"
            ], ensure_ascii=False),
            "academic",
            "/static/images/academic.jpg",
            "Akademik",
            0
        ),
        (
            "kulturel-sanatsal",
            "Kültür & Sanat",
            "Konser, müzik festivali, tiyatro, sergi ve imza günleri",
            "Müzik festivalleri, konserler, tiyatro gösterimleri, resim/heykel sergileri ve imza günleri için sahne, ışık ve kürasyon yönetimi.",
            json.dumps([
                "Müzik Festivalleri", "Konserler & Resitaller", "Tiyatro Oyunları",
                "Resim & Heykel Sergileri", "Kitap İmza Günleri", "Açık Hava Sinema Gecesi"
            ], ensure_ascii=False),
            "palette",
            "/static/images/cultural.jpg",
            "Kültür & Sanat",
            0
        ),
        (
            "spor-dijital",
            "Spor & Dijital Yayın",
            "Turnuva, maraton, e-spor, webinar ve sanal fuarlar",
            "Futbol/basketbol turnuvaları, maratonlar ve e-spor şampiyonaları ile 4K webinarlar, sanal kariyer fuarları ve online canlı yayın etkinlikleri.",
            json.dumps([
                "Futbol & Basketbol Turnuvaları", "Maraton & Olimpiyatlar", "E-Spor Şampiyonaları",
                "4K Webinarlar", "Sanal Kariyer Fuarları", "Online & Hibrit Yayınlar"
            ], ensure_ascii=False),
            "trophy",
            "/static/images/sports_digital.jpg",
            "Spor & Dijital",
            0
        ),
    ]

    conn.executemany(
        """
        INSERT INTO categories (
            slug, title, short_tagline, description, examples_json,
            icon_name, image_url, badge_text, is_home_featured
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        categories_seed,
    )

    cat_map = {
        row["slug"]: row["id"]
        for row in conn.execute("SELECT id, slug FROM categories").fetchall()
    }

    packages_seed = [
        # 1. Düğün & Nişan (3 Paket)
        (
            cat_map["dugun-nisan"],
            "Grand Bordo Düğün Salonu Paketi",
            "Tarihi Kemerli Balo & Düğün Salonu",
            150, 500, 165000, 1200,
            "Bordo güller, kırık beyaz keten masa düzeni, kristal avizeler, 5 katlı düğün pastası, canlı orkestra ve dijital LCV davetiye dahil imza düğün paketi.",
            json.dumps(["Bordo & Kırık Beyaz Çiçek Tasarımı", "5 Katlı Pasta & Gala Menüsü", "Canlı Orkestra & Işık Rejisi"], ensure_ascii=False),
            "/static/images/social_wedding.jpg",
            "İmza Düğün"
        ),
        (
            cat_map["dugun-nisan"],
            "Romantik Kır & Bahçe Düğünü",
            "Panoramik Kır Bahçesi & Nikah Kemeri",
            100, 600, 145000, 1100,
            "Açık havada çiçekli nikah kemeri, sıcak rustik ışık zincirleri, kokteyl karşılama, ana yemek servisi ve drone çekimi.",
            json.dumps(["Çiçekli Açık Hava Nikah Kemeri", "Kokteyl & Ziyafet Menüsü", "Fotoğraf, Klip & Drone Çekimi"], ensure_ascii=False),
            "/static/images/social_wedding.jpg",
            "Kır Düğünü"
        ),
        (
            cat_map["dugun-nisan"],
            "Zarif Nişan, Söz & Kına Gecesi",
            "Butik Davet Salonu & Avlu",
            50, 250, 76000, 900,
            "Özel tasarım nişan tagı veya kına tahtı kurulumu, yüzük tepsisi merasimi, zengin ikram masası ve DJ müzik performansı.",
            json.dumps(["Özel Çiçekli Tag / Kına Tahtı", "Zengin İkram & Tatlı Büfesi", "DJ Performansı & Fotoğraf Çekimi"], ensure_ascii=False),
            "/static/images/invitation.jpg",
            "Nişan & Kına"
        ),

        # 2. Mezuniyet Kutlamaları (4 Detaylı Paket!)
        (
            cat_map["mezuniyet"],
            "Üniversite & Lise Prestij Mezuniyet Balosu",
            "5 Yıldızlı Otel Balo Salonu & Teras",
            80, 500, 118000, 1050,
            "Kırmızı halı karşılama, 360° video booth kabini, 4 aşamalı gala yemeği, mezuniyet pastası ve gece boyu DJ performansı.",
            json.dumps(["Kırmızı Halı & 360° Video Kabini", "Gala Yemeği & Mezuniyet Pastası", "Sahne Işık Şovu & DJ Seti"], ensure_ascii=False),
            "/static/images/graduation.jpg",
            "En Popüler Balo"
        ),
        (
            cat_map["mezuniyet"],
            "Kampüs Kep Atma Töreni & Sahne Prodüksiyonu",
            "Kampüs Amfi / Stadyum Tören Alanı",
            150, 1500, 128000, 400,
            "Dev LED ekranlı diploma takdim sahnesi, protokol ve aile tribün ses sistemi, soğuk kıvılcım ve konfeti eşliğinde kep atma finali.",
            json.dumps(["Tören Sahnesi & Dev LED Ekran", "Soğuk Kıvılcım & Konfeti Şovu", "Çok Kameralı Tören & Drone Kaydı"], ensure_ascii=False),
            "/static/images/graduation.jpg",
            "Kep Töreni"
        ),
        (
            cat_map["mezuniyet"],
            "Boğaz'da Tekne & Yat Mezuniyet Kutlaması",
            "Özel Davet Gemisi / Panoramik Yat",
            50, 250, 92000, 980,
            "Deniz üzerinde 4 saatlik tur, güverte sahne ve DJ kurulumu, akşam yemeği veya kokteyl menüsü ve lazer isim gösterisi.",
            json.dumps(["4 Saatlik Özel Tekne & Yat Turu", "Güverte DJ, Ses & Lazer Şov", "Akşam Yemeği & Mezuniyet Pastası"], ensure_ascii=False),
            "/static/images/graduation.jpg",
            "Teknede Mezuniyet"
        ),
        (
            cat_map["mezuniyet"],
            "Rooftop Mezuniyet Kokteyli & After-Party",
            "Panoramik Teras Lounge & Kulüp",
            40, 220, 62000, 800,
            "Tören sonrası genç ve enerjik eğlence için kokteyl prolonge ikram, neon fotoğraf köşesi, MC ve DJ after-party performansı.",
            json.dumps(["Rooftop Sahne & DJ After-Party", "Kokteyl Prolonge & Atıştırmalık Bar", "Neon Anı Köşesi & Reels Çekimi"], ensure_ascii=False),
            "/static/images/social_party.jpg",
            "After-Party"
        ),

        # 3. Doğum Günü & Parti (3 Paket)
        (
            cat_map["dogum-gunu"],
            "VIP Teras Doğum Günü Partisi",
            "Panoramik Teras Lounge & Parti Salonu",
            25, 140, 48000, 850,
            "Özel tasarım bordo-krem yaş günü pastası, volkan seremonisi, DJ performansı, balon/çiçek arka fon ve sıcak-soğuk ikramlar.",
            json.dumps(["Özel Tasarım Pasta & Volkan", "DJ Performansı & Ses-Işık", "Konsept Arka Fon & İkramlar"], ensure_ascii=False),
            "/static/images/social_party.jpg",
            "VIP Yaş Günü"
        ),
        (
            cat_map["dogum-gunu"],
            "Sürpriz Yaş Günü & Butik Kutlama",
            "Özel Kapatılan Butik Salon / Bahçe",
            15, 75, 34000, 750,
            "İsme özel karşılama panosu, polaroid anı köşesi, butik pasta ve canlı akustik müzikle unutulmaz sürpriz doğum günü.",
            json.dumps(["Kişiye Özel Sürpriz Sahne", "Butik Pasta & Kokteyl İkramı", "Fotoğraf Köşesi & Çekim"], ensure_ascii=False),
            "/static/images/social_party.jpg",
            "Sürpriz Parti"
        ),
        (
            cat_map["dogum-gunu"],
            "Baby Shower & Cinsiyet Partisi (Gender Reveal)",
            "Aydınlık Kış Bahçesi & Davet Evi",
            20, 100, 39000, 780,
            "Renkli duman/konfeti cinsiyet açıklama seremonisi, konsept tatlı büfesi, çay saati ikramları ve hediyelik anı masası.",
            json.dumps(["Konsept Tatlı & Çay Saati Büfesi", "Cinsiyet Açıklama Konfeti Şovu", "İsimli Arka Fon & Fotoğrafçı"], ensure_ascii=False),
            "/static/images/invitation.jpg",
            "Baby Shower"
        ),

        # 4. Yemek & Gala Daveti (3 Paket)
        (
            cat_map["yemek-gala"],
            "Prestij Gala Yemeği & Ödül Gecesi",
            "Büyük Ziyafet & Fine-Dining Salonu",
            80, 500, 135000, 1350,
            "4 aşamalı şef menüsü, şamdan mumlu ve bordo çiçekli ziyafet masaları, canlı yemek müziği ve sahne kürsü kurulumu.",
            json.dumps(["4 Aşamalı Şef Gala Menüsü", "Bordo Gül & Kristal Sofra Düzeni", "Canlı Piyano / Yaylı Trio"], ensure_ascii=False),
            "/static/images/gala_dinner.jpg",
            "Gala Yemeği"
        ),
        (
            cat_map["yemek-gala"],
            "Özel Aile / Grup Yemeği & Şef Masası",
            "VIP Özel Yemek Salonu (Private Dining)",
            15, 80, 42000, 1250,
            "Yıl dönümü, aile buluşması ve VIP iş yemekleri için isme özel basılı menü kartları, çiçekli sofra ve özel garson servisi.",
            json.dumps(["Şef Özel Seçmeli Tadım Menüsü", "İsme Özel Menü & Masa Kartı", "Özel Servis Ekibi & Mum Dekoru"], ensure_ascii=False),
            "/static/images/gala_dinner.jpg",
            "VIP Sofra"
        ),
        (
            cat_map["yemek-gala"],
            "Kurumsal Yemek, İftar & Bayram Ziyafeti",
            "Modern & Geleneksel Ziyafet Salonu",
            60, 600, 86000, 950,
            "Şirket ekipleri, dernekler ve kalabalık aileler için zengin geleneksel ziyafet menüsü, karşılama ve masa planı yönetimi.",
            json.dumps(["Zengin Geleneksel Ziyafet Menüsü", "Masa Planı & Karşılama Ekibi", "Ses Sistemi & Çay-Tatlı İkramı"], ensure_ascii=False),
            "/static/images/gala_dinner.jpg",
            "Grup Ziyafeti"
        ),

        # 5. Evlilik Teklifi, Sünnet & Açılış (3 YENİ Popüler Türkiye Paketi!)
        (
            cat_map["teklif-sunnet-acilis"],
            "Yatta veya Tarihi Terasta Sürpriz Evlilik Teklifi",
            "Özel Lüks Yat / Panoramik Tarihi Teras",
            2, 30, 32000, 1100,
            "Kırmızı halı ve mumlarla süslenmiş romantik yürüyüş yolu, dev çiçek kalp takı, keman dinletisi, romantik akşam yemeği ve drone çekimi.",
            json.dumps(["Çiçekli Kalp Takı & Mum Yolu", "Canlı Keman & Romantik Yemek", "Sinematik Klip & Fotoğraf Çekimi"], ensure_ascii=False),
            "/static/images/invitation.jpg",
            "Evlilik Teklifi"
        ),
        (
            cat_map["teklif-sunnet-acilis"],
            "Geleneksel & Modern Sünnet Düğünü Paketi",
            "Balo Salonu / Kır Bahçesi",
            80, 450, 96000, 950,
            "Görkemli sünnet tahtı ve yeniçeri karşılama ekibi, çocuk animasyon/oyun alanı, yemekli davet menüsü ve orkestra.",
            json.dumps(["Sünnet Tahtı & Tören Girişi", "Yemekli Menü & Sünnet Pastası", "Çocuk Etkinlik Köşesi & Müzik"], ensure_ascii=False),
            "/static/images/social_wedding.jpg",
            "Sünnet Düğünü"
        ),
        (
            cat_map["teklif-sunnet-acilis"],
            "Mağaza, Şube & İşletme Açılış Organizasyonu",
            "İşletme Önü & Kurumsal Açılış Alanı",
            30, 400, 45000, 450,
            "Kurumsal renklerde zincir balon ve çiçek takı, protokol kurdele kesim seti, bistro masalarda kokteyl ikram, DJ/ses sistemi ve karşılama hostesleri.",
            json.dumps(["Kurdele Kesimi & Bistro Kokteyl", "Ses Sistemi, DJ & Balon Dekoru", "Karşılama Hostesi & Fotoğraf/Video"], ensure_ascii=False),
            "/static/images/corporate.jpg",
            "İşletme Açılışı"
        ),

        # 6. Kurumsal Etkinlikler (3 Paket)
        (
            cat_map["kurumsal"],
            "Ürün Lansmanı & Basın Buluşması",
            "Kavisli LED Sahne & Kongre Merkezi",
            80, 800, 152000, 950,
            "Kavisli LED ekran, profesyonel ses-ışık rejisi, QR basın akreditasyonu ve lansman kokteyli.",
            json.dumps(["Kavisli LED Sahne & Işık Rejisi", "QR Kayıt & Basın Karşılama", "VIP Networking Kokteyli"], ensure_ascii=False),
            "/static/images/corporate.jpg",
            "Lansman"
        ),
        (
            cat_map["kurumsal"],
            "Yıllık Bayi Toplantısı & Konferans",
            "Kongre Oteli Konferans Oditoryumu",
            80, 700, 118000, 880,
            "Tam donanımlı konferans salonu, kahve molaları, öğle yemeği ve bayi ödül töreni sahnesi.",
            json.dumps(["Konferans Salonu & Ses Sistemi", "Coffee Break & Öğle Yemeği", "Ödül Töreni & Yaka Kartı"], ensure_ascii=False),
            "/static/images/corporate.jpg",
            "Bayi Zirvesi"
        ),
        (
            cat_map["kurumsal"],
            "Şirket Motivasyon Pikniği & Team Building",
            "Doğa Kampüsü & Kurumsal Etkinlik Parkı",
            50, 600, 78000, 680,
            "Çalışan motivasyonunu artıran takım oyunları, açık hava sahnesi, barbekü/ikram istasyonları ve turnuva ödülleri.",
            json.dumps(["Moderatörlü Takım Oyunları", "Açık Hava Sahne & Müzik", "Gün Boyu Barbekü & İkram"], ensure_ascii=False),
            "/static/images/academic.jpg",
            "Team Building"
        ),

        # 7. Eğitim & Akademik (3 Paket)
        (
            cat_map["egitim-akademik"],
            "Uluslararası Sempozyum & Kongre",
            "Üniversite Kongre Merkezi",
            100, 1200, 105000, 550,
            "Paralel oturum salonları, simultane tercüme altyapısı, QR yoklama ve dijital katılım sertifikası.",
            json.dumps(["Paralel Salon & Panel Yönetimi", "Simultane Tercüme Sistemi", "Dijital Sertifika & Fuaye İkramı"], ensure_ascii=False),
            "/static/images/academic.jpg",
            "Kongre"
        ),
        (
            cat_map["egitim-akademik"],
            "Uygulamalı Çalıştay (Workshop) & Panel",
            "Modern Forum & Yuvarlak Masa Salonu",
            20, 150, 41000, 520,
            "Masaüstü mikrofonlu grup masaları, sunum ekranları, basılı çalıştay kiti ve tam gün ikram.",
            json.dumps(["Yuvarlak Masa & Mikrofon Düzeni", "Basılı Çalıştay Materyal Kiti", "Tam Gün Kahve & İkram"], ensure_ascii=False),
            "/static/images/academic.jpg",
            "Workshop"
        ),
        (
            cat_map["egitim-akademik"],
            "Kampüs Kariyer Günleri & Eğitim Fuarı",
            "Üniversite Fuaye & Kültür Merkezi",
            100, 1000, 72000, 380,
            "Kurumsal tanıtım stantları, mülakat kabinleri, ana sahne kariyer panelleri ve öğrenci kayıt sistemi.",
            json.dumps(["Modüler Şirket Stant Alanları", "Kariyer Panel Sahnesi", "QR Öğrenci Kayıt & Çekiliş"], ensure_ascii=False),
            "/static/images/academic.jpg",
            "Kariyer Günü"
        ),

        # 8. Kültür & Sanat (3 Paket)
        (
            cat_map["kulturel-sanatsal"],
            "Konser, Tiyatro & Sahne Gösterisi",
            "Akustik Konser Salonu & Kültür Merkezi",
            100, 900, 136000, 680,
            "Akustik ses mühendisliği, teatral sahne ışığı, QR biletleme ve sanatçı kulis ağırlaması.",
            json.dumps(["Akustik Ses & Sahne Işığı", "QR Biletleme & Yer Gösterimi", "Sanatçı Kulisi & Güvenlik"], ensure_ascii=False),
            "/static/images/cultural.jpg",
            "Konser & Tiyatro"
        ),
        (
            cat_map["kulturel-sanatsal"],
            "Resim/Heykel Sergisi & İmza Günü",
            "Kemerli Sanat Galerisi",
            50, 350, 74000, 620,
            "Galeri tipi noktasal ışıklandırma, heykel kaideleri, sergi kataloğu ve açılış kokteyli.",
            json.dumps(["Galeri Işık & Kaide Kurulumu", "Sergi Açılış Kokteyli", "Basılı Katalog & Davetiye"], ensure_ascii=False),
            "/static/images/cultural.jpg",
            "Sergi & Gala"
        ),
        (
            cat_map["kulturel-sanatsal"],
            "Açık Hava Müzik & Kültür Festivali",
            "Festival Parkı & Açık Hava Amfi",
            300, 2500, 240000, 450,
            "Ana sahne truss kurulumu, line-array ses kuleleri, bileklikli giriş kontrolü ve atölye alanları.",
            json.dumps(["Festival Sahnesi & Line-Array Ses", "QR Bileklik & Turnike Girişi", "İSG, Güvenlik & İkram Alanı"], ensure_ascii=False),
            "/static/images/cultural.jpg",
            "Festival"
        ),

        # 9. Spor & Dijital Yayın (3 Paket)
        (
            cat_map["spor-dijital"],
            "E-Spor Şampiyonası & Arena Finali",
            "Şampiyona Arenası & 4K Yayın Stüdyosu",
            100, 1500, 175000, 420,
            "Fiber oyuncu sahnesi, spiker masası, dev skor ekranı, kupa seremonisi ve canlı yayın.",
            json.dumps(["Oyuncu Sahnesi & Fiber Ağ", "4K Çoklu Platform Canlı Yayın", "Şampiyonluk Kupası & Işık Şovu"], ensure_ascii=False),
            "/static/images/sports_digital.jpg",
            "E-Spor"
        ),
        (
            cat_map["spor-dijital"],
            "Futbol/Basketbol Turnuvası & Maraton",
            "Spor Kompleksi & Şehir Parkuru",
            60, 2000, 92000, 350,
            "Hakem ve fikstür yönetimi, çipli skor ölçümü, sağlık ekibi, sporcu formaları ve kupa töreni.",
            json.dumps(["Hakem, Fikstür & Çipli Skor", "Sporcu Kiti & Sağlık Ekibi", "Kupa & Madalya Töreni"], ensure_ascii=False),
            "/static/images/sports_digital.jpg",
            "Turnuva"
        ),
        (
            cat_map["spor-dijital"],
            "Sanal Kariyer Fuarı & 4K Webinar",
            "Ahm 3B Dijital Expo & Canlı Yayın",
            100, 2500, 62000, 130,
            "3B sanal şirket stantları, 4K interaktif webinar yayını, canlı anket/Q&A ve katılımcı analitik raporu.",
            json.dumps(["3B Sanal Fuar Stantları", "4K Canlı Yayın & Anket/Q&A", "Katılımcı Analitik Raporu"], ensure_ascii=False),
            "/static/images/corporate.jpg",
            "Dijital Expo"
        ),
    ]

    conn.executemany(
        """
        INSERT INTO packages (
            category_id, name, venue_type, min_guests, max_guests,
            base_price, per_guest_price, description, features_json, image_url, badge_text
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        packages_seed,
    )

    events_seed = [
        (
            "AHM-204",
            "Selin ♥ Mert Düğün Daveti",
            cat_map["dugun-nisan"], 1,
            "Selin & Mert", "selin.demir@ornekmail.com", "0533 204 20 40",
            "2027-08-24", "Tarihi Kemerli Bordo Düğün Salonu", 250, 228, 492500,
            json.dumps(["Bordo & Kırık Beyaz Çiçek/Sahne", "Mühürlü & QR Dijital Davetiye"], ensure_ascii=False),
            "Nikah seremonisi saat 19:30, yemek servisi 20:15.",
            "Kutlamaya Hazır"
        ),
        (
            "AHM-522",
            "Mühendislik Fakültesi 2027 Mezuniyet Balosu",
            cat_map["mezuniyet"], 4,
            "Mezuniyet Komitesi", "mezuniyet@kampus.edu.tr", "0535 522 52 20",
            "2027-07-03", "Bosphorus Balo Salonu & Teras", 320, 295, 444400,
            json.dumps(["Profesyonel Fotoğraf & Drone", "Özel İkram & Tasarım Pasta"], ensure_ascii=False),
            "Kırmızı halı girişi 19:00, kep atma ve DJ after-party 22:30.",
            "Mekan Onaylı"
        ),
        (
            "AHM-308",
            "Ece 28. Yaş VIP Teras Doğum Günü",
            cat_map["dogum-gunu"], 8,
            "Ece Yıldırım", "ece@ornekmail.com", "0534 308 30 80",
            "2027-09-14", "Panoramik Teras Lounge", 80, 74, 135500,
            json.dumps(["Özel İkram & Tasarım Pasta"], ensure_ascii=False),
            "2 katlı bordo-krem tasarım pasta ve DJ performansı.",
            "Kutlamaya Hazır"
        ),
        (
            "AHM-415",
            "Anadolu Holding Yıllık Prestij Gala Yemeği",
            cat_map["yemek-gala"], 11,
            "Haldun Karaca", "h.karaca@holding.com", "0532 415 41 50",
            "2027-11-06", "Grand Ziyafet & Fine-Dining Salonu", 180, 162, 406000,
            json.dumps(["Bordo & Kırık Beyaz Çiçek/Sahne"], ensure_ascii=False),
            "4 aşamalı şef menüsü ve yaylı trio dinletisi.",
            "Mekan Onaylı"
        ),
        (
            "AHM-190",
            "Boğaz'da Yatta Sürpriz Evlilik Teklifi (Elif ♥ Burak)",
            cat_map["teklif-sunnet-acilis"], 14,
            "Burak Kaya", "burak@ornekmail.com", "0532 190 19 00",
            "2027-06-14", "Özel Boğaz Yatı • Bebek Koyu", 12, 12, 64700,
            json.dumps(["Profesyonel Fotoğraf & Drone"], ensure_ascii=False),
            "Gün batımı keman dinletisi ve çiçekli kalp takı hazır.",
            "Kutlamaya Hazır"
        ),
        (
            "AHM-101",
            "Yeni Nesil Teknoloji Ürün Lansmanı",
            cat_map["kurumsal"], 17,
            "Ahmet Yılmaz", "ahmet@kurumsal.com", "0532 410 10 10",
            "2027-04-18", "Kavisli LED Kongre Merkezi", 350, 318, 483250,
            json.dumps(["4K Canlı Yayın & Reji"], ensure_ascii=False),
            "Basın lansmanı ve VIP networking kokteyli.",
            "Mekan Onaylı"
        ),
    ]

    conn.executemany(
        """
        INSERT INTO events (
            event_code, title, category_id, package_id,
            organizer_name, organizer_email, organizer_phone,
            event_date, venue_name, guest_capacity, rsvp_confirmed,
            estimated_budget, addons_json, notes, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        events_seed,
    )

    guests_seed = [
        (1, "Deniz Aksoy", "deniz@ornek.com", 2, "Katılıyor", "Gelin tarafı masa 2"),
        (1, "Kaan Yıldız", "kaan@ornek.com", 2, "Katılıyor", "Damat tarafı masa 4"),
        (2, "Arda Çetin", "arda@kampus.edu.tr", 2, "Katılıyor", "Mezuniyet masa 6"),
        (3, "Melis Şahin", "melis@ornek.com", 2, "Katılıyor", "Teras doğum günü"),
    ]

    conn.executemany(
        """
        INSERT INTO rsvp_guests (event_id, full_name, email, attendee_count, attendance_status, note)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        guests_seed,
    )
