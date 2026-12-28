# Hafta 9 — Ön Yüz ve Arka Plan Entegrasyonu (`PY4, PY12`)

![Hafta 9 Dijital Davetiye, Şans Çarkı ve Kişisel Panel Entegrasyonu](./hafta09-davetiye-cark-ve-hesabim.png)

## 1. Asenkron Fetch API Entegrasyonu ve Etkileşimli Modüller
`static/js/app.js` aracılığıyla tüm ön yüz bileşenleri Flask REST API uç noktalarıyla sayfa yenilenmeden konuşacak şekilde birleştirilmiştir:
1. **Kırmızı Kurdeleli & Beyaz Parıltılı Dijital Düğün Davetiyesi:** Zarf başlangıçta kırmızı saten kurdeleyle tamamen kapalıdır; açılışta kurdele çözülür, parlak beyaz ışık huzmeleri ve yıldız parıltıları (`✦ ✧`) eşliğinde davetiye zarfın içinden düz şekilde süzülerek çıkar, zarf kaybolur ve davetiye tamamen çıktığında parıltı sona erer.
2. **Sade Tek Link WhatsApp Paylaşımı (`/?davet=DUGUN-XXX`):** Karşı tarafa hiçbir uzun metin veya bozuk emoji olmadan yalnızca sitenin kendi linki gider; tıklandığında ekranda sadece davetiye otomatik açılır.
3. **Sadece Giriş Sonrası Üst Bölge Şans Çarkı & Alt Alta Açılan Profil Bölmesi:** Hesap açıp giriş yapan kullanıcıda üst uyarı bandı ve şans çarkı açılır; profile basıldığında iletişim bilgileri ve alınan tüm hizmetler (*Düğün Davetiyesi, Paket Siparişi, QR Bilet*) alt alta sıralanır.

## 2. Bu Haftanın Kod Dosyaları
- `static/js/app.js` ve etkileşimli şablonlar (`planner.html`, `invitation.html`, `_wedding_studio.html`, `wedding_guest.html`, `auth.html`, `account.html`, `dashboard.html`)
- [`istemci_entegrasyon_ozeti.js`](./istemci_entegrasyon_ozeti.js): Asenkron JSON API haberleşme yardımcı modülü.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | WhatsApp `wa.me/?text=` bağlantısında özel Unicode emojilerin masaüstü istemcilerde bozuk soru işareti (``) olarak görünmesi. | Paylaşım metnindeki tüm karmaşık emojiler ve kalabalık yazılar kaldırılarak WhatsApp'a yalnızca temiz `/?davet=DUGUN-XXX` linki gönderildi. |
| **S2** | Davetiye kartı zarftan dönerken yazıların ters görünmesi ve zarfın içinden çıkış hissinin zayıflaması. | Dönme hareketi kaldırıldı; kart `z-index: 4` katmanında ön cep (`z-index: 6`) ile arka gövde (`z-index: 2`) arasına yerleştirilip dik ve okunur şekilde yükselerek tepe noktada öne (`z-index: 26`) alındı. |
