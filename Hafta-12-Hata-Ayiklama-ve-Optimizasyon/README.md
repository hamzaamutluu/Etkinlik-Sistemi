# Hafta 12 — Hata Ayıklama (Debugging) ve Optimizasyon (`PY6, PY14`)

![Hafta 12 Hata Ayıklama ve Optimizasyon](./hafta12-hata-ayiklama-ve-optimizasyon.png)

## 1. Gerçekleştirilen Hata Ayıklama ve Siber Güvenlik İyileştirmeleri
1. **SQL Enjeksiyonu Koruması:** Tüm SQLite sorgularında metin birleştirme yerine `%100` parametreli sorgular (`?` yer tutucuları) kullanılmıştır.
2. **XSS (Cross-Site Scripting) Koruması:** Dinamik oluşturulan davetli, LCV ve tablo satırlarında `escapeHtml()` fonksiyonu ve Jinja2 otomatik kaçış mekanizması uygulanmıştır.
3. **Koyu Mod Kontrast & Zarf Katman (Z-Index) Hata Ayıklaması:** Zarfın içinden çıkan davetiyenin üst başlıkla çakışmaması ve beyaz ışık parıltısının mektup tamamen çıktığında (`100%` keyframe) `visibility: hidden` ile sıfırlanması optimize edilmiştir.
4. **Görsel & Sorgu Optimizasyonu:** Paket kartlarındaki görsellere `loading="lazy"` eklenmiş, kategori sayıları tek bir `LEFT JOIN ... GROUP BY` sorgusuyla (`N+1` sorgu problemi olmadan) çekilmiştir.

## 2. Bu Haftanın Kod Modülü
- [`guvenlik_ve_optimizasyon_denetimi.py`](./guvenlik_ve_optimizasyon_denetimi.py): Kaynak kodlarda güvensiz SQL biçimlendirmesi olup olmadığını ve XSS kaçış kurallarını denetleyen güvenlik betiği.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Aynı Wi-Fi ağındaki telefonlardan WhatsApp davetiye linkine tıklandığında `127.0.0.1` adresinin açılamaması. | Sunucu `0.0.0.0` arayüzüne bağlandı ve yerel ağ IP adresini (`_detect_lan_ip`) algılayarak paylaşım linkini otomatik uyarlayan yardımcı eklendi. |
| **S2** | Üst uyarı bandındaki kalın (`<strong>`) etiketin CSS seçicisi nedeniyle alt satıra kırılması. | Seçici `.top-wheel-alert-text > div > strong` olarak daraltılarak tek satır hizası korundu. |
