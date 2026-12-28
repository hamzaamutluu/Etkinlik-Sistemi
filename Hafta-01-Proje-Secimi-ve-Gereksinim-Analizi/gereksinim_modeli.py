"""
Hafta 1: AhmOrganizasyon Proje Gereksinim ve Kapsam Modelleme Modülü (Clean Code).
"""

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class FunctionalRequirement:
    code: str
    title: str
    priority: str
    acceptance_criteria: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class EventCategorySpec:
    slug: str
    title: str
    min_packages: int
    target_audience: str


PROJECT_CATEGORIES: List[EventCategorySpec] = [
    EventCategorySpec("dugun-nisan", "Düğün & Nişan", 3, "Çiftler ve Aileler"),
    EventCategorySpec("mezuniyet", "Mezuniyet Kutlamaları", 4, "Üniversite ve Lise Mezuniyet Komiteleri"),
    EventCategorySpec("dogum-gunu", "Doğum Günü & Parti", 3, "Bireysel Kutlama Sahipleri"),
    EventCategorySpec("yemek-gala", "Yemek & Gala Daveti", 3, "Şirketler, Dernekler ve VIP Gruplar"),
    EventCategorySpec("teklif-sunnet-acilis", "Evlilik Teklifi, Sünnet & Açılış", 3, "Çiftler, Aileler ve İşletmeler"),
    EventCategorySpec("kurumsal", "Kurumsal Etkinlikler", 3, "Kurumsal İletişim ve İK Departmanları"),
    EventCategorySpec("egitim-akademik", "Eğitim & Akademik", 3, "Üniversiteler ve Meslek Odaları"),
    EventCategorySpec("kulturel-sanatsal", "Kültür & Sanat", 3, "Sanatçılar, Galeriler ve Organizatörler"),
    EventCategorySpec("spor-dijital", "Spor & Dijital Yayın", 3, "Kulüpler, E-Spor Takımları ve Sanal Fuarlar"),
]

REQUIREMENTS: List[FunctionalRequirement] = [
    FunctionalRequirement(
        "FG-01",
        "Çoklu Kategori ve Konsept Paket Kataloğu",
        "Yüksek",
        ["9 uzmanlık kategorisi listelenmeli", "Toplam en az 28 paket kategoriye göre filtrelenebilmeli"],
    ),
    FunctionalRequirement(
        "FG-02",
        "Algoritmik Bütçe, Masa ve İndirim Hesaplama",
        "Yüksek",
        ["300+ davetlide %10 ölçek indirimi uygulanmalı", "İlk giriş çark kuponu (%10-%50) ilk siparişte düşülmeli"],
    ),
    FunctionalRequirement(
        "FG-03",
        "Kırmızı Kurdeleli Dijital Düğün Davetiyesi ve Paylaşım",
        "Yüksek",
        ["Canlı isim ve söz önizlemesi olmalı", "WhatsApp tek linkte (/?davet=KOD) otomatik açılmalı"],
    ),
    FunctionalRequirement(
        "FG-04",
        "Üyelik, QR Bilet ve Kurucu Yönetim Paneli",
        "Yüksek",
        ["Şifreler hash'lenerek saklanmalı", "Yönetim paneli yalnızca Kurucu Yönetici hesabında açılmalı"],
    ),
]


def validate_project_scope() -> dict:
    total_planned_packages = sum(c.min_packages for c in PROJECT_CATEGORIES)
    assert len(PROJECT_CATEGORIES) == 9, "Kapsamda 9 ana kategori bulunmalıdır."
    assert total_planned_packages == 28, "Kapsamda 28 konsept paketi bulunmalıdır."
    return {
        "categories_count": len(PROJECT_CATEGORIES),
        "planned_packages": total_planned_packages,
        "requirements_count": len(REQUIREMENTS),
        "status": "Gereksinim Analizi Onaylandı",
    }


if __name__ == "__main__":
    print(validate_project_scope())
