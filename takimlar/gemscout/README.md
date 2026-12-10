# gemscout

İHA/İKA kamerasından gelen görüntüde araç ve insanları gerçek zamanlı tespit edip izleyen, çıkarımın tamamını T3 Gemstone O1 üzerinde (TIDL hızlandırıcısı, internetsiz) yapan algı modülü.

> Durum: geliştirme sürüyor (faz 0 — temel). Henüz doldurulmamış bölümler ilgili fazda tamamlanır.

## Problem ve kullanım senaryosu

İnsansız hava ve kara araçları, keşif, arama-kurtarma ve trafik gözetimi görevlerinde çevresindeki araç ve insanları anlık olarak bilmek zorundadır. Görüntüyü buluta ya da yer istasyonuna göndermek bant genişliği, gecikme ve bağlantı kopması riski taşır; sahada bağlantı çoğu zaman yoktur. Bu yüzden algı, aracın üzerindeki düşük güçlü kartta (uçta) yapılır: T3 Gemstone O1'in C7x/MMA hızlandırıcısı tespiti, CPU ise takip ve uygulama mantığını yürütür. Çıktı: nesne kutuları, iz kimlikleri ve (isteğe bağlı) otopilot/ROS 2 mesajı.

## Donanım düzeneği

Planlanan düzenek: T3 Gemstone O1 + USB UVC kamera. Kesin kamera modeli ve fotoğraf kart geldiğinde eklenecek (faz 3).

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + t3-gem-o1-edgeai 11.0.

Kurulum tamamlandıktan sonra uygulama internet bağlantısı olmadan çalışmalıdır.

```bash
# Kurulum (repo kök dizininden). Model dosyası repodadır (model/), indirme gerekmez.
pip install -r takimlar/gemscout/requirements.txt

# Uygulama bilgisi ve kullanılacak çıkarım sağlayıcısı
PYTHONPATH=takimlar/gemscout/src python3 -m gemscout

# test-seti/ ile değerlendirme (repo kök dizininden; degerlendir.sh'ı çalıştırır)
sudo python3 olcum/calistir.py --takim gemscout
```

Geliştirme ortamı (PC/CI): `bash takimlar/gemscout/gelistirme/kur.sh` ve `bash takimlar/gemscout/gelistirme/denetle.sh`.

## Model

- **Mimari:** YOLOX-tiny-lite, giriş 416×416 (TI model zoo, TIDL uyumlu "lite" varyantı; NMS grafikte). Yedek: YOLOX-nano-lite.
- **Model biçimi:** ONNX; hızlandırıcı için TIDL 11.0 artefaktları.
- **Model dosyaları:** `model/yolox_tiny_lite_416x416_20220217.onnx` (20 MB) ve TIDL için `.prototxt`; kaynak ve SHA256: [model/README.md](model/README.md).
- **Görev türü:** Nesne tespiti (sınıflar: insan, araç) + takip.
- **Başarım metriği ve gerekçesi:** mAP@0.5 (COCO tarzı 101 noktalı AP, sınıf ortalaması). Uçuş/sürüş görevinde önemli olan nesnenin bulunması ve kabaca konumlanmasıdır; 0.5 IoU eşiği küçük ve uzak nesnelerde kutu sınırı belirsizliğini cezalandırmadan tespit kalitesini ölçer. Ek metrikler: mAP@0.5:0.95, precision, recall, FPS, gecikme.
- **Eğitim verisi:** VisDrone2019-DET train (doğrulama: val) — İHA'dan çekilmiş kentsel görüntüler; 10 sınıf insan (pedestrian, people) ve araç (car, van, truck, bus, motor) olarak birleştirilir, yok sayılan bölgeler maskelenir (`training/visdrone_donustur.py`, YOLO + COCO JSON). Lisansı belirsiz olduğu için yalnız eğitimde kullanılır, repoda yayımlanmaz; not defteri kendisi indirir. Test setiyle yakın kopya olmadığı `training/ayrim_denetle.py` (algısal özet) ile denetlenir.
- **Test verisi:** `test-seti/`: Mendeley Data "Drone Imagery Object Detection - YOLO" (Litvanya, 13 drone videosu, 45–90 m) kümesinden 193 kare (640×360), sınıflar insan (pedestrian) / araç (car, bus, truck), YOLO etiketleri ([Test Seti Biçimleri](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/test-set-formats)). `training/test_seti_mendeley.py` ile belirlenimci seçilir: her videodan eşit aralıklı kareler, yaya içeren videolarda yaya içeren karelerden iki kat (kutular: 491 insan, 6019 araç). Görüntüler gözle denetlendi; yüksekten çekim olduğundan yüz ve plaka okunmaz. Eğitim verisi (VisDrone, Çin) farklı kaynaktır; `egit.sh` eğitimden önce `training/ayrim_denetle.py` ile yakın kopya denetler. Atıf: [test-seti/atif.md](test-seti/atif.md). Faz 0'daki 40 görüntülük sokak seviyesi küme (`training/test_seti_hazirla.py`, Open Images) yerini buna bıraktı.
- **Eğitim süreci:** `training/egit.sh` (yerel GPU) ve onu çağıran `training/gemscout_egitim.ipynb` (Colab, T4): TI edgeai-mmdetection (sabit commit), Python 3.10 sanal ortamı, torch 2.4.0, mmcv 2.2.0; `training/yolox_tiny_lite_gemscout.py` yapılandırmasıyla TI COCO ağırlıklarından 2 sınıfa ince ayar (416×416, 30 epoch, en iyi doğrulama mAP'li checkpoint), `torch2onnx` ile ONNX + TIDL prototxt. Eğitim kartta yapılmaz; internet gerektirir. CPU kuru koşusu oturumda doğrulandı (sentetik 4 görüntü, 1 epoch); asıl eğitim sonucu henüz yok.
- **Hızlandırıcıya derleme:** Faz 2'de (TI edgeai araçları, TIDL 11.0).
- **Hızlandırıcıda / CPU'da çalışan kısım:** Faz 2'de ölçülüp yazılacak. Kod, TIDL sağlayıcısı yoksa CPU'ya düşer ve bunu `sonuc.json` → `ek_metrikler.tidl_kullanildi` ile bildirir.
- **Hazır model kullanıldıysa:** TI edgeai-modelzoo `yolox_tiny_lite_416x416_20220217` (COCO ön-eğitimli; BSD-3-Clause, Texas Instruments; mimari YOLOX/MMDetection, Apache-2.0). Faz 1'de insan/araç için ince ayar yapılacak.

## Sonuçlar

Ölçüm: `python3 olcum/calistir.py --takim gemscout` → `sonuc.json`. Ortam yanında yazılıdır; kart ölçümleri faz 2–4'te eklenecek.

| | x86 CPU — geliştirme konteyneri (4 çekirdek Xeon) |
|---|---|
| mAP@0.5 | 0.0519 |
| mAP@0.5:0.95 | 0.027 |
| AP@0.5 insan / araç | 0.0003 / 0.1035 |
| Precision / recall (skor ≥ 0.3, IoU 0.5) | 0.8482 / 0.0395 |
| FPS | 55.0 |
| Gecikme ortalama / p95 (ms) | 18.2 / 23.0 |
| Hızlandırıcı | yok (`tidl_kullanildi` = 0) |

Model: ince ayarsız COCO ön-eğitimli YOLOX-tiny-lite; onnxruntime CPU. Test seti: 193 karelik hava kümesi. COCO modeli yukarıdan görülen küçük nesnelerde zayıf; ince ayarlı model (VisDrone) faz 1/04'te bu tabloya eklenecek. Gecikme yalnız model çağrısını ölçer (ön/son işleme hariç).

Önceki ölçüm (faz 0, 40 görüntülük sokak seviyesi küme, aynı model): mAP@0.5 0.4145 — x86 geliştirme konteyneri, GitHub Actions x86 ve arm64'te aynı; FPS 63.2 / 24.1 / 23.5 (4018a70).

## Demo videosu

Faz 4'te eklenecek.

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir.

## Kullanılan yapay zekâ araçları

Claude Code: kod, test, belge yazımı ve geliştirme planının yürütülmesi. Tüm sonuçlar betiklerle ölçülür.

## Takım ve lisans

- **Takım:** gemscout
- **Takım Kaptanı:** muskec06
- **Üyeler:** muskec06
- **Danışman:** yok
- **Lisans:** Bu repodaki çalışmalar referans repodaki lisans koşullarına tabidir; [LICENSE](LICENSE) dosyasına bakın.
- **Üçüncü taraf model, veri seti ve kütüphaneler:**
  - TI edgeai-modelzoo YOLOX-tiny-lite ağırlıkları — BSD-3-Clause (Texas Instruments); YOLOX ve MMDetection kodu — Apache-2.0.
  - Eğitimde (repoda değil, betik indirir): TI edgeai-tensorlab — edgeai-mmdetection ve edgeai-mmdeploy (BSD-3-Clause TI + Apache-2.0 OpenMMLab), edgeai-modeloptimization/torchmodelopt (BSD-3-Clause TI); PyTorch (BSD-3-Clause), MMCV/MMEngine (Apache-2.0); VisDrone2019-DET (lisans belirtilmemiş; yalnız eğitim, yayımlanmaz).
  - Test seti: Kömürcü, Kürşat (2024), "Drone Imagery Object Detection - YOLO", Mendeley Data, V1, doi: 10.17632/2x835nv2nh.1 — CC BY 4.0; değişiklikler: kare seçimi, sınıf birleştirme, 640 piksele küçültme ([test-seti/atif.md](test-seti/atif.md)).
  - Open Images V7 (faz 0 test seti, artık repoda değil; betik `training/test_seti_hazirla.py`) — etiketler CC BY 4.0, görüntüler CC BY 2.0.
  - onnxruntime (MIT), NumPy (BSD-3-Clause), OpenCV (Apache-2.0).
