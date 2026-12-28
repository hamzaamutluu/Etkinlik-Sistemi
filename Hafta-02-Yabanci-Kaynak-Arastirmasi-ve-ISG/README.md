# Hafta 2 — Yabancı Kaynak Araştırması ve İSG (`PY2, PY10`)

![Hafta 2 Yabancı Kaynak Araştırması ve İSG](./hafta02-yabanci-kaynak-ve-isg.png)

## 1. Yabancı Kaynak ve Küresel Platform İncelemesi
Proje mimarisi tasarlanırken üç uluslararası platform ve temel mühendislik kaynağı incelenmiştir:
1. **Eventbrite (ABD):** QR kodlu dijital etkinlik biletleme (`BLT-XXXX`) ve katılımcı doğrulama akışı referans alınmıştır.
2. **Cvent (ABD):** Kurumsal kongre/lansman kapasite planlaması ve çok kriterli etkinlik durum yönetimi (*Planlamada, Mekan Onaylı, Kutlamaya Hazır*) incelenmiştir.
3. **Paperless Post (ABD):** Zarftan çıkan dijital davetiye deneyimi incelenmiş; projemizde yerel kültüre uygun **kırmızı saten kurdele çözülüşü ve beyaz ışık parıltılı** özgün animasyon geliştirilmiştir.
4. **Robert C. Martin — *Clean Code*:** *Single Responsibility Principle (SRP)* gereği veri tabanı, servis algoritmaları ve web rotalarının ayrı modüllerde yazılması kararlaştırılmıştır.

## 2. İş Sağlığı ve Güvenliği (İSG) Gereksinimleri
Etkinlik sahalarında ve yazılım ortamında uyulması zorunlu İSG kuralları hem `isg_kapasite_denetleyici.py` kod modülüne hem de sitenin `/kurumsal` sayfasına entegre edilmiştir:
- **İSG-1 Sahne & Elektrik:** Truss statik yük onayı ve `30mA` kaçak akım rölesi koruması.
- **İSG-2 Kalabalık & Acil Çıkış:** Salon maksimum kapasitesinin yazılımda sınırlandırılması ve acil tahliye kapısı hesabı.
- **İSG-3 Gıda Güvenliği:** Gala ve düğün ikramlarında `ISO 22000` soğuk zincir protokolü.
- **İSG-4 Efekt Güvenliği:** İç mekanlarda yangın riski taşıyan sıcak piroteknik yerine **soğuk kıvılcım (cold spark)** zorunluluğu.

## 3. Bu Haftanın Kod Modülü
- [`isg_kapasite_denetleyici.py`](./isg_kapasite_denetleyici.py): Etkinlik kapasitesine göre gerekli acil çıkış kapısı sayısını, sağlık personeli ihtiyacını ve iç mekan efekt güvenliğini denetleyen Python modülü.

## 4. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Yabancı davetiye platformlarının abonelik duvarı ve karmaşık kayıt formlarıyla davetlileri yorması. | Karşı tarafın üye olmadan tek linkle (`/?davet=KOD`) doğrudan davetiyeyi görebileceği sade mimari tasarlandı. |
| **S2** | Kapalı düğün salonlarında yüksek katılımcı girişiyle izdiham ve İSG kapasite aşımı riski. | Paket şemasına `min_guests` / `max_guests` sınırları ve İSG acil çıkış/sağlık ekibi hesaplama kuralları eklendi. |
