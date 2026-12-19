# Demo videosu senaryosu (sahip çeker; SAHIP #9)

Şartname: 30–90 sn, **kesintisiz ve kurgusuz** tek çekim; gerçek ortamda, gerçek zamanlı çalışma; kart,
düzenek ve canlı çalışma anlaşılır. YouTube bağlantısı README "Demo videosu" bölümüne ve başvuru
formuna. Yüz ve plaka seçilmeyecek uzaklık; 18 yaş altı kimse yok; ekranda parola, Wi-Fi adı, e-posta
görünmez.

## Hangi ekran
- **Web (önerilen, 25 FPS):** görüntü aynı ağdaki dizüstünde, tarayıcıda. Kart ve dizüstü aynı kadrajda olmalı ki
  çalışmanın kartta olduğu anlaşılsın. Modemin **internet kablosu** çekilir, Wi-Fi açık kalır.
- **HDMI (yedek, 15 FPS görüntü):** tek monitör, ağ gerekmez; Wi-Fi tümüyle kapatılabilir.

## Hazırlık (kayıt dışı)
1. Kart (Desktop imajı), USB kamera, ekran ve klavye tek masada, hepsi bir kadraja sığacak.
2. Kamera pencereden yola/otoparka, **yüksekten aşağı** baksın (3. kat ve üstü iyi; model 45–90 m'den
   çekilmiş görüntülerle sınandı, göz hizasında ve çok yakın nesnede zayıftır). Gündüz ışığı.
3. Deneme: `cd ~/gemscout`, `sudo bash takimlar/gemscout/gelistirme/demo.sh web 90` (HDMI için `ekran 90`).
   Web'de dizüstünde `http://gemstone.local:8080/` (açılmazsa kartın IP adresiyle); sayfaya tıklayınca tam ekran.
   Kutular ve "TIDL" yazısı görünmeli. Sayfa açık kalsın: komut yeniden başlayınca kendisi bağlanır.
4. Parola denemede girildiği için çekimde yeniden sorulmaz (~15 dk). İnterneti kes, terminalde `clear`.
5. Telefon **yatay**, sabit ya da iki elle; tek kayıt, durdurma yok.

## Çekim (tek plan, ~70 sn)
| Süre | Kadraj | Ne yapılır / söylenir |
|---|---|---|
| 0–12 sn | Kart yakın, sonra kamera ve kablolar | "gemscout: T3 Gemstone O1 üzerinde araç ve insan tespiti; bu USB kamera, internet kapalı." |
| 12–22 sn | Kartın terminali + klavye | Komut yazılır: `sudo bash takimlar/gemscout/gelistirme/demo.sh web 90` |
| 22–35 sn | Önce pencereden sahne, sonra ekran (aynı sahne) | Görüntünün canlı olduğu anlaşılır |
| 35–60 sn | Ekran dolu kadraj | Kutular, iz numaraları (aynı araç aynı no), üstte TIDL ve FPS. "Çıkarım kartın C7x hızlandırıcısında; bu sahne eğitimde kullanılmadı." |
| 60–70 sn | Ekran + kart birlikte | Kart ve çalışan ekran aynı karede; kayıt biter |

## Sonra
- Kısa denetim: 30–90 sn mi, yüz/plaka/parola seçiliyor mu, FPS yazısı okunuyor mu?
- YouTube'a "liste dışı" ya da herkese açık yükle; bağlantıyı oturuma ver → README "Demo videosu".
- Aynı düzenekten bir fotoğraf (faz-4/04): kart + kamera + ekran; `docs/duzenek.jpg`.
