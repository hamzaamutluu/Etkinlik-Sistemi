"""
Hafta 5: SQLite Parametreli CRUD (Create, Read, Update, Delete) Doğrulama Betiği.
"""

from pathlib import Path
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.database import init_db, get_connection


def demo_crud_lifecycle() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_file = Path(tmp) / "hafta5_demo.db"
        init_db(db_file)
        with get_connection(db_file) as conn:
            # READ
            pkg_count = conn.execute("SELECT COUNT(*) FROM packages").fetchone()[0]
            # CREATE
            cur = conn.execute(
                """
                INSERT INTO events (
                    event_code, title, category_id, package_id, organizer_name,
                    organizer_email, organizer_phone, event_date, venue_name,
                    guest_capacity, estimated_budget, status
                ) VALUES (?, ?, 1, 1, ?, ?, ?, '2027-10-10', ?, 200, 405000, 'Planlamada')
                """,
                ("AHM-999", "Hafta 5 CRUD Test Düğünü", "Ali Hamza Mutlu", "hamzamtl29@gmail.com", "05320000000", "Kemerli Salon"),
            )
            ev_id = cur.lastrowid
            # UPDATE
            conn.execute("UPDATE events SET status = ? WHERE id = ?", ("Mekan Onaylı", ev_id))
            status = conn.execute("SELECT status FROM events WHERE id = ?", (ev_id,)).fetchone()["status"]
            # DELETE
            conn.execute("DELETE FROM events WHERE id = ?", (ev_id,))
            conn.commit()
            print(f"Paket Sayısı: {pkg_count}, Güncellenen Durum: {status}, Silme Başarılı!")


if __name__ == "__main__":
    demo_crud_lifecycle()
