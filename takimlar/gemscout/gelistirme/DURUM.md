# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-3/02-takip](adimlar/faz-3/02-takip.md) (faz-2/04 kart bekliyor)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | bitti |
| 1 | Model | 13 Ara | bitti |
| 2 | Hızlandırıcı | 16 Ara | bitti (04 ertelendi) |
| 3 | Uygulama | 18 Ara | etkin |
| 4 | Teslim | 20 Ara | bekliyor |

## Faz 3 — Uygulama

| Adım | Durum | Commit |
| --- | --- | --- |
| [faz-2/04-kartta-olcum](adimlar/faz-2/04-kartta-olcum.md) (faz 2'den) | ertelendi (SAHIP #3/#6 ya da #7) | |
| [01-kamera-hatti](adimlar/faz-3/01-kamera-hatti.md) | bitti | (bu commit) |
| [02-takip](adimlar/faz-3/02-takip.md) | bekliyor | |
| [03-goruntu-cikti](adimlar/faz-3/03-goruntu-cikti.md) | bekliyor | |
| [04-mavlink-cikisi](adimlar/faz-3/04-mavlink-cikisi.md) | bekliyor | |
| [05-kartta-uygulama](adimlar/faz-3/05-kartta-uygulama.md) | bekliyor (kart + kamera) | |
| [06-faz3-kapisi](adimlar/faz-3/06-faz3-kapisi.md) | bekliyor | |

Faz 0: [gecmis/faz-0.md](gecmis/faz-0.md) · Faz 1: [gecmis/faz-1.md](gecmis/faz-1.md) · Faz 2: [gecmis/faz-2.md](gecmis/faz-2.md).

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

### faz-2/05 — bitti (8e89f76)
- Ne var: kurulum.sh (model/SHA256SUMS denetimi, cv2/numpy/onnxruntime ve TIDL sağlayıcısı bildirimi), README kurulum bölümü
- Sıradaki adım kullanacak: calistir.py → requirements.txt → kurulum.sh → degerlendir.sh (internetsiz); indirme yok
- Çalıştır: `bash takimlar/gemscout/kurulum.sh` (calistir.py kendisi çağırır)
- Karar: yok (artefaktlar 6.9 MB, repoda; indir.txt gerekmedi)
- Açık/sorun: kartta opencv-python-headless tekerleğinin kurulumu ve TIDL sağlayıcısı 04'te doğrulanacak

### faz-2/06 — bitti (083f6fe)
- Ne var: faz 2 kontrol listesi tamam (CI x86+arm64 yeşil, emülasyon 2×1 0.541, katman dökümü, kurulum.sh); faz 3 adımları; gecmis/faz-2.md
- Sıradaki adım kullanacak: tespit.Dedektor(parcalar=(2,1)), cikarim (varsayılan model/tidl/, `GEMSCOUT_TIDL_ARTIFACTS=cpu` ile CPU), takip.py (boş iskelet)
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: yok
- Açık/sorun: kart sonucu yok (SAHIP #2–#4, #6/#7 bekliyor) → faz-2/04 faz 3 tablosunda ertelendi

### faz-3/01 — bitti (bu commit)
- Ne var: src/gemscout/kaynak.py (kareler(): kamera V4L2 MJPG 1280×720, gst:, klasör, video), uygulama.py (isle() üreteci, Ozet adım süreleri), `python3 -m gemscout calistir`
- Sıradaki adım kullanacak: uygulama.isle() → Sonuc(kare, tespitler (n,6), model_ms, toplam_ms); takip ve çizim bu döngüye eklenir
- Çalıştır: `PYTHONPATH=takimlar/gemscout/src python3 -m gemscout calistir --kaynak takimlar/gemscout/test-seti/goruntuler --kare-sayisi 40` (x86 CPU 26.9 FPS uçtan uca)
- Karar: yok
- Açık/sorun: pip opencv-python-headless GStreamer'sız: MIPI CSI (gst:) için kartın sistem cv2'si gerekir; USB V4L2 yeterli
