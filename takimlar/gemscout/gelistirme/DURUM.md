# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [05](adimlar/faz-4/05-k003-durumu.md) (19 Ara), sonra [06](adimlar/faz-4/06-teslim-kapisi.md); sahipten: yedek SD'de Minimal v2026.1 (02'nin kalanı), düzenek fotoğrafı (04), demo videosu (SAHIP #9)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | bitti |
| 1 | Model | 13 Ara | bitti |
| 2 | Hızlandırıcı | 16 Ara | bitti |
| 3 | Uygulama | 18 Ara | bitti |
| 4 | Teslim | 20 Ara | etkin |

## Faz 4 — Teslim

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-readme-tamami](adimlar/faz-4/01-readme-tamami.md) | bitti | 38031d5 |
| [01b-insan-640](adimlar/faz-4/01b-insan-640.md) | bitti | dc6c263 |
| [03-demo-senaryosu](adimlar/faz-4/03-demo-senaryosu.md) | bitti | 59ae299 |
| [05-k003-durumu](adimlar/faz-4/05-k003-durumu.md) | bekliyor (forum yanıtı ya da 19 Ara) | |
| [faz-2/04-kartta-olcum](adimlar/faz-2/04-kartta-olcum.md) (faz 2'den) | bitti | ölçüm: 275900f |
| [faz-3/05-kartta-uygulama](adimlar/faz-3/05-kartta-uygulama.md) (faz 3'ten) | bitti | canlı C270, K-043 |
| [02-referans-imajda-kurulum](adimlar/faz-4/02-referans-imajda-kurulum.md) | kısmi (Desktop imajında başarılı; Minimal kaldı, yedek SD'de) | ölçüm: 275900f |
| [04-duzenek-fotografi](adimlar/faz-4/04-duzenek-fotografi.md) | bekliyor (sahip çekecek; kart + kamera hazır) | |
| [06-teslim-kapisi](adimlar/faz-4/06-teslim-kapisi.md) | bekliyor | |

Faz 0: [gecmis/faz-0.md](gecmis/faz-0.md) · Faz 1: [gecmis/faz-1.md](gecmis/faz-1.md) · Faz 2: [gecmis/faz-2.md](gecmis/faz-2.md) · Faz 3: [gecmis/faz-3.md](gecmis/faz-3.md).

## Açık konular

- Sahibin işleri: [SAHIP.md](SAHIP.md). Actions etkin (#1 bitti); kart, kamera, uzaktan erişim, forum (#2–#4) bekliyor.
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)
- Open Images 'Aerial photography'/'Bird's-eye view' etiketli + hedefli 23 görüntü; kurallardan 0'ı geçiyor (K-020).
- Ayrım denetimi yalnız aHash ile 39 bin parçada yanlış alarm verdi (K-028).
- Kaggle: doğrulanmamış hesapta internet yok; uv sistem Python'una (3.13) kurdu; Kaggle VisDrone kopyasında val yok, train iç içe (hepsi düzeltildi).
- Sınıf eşlemesi dosya adından (`gemscout` geçmeli): Kaggle'dan inen `model.onnx` COCO sanıldı, araç AP 0 çıktı; yeniden adlandırınca düzeldi.
- Test seti insan etiketi düzeltme: 40 adayın çoğu kayma değil gevşek kutu/etiketsiz kişi; düzeltilmedi (K-040).

## Devir notları (son 3)

### faz-4 kart hızlandırma (K-042) — bitti
- Ne var: tespit.Dedektor.on_isle/modeli_calistir/son_isle_kare, hızlı nms, takip.Kalman (toplu), uygulama.isle(paralel=)
- Sonuç (kart, TIDL): v3 2×1 uçtan uca 5.4 → 14.8 FPS, dönüşümlü 24.2; tahminler/izler önceki kodla birebir aynı
- Sıradaki adım kullanacak: faz-3/05'te canlı FPS ve gecikme (özet JSON: gecikme_ort_ms)
- Çalıştır: `sudo bash -c 'source /opt/t3-edgeai-env; PYTHONPATH=src python3 -m gemscout calistir --kaynak test-seti/goruntuler --ozet o.json'`
- Açık/sorun: kartta TIDL root ister; root'suz koşuda onnxruntime çöker (denetle.sh kartta sudo ile)

### faz-3/05 — bitti
- Ne var: docs/kart-olcum/canli-*.json, README canlı kamera tablosu; kaynak.py tamponu 2, onden_oku kapanışı süren model çağrısını bekler
- Sonuç (kart, C270 720p): v3 2×1 60 sn 14.8 / 10 dk 15.8 FPS, gecikme 241 ms; dönüşümlü 26.4; CPU 0.2 FPS; 85 °C'de kararlı
- Sıradaki adım kullanacak: demo videosu (kamera /dev/video2, önce `exposure_dynamic_framerate=0`)
- Çalıştır: `sudo bash -c 'source /opt/t3-edgeai-env; PYTHONPATH=src python3 -m gemscout calistir --kaynak /dev/video2 --web 8080'`
- Karar: K-043
- Açık/sorun: Desktop imajında uvcvideo yok (apt: kernel-module-uvcvideo-6.12.24-ti); Minimal imajda da denetlenmeli. Canlı varsayılan K-045 ile dönüşümlü oldu

### faz-4 izleme ve demo (K-044, K-045, K-046) — bitti
- Ne var: src/gemscout/web.py + izle.html (`--web`), cizim.Ekran/IzlemeSureci (`--ekran`), gelistirme/demo.sh, demo-senaryosu.md; docs/kart-olcum/izle-*.json
- Sonuç (kart, C270, dönüşümlü): web 25.3 FPS tespit = görüntü, gecikme 150 ms; HDMI 19.2 tespit / 15.2 görüntü; sınırdaki çift sayma giderildi, jüri sonucu mAP@0.5 0.5897
- Çalıştır: `sudo bash takimlar/gemscout/gelistirme/demo.sh web 60` (ya da `ekran`)
- Açık/sorun: web başka bilgisayarda denendi, akıcı (sahip); demo videosu ve fotoğraf sahipte
- Sıradaki: yedek SD'de Minimal v2026.1 ile faz-4/02'nin kalanı (eMMC'ye geçilmeyecek, sahip kararı)
