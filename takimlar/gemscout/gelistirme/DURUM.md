# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-4/01b-insan-640](adimlar/faz-4/01b-insan-640.md) (Kaggle eğitimi sürüyor; 05 19 Ara'da) (faz-2/04 kart bekliyor)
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
| [01-readme-tamami](adimlar/faz-4/01-readme-tamami.md) | bitti | 38031d5 |
| [01b-insan-640](adimlar/faz-4/01b-insan-640.md) | kısmi (Kaggle eğitimi) | |
| [03-demo-senaryosu](adimlar/faz-4/03-demo-senaryosu.md) | bitti | 59ae299 |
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

### faz-3/06 — bitti (758c573)
- Ne var: faz 3 kontrol listesi tamam (CI x86+arm64 yeşil; calistir: kaynak → tespit → takip → MP4/MJPEG/UDP; 70 test); faz 4 adımları; gecmis/faz-3.md
- Sıradaki adım kullanacak: README bölümleri, gelistirme/katman-dokumu.md, emülasyon/CPU tabloları
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: yok
- Açık/sorun: kart/kamera adımları (faz-2/04, faz-3/05, faz-4/02, 04) SAHIP #2–#4, #6/#7 bekliyor

### faz-4/01 — bitti (38031d5)
- Ne var: README tüm bölümler (durum, düzenek planı, metrik gerekçesi, katkı, YZ araçları, CI ve uygulama hattı sayıları)
- Sıradaki adım kullanacak: README "Demo videosu" bölümü (03), "Donanım düzeneği" fotoğraf yeri (04)
- Çalıştır: `python3 olcum/kontrol.py --takim gemscout` (uygun)
- Karar: yok
- Açık/sorun: kart sütunları ve düzenek fotoğrafı yok (kart bekleniyor); README bunu açıkça yazıyor

### faz-4/03 — bitti (59ae299)
- Ne var: gelistirme/demo-senaryosu.md (60 sn tek plan: düzenek → komut → MJPEG'de kutu/iz/TIDL/FPS → özet), README ve SAHIP #9 bağlantısı
- Sıradaki adım kullanacak: sahip videoyu çekince README "Demo videosu"na YouTube bağlantısı
- Çalıştır: —
- Karar: kart yoksa PC çekimi "kartta" gibi gösterilmez (kurgusuz koşulu)
- Açık/sorun: kart + kamera (SAHIP #2, #7)
