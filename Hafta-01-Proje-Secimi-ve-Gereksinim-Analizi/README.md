# Hafta 1 — Proje Seçimi ve Gereksinim Analizi (`PY1, PY5`)

![Hafta 1 Sorun ve Gereksinim Analizi](./hafta01-sorun-ve-gereksinim-analizi.png)

## 1. Gerçek Dünya Problemi ve Proje Seçimi (Kazanım 1.1)
Geleneksel etkinlik ve organizasyon sektöründe (düğün salonları, mezuniyet komiteleri, kurumsal lansmanlar ve akademik kongreler) paket fiyatları şeffaf değildir; kişi sayısına göre masa/servis hesaplamaları kağıt veya dağınık Excel dosyalarında yapılmakta, davetli LCV (katılım) bildirimleri ve dijital davetiyeler tek bir merkezden takip edilememektedir.

Bu problemi çözmek amacıyla **AhmOrganizasyon — Etkinlik, Bütçe ve Dijital Davetiye Yönetim Platformu** projesi seçilmiştir.

## 2. Belirlenen Fonksiyonel Gereksinimler
- **FG-01 (Kategori & Paket Kataloğu):** 9 ana uzmanlık kategorisi ve 28 hazır konsept paketinin kapasite ve fiyatlarıyla sunulması.
- **FG-02 (Algoritmik Teklif Motoru):** Kişi sayısı, masa boyutu, ek prodüksiyon kalemleri, `300+` kişide `%10` ölçek indirimi ve ilk giriş şans çarkı kuponuna (`%10 – %50`) göre anlık bütçe hesaplama.
- **FG-03 (Dijital Düğün Davetiyesi):** Gelin/damat isimleri, tarih, mekan ve söz ile kırmızı kurdeleli, beyaz ışık parıltılı dijital davetiye üretimi ve tek linkle (`/?davet=KOD`) paylaşım.
- **FG-04 (Üyelik, QR Bilet & Kurucu Paneli):** Üye kayıt/giriş sistemi, kişisel sipariş ve QR bilet (`BLT-XXXX`) düzenleme ekranı, genel ziyaretçiye gizli tam yetkili Kurucu Yönetim Merkezi.

## 3. Bu Haftanın Kod Modülü
- [`gereksinim_modeli.py`](./gereksinim_modeli.py): Veri sınıfları (`dataclass`) ile 9 ana etkinlik kategorisinin, fonksiyonel gereksinimlerin ve kapasite sınırlarının modellendiği ve doğrulandığı Python modülü.

## 4. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | İlk kapsamda yalnızca düğün etkinlikleri düşünüldüğünde kurumsal, akademik ve mezuniyet senaryolarının dışarıda kalması. | Kapsam genişletilerek 9 uzmanlık kategorisi ve 28 ölçeklenebilir konsept paketini kapsayan modüler kategori-paket veri modeli tasarlandı. |
| **S2** | Paket fiyatlarının sabit tutulması durumunda 50 kişilik butik davet ile 600 kişilik balo arasındaki maliyet farkının hesaplanamaması. | Fiyatlandırma `Taban Paket Ücreti + (Kişi Sayısı × Kişi Başı Maliyet)` hibrit formülüne dönüştürüldü. |
| **S3** | Gereksinimlerin sözlü kalması nedeniyle kodlama aşamasında belirsizlik riski oluşması. | `gereksinim_modeli.py` içerisinde her gereksinim ölçülebilir kabul kriterleriyle nesne yönelimli olarak tanımlandı. |
