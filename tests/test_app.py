"""
AhmOrganizasyon - Çok Sayfalı (Multi-Page) Yazılım Test Süreçleri (Birim ve Entegrasyon Testleri).
"""

import pytest
from app import create_app


@pytest.fixture()
def client(tmp_path):
    test_db = tmp_path / "test_ahm_multipage.db"
    app = create_app(db_path=test_db)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_home_page_logo_categories_and_wedding_envelope_studio(client):
    res = client.get("/")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "AHM Klasik Amblem" in html
    assert "#641d31" in html and "#c9aa7a" in html
    for expected in [
        "Düğün &amp; Nişan",
        "Mezuniyet Kutlamaları",
        "Doğum Günü &amp; Parti",
        "Yemek &amp; Gala Daveti",
        "Dijital Düğün Davetiyesi Bölümü",
        "spin-envelope-stage",
    ]:
        assert expected in html
    # Giriş yapmamış ziyaretçide çark veya uyarı kesinlikle görünmemeli!
    assert "topWheelAlertBar" not in html
    assert "topWheelTriggerBtn" not in html


def test_all_separate_tab_pages_render_cleanly(client):
    routes = [
        "/",
        "/kategoriler",
        "/kategori/dugun-nisan",
        "/kategori/dogum-gunu",
        "/kategori/yemek-gala",
        "/kategori/mezuniyet",
        "/kategori/teklif-sunnet-acilis",
        "/kategori/kurumsal",
        "/kategori/egitim-akademik",
        "/kategori/kulturel-sanatsal",
        "/kategori/spor-dijital",
        "/paketler",
        "/planla",
        "/davetiye",
        "/kurumsal",
        "/giris",
        "/kayit",
    ]
    for route in routes:
        res = client.get(route)
        assert res.status_code == 200, f"Route failed: {route}"
        html = res.get_data(as_text=True)
        assert "AHM Klasik Amblem" in html
        assert 'href="/yonetim"' not in html

    # Genel ziyaretçiye yönetim sayfası kapalı olmalı
    assert client.get("/yonetim").status_code == 302

    assert client.get("/kategori/olmayan-kategori").status_code == 404


def test_nine_categories_and_twenty_eight_packages_api(client):
    cats = client.get("/api/categories").get_json()
    assert len(cats) == 9

    pkgs_all = client.get("/api/packages").get_json()
    assert len(pkgs_all) == 28

    pkgs_dinner = client.get("/api/packages?category=yemek-gala").get_json()
    assert len(pkgs_dinner) == 3
    assert all(p["category_slug"] == "yemek-gala" for p in pkgs_dinner)


def test_quote_algorithm_with_and_without_volume_discount(client):
    r1 = client.post(
        "/api/calculate-quote",
        json={
            "base_price": 100000,
            "per_guest_price": 500,
            "guest_capacity": 100,
            "addons": ["4K Canlı Yayın & Reji"],
        },
    ).get_json()
    assert r1["volume_discount"] == 0
    assert r1["estimated_budget"] == 182000

    r2 = client.post(
        "/api/calculate-quote",
        json={
            "base_price": 100000,
            "per_guest_price": 500,
            "guest_capacity": 400,
            "addons": [],
        },
    ).get_json()
    assert r2["volume_discount"] == 20000
    assert r2["estimated_budget"] == 280000


def test_full_event_crud_and_rsvp_flow(client):
    create_res = client.post(
        "/api/events",
        json={
            "title": "Test 2027 Mezuniyet Balosu",
            "category_slug": "mezuniyet",
            "package_id": 4,
            "organizer_name": "Hakan Demir",
            "organizer_email": "hakan@uni.edu.tr",
            "organizer_phone": "0532 111 22 33",
            "event_date": "2027-07-18",
            "venue_name": "Bosphorus Balo Salonu",
            "guest_capacity": 300,
            "addons": ["Özel İkram & Tasarım Pasta"],
            "notes": "Mezuniyet test kaydı",
        },
    )
    assert create_res.status_code == 201
    created = create_res.get_json()
    code = created["event_code"]
    ev_id = created["id"]

    assert client.get(f"/api/events/{code}").status_code == 200

    rsvp_res = client.post(
        f"/api/events/{code}/rsvp",
        json={
            "full_name": "Ayşe Yılmaz",
            "email": "ayse@uni.edu.tr",
            "attendee_count": 2,
            "attendance_status": "Katılıyor",
        },
    )
    assert rsvp_res.status_code == 201
    assert rsvp_res.get_json()["rsvp_confirmed"] == 2

    upd_res = client.put(
        f"/api/events/{ev_id}",
        json={"status": "Kutlamaya Hazır", "venue_name": "Grand Teras Balo"},
    )
    assert upd_res.status_code == 200
    assert upd_res.get_json()["status"] == "Kutlamaya Hazır"

    assert client.delete(f"/api/events/{ev_id}").status_code == 200
    assert client.get(f"/api/events/{code}").status_code == 404


def test_hamza_admin_login_badge_and_member_registration(client):
    # Başlangıçta giriş yapılmamış olmalı ve yönetim kapalı olmalı
    assert client.get("/hesabim").status_code == 302
    assert client.get("/yonetim").status_code == 302

    # Kurucu yönetici girişi (hamzamtl29@gmail.com / Hamza646)
    login_res = client.post(
        "/api/auth/login",
        json={"identifier": "hamzamtl29@gmail.com", "password": "Hamza646"},
    )
    assert login_res.status_code == 200
    user = login_res.get_json()["user"]
    assert user["is_admin"] is True
    assert user["email"] == "hamzamtl29@gmail.com"
    assert "Kurucu" in user["role_title"]

    # Ana sayfa, yönetim ve hesabım sayfalarında YÖNETİCİ rozeti görünmeli
    home_html = client.get("/").get_data(as_text=True)
    assert "YÖNETİCİ" in home_html
    assert 'href="/yonetim"' in home_html

    acc_res = client.get("/hesabim")
    assert acc_res.status_code == 200
    assert "KURUCU YÖNETİCİ HESABI" in acc_res.get_data(as_text=True)

    dash_res = client.get("/yonetim")
    assert dash_res.status_code == 200
    assert "Yönetici Oturumu Aktif:" in dash_res.get_data(as_text=True)

    # Çıkış ve yeni üye kaydı testi
    client.get("/cikis")
    reg_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Zeynep Kaya",
            "username": "zeynepk",
            "email": "zeynep@ornek.com",
            "phone": "0533 111 22 33",
            "password": "sifre123",
        },
    )
    assert reg_res.status_code == 201
    reg_user = reg_res.get_json()["user"]
    assert reg_user["is_admin"] is False
    assert reg_user["role"] == "member"


def test_digital_wedding_invitation_save_and_load(client):
    res = client.post(
        "/api/wedding-invitations",
        json={
            "bride_name": "Elif",
            "groom_name": "Kaan",
            "wedding_date_text": "12 Eylül 2027 • Saat 20:00",
            "venue_name": "Bosphorus Kır & Balo Bahçesi",
            "message_text": "Mutluluğumuza ortak olmanız dileğiyle.",
            "theme_key": "burgundy",
            "visual_key": "rings",
        },
    )
    assert res.status_code == 201
    created = res.get_json()
    code = created["invite_code"]
    assert code.startswith("DUGUN-")

    fetched = client.get(f"/api/wedding-invitations/{code}")
    assert fetched.status_code == 200
    assert fetched.get_json()["bride_name"] == "Elif"

    page_res = client.get(f"/davetiye?dugun={code}")
    assert page_res.status_code == 200
    assert "Elif" in page_res.get_data(as_text=True)
    assert "Kaan" in page_res.get_data(as_text=True)


def test_logged_in_user_personal_orders_tickets_rsvps_and_dark_mode(client):
    # Tema butonu tüm sayfalarda bulunmalı
    home_html = client.get("/").get_data(as_text=True)
    assert "themeToggleBtn" in home_html
    assert "Koyu Mod" in home_html

    # Yeni üye kaydı ve otomatik giriş
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Caner Aydın",
            "username": "caneraydin",
            "email": "caner@ornek.com",
            "phone": "0532 999 88 77",
            "password": "caner123",
        },
    )
    assert reg.status_code == 201

    # 1. Üye kendi organizasyon siparişini oluşturur ve düzenler
    ord_res = client.post(
        "/api/events",
        json={
            "title": "Caner & Buse Nişan Merasimi",
            "category_slug": "dugun-nisan",
            "package_id": 3,
            "organizer_name": "Caner Aydın",
            "organizer_email": "caner@ornek.com",
            "organizer_phone": "0532 999 88 77",
            "event_date": "2027-09-20",
            "venue_name": "Butik Avlu",
            "guest_capacity": 100,
            "addons": [],
        },
    )
    assert ord_res.status_code == 201
    order = ord_res.get_json()
    old_budget = order["estimated_budget"]

    upd_ord = client.put(
        f"/api/my/orders/{order['id']}",
        json={"guest_capacity": 180, "venue_name": "Kemerli Bordo Salon", "notes": "Özel menü"},
    )
    assert upd_ord.status_code == 200
    assert upd_ord.get_json()["guest_capacity"] == 180
    assert upd_ord.get_json()["estimated_budget"] > old_budget

    # 2. Üye aktif bir etkinliğe dijital QR bilet alır ve düzenler
    tk_res = client.post(
        "/api/my/tickets",
        json={
            "event_code": "AHM-204",
            "ticket_tier": "VIP Protokol & Sahne Önü",
            "holder_name": "Caner Aydın",
            "seat_count": 2,
            "seat_note": "Ön sıra",
        },
    )
    assert tk_res.status_code == 201
    ticket = tk_res.get_json()
    assert ticket["ticket_code"].startswith("BLT-")
    assert ticket["total_price"] == 2500

    upd_tk = client.put(
        f"/api/my/tickets/{ticket['id']}",
        json={"seat_count": 4, "seat_note": "Aile masası"},
    )
    assert upd_tk.status_code == 200
    assert upd_tk.get_json()["total_price"] == 5000

    # 3. Üye kendi dijital düğün davetiyesini kaydeder ve Hesabım'dan düzenler
    wed_res = client.post(
        "/api/wedding-invitations",
        json={"bride_name": "Buse", "groom_name": "Caner"},
    )
    assert wed_res.status_code == 201
    wed = wed_res.get_json()

    upd_wed = client.put(
        f"/api/my/wedding-invitations/{wed['id']}",
        json={"bride_name": "Buse Nur", "groom_name": "Caner", "theme_key": "burgundy"},
    )
    assert upd_wed.status_code == 200
    assert upd_wed.get_json()["bride_name"] == "Buse Nur"

    # Hesabım sayfasında ve üst profil açılır bölmesinde tüm kişisel bölümler görünmeli
    acc_html = client.get("/hesabim").get_data(as_text=True)
    assert "Siparişlerim &amp; Düzenleme" in acc_html
    assert "Biletlerim &amp; Davet Katılımlarım" in acc_html
    assert ticket["ticket_code"] in acc_html
    assert "Buse Nur" in acc_html
    # Üst profil bölmesinde telefon, e-posta ve alınanlar alt alta yer almalı, ama normal üyede Yönetim olmamalı
    assert "caner@ornek.com" in acc_html
    assert "0532 999 88 77" in acc_html
    assert "Dijital Düğün Davetiyesi" in acc_html
    assert 'href="/yonetim"' not in acc_html


def test_first_login_top_wheel_discount_and_shared_wedding_page(client):
    # Yeni üye açıp giriş yapınca üstte ilk giriş çark uyarısı ve üst bölge çark butonu gelmeli
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Selim Kara",
            "email": "selim@ornek.com",
            "phone": "0544 111 22 33",
            "password": "selim123",
        },
    )
    assert reg.status_code == 201
    home_logged = client.get("/").get_data(as_text=True)
    assert "topWheelAlertBar" in home_logged
    assert "topWheelTriggerBtn" in home_logged

    # Çark çevrildiğinde %50'yi geçmeyen bir indirim vermeli ve ikinci kez çevrilememeli
    spin_res = client.post("/api/my/spin-wheel")
    assert spin_res.status_code == 200
    spin_data = spin_res.get_json()
    pct = spin_data["discount_percent"]
    assert 10 <= pct <= 50
    assert client.post("/api/my/spin-wheel").status_code == 400

    # İlk sipariş bütçe hesaplamasında çark indirimi otomatik düşmeli
    quote = client.post(
        "/api/calculate-quote",
        json={"base_price": 100000, "per_guest_price": 500, "guest_capacity": 100, "addons": []},
    ).get_json()
    assert quote["first_order_discount_pct"] == pct
    assert quote["first_order_discount"] == int(round(150000 * pct / 100.0))

    # İlk siparişi oluşturduktan sonra kupon kullanılmış olmalı (ikinci siparişte tekrar düşmemeli)
    ev1 = client.post(
        "/api/events",
        json={
            "title": "Selim İlk Sipariş",
            "category_slug": "dugun-nisan",
            "organizer_name": "Selim Kara",
            "organizer_email": "selim@ornek.com",
            "guest_capacity": 100,
        },
    )
    assert ev1.status_code == 201
    quote_after = client.post(
        "/api/calculate-quote",
        json={"base_price": 100000, "per_guest_price": 500, "guest_capacity": 100, "addons": []},
    ).get_json()
    assert quote_after["first_order_discount"] == 0

    # Ana sayfa davetiye linki (/?davet=DUGUN-204) girildiği anda sadece davetiyeyi göstermeli (menü ve yanıt formu olmadan!)
    guest_page = client.get("/?davet=DUGUN-204")
    assert guest_page.status_code == 200
    g_html = guest_page.get_data(as_text=True)
    assert "pure-invitation-screen" in g_html
    assert "guest-letter-stage" in g_html
    assert "Hayatımızın en mutlu gününü sevdiklerimizle paylaşmaktan onur duyarız." in g_html
    assert "Fiyat &amp; Kişi Hesapla" not in g_html
    assert "Yanıtımı Gönder" not in g_html
    assert "Katılım Bildir" not in g_html

    # Eski /d/DUGUN-204 linki de ana sayfadaki /?davet=DUGUN-204 adresine yönlendirmeli
    old_link = client.get("/d/DUGUN-204")
    assert old_link.status_code == 302
    assert "davet=DUGUN-204" in old_link.headers["Location"]

    og_img = client.get("/api/envelope-preview/DUGUN-204.png")
    assert og_img.status_code == 200
    assert og_img.mimetype == "image/png"

    rsvp_w = client.post(
        "/api/wedding-invitations/DUGUN-204/rsvp",
        json={"guest_name": "Ahmet Yılmaz ve Ailesi", "attendee_count": 3, "wish_note": "Mutluluklar!"},
    )
    assert rsvp_w.status_code == 201
    assert rsvp_w.get_json()["total_attending"] >= 3

    qr_res = client.get("/api/qr?data=https://ahmorganizasyon.local/d/DUGUN-204")
    assert qr_res.status_code == 200
    assert qr_res.mimetype == "image/png"
