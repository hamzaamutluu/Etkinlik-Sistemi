"""
Hafta 3: AhmOrganizasyon Algoritmik Bütçe, Masa Planı ve İlk Giriş Çark İndirimi Motoru.
"""

from typing import Dict, List

ADDON_PRICES: Dict[str, int] = {
    "Bordo & Kırık Beyaz Çiçek/Sahne": 28000,
    "Mühürlü & QR Dijital Davetiye": 14500,
    "4K Canlı Yayın & Reji": 32000,
    "Özel İkram & Tasarım Pasta": 24000,
    "Simultane Tercüme & Ses": 26000,
    "Profesyonel Fotoğraf & Drone": 19500,
}

ALLOWED_WHEEL_RATES = (10, 15, 20, 25, 35, 50)


def compute_quote_algorithm(
    base_price: int,
    per_guest_price: int,
    guest_capacity: int,
    addons: List[str],
    table_size: int = 10,
    first_order_wheel_pct: int = 0,
) -> dict:
    guests = max(2, min(5000, int(guest_capacity)))
    guest_cost = guests * int(per_guest_price)
    volume_discount = int(guest_cost * 0.10) if guests >= 300 else 0
    addons_total = sum(ADDON_PRICES.get(a, 15000) for a in addons)

    subtotal = int(base_price) + guest_cost - volume_discount + addons_total
    safe_wheel_pct = max(0, min(50, int(first_order_wheel_pct)))
    wheel_discount = int(round(subtotal * safe_wheel_pct / 100.0))
    net_budget = max(0, subtotal - wheel_discount)

    return {
        "guests": guests,
        "subtotal": subtotal,
        "volume_discount": volume_discount,
        "wheel_discount_pct": safe_wheel_pct,
        "wheel_discount": wheel_discount,
        "estimated_budget": net_budget,
        "required_tables": (guests + table_size - 1) // table_size,
        "waiters_count": max(2, (guests + 14) // 15),
        "coordinators_count": max(1, (guests + 149) // 150),
    }


if __name__ == "__main__":
    sample = compute_quote_algorithm(165000, 1200, 320, ["Özel İkram & Tasarım Pasta"], first_order_wheel_pct=25)
    print("Örnek Algoritma Çıktısı:", sample)
