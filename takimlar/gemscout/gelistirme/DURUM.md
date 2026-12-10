# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-3/04-mavlink-cikisi](adimlar/faz-3/04-mavlink-cikisi.md) (faz-2/04 kart bekliyor)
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
| [01-kamera-hatti](adimlar/faz-3/01-kamera-hatti.md) | bitti | 53759c3 |
| [02-takip](adimlar/faz-3/02-takip.md) | bitti | 64ee8a4 |
| [03-goruntu-cikti](adimlar/faz-3/03-goruntu-cikti.md) | bitti | (bu commit) |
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

### faz-3/01 — bitti (53759c3)
- Ne var: src/gemscout/kaynak.py (kareler(): kamera V4L2 MJPG 1280×720, gst:, klasör, video), uygulama.py (isle() üreteci, Ozet adım süreleri), `python3 -m gemscout calistir`
- Sıradaki adım kullanacak: uygulama.isle() → Sonuc(kare, tespitler (n,6), model_ms, toplam_ms); takip ve çizim bu döngüye eklenir
- Çalıştır: `PYTHONPATH=takimlar/gemscout/src python3 -m gemscout calistir --kaynak takimlar/gemscout/test-seti/goruntuler --kare-sayisi 40` (x86 CPU 26.9 FPS uçtan uca)
- Karar: yok
- Açık/sorun: pip opencv-python-headless GStreamer'sız: MIPI CSI (gst:) için kartın sistem cv2'si gerekir; USB V4L2 yeterli

### faz-3/02 — bitti (64ee8a4)
- Ne var: src/gemscout/takip.py (Takipci: ByteTrack benzeri iki aşamalı IoU eşleme + Kalman, NumPy), uygulama.Sonuc.izler (m,7), `calistir --izler iz.csv`
- Sıradaki adım kullanacak: Sonuc.izler (x1,y1,x2,y2,skor,sınıf,iz_no) çizim için; Ozet takip_ms, iz_sayisi
- Çalıştır: `python3 -m gemscout calistir --kaynak <klasör> --izler /tmp/iz.csv`
- Karar: yok (eşikler ByteTrack varsayılanları: 0.5/0.1, yeni iz 0.6, 30 kare kayıp)
- Açık/sorun: etiketli takip verisi yok; kayan pencere benzetiminde (60 kare, ~124 nesne) 112 iz ≥55 kare kesintisiz, takip 4.5 ms/kare (x86)

### faz-3/03 — bitti (bu commit)
- Ne var: src/gemscout/cizim.py (ciz(): kutu/iz no/FPS/sağlayıcı bindirmesi, VideoYazici MP4, MjpegSunucu), `calistir --video --mjpeg`
- Sıradaki adım kullanacak: uygulama.calistir döngüsü (çıkış kanalları buraya eklenir), Sonuc.izler
- Çalıştır: `python3 -m gemscout calistir --kaynak /tmp/kayan --video /tmp/demo.mp4` (kayan pencere: 19 FPS, çizim 4.9 ms, x86)
- Karar: ekran çıktısı yerine MJPEG (pip opencv headless, GUI yok)
- Açık/sorun: yayalar küçük ölçekte hâlâ kaçıyor (insan AP 0.13)
