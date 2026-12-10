# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-4/01-readme-tamami](adimlar/faz-4/01-readme-tamami.md) (kart adımları ertelendi) (faz-2/04 kart bekliyor)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | bitti |
| 1 | Model | 13 Ara | bitti |
| 2 | Hızlandırıcı | 16 Ara | bitti (04 ertelendi) |
| 3 | Uygulama | 18 Ara | bitti (05 ertelendi) |
| 4 | Teslim | 20 Ara | etkin |

## Faz 4 — Teslim

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-readme-tamami](adimlar/faz-4/01-readme-tamami.md) | bekliyor | |
| [03-demo-senaryosu](adimlar/faz-4/03-demo-senaryosu.md) | bekliyor | |
| [05-k003-durumu](adimlar/faz-4/05-k003-durumu.md) | bekliyor (forum yanıtı ya da 19 Ara) | |
| [faz-2/04-kartta-olcum](adimlar/faz-2/04-kartta-olcum.md) (faz 2'den) | ertelendi (kart: SAHIP #6/#7) | |
| [faz-3/05-kartta-uygulama](adimlar/faz-3/05-kartta-uygulama.md) (faz 3'ten) | ertelendi (kart + kamera) | |
| [02-referans-imajda-kurulum](adimlar/faz-4/02-referans-imajda-kurulum.md) | ertelendi (kart) | |
| [04-duzenek-fotografi](adimlar/faz-4/04-duzenek-fotografi.md) | ertelendi (kart + kamera) | |
| [06-teslim-kapisi](adimlar/faz-4/06-teslim-kapisi.md) | bekliyor | |

Faz 0: [gecmis/faz-0.md](gecmis/faz-0.md) · Faz 1: [gecmis/faz-1.md](gecmis/faz-1.md) · Faz 2: [gecmis/faz-2.md](gecmis/faz-2.md) · Faz 3: [gecmis/faz-3.md](gecmis/faz-3.md).

## Açık konular

- Sahibin işleri: [SAHIP.md](SAHIP.md). Actions etkin (#1 bitti); kart, kamera, uzaktan erişim, forum (#2–#4) bekliyor.
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?
- TIDL araç sürümü (11_00_06_00) kartın paket kaynağından çıkarıldı; kartta ilk çalıştırmada artefakt uyumu doğrulanmalı (faz-2/04).

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)
- Test seti: yalnız yazar takma adı + küçük kutu filtresiyle araç görüntüsü çok az (2); araç kutusu sınırı %10'a, en az kutu 1'e çekildi.
- Open Images 'Aerial photography'/'Bird's-eye view' etiketli + hedefli 23 görüntü; kurallardan 0'ı geçiyor (K-020).
- Ayrım denetimi yalnız aHash ile 39 bin parçada yanlış alarm verdi (K-028).
- Kaggle: doğrulanmamış hesapta internet yok; uv sistem Python'una (3.13) kurdu; Kaggle VisDrone kopyasında val yok, train iç içe (hepsi düzeltildi).

## Devir notları (son 3)

### faz-3/03 — bitti (274c3f7)
- Ne var: src/gemscout/cizim.py (ciz(): kutu/iz no/FPS/sağlayıcı bindirmesi, VideoYazici MP4, MjpegSunucu), `calistir --video --mjpeg`
- Sıradaki adım kullanacak: uygulama.calistir döngüsü (çıkış kanalları buraya eklenir), Sonuc.izler
- Çalıştır: `python3 -m gemscout calistir --kaynak /tmp/kayan --video /tmp/demo.mp4` (kayan pencere: 19 FPS, çizim 4.9 ms, x86)
- Karar: ekran çıktısı yerine MJPEG (pip opencv headless, GUI yok)
- Açık/sorun: yayalar küçük ölçekte hâlâ kaçıyor (insan AP 0.13)

### faz-3/04 — bitti (f944d62)
- Ne var: src/gemscout/yayin.py (mesaj(): kare başına JSON, UdpYayin), `calistir --udp adres:port`
- Sıradaki adım kullanacak: README'de çıkış biçimi; kartta yer istasyonuna yayın denemesi (05)
- Çalıştır: `python3 -m gemscout calistir --kaynak <klasör> --udp 127.0.0.1:14560`
- Karar: K-034 (MAVLink kütüphanesi yok, UDP-JSON)
- Açık/sorun: yok

### faz-3/06 — bitti (kapı commit'i)
- Ne var: faz 3 kontrol listesi tamam (CI x86+arm64 yeşil; calistir: kaynak → tespit → takip → MP4/MJPEG/UDP; 70 test); faz 4 adımları; gecmis/faz-3.md
- Sıradaki adım kullanacak: README bölümleri, gelistirme/katman-dokumu.md, emülasyon/CPU tabloları
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: yok
- Açık/sorun: kart/kamera adımları (faz-2/04, faz-3/05, faz-4/02, 04) SAHIP #2–#4, #6/#7 bekliyor
