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
