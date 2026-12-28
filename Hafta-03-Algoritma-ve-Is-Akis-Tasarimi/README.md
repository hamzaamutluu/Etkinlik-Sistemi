# Hafta 3 — Algoritma ve İş Akış Tasarımı (`PY6, PY11`)

![Hafta 3 Algoritma ve İş Akış Diyagramı](./hafta03-algoritma-akis-diyagrami.png)

## 1. Tasarlanan Algoritmalar (Kazanım 1.2)
Projenin kalbinde iki temel deterministik/kontrollü iş mantığı algoritması yer almaktadır:
1. **Çok Değişkenli Etkinlik Bütçe ve Lojistik Algoritması (`calculate_event_quote`):**
   - `Katılımcı Maliyeti = Kişi Sayısı × Kişi Başı Paket Ücreti`
   - **Ölçek Avantajı Koşulu:** `Kişi Sayısı >= 300` ise kişi başı maliyete otomatik **`%10` ölçek indirimi** uygulanır.
   - **İlk Alışveriş Çark İndirimi:** Kullanıcının ilk giriş şans çarkından kazandığı aktif kupon (`%10 – %50`, asla `%50`'yi geçmez) ara toplamdan düşülür ve ilk sipariş tamamlandığında kupon kapatılır (`discount_used = 1`).
   - **Saha Lojistiği:** Yuvarlama formülleriyle gerekli **masa sayısı** `⌈Kişi / MasaBoyutu⌉`, **servis personeli** `⌈Kişi / 15⌉` ve **saha koordinatörü** `⌈Kişi / 150⌉` otomatik hesaplanır.
2. **Tek Seferlik İlk Giriş Şans Çarkı Algoritması:**
   - Giriş yapmamış ziyaretçilerde görünmez; yalnızca üye olup ilk kez giriş yapan kullanıcıda üst bölgede açılır ve en fazla 1 kez çevrilebilir.

## 2. Bu Haftanın Kod Modülü
- [`butce_ve_cark_algoritmasi.py`](./butce_ve_cark_algoritmasi.py): Teklif, masa/ekip ve ilk giriş indirim algoritmasının saf Python implementasyonu ve doğrulama testleri.

## 3. Karşılaşılan Sorunlar ve Uygulanan Çözümler
| # | Karşılaşılan Sorun | Uygulanan Mühendislik Çözümü |
| :--- | :--- | :--- |
| **S1** | Masa sayısı hesaplanırken tam bölünmeyen davetli sayılarında (`örn. 154 kişi / 10 kişilik masa`) açıkta misafir kalması. | Tamsayı tavan bölme algoritması `(guests + table_size - 1) // table_size` kullanılarak `16` masa üretilmesi sağlandı. |
| **S2** | Hem `300+` kişi ölçek indirimi hem de ilk giriş çark indirimi aynı anda uygulandığında sıralama karmaşası oluşması. | Önce kişi başı maliyete `%10` ölçek indirimi uygulanıp ara toplam (`subtotal`) bulundu, ardından ilk sipariş çark yüzdesi ara toplam üzerinden düşüldü ve `%50` üst sınırı (`min(50, pct)`) zorunlu kılındı. |
