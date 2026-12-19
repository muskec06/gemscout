# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [05](adimlar/faz-4/05-k003-durumu.md) (19 Ara), sonra [06](adimlar/faz-4/06-teslim-kapisi.md); sahipten: eMMC'ye Minimal v2026.1 (02'nin kalanı) ve USB kamera (faz-3/05)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | bitti |
| 1 | Model | 13 Ara | bitti |
| 2 | Hızlandırıcı | 16 Ara | bitti |
| 3 | Uygulama | 18 Ara | bitti (05 ertelendi) |
| 4 | Teslim | 20 Ara | etkin |

## Faz 4 — Teslim

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-readme-tamami](adimlar/faz-4/01-readme-tamami.md) | bitti | 38031d5 |
| [01b-insan-640](adimlar/faz-4/01b-insan-640.md) | bitti | dc6c263 |
| [03-demo-senaryosu](adimlar/faz-4/03-demo-senaryosu.md) | bitti | 59ae299 |
| [05-k003-durumu](adimlar/faz-4/05-k003-durumu.md) | bekliyor (forum yanıtı ya da 19 Ara) | |
| [faz-2/04-kartta-olcum](adimlar/faz-2/04-kartta-olcum.md) (faz 2'den) | bitti | ölçüm: 275900f |
| [faz-3/05-kartta-uygulama](adimlar/faz-3/05-kartta-uygulama.md) (faz 3'ten) | ertelendi (kart var, kamera takılı değil: SAHIP #2) | |
| [02-referans-imajda-kurulum](adimlar/faz-4/02-referans-imajda-kurulum.md) | kısmi (Desktop imajında başarılı; Minimal/eMMC kaldı) | ölçüm: 275900f |
| [04-duzenek-fotografi](adimlar/faz-4/04-duzenek-fotografi.md) | ertelendi (kart + kamera) | |
| [06-teslim-kapisi](adimlar/faz-4/06-teslim-kapisi.md) | bekliyor | |

Faz 0: [gecmis/faz-0.md](gecmis/faz-0.md) · Faz 1: [gecmis/faz-1.md](gecmis/faz-1.md) · Faz 2: [gecmis/faz-2.md](gecmis/faz-2.md) · Faz 3: [gecmis/faz-3.md](gecmis/faz-3.md).

## Açık konular

- Sahibin işleri: [SAHIP.md](SAHIP.md). Actions etkin (#1 bitti); kart, kamera, uzaktan erişim, forum (#2–#4) bekliyor.
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?
- Uçtan uca hız kartta 5.4 FPS (hedef 15): darboğaz A53'teki ön/son işleme, NMS ve takip; hızlandırma yapılmadı.

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)
- Open Images 'Aerial photography'/'Bird's-eye view' etiketli + hedefli 23 görüntü; kurallardan 0'ı geçiyor (K-020).
- Ayrım denetimi yalnız aHash ile 39 bin parçada yanlış alarm verdi (K-028).
- Kaggle: doğrulanmamış hesapta internet yok; uv sistem Python'una (3.13) kurdu; Kaggle VisDrone kopyasında val yok, train iç içe (hepsi düzeltildi).
- Sınıf eşlemesi dosya adından (`gemscout` geçmeli): Kaggle'dan inen `model.onnx` COCO sanıldı, araç AP 0 çıktı; yeniden adlandırınca düzeldi.
- Test seti insan etiketi düzeltme: 40 adayın çoğu kayma değil gevşek kutu/etiketsiz kişi; düzeltilmedi (K-040).

## Devir notları (son 3)

### faz-4/01b-insan-640 — bitti ((dc6c263))
- Ne var: model/yolox_tiny_lite_gemscout_640.onnx (v3, varsayılan) + model/tidl/yolox_tiny_lite_gemscout_640/; katman-dokumu.md v3 (7.6 GMAC); README tabloları
- Sonuç: 2×1 mAP@0.5 TIDL emülasyonu 0.541→0.583, insan 0.128→0.196; x86 CPU 0.520→0.566 (FPS 33.5→13.8)
- Sıradaki adım kullanacak: kartta v3 ve v2 2×1 hızı (faz-2/04); yetmezse `--model model/yolox_tiny_lite_gemscout.onnx`
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: K-036
- Açık/sorun: Kaggle eğitimi 3 sa 10 dk; TIDL 640 derlemesi PC'de ~2 sa (20 kalibrasyon turu)

### faz-4 başarım (K-037, K-038) — bitti ((aeda6fe))
- Ne var: uygulama.onden_oku/ArkaIsci (paralel hat), Dedektor(donusumlu=), `calistir --donusumlu/--sirali`; VARSAYILAN_ORTUSME 0.05; tarama 1x1/2x1/2x2
- Sonuç (x86 CPU, v3): test seti 2×1 0.566→0.583, 2×2 0.595; VisDrone val (548, yalnız yerel ölçüm) 2×1 0.649, 2×2 0.667; dönüşümlü 9.8→17.3 FPS
- Sıradaki adım kullanacak: kartta 2×1/2×2 × paralel/sıralı/dönüşümlü FPS (faz-2/04, faz-3/05)
- Çalıştır: `PYTHONPATH=src python3 -m gemscout calistir --kaynak <klasör> --video o.mp4 [--donusumlu]`
- Açık/sorun: yok — emülasyon %5: 2×1 0.5887, 2×2 0.5879 (README tablosunda)

### faz-2/04 + faz-4/02 (kart) — bitti / kısmi (ölçüm: 275900f)
- Ne var: docs/kart-olcum/*.json (ham sonuçlar), README kart tabloları; artefakt uyumu doğrulandı (kart TIDL = emülasyon, 0.5887)
- Sıradaki adım kullanacak: darboğaz A53'te (letterbox, nms, Takipci); model çağrısı 60 ms, kare toplamı ~225 ms
- Çalıştır: `sudo python3 olcum/calistir.py --takim gemscout` (102 sn)
- Karar: K-041 (v3 2×1 kalır)
- Açık/sorun: paket kurulumundan sonra yazılımsal yeniden başlatmada C7x IPC açılmadı, güç kesilince düzeldi; faz-3/05 kamera yok
- Kalan: 02'yi eMMC'deki Minimal v2026.1'de tekrarla
