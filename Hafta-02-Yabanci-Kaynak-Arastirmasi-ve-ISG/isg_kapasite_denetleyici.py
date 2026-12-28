"""
Hafta 2: Organizasyon Sahası İş Sağlığı ve Güvenliği (İSG) Kapasite Denetleyici Modülü.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class IsgAuditReport:
    guest_count: int
    venue_max_capacity: int
    is_capacity_safe: bool
    required_emergency_exits: int
    medical_staff_required: int
    spark_effect_type: str
    residual_current_relay_ma: int = 30


def evaluate_event_isg(guest_count: int, venue_max_capacity: int, is_indoor: bool = True) -> IsgAuditReport:
    """
    İSG standartlarına göre salon kapasite uygunluğunu, acil çıkış ve sağlık ekibi gereksinimini hesaplar.
    """
    if guest_count <= 0 or venue_max_capacity <= 0:
        raise ValueError("Kapasite değerleri pozitif olmalıdır.")

    is_safe = guest_count <= venue_max_capacity
    exits = max(2, (guest_count + 249) // 250 + 1)
    medics = max(1, (guest_count + 399) // 400)
    effect = "Soğuk Kıvılcım (Cold Spark - İç Mekan İSG Uyumlu)" if is_indoor else "Açık Alan Sertifikalı Sahne Efekti"

    return IsgAuditReport(
        guest_count=guest_count,
        venue_max_capacity=venue_max_capacity,
        is_capacity_safe=is_safe,
        required_emergency_exits=exits,
        medical_staff_required=medics,
        spark_effect_type=effect,
    )


if __name__ == "__main__":
    print(evaluate_event_isg(guest_count=320, venue_max_capacity=500, is_indoor=True))
