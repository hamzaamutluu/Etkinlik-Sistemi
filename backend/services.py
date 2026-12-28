"""
AhmOrganizasyon - İş Mantığı, Algoritmik Teklif Hesaplama ve CRUD Servis Katmanı.
"""

import json
import random
import re
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional
from werkzeug.security import check_password_hash, generate_password_hash

from backend.database import get_connection

ADDON_CATALOG: Dict[str, int] = {
    "Bordo & Kırık Beyaz Çiçek/Sahne": 28000,
    "Mühürlü & QR Dijital Davetiye": 14500,
    "4K Canlı Yayın & Reji": 32000,
    "Özel İkram & Tasarım Pasta": 24000,
    "Simultane Tercüme & Ses": 26000,
    "Profesyonel Fotoğraf & Drone": 19500,
}

VALID_STATUSES = {"Planlamada", "Mekan Onaylı", "Kutlamaya Hazır", "Tamamlandı", "İptal Edildi"}

TICKET_TIERS: Dict[str, int] = {
    "VIP Protokol & Sahne Önü": 1250,
    "Standart Etkinlik Bileti": 650,
    "Özel Davetli Giriş Kartı (Ücretsiz / LCV)": 0,
}

# İlk girişe & ilk alışverişe özel çark dilimleri (Maksimum %50!)
WHEEL_SLICES: List[Dict[str, Any]] = [
    {"label": "%10 İndirim", "percent": 10},
    {"label": "%25 İndirim", "percent": 25},
    {"label": "%15 İndirim", "percent": 15},
    {"label": "%50 BÜYÜK ÖDÜL", "percent": 50},
    {"label": "%20 İndirim", "percent": 20},
    {"label": "%35 İndirim", "percent": 35},
]


def calculate_event_quote(
    base_price: int,
    per_guest_price: int,
    guest_capacity: int,
    addons: List[str],
    table_size: int = 10,
    first_order_discount_pct: int = 0,
) -> Dict[str, Any]:
    """
    Etkinlik bütçe, kişi başı maliyet, masa, servis ekibi ve ilk alışveriş çark indirimi hesaplama algoritması.
    """
    guests = max(2, min(5000, int(guest_capacity)))
    guest_cost = guests * int(per_guest_price)

    # 300+ kişilik büyük ölçekli organizasyonlarda kişi başı %10 ölçek avantajı
    volume_discount = int(guest_cost * 0.10) if guests >= 300 else 0

    addon_items = []
    addons_total = 0
    for name in addons:
        price = ADDON_CATALOG.get(name, 15000)
        addons_total += price
        addon_items.append({"name": name, "price": price})

    subtotal = int(base_price) + guest_cost - volume_discount + addons_total
    safe_pct = max(0, min(50, int(first_order_discount_pct or 0)))
    first_order_discount = int(round(subtotal * safe_pct / 100.0)) if safe_pct > 0 else 0
    total_budget = max(0, subtotal - first_order_discount)

    tsize = max(4, int(table_size or 10))
    required_tables = (guests + tsize - 1) // tsize
    waiters = max(2, (guests + 14) // 15)
    coordinators = max(1, (guests + 149) // 150)
    per_person_avg = round(total_budget / guests)

    return {
        "base_price": int(base_price),
        "guest_capacity": guests,
        "guest_cost": guest_cost,
        "volume_discount": volume_discount,
        "addons": addon_items,
        "addons_total": addons_total,
        "subtotal_before_wheel": subtotal,
        "first_order_discount_pct": safe_pct,
        "first_order_discount": first_order_discount,
        "estimated_budget": total_budget,
        "per_person_average": per_person_avg,
        "table_size": tsize,
        "required_tables": required_tables,
        "waiters_count": waiters,
        "coordinators_count": coordinators,
    }


def list_categories(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT c.*, COUNT(p.id) AS package_count
            FROM categories c
            LEFT JOIN packages p ON p.category_id = c.id
            GROUP BY c.id
            ORDER BY c.id ASC
            """
        ).fetchall()
        result = []
        for r in rows:
            item = dict(r)
            item["examples"] = json.loads(item.pop("examples_json"))
            result.append(item)
        return result


def get_category_by_slug(slug: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    for cat in list_categories(db_path):
        if cat["slug"] == slug:
            return cat
    return None


def list_packages(category_slug: Optional[str] = None, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        query = """
            SELECT p.*, c.slug AS category_slug, c.title AS category_title
            FROM packages p
            JOIN categories c ON c.id = p.category_id
        """
        params: List[Any] = []
        if category_slug and category_slug != "all":
            query += " WHERE c.slug = ?"
            params.append(category_slug)
        query += " ORDER BY p.id ASC"

        rows = conn.execute(query, params).fetchall()
        result = []
        for r in rows:
            item = dict(r)
            item["features"] = json.loads(item.pop("features_json"))
            result.append(item)
        return result


def list_events(
    category_slug: Optional[str] = None,
    status: Optional[str] = None,
    search_query: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        query = """
            SELECT e.*, c.slug AS category_slug, c.title AS category_title,
                   COALESCE(p.name, 'Özel Konsept') AS package_name
            FROM events e
            JOIN categories c ON c.id = e.category_id
            LEFT JOIN packages p ON p.id = e.package_id
            WHERE 1=1
        """
        params: List[Any] = []
        if category_slug and category_slug != "all":
            query += " AND c.slug = ?"
            params.append(category_slug)
        if status and status != "all":
            query += " AND e.status = ?"
            params.append(status)
        if search_query:
            like_term = f"%{search_query.strip()}%"
            query += " AND (e.event_code LIKE ? OR e.title LIKE ? OR e.venue_name LIKE ? OR e.organizer_name LIKE ?)"
            params.extend([like_term, like_term, like_term, like_term])

        query += " ORDER BY e.id DESC"
        rows = conn.execute(query, params).fetchall()
        return [_serialize_event(r) for r in rows]


def get_event_by_code(event_code: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    code = event_code.strip().upper()
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT e.*, c.slug AS category_slug, c.title AS category_title,
                   COALESCE(p.name, 'Özel Konsept') AS package_name
            FROM events e
            JOIN categories c ON c.id = e.category_id
            LEFT JOIN packages p ON p.id = e.package_id
            WHERE UPPER(e.event_code) = ?
            """,
            (code,),
        ).fetchone()
        if not row:
            return None
        event_dict = _serialize_event(row)
        guests = conn.execute(
            "SELECT * FROM rsvp_guests WHERE event_id = ? ORDER BY id DESC",
            (event_dict["id"],),
        ).fetchall()
        event_dict["guests"] = [dict(g) for g in guests]
        return event_dict


def create_event(
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
    user_id: Optional[int] = None,
) -> Dict[str, Any]:
    title = str(payload.get("title", "")).strip()
    organizer_name = str(payload.get("organizer_name", "")).strip()
    if not title or not organizer_name:
        raise ValueError("Etkinlik başlığı ve organizasyon sahibi adı zorunludur.")

    organizer_email = str(payload.get("organizer_email", "iletisim@ahmorganizasyon.com")).strip()
    organizer_phone = str(payload.get("organizer_phone", "0532 000 00 00")).strip()
    event_date = str(payload.get("event_date", "2027-09-15")).strip()
    guest_capacity = max(2, int(payload.get("guest_capacity", 150)))
    addons = payload.get("addons", [])
    if not isinstance(addons, list):
        addons = []
    notes = str(payload.get("notes", "")).strip()

    with get_connection(db_path) as conn:
        category_id = payload.get("category_id")
        category_slug = payload.get("category_slug")
        if category_slug and not category_id:
            cat_row = conn.execute("SELECT id FROM categories WHERE slug = ?", (category_slug,)).fetchone()
            if cat_row:
                category_id = cat_row["id"]
        category_id = int(category_id or 1)

        package_id = payload.get("package_id")
        base_price, per_guest_price = 75000, 650
        default_venue = "Ahm İmza Etkinlik & Kongre Salonu"

        if package_id:
            pkg_row = conn.execute("SELECT * FROM packages WHERE id = ?", (int(package_id),)).fetchone()
            if pkg_row:
                package_id = pkg_row["id"]
                category_id = pkg_row["category_id"]
                base_price = pkg_row["base_price"]
                per_guest_price = pkg_row["per_guest_price"]
                default_venue = pkg_row["venue_type"]
            else:
                package_id = None

        venue_name = str(payload.get("venue_name", "")).strip() or default_venue
        wheel_pct = 0
        if user_id:
            u_row = conn.execute(
                "SELECT wheel_spun, discount_percent, discount_used FROM users WHERE id = ?",
                (int(user_id),),
            ).fetchone()
            if u_row and u_row["wheel_spun"] and u_row["discount_percent"] > 0 and not u_row["discount_used"]:
                wheel_pct = min(50, int(u_row["discount_percent"]))

        quote = calculate_event_quote(
            base_price,
            per_guest_price,
            guest_capacity,
            addons,
            first_order_discount_pct=wheel_pct,
        )
        event_code = _generate_unique_code(conn)

        if user_id and wheel_pct > 0:
            conn.execute("UPDATE users SET discount_used = 1 WHERE id = ?", (int(user_id),))

        cursor = conn.execute(
            """
            INSERT INTO events (
                event_code, title, category_id, package_id,
                organizer_name, organizer_email, organizer_phone,
                event_date, venue_name, guest_capacity, rsvp_confirmed,
                estimated_budget, addons_json, notes, status, created_by_user_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_code,
                title,
                category_id,
                package_id,
                organizer_name,
                organizer_email,
                organizer_phone,
                event_date,
                venue_name,
                guest_capacity,
                0,
                quote["estimated_budget"],
                json.dumps(addons, ensure_ascii=False),
                notes,
                "Planlamada",
                user_id,
            ),
        )
        conn.commit()
        new_row = conn.execute(
            """
            SELECT e.*, c.slug AS category_slug, c.title AS category_title,
                   COALESCE(p.name, 'Özel Konsept') AS package_name
            FROM events e
            JOIN categories c ON c.id = e.category_id
            LEFT JOIN packages p ON p.id = e.package_id
            WHERE e.id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()
        return _serialize_event(new_row)


def update_event(event_id: int, payload: Dict[str, Any], db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        if not existing:
            return None

        title = str(payload.get("title", existing["title"])).strip() or existing["title"]
        venue_name = str(payload.get("venue_name", existing["venue_name"])).strip() or existing["venue_name"]
        event_date = str(payload.get("event_date", existing["event_date"])).strip() or existing["event_date"]
        guest_capacity = max(10, int(payload.get("guest_capacity", existing["guest_capacity"])))
        rsvp_confirmed = max(0, int(payload.get("rsvp_confirmed", existing["rsvp_confirmed"])))
        notes = str(payload.get("notes", existing["notes"])).strip()
        status = str(payload.get("status", existing["status"])).strip()
        if status not in VALID_STATUSES:
            status = existing["status"]

        conn.execute(
            """
            UPDATE events
            SET title = ?, venue_name = ?, event_date = ?,
                guest_capacity = ?, rsvp_confirmed = ?, notes = ?, status = ?
            WHERE id = ?
            """,
            (title, venue_name, event_date, guest_capacity, rsvp_confirmed, notes, status, event_id),
        )
        conn.commit()

        updated = conn.execute(
            """
            SELECT e.*, c.slug AS category_slug, c.title AS category_title,
                   COALESCE(p.name, 'Özel Konsept') AS package_name
            FROM events e
            JOIN categories c ON c.id = e.category_id
            LEFT JOIN packages p ON p.id = e.package_id
            WHERE e.id = ?
            """,
            (event_id,),
        ).fetchone()
        return _serialize_event(updated)


def delete_event(event_id: int, db_path: Optional[Path] = None) -> bool:
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
        conn.commit()
        return cursor.rowcount > 0


def add_rsvp_guest(
    event_code: str,
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
    user_id: Optional[int] = None,
) -> Dict[str, Any]:
    full_name = str(payload.get("full_name", "")).strip()
    if not full_name:
        raise ValueError("Katılımcı adı ve soyadı zorunludur.")
    email = str(payload.get("email", "davetli@ornek.com")).strip()
    attendee_count = max(1, min(20, int(payload.get("attendee_count", 1))))
    attendance_status = str(payload.get("attendance_status", "Katılıyor")).strip()
    note = str(payload.get("note", "")).strip()

    with get_connection(db_path) as conn:
        ev = conn.execute("SELECT * FROM events WHERE UPPER(event_code) = ?", (event_code.strip().upper(),)).fetchone()
        if not ev:
            raise LookupError("Etkinlik kodu bulunamadı.")

        conn.execute(
            """
            INSERT INTO rsvp_guests (event_id, full_name, email, attendee_count, attendance_status, note, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (ev["id"], full_name, email, attendee_count, attendance_status, note, user_id),
        )

        if attendance_status == "Katılıyor":
            new_rsvp = min(ev["guest_capacity"], ev["rsvp_confirmed"] + attendee_count)
            conn.execute("UPDATE events SET rsvp_confirmed = ? WHERE id = ?", (new_rsvp, ev["id"]))

        conn.commit()
    return get_event_by_code(event_code, db_path)


def get_platform_overview(db_path: Optional[Path] = None) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        totals = conn.execute(
            """
            SELECT COUNT(*) AS total_events,
                   COALESCE(SUM(guest_capacity), 0) AS total_capacity,
                   COALESCE(SUM(rsvp_confirmed), 0) AS total_rsvp,
                   COALESCE(SUM(estimated_budget), 0) AS total_budget
            FROM events
            """
        ).fetchone()
        cat_counts = conn.execute(
            """
            SELECT c.title, c.slug, COUNT(e.id) AS event_count
            FROM categories c
            LEFT JOIN events e ON e.category_id = c.id
            GROUP BY c.id
            ORDER BY c.id ASC
            """
        ).fetchall()
        return {
            "total_events": totals["total_events"],
            "total_capacity": totals["total_capacity"],
            "total_rsvp": totals["total_rsvp"],
            "total_budget": totals["total_budget"],
            "categories_breakdown": [dict(r) for r in cat_counts],
            "addon_catalog": ADDON_CATALOG,
        }


def _generate_unique_code(conn: sqlite3.Connection) -> str:
    for _ in range(50):
        code = f"AHM-{random.randint(700, 999)}"
        exists = conn.execute("SELECT 1 FROM events WHERE event_code = ?", (code,)).fetchone()
        if not exists:
            return code
    return f"AHM-{random.randint(1000, 9999)}"


def _serialize_event(row: sqlite3.Row) -> Dict[str, Any]:
    item = dict(row)
    item["addons"] = json.loads(item.pop("addons_json", "[]"))
    return item


# ------------------- USER AUTH & ADMIN ACCOUNT SERVICES -------------------
def _serialize_user(row: sqlite3.Row) -> Dict[str, Any]:
    keys = row.keys()
    wheel_spun = bool(row["wheel_spun"]) if "wheel_spun" in keys else False
    discount_pct = int(row["discount_percent"]) if "discount_percent" in keys else 0
    discount_code = str(row["discount_code"]) if "discount_code" in keys else ""
    discount_used = bool(row["discount_used"]) if "discount_used" in keys else False
    return {
        "id": row["id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "email": row["email"],
        "phone": row["phone"],
        "role": row["role"],
        "role_title": row["role_title"],
        "is_admin": row["role"] == "admin",
        "wheel_spun": wheel_spun,
        "discount_percent": discount_pct,
        "discount_code": discount_code,
        "discount_used": discount_used,
        "has_active_discount": wheel_spun and discount_pct > 0 and not discount_used,
        "created_at": row["created_at"],
    }


def spin_first_login_wheel(user_id: int, db_path: Optional[Path] = None) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (int(user_id),)).fetchone()
        if not row:
            raise LookupError("Kullanıcı bulunamadı.")
        if row["wheel_spun"]:
            raise ValueError("İlk giriş indirim çarkı hakkınızı daha önce kullandınız.")

        win_idx = random.randrange(len(WHEEL_SLICES))
        chosen = WHEEL_SLICES[win_idx]
        pct = min(50, int(chosen["percent"]))
        code = f"ILKGIRIS{pct}"

        conn.execute(
            """
            UPDATE users
            SET wheel_spun = 1, discount_percent = ?, discount_code = ?, discount_used = 0
            WHERE id = ?
            """,
            (pct, code, int(user_id)),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM users WHERE id = ?", (int(user_id),)).fetchone()
        return {
            "slice_index": win_idx,
            "discount_percent": pct,
            "discount_code": code,
            "label": chosen["label"],
            "user": _serialize_user(updated),
        }


def get_user_profile_dropdown_items(user: Dict[str, Any], db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """
    Profile basınca iletişim bilgilerinin altında alt alta sıralanacak alınan/oluşturulan tüm hizmetler.
    """
    items: List[Dict[str, Any]] = []
    uid = int(user["id"])
    uemail = str(user.get("email") or "")

    for w in list_user_wedding_invitations(uid, db_path):
        items.append({
            "kind": "Dijital Düğün Davetiyesi",
            "icon": "💌",
            "title": f"{w['bride_name']} ♥ {w['groom_name']} Düğün Davetiyesi",
            "meta": f"{w['invite_code']} • {w['wedding_date_text']}",
            "url": f"/?davet={w['invite_code']}",
            "action_label": "Davetiyeyi Aç",
        })

    for o in list_user_orders(uid, uemail, db_path):
        items.append({
            "kind": f"Organizasyon Siparişi ({o['category_title']})",
            "icon": "🏛️",
            "title": o["title"],
            "meta": f"{o['event_code']} • {o['guest_capacity']} Kişi • {o['status']}",
            "url": "/hesabim?sekme=siparisler",
            "action_label": "Düzenle",
        })

    for t in list_user_tickets(uid, db_path):
        items.append({
            "kind": "Etkinlik Bileti",
            "icon": "🎟️",
            "title": f"{t['event_title']} ({t['seat_count']} Kişilik)",
            "meta": f"{t['ticket_code']} • {t['ticket_tier']}",
            "url": "/hesabim?sekme=biletler",
            "action_label": "Biletim",
        })

    for r in list_user_rsvps(uid, uemail, db_path):
        items.append({
            "kind": "LCV Davet Katılımı",
            "icon": "📋",
            "title": r["event_title"],
            "meta": f"{r['event_code']} • {r['attendee_count']} Kişi ({r['attendance_status']})",
            "url": "/hesabim?sekme=biletler",
            "action_label": "Detay",
        })

    return items


def authenticate_user(
    identifier: str,
    password: str,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    ident = str(identifier or "").strip().lower()
    pwd = str(password or "")
    if not ident or not pwd:
        return None

    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT * FROM users
            WHERE LOWER(username) = ? OR LOWER(email) = ?
            LIMIT 1
            """,
            (ident, ident),
        ).fetchone()
        if not row:
            return None
        if not check_password_hash(row["password_hash"], pwd):
            return None
        return _serialize_user(row)


def get_user_by_id(user_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (int(user_id),)).fetchone()
        return _serialize_user(row) if row else None


def register_user(payload: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    full_name = str(payload.get("full_name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    raw_username = str(payload.get("username", "")).strip().lower()
    phone = str(payload.get("phone", "")).strip()
    password = str(payload.get("password", ""))

    if not full_name:
        raise ValueError("Ad Soyad alanı zorunludur.")
    if not email or "@" not in email:
        raise ValueError("Geçerli bir e-posta adresi giriniz.")
    if len(password) < 4:
        raise ValueError("Şifreniz en az 4 karakter olmalıdır.")

    base_user = re.sub(r"[^a-z0-9_.-]", "", raw_username or email.split("@")[0]) or "uye"

    with get_connection(db_path) as conn:
        if conn.execute("SELECT 1 FROM users WHERE LOWER(email) = ?", (email,)).fetchone():
            raise ValueError("Bu e-posta adresi ile kayıtlı bir hesap zaten mevcut.")

        username = base_user
        if raw_username:
            if conn.execute("SELECT 1 FROM users WHERE LOWER(username) = ?", (username,)).fetchone():
                raise ValueError("Bu kullanıcı adı zaten kullanılıyor. Başka bir kullanıcı adı seçiniz.")
        else:
            suffix = 1
            while conn.execute("SELECT 1 FROM users WHERE LOWER(username) = ?", (username,)).fetchone():
                suffix += 1
                username = f"{base_user}{suffix}"

        cursor = conn.execute(
            """
            INSERT INTO users (username, full_name, email, phone, password_hash, role, role_title)
            VALUES (?, ?, ?, ?, ?, 'member', 'Kayıtlı Üye')
            """,
            (username, full_name, email, phone, generate_password_hash(password)),
        )
        conn.commit()
        new_user = conn.execute("SELECT * FROM users WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return _serialize_user(new_user)


def update_user_profile(
    user_id: int,
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM users WHERE id = ?", (int(user_id),)).fetchone()
        if not existing:
            raise LookupError("Kullanıcı bulunamadı.")

        full_name = str(payload.get("full_name", existing["full_name"])).strip() or existing["full_name"]
        username = str(payload.get("username", existing["username"])).strip().lower() or existing["username"]
        email = str(payload.get("email", existing["email"])).strip().lower() or existing["email"]
        phone = str(payload.get("phone", existing["phone"])).strip()
        new_password = str(payload.get("new_password", "")).strip()

        if "@" not in email:
            raise ValueError("Geçerli bir e-posta adresi giriniz.")

        dup_email = conn.execute(
            "SELECT 1 FROM users WHERE LOWER(email) = ? AND id != ?",
            (email, int(user_id)),
        ).fetchone()
        if dup_email:
            raise ValueError("Bu e-posta adresi başka bir hesap tarafından kullanılıyor.")

        dup_user = conn.execute(
            "SELECT 1 FROM users WHERE LOWER(username) = ? AND id != ?",
            (username, int(user_id)),
        ).fetchone()
        if dup_user:
            raise ValueError("Bu kullanıcı adı başka bir hesap tarafından kullanılıyor.")

        pwd_hash = existing["password_hash"]
        if new_password:
            if len(new_password) < 4:
                raise ValueError("Yeni şifreniz en az 4 karakter olmalıdır.")
            pwd_hash = generate_password_hash(new_password)

        conn.execute(
            """
            UPDATE users
            SET full_name = ?, username = ?, email = ?, phone = ?, password_hash = ?
            WHERE id = ?
            """,
            (full_name, username, email, phone, pwd_hash, int(user_id)),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM users WHERE id = ?", (int(user_id),)).fetchone()
        return _serialize_user(updated)


def list_users(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM users ORDER BY CASE WHEN role = 'admin' THEN 0 ELSE 1 END, id DESC"
        ).fetchall()
        return [_serialize_user(r) for r in rows]


# ------------------- DIGITAL WEDDING INVITATION SERVICES -------------------
VALID_WEDDING_THEMES = {"ivory", "burgundy", "champagne"}
VALID_WEDDING_VISUALS = {"wedding", "rings", "ballroom", "minimal"}


def create_wedding_invitation(
    payload: Dict[str, Any],
    user_id: Optional[int] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    bride_name = str(payload.get("bride_name", "")).strip()
    groom_name = str(payload.get("groom_name", "")).strip()
    if not bride_name or not groom_name:
        raise ValueError("Lütfen gelin ve damat isimlerini giriniz.")

    wedding_date_text = str(payload.get("wedding_date_text", "")).strip() or "24 Ağustos 2027 • Saat 19:30"
    venue_name = str(payload.get("venue_name", "")).strip() or "Tarihi Kemerli Bordo Düğün Salonu"
    message_text = (
        str(payload.get("message_text", "")).strip()
        or "Hayatımızın en mutlu gününü sevdiklerimizle paylaşmaktan onur duyarız."
    )
    theme_key = str(payload.get("theme_key", "ivory")).strip()
    if theme_key not in VALID_WEDDING_THEMES:
        theme_key = "ivory"
    visual_key = str(payload.get("visual_key", "wedding")).strip()
    if visual_key not in VALID_WEDDING_VISUALS:
        visual_key = "wedding"

    with get_connection(db_path) as conn:
        invite_code = f"DUGUN-{random.randint(300, 999)}"
        while conn.execute("SELECT 1 FROM wedding_invitations WHERE invite_code = ?", (invite_code,)).fetchone():
            invite_code = f"DUGUN-{random.randint(1000, 9999)}"

        cursor = conn.execute(
            """
            INSERT INTO wedding_invitations (
                invite_code, bride_name, groom_name, wedding_date_text,
                venue_name, message_text, theme_key, visual_key, created_by_user_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                invite_code,
                bride_name,
                groom_name,
                wedding_date_text,
                venue_name,
                message_text,
                theme_key,
                visual_key,
                user_id,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM wedding_invitations WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)


def get_wedding_invitation_by_code(
    invite_code: str,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    code = str(invite_code or "").strip().upper()
    if not code:
        return None
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM wedding_invitations WHERE UPPER(invite_code) = ?",
            (code,),
        ).fetchone()
        if not row:
            return None
        inv = dict(row)
        rsvps = conn.execute(
            "SELECT * FROM wedding_rsvps WHERE invitation_id = ? ORDER BY id DESC",
            (inv["id"],),
        ).fetchall()
        inv["rsvps"] = [dict(r) for r in rsvps]
        inv["total_attending"] = sum(
            int(r["attendee_count"]) for r in rsvps if r["attendance_status"] == "Katılıyor"
        )
        return inv


def add_wedding_guest_rsvp(
    invite_code: str,
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    guest_name = str(payload.get("guest_name", "")).strip()
    if not guest_name:
        raise ValueError("Lütfen adınızı ve soyadınızı yazınız.")
    attendee_count = max(1, min(15, int(payload.get("attendee_count", 2))))
    attendance_status = str(payload.get("attendance_status", "Katılıyor")).strip()
    if attendance_status not in {"Katılıyor", "Katılamıyor"}:
        attendance_status = "Katılıyor"
    wish_note = str(payload.get("wish_note", "")).strip()

    with get_connection(db_path) as conn:
        inv = conn.execute(
            "SELECT id FROM wedding_invitations WHERE UPPER(invite_code) = ?",
            (str(invite_code or "").strip().upper(),),
        ).fetchone()
        if not inv:
            raise LookupError("Düğün davetiyesi bulunamadı.")
        conn.execute(
            """
            INSERT INTO wedding_rsvps (invitation_id, guest_name, attendee_count, attendance_status, wish_note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (inv["id"], guest_name, attendee_count, attendance_status, wish_note),
        )
        conn.commit()
    return get_wedding_invitation_by_code(invite_code, db_path)


def list_wedding_invitations(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM wedding_invitations ORDER BY id DESC LIMIT 12").fetchall()
        return [dict(r) for r in rows]


# ------------------- LOGGED-IN USER PERSONAL SECTIONS (ORDERS, TICKETS, RSVPS, INVITATIONS) -------------------
def list_user_orders(
    user_id: int,
    user_email: str,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT e.*, c.slug AS category_slug, c.title AS category_title,
                   COALESCE(p.name, 'Özel Konsept') AS package_name
            FROM events e
            JOIN categories c ON c.id = e.category_id
            LEFT JOIN packages p ON p.id = e.package_id
            WHERE e.created_by_user_id = ? OR LOWER(e.organizer_email) = LOWER(?)
            ORDER BY e.id DESC
            """,
            (int(user_id), str(user_email or "").strip()),
        ).fetchall()
        return [_serialize_event(r) for r in rows]


def _can_manage_order(user: Dict[str, Any], event_row: sqlite3.Row) -> bool:
    if user.get("is_admin"):
        return True
    if event_row["created_by_user_id"] and int(event_row["created_by_user_id"]) == int(user["id"]):
        return True
    if str(event_row["organizer_email"] or "").strip().lower() == str(user.get("email") or "").strip().lower():
        return True
    return False


def update_user_order(
    user: Dict[str, Any],
    event_id: int,
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM events WHERE id = ?", (int(event_id),)).fetchone()
        if not existing:
            raise LookupError("Sipariş bulunamadı.")
        if not _can_manage_order(user, existing):
            raise PermissionError("Bu siparişi düzenleme yetkiniz yok.")

        title = str(payload.get("title", existing["title"])).strip() or existing["title"]
        venue_name = str(payload.get("venue_name", existing["venue_name"])).strip() or existing["venue_name"]
        event_date = str(payload.get("event_date", existing["event_date"])).strip() or existing["event_date"]
        guest_capacity = max(2, min(5000, int(payload.get("guest_capacity", existing["guest_capacity"]))))
        notes = str(payload.get("notes", existing["notes"])).strip()
        status = str(payload.get("status", existing["status"])).strip()
        if status not in VALID_STATUSES:
            status = existing["status"]

        # Recalculate estimated budget if guest_capacity changed
        estimated_budget = existing["estimated_budget"]
        if guest_capacity != existing["guest_capacity"]:
            base_price, per_guest_price = 75000, 650
            if existing["package_id"]:
                pkg = conn.execute("SELECT * FROM packages WHERE id = ?", (existing["package_id"],)).fetchone()
                if pkg:
                    base_price = pkg["base_price"]
                    per_guest_price = pkg["per_guest_price"]
            addons = json.loads(existing["addons_json"] or "[]")
            estimated_budget = calculate_event_quote(base_price, per_guest_price, guest_capacity, addons)["estimated_budget"]

        conn.execute(
            """
            UPDATE events
            SET title = ?, venue_name = ?, event_date = ?,
                guest_capacity = ?, estimated_budget = ?, notes = ?, status = ?
            WHERE id = ?
            """,
            (title, venue_name, event_date, guest_capacity, estimated_budget, notes, status, int(event_id)),
        )
        conn.commit()
        updated = conn.execute(
            """
            SELECT e.*, c.slug AS category_slug, c.title AS category_title,
                   COALESCE(p.name, 'Özel Konsept') AS package_name
            FROM events e
            JOIN categories c ON c.id = e.category_id
            LEFT JOIN packages p ON p.id = e.package_id
            WHERE e.id = ?
            """,
            (int(event_id),),
        ).fetchone()
        return _serialize_event(updated)


def delete_user_order(user: Dict[str, Any], event_id: int, db_path: Optional[Path] = None) -> bool:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM events WHERE id = ?", (int(event_id),)).fetchone()
        if not existing:
            return False
        if not _can_manage_order(user, existing):
            raise PermissionError("Bu siparişi silme yetkiniz yok.")
        conn.execute("DELETE FROM events WHERE id = ?", (int(event_id),))
        conn.commit()
        return True


def list_user_tickets(user_id: int, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT t.*, e.event_code, e.title AS event_title, e.event_date, e.venue_name,
                   c.title AS category_title
            FROM user_tickets t
            JOIN events e ON e.id = t.event_id
            JOIN categories c ON c.id = e.category_id
            WHERE t.user_id = ?
            ORDER BY t.id DESC
            """,
            (int(user_id),),
        ).fetchall()
        return [dict(r) for r in rows]


def list_all_tickets(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT t.*, u.full_name AS account_name, u.username,
                   e.event_code, e.title AS event_title, e.event_date, e.venue_name
            FROM user_tickets t
            JOIN users u ON u.id = t.user_id
            JOIN events e ON e.id = t.event_id
            ORDER BY t.id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def create_user_ticket(
    user: Dict[str, Any],
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    event_code = str(payload.get("event_code", "")).strip().upper()
    event_id = payload.get("event_id")
    holder_name = str(payload.get("holder_name", user["full_name"])).strip() or user["full_name"]
    ticket_tier = str(payload.get("ticket_tier", "VIP Protokol & Sahne Önü")).strip()
    if ticket_tier not in TICKET_TIERS:
        ticket_tier = "VIP Protokol & Sahne Önü"
    seat_count = max(1, min(10, int(payload.get("seat_count", 2))))
    seat_note = str(payload.get("seat_note", "")).strip()
    unit_price = TICKET_TIERS[ticket_tier]
    total_price = unit_price * seat_count

    with get_connection(db_path) as conn:
        if event_id:
            ev = conn.execute("SELECT * FROM events WHERE id = ?", (int(event_id),)).fetchone()
        else:
            ev = conn.execute("SELECT * FROM events WHERE UPPER(event_code) = ?", (event_code,)).fetchone()
        if not ev:
            raise LookupError("Seçilen etkinlik bulunamadı.")

        ticket_code = f"BLT-{random.randint(1000, 9999)}"
        while conn.execute("SELECT 1 FROM user_tickets WHERE ticket_code = ?", (ticket_code,)).fetchone():
            ticket_code = f"BLT-{random.randint(1000, 9999)}"

        cur = conn.execute(
            """
            INSERT INTO user_tickets (
                ticket_code, user_id, event_id, holder_name,
                ticket_tier, seat_count, unit_price, total_price, seat_note, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif')
            """,
            (
                ticket_code,
                int(user["id"]),
                ev["id"],
                holder_name,
                ticket_tier,
                seat_count,
                unit_price,
                total_price,
                seat_note,
            ),
        )
        new_rsvp = min(ev["guest_capacity"], ev["rsvp_confirmed"] + seat_count)
        conn.execute("UPDATE events SET rsvp_confirmed = ? WHERE id = ?", (new_rsvp, ev["id"]))
        conn.commit()

        row = conn.execute(
            """
            SELECT t.*, e.event_code, e.title AS event_title, e.event_date, e.venue_name,
                   c.title AS category_title
            FROM user_tickets t
            JOIN events e ON e.id = t.event_id
            JOIN categories c ON c.id = e.category_id
            WHERE t.id = ?
            """,
            (cur.lastrowid,),
        ).fetchone()
        return dict(row)


def update_user_ticket(
    user: Dict[str, Any],
    ticket_id: int,
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM user_tickets WHERE id = ?", (int(ticket_id),)).fetchone()
        if not existing:
            raise LookupError("Bilet bulunamadı.")
        if not user.get("is_admin") and int(existing["user_id"]) != int(user["id"]):
            raise PermissionError("Bu bileti düzenleme yetkiniz yok.")

        holder_name = str(payload.get("holder_name", existing["holder_name"])).strip() or existing["holder_name"]
        ticket_tier = str(payload.get("ticket_tier", existing["ticket_tier"])).strip()
        if ticket_tier not in TICKET_TIERS:
            ticket_tier = existing["ticket_tier"]
        seat_count = max(1, min(10, int(payload.get("seat_count", existing["seat_count"]))))
        seat_note = str(payload.get("seat_note", existing["seat_note"])).strip()
        status = str(payload.get("status", existing["status"])).strip()
        if status not in {"Aktif", "İptal Edildi"}:
            status = existing["status"]

        unit_price = TICKET_TIERS.get(ticket_tier, existing["unit_price"])
        total_price = unit_price * seat_count

        conn.execute(
            """
            UPDATE user_tickets
            SET holder_name = ?, ticket_tier = ?, seat_count = ?,
                unit_price = ?, total_price = ?, seat_note = ?, status = ?
            WHERE id = ?
            """,
            (holder_name, ticket_tier, seat_count, unit_price, total_price, seat_note, status, int(ticket_id)),
        )
        conn.commit()
        row = conn.execute(
            """
            SELECT t.*, e.event_code, e.title AS event_title, e.event_date, e.venue_name,
                   c.title AS category_title
            FROM user_tickets t
            JOIN events e ON e.id = t.event_id
            JOIN categories c ON c.id = e.category_id
            WHERE t.id = ?
            """,
            (int(ticket_id),),
        ).fetchone()
        return dict(row)


def delete_user_ticket(user: Dict[str, Any], ticket_id: int, db_path: Optional[Path] = None) -> bool:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM user_tickets WHERE id = ?", (int(ticket_id),)).fetchone()
        if not existing:
            return False
        if not user.get("is_admin") and int(existing["user_id"]) != int(user["id"]):
            raise PermissionError("Bu bileti silme yetkiniz yok.")
        conn.execute("DELETE FROM user_tickets WHERE id = ?", (int(ticket_id),))
        conn.commit()
        return True


def list_user_rsvps(
    user_id: int,
    user_email: str,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT g.*, e.event_code, e.title AS event_title, e.event_date, e.venue_name
            FROM rsvp_guests g
            JOIN events e ON e.id = g.event_id
            WHERE g.user_id = ? OR LOWER(g.email) = LOWER(?)
            ORDER BY g.id DESC
            """,
            (int(user_id), str(user_email or "").strip()),
        ).fetchall()
        return [dict(r) for r in rows]


def update_user_rsvp(
    user: Dict[str, Any],
    rsvp_id: int,
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM rsvp_guests WHERE id = ?", (int(rsvp_id),)).fetchone()
        if not existing:
            raise LookupError("LCV kaydı bulunamadı.")
        owns = (
            user.get("is_admin")
            or (existing["user_id"] and int(existing["user_id"]) == int(user["id"]))
            or str(existing["email"] or "").strip().lower() == str(user.get("email") or "").strip().lower()
        )
        if not owns:
            raise PermissionError("Bu LCV kaydını düzenleme yetkiniz yok.")

        attendee_count = max(1, min(20, int(payload.get("attendee_count", existing["attendee_count"]))))
        attendance_status = str(payload.get("attendance_status", existing["attendance_status"])).strip()
        if attendance_status not in {"Katılıyor", "Katılamıyor"}:
            attendance_status = existing["attendance_status"]
        note = str(payload.get("note", existing["note"])).strip()

        conn.execute(
            """
            UPDATE rsvp_guests
            SET attendee_count = ?, attendance_status = ?, note = ?
            WHERE id = ?
            """,
            (attendee_count, attendance_status, note, int(rsvp_id)),
        )
        conn.commit()
        row = conn.execute(
            """
            SELECT g.*, e.event_code, e.title AS event_title, e.event_date, e.venue_name
            FROM rsvp_guests g
            JOIN events e ON e.id = g.event_id
            WHERE g.id = ?
            """,
            (int(rsvp_id),),
        ).fetchone()
        return dict(row)


def delete_user_rsvp(user: Dict[str, Any], rsvp_id: int, db_path: Optional[Path] = None) -> bool:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM rsvp_guests WHERE id = ?", (int(rsvp_id),)).fetchone()
        if not existing:
            return False
        owns = (
            user.get("is_admin")
            or (existing["user_id"] and int(existing["user_id"]) == int(user["id"]))
            or str(existing["email"] or "").strip().lower() == str(user.get("email") or "").strip().lower()
        )
        if not owns:
            raise PermissionError("Bu LCV kaydını silme yetkiniz yok.")
        conn.execute("DELETE FROM rsvp_guests WHERE id = ?", (int(rsvp_id),))
        conn.commit()
        return True


def list_user_wedding_invitations(user_id: int, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM wedding_invitations WHERE created_by_user_id = ? ORDER BY id DESC",
            (int(user_id),),
        ).fetchall()
        return [dict(r) for r in rows]


def update_user_wedding_invitation(
    user: Dict[str, Any],
    inv_id: int,
    payload: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM wedding_invitations WHERE id = ?", (int(inv_id),)).fetchone()
        if not existing:
            raise LookupError("Davetiye bulunamadı.")
        if not user.get("is_admin") and existing["created_by_user_id"] != int(user["id"]):
            raise PermissionError("Bu davetiyeyi düzenleme yetkiniz yok.")

        bride_name = str(payload.get("bride_name", existing["bride_name"])).strip() or existing["bride_name"]
        groom_name = str(payload.get("groom_name", existing["groom_name"])).strip() or existing["groom_name"]
        wedding_date_text = (
            str(payload.get("wedding_date_text", existing["wedding_date_text"])).strip()
            or existing["wedding_date_text"]
        )
        venue_name = str(payload.get("venue_name", existing["venue_name"])).strip() or existing["venue_name"]
        message_text = str(payload.get("message_text", existing["message_text"])).strip() or existing["message_text"]
        theme_key = str(payload.get("theme_key", existing["theme_key"])).strip()
        if theme_key not in VALID_WEDDING_THEMES:
            theme_key = existing["theme_key"]

        conn.execute(
            """
            UPDATE wedding_invitations
            SET bride_name = ?, groom_name = ?, wedding_date_text = ?,
                venue_name = ?, message_text = ?, theme_key = ?
            WHERE id = ?
            """,
            (bride_name, groom_name, wedding_date_text, venue_name, message_text, theme_key, int(inv_id)),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM wedding_invitations WHERE id = ?", (int(inv_id),)).fetchone()
        return dict(updated)


def delete_user_wedding_invitation(user: Dict[str, Any], inv_id: int, db_path: Optional[Path] = None) -> bool:
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM wedding_invitations WHERE id = ?", (int(inv_id),)).fetchone()
        if not existing:
            return False
        if not user.get("is_admin") and existing["created_by_user_id"] != int(user["id"]):
            raise PermissionError("Bu davetiyeyi silme yetkiniz yok.")
        conn.execute("DELETE FROM wedding_invitations WHERE id = ?", (int(inv_id),))
        conn.commit()
        return True
