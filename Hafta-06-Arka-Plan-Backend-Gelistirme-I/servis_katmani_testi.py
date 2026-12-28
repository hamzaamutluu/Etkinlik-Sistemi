"""
Hafta 6: Backend Servis Katmanı Bağımsız İş Mantığı Doğrulaması.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend import services


def verify_service_layer() -> None:
    quote = services.calculate_event_quote(
        base_price=145000,
        per_guest_price=1100,
        guest_capacity=350,
        addons=["Profesyonel Fotoğraf & Drone"],
        first_order_discount_pct=20,
    )
    assert quote["volume_discount"] == 38500
    assert quote["first_order_discount_pct"] == 20
    print("Servis Katmanı Bütçe Çıktısı:", quote)


if __name__ == "__main__":
    verify_service_layer()
