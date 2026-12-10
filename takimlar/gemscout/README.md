# gemscout

İHA/İKA kamerasından gelen görüntüde araç ve insanları gerçek zamanlı tespit edip izleyen, çıkarımın tamamını T3 Gemstone O1 üzerinde (TIDL hızlandırıcısı, internetsiz) yapan algı modülü.

> Durum: model, TIDL derlemesi ve uygulama hattı tamam; PC TIDL emülasyonunda doğrulandı. Kart üzerindeki ölçümler (FPS, uçtan uca) kart erişimi gelince eklenecek.

## Problem ve kullanım senaryosu

İnsansız hava ve kara araçları, keşif, arama-kurtarma ve trafik gözetimi görevlerinde çevresindeki araç ve insanları anlık olarak bilmek zorundadır. Görüntüyü buluta ya da yer istasyonuna göndermek bant genişliği, gecikme ve bağlantı kopması riski taşır; sahada bağlantı çoğu zaman yoktur. Bu yüzden algı, aracın üzerindeki düşük güçlü kartta (uçta) yapılır: T3 Gemstone O1'in C7x/MMA hızlandırıcısı tespiti, CPU ise takip ve uygulama mantığını yürütür. Çıktı: nesne kutuları, iz kimlikleri ve (isteğe bağlı) otopilot/ROS 2 mesajı.

## Donanım düzeneği

Planlanan düzenek: T3 Gemstone O1 (TI AM67A: 4× Cortex-A53, C7x/MMA ~4 TOPS) + USB UVC kamera (720p, ör. Logitech C270; MJPG 1280×720) + 5 V güç adaptörü; isteğe bağlı MIPI CSI kamera (GStreamer kaynağı, `--kaynak gst:...`). Kart tüm çıkarımı internetsiz yapar; sonuçlar yerel ağda MJPEG görüntü yayını ve UDP-JSON ile verilir. Düzenek fotoğrafı kart ve kamera elimize geçince eklenecek (henüz yok).

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + t3-gem-o1-edgeai 11.0.

Kurulum tamamlandıktan sonra uygulama internet bağlantısı olmadan çalışmalıdır.

```bash
# Kurulum (repo kök dizininden). Model ve TIDL artefaktları repodadır (model/), indirme gerekmez.
pip install -r takimlar/gemscout/requirements.txt
bash takimlar/gemscout/kurulum.sh   # SHA256 ve modül denetimi; TIDL sağlayıcısını bildirir

# Uygulama bilgisi ve kullanılacak çıkarım sağlayıcısı
PYTHONPATH=takimlar/gemscout/src python3 -m gemscout

# Canlı tespit: USB kamera (/dev/video0), video dosyası ya da görüntü klasörü
PYTHONPATH=takimlar/gemscout/src python3 -m gemscout calistir --kaynak /dev/video0 --sure 60 --ozet ozet.json
#   ek çıktılar: --video demo.mp4 (kutu/iz/FPS bindirmeli), --mjpeg 8080 (tarayıcıda http://<kart>:8080/),
#   --izler iz.csv (kare, iz no, sınıf, kutu, skor); --udp adres:port (kare başına JSON, K-034);
#   --parcalar 1x1|2x1|3x2

# test-seti/ ile değerlendirme (repo kök dizininden; degerlendir.sh'ı çalıştırır)
sudo python3 olcum/calistir.py --takim gemscout
```

`calistir.py` bu iki adımı kendisi yapar (`requirements.txt`, sonra `kurulum.sh`). Kartta TIDL sağlayıcılı onnxruntime referans imajdan gelir; `model/tidl/yolox_tiny_lite_gemscout/` artefaktları kendiliğinden kullanılır (`GEMSCOUT_TIDL_ARTIFACTS` ile değiştirilebilir). Sağlayıcı yoksa ya da artefakt açılamazsa CPU'ya düşülür ve `sonuc.json` → `ek_metrikler.tidl_kullanildi` = 0 olur.

Geliştirme ortamı (PC/CI): `bash takimlar/gemscout/gelistirme/kur.sh` ve `bash takimlar/gemscout/gelistirme/denetle.sh`.

## Model

- **Mimari:** YOLOX-tiny-lite, giriş 416×416 (TI model zoo, TIDL uyumlu "lite" varyantı; NMS grafikte). Yedek: YOLOX-nano-lite.
- **Model biçimi:** ONNX (opset 17, IR 8); hızlandırıcı için TIDL 11_00_06_00 artefaktları (`model/tidl/`, INT8 + 10 katman 16 bit, 6.9 MB).
- **Model dosyaları:** `model/yolox_tiny_lite_gemscout.onnx` (20 MB, ince ayarlı, varsayılan) ve TIDL için `.prototxt`; karşılaştırma için hazır COCO modeli `model/yolox_tiny_lite_416x416_20220217.onnx`. Kaynak ve SHA256: [model/README.md](model/README.md).
- **Görev türü:** Nesne tespiti (sınıflar: insan, araç) + takip (ByteTrack benzeri, `src/gemscout/takip.py`). Uygulama hattı: kaynak (USB/MIPI kamera, video, klasör) → 2×1 parçalı tespit → takip → bindirmeli MP4 / MJPEG yayını / UDP-JSON (`python3 -m gemscout calistir`).
- **Başarım metriği ve gerekçesi:** mAP@0.5 (COCO tarzı 101 noktalı AP, sınıf ortalaması). Uçuş/sürüş görevinde önemli olan nesnenin bulunması ve kabaca konumlanmasıdır; 0.5 IoU eşiği küçük ve uzak nesnelerde kutu sınırı belirsizliğini cezalandırmadan tespit kalitesini ölçer. Sınıf ortalaması, sayıca az olan insan sınıfının (491 kutu, araç 6019) sonucu gizlenmesin diye seçildi. Ek metrikler: mAP@0.5:0.95, sınıf başına AP, precision/recall (skor ≥ 0.3), FPS, gecikme. Değerlendirme 2×1 parçalı taramayla yapılır (K-027, K-029): 1280×720 kare iki örtüşen parçaya bölünür; kamera hattında da aynı ayar kullanılır.
- **Eğitim verisi:** VisDrone2019-DET train (doğrulama: val) — İHA'dan çekilmiş kentsel görüntüler; 10 sınıf insan (pedestrian, people) ve araç (car, van, truck, bus, motor) olarak birleştirilir, yok sayılan bölgeler maskelenir (`training/visdrone_donustur.py`, YOLO + COCO JSON). Lisansı belirsiz olduğu için yalnız eğitimde kullanılır, repoda yayımlanmaz; not defteri kendisi indirir. Test setiyle yakın kopya olmadığı `training/ayrim_denetle.py` (algısal özet) ile denetlenir.
- **Test verisi:** `test-seti/`: Mendeley Data "Drone Imagery Object Detection - YOLO" (Litvanya, 13 drone videosu, 45–90 m) kümesinden 193 kare (özgün 1280×720, K-030), sınıflar insan (pedestrian) / araç (car, bus, truck), YOLO etiketleri ([Test Seti Biçimleri](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/test-set-formats)). `training/test_seti_mendeley.py` ile belirlenimci seçilir: her videodan eşit aralıklı kareler, yaya içeren videolarda yaya içeren karelerden iki kat (kutular: 491 insan, 6019 araç). Görüntüler gözle denetlendi: 45–90 m'den tepeden çekim, en büyük yaya ~35 px'lik silüet; yüz ve plaka okunmaz. Eğitim verisi (VisDrone, Çin) farklı kaynaktır; `egit.sh` eğitimden önce `training/ayrim_denetle.py` ile yakın kopya denetler. Atıf: [test-seti/atif.md](test-seti/atif.md). Faz 0'daki 40 görüntülük sokak seviyesi küme (`training/test_seti_hazirla.py`, Open Images) yerini buna bıraktı.
- **Eğitim süreci:** `training/egit.sh` (yerel GPU), onu çağıran `training/gemscout_egitim.ipynb` (Colab) ve `training/kaggle_egitim.py` (Kaggle Notebooks): TI edgeai-mmdetection (sabit commit), Python 3.10 sanal ortamı, torch 2.4.0, mmcv 2.2.0; `training/yolox_tiny_lite_gemscout.py` yapılandırmasıyla TI COCO ağırlıklarından 2 sınıfa ince ayar (416×416, çok ölçekli 320–512, 30 epoch, lr 0.002, EMA), `torch2onnx` ile ONNX + TIDL prototxt. Modeller Kaggle T4 GPU'da eğitildi (kurulum ~25 dk). v1: tüm kare (416'ya küçültülmüş), 30 epoch, 2 sa 23 dk; VisDrone test-dev doğrulaması bbox mAP@0.5 0.379. v2 (varsayılan, K-027): VisDrone küçültülmeden 640 px parçalara bölündü (39.581 parça, `PARCA=640`), 8 epoch, 2 sa 5 dk; parçalı test-dev doğrulaması bbox mAP@0.5 0.612, küçük nesne mAP 0.216 (v1: 0.085; doğrulama kümeleri farklı olduğundan doğrudan kıyaslanmaz). Eğitim kartta yapılmaz; internet gerektirir.
- **Hızlandırıcıya derleme:** TI edgeai-tidl-tools 11_00_06_00 (kartın PSDK 11.00.00.06 sürümüyle eşleşir, K-031): `bash training/tidl_kur.sh`, `training/kalibrasyon_sec.py` (VisDrone train'den 64 parça), `training/tidl_derle.py` (INT8, asimetrik, uç katmanlar 16 bit; K-033). Artefaktlar `model/tidl/` altında; komutlar [model/README.md](model/README.md).
- **Hızlandırıcıda / CPU'da çalışan kısım:** Modelin tamamı C7x/MMA'da: onnxruntime grafiğinin 269 düğümünün 269'u tek TIDL alt-grafiğinde (121 TIDL katmanı; 84 konvolüsyon işlemin %99.8'i; YOLOX kutu çözme + NMS dahil), çıkarım başına 3.2 GMAC; 10 katman 16 bit, gerisi INT8. ARM'de yalnız görüntü okuma, parçalara bölme, letterbox ve parça sonuçlarını birleştiren NMS kalır. Ayrıntı: [gelistirme/katman-dokumu.md](gelistirme/katman-dokumu.md) (`training/katman_dokumu.py`, derleme çıktısından). Kod, TIDL sağlayıcısı yoksa CPU'ya düşer ve bunu `sonuc.json` → `ek_metrikler.tidl_kullanildi` ile bildirir.
- **Hazır model kullanıldıysa:** Başlangıç ağırlıkları TI edgeai-modelzoo `yolox_tiny_lite_416x416_20220217` (COCO ön-eğitimli; BSD-3-Clause, Texas Instruments; mimari YOLOX/MMDetection, Apache-2.0). Üzerine VisDrone ile kendi ince ayarımız yapıldı; değerlendirmede ince ayarlı model kullanılır.

## Sonuçlar

Ölçüm: `python3 olcum/calistir.py --takim gemscout` → `sonuc.json`. Ortam yanında yazılıdır. Kart ölçümleri (TIDL ve CPU, FPS) kart erişimi gelince eklenecek; henüz yoktur.

| x86 CPU — geliştirme konteyneri (4 çekirdek Xeon) | Hazır COCO modeli, tüm kare | İnce ayarlı (v2), tüm kare | **İnce ayarlı (v2), 2×1 parçalı — varsayılan** | İnce ayarlı (v2), 3×2 parçalı |
|---|---|---|---|---|
| mAP@0.5 | 0.0627 | 0.3523 | **0.5202** | 0.5632 |
| mAP@0.5:0.95 | 0.0315 | 0.195 | 0.3323 | 0.3417 |
| AP@0.5 insan / araç | 0.0002 / 0.1253 | 0.0243 / 0.6802 | 0.095 / 0.9454 | 0.1631 / 0.9633 |
| Precision / recall (skor ≥ 0.3, IoU 0.5) | 0.8483 / 0.0464 | 0.7893 / 0.6564 | 0.858 / 0.8972 | 0.7872 / 0.9204 |
| FPS | 64.2 | 70.6 | 33.5 | 10.2 |
| Gecikme ortalama / p95 (ms) | 15.6 / 17.9 | 14.2 / 16.2 | 29.9 / 33.0 | 98.4 / 110.8 |
| Hızlandırıcı | yok (`tidl_kullanildi` = 0) | yok | yok | yok |

Test seti: 193 karelik hava kümesi (1280×720); onnxruntime CPU. İnce ayar (v2: VisDrone 640 px parçalarıyla, K-027) ve parçalı tarama birlikte mAP@0.5'i 0.063'ten 0.520'ye çıkardı; araç AP 0.95. Yayalar küçük (çoğu 15 px civarı) olduğundan insan AP düşük kalıyor; 3×2 tarama onu 0.163'e çıkarıyor ama kare başına 6 model çağrısı gerektiriyor (faz 2'de TIDL hızına göre seçilecek, K-029). Parçalı taramada gecikme parçaların toplamıdır; yalnız model çağrılarını ölçer (ön/son işleme hariç). Önceki ölçümler (640 px test seti, v1 modeli) git geçmişinde.

PC TIDL emülasyonu — x86 geliştirme konteynerinde C7x benzetimi (TIDL 11_00_06_00, AM67A; INT8, asimetrik nicemleme, uç katmanlar 16 bit; K-031–K-033). Doğruluk kartla aynı olmalı; FPS benzetim hızıdır, kartı temsil etmez:

| PC TIDL emülasyonu (x86) | İnce ayarlı (v2), tüm kare | **İnce ayarlı (v2), 2×1 — varsayılan** | İnce ayarlı (v2), 3×2 |
|---|---|---|---|
| mAP@0.5 | 0.4183 | **0.541** | 0.5543 |
| mAP@0.5:0.95 | 0.2206 | 0.3371 | 0.3385 |
| AP@0.5 insan / araç | 0.0185 / 0.8181 | 0.1284 / 0.9536 | 0.1469 / 0.9617 |
| Precision / recall (skor ≥ 0.3, IoU 0.5) | 0.6682 / 0.8181 | 0.8092 / 0.9089 | 0.7343 / 0.9232 |
| Hızlandırıcı | TIDL (`tidl_kullanildi` = 1), tüm grafik tek alt-graf | TIDL | TIDL |

TIDL'in algılama son işlemesi (prototxt) ONNX grafiğindekinden ayrı çalışır; skor/NMS eşikleri ONNX'le eşitlendi ve NMS öncesi aday sınırı 200'den 1000'e çıkarıldı (kalabalık sahnelerde karede 150'ye kadar araç). Bu yüzden tüm karede TIDL, CPU'dan yüksek çıkıyor (0.418 / 0.352): CPU grafiğinin aday sınırı ayrıca incelenecek. Hazır COCO modelinin ilk derlemesi (varsayılan ayarlar, 2 kalibrasyon karesi) 2×1'de 0.0749 vermişti (CPU 0.1615).

GitHub Actions (CPU, aynı kod, 09e67f8): x86 (ubuntu-22.04) ve arm64 (ubuntu-22.04-arm, Neoverse) koşuları geliştirme konteyneriyle aynı doğruluğu verir — mAP@0.5 0.5202, insan/araç AP 0.095/0.9454; 2×1 FPS x86 12.9, arm64 11.6 (paylaşımlı sanal makineler; kartın Cortex-A53 CPU'su bundan yavaştır, bu yüzden model kartta C7x/MMA'da çalışır).

Uygulama hattı uçtan uca (`python3 -m gemscout calistir`, özet JSON; x86 CPU, 2×1): test seti kareleriyle 26.2 FPS (kare başına yakalama 4.1 + model 30.1 + takip 0.4 ms); karede ~120 aracın olduğu kalabalık sahnede (kayan pencereyle 60 kare) 19.1 FPS, takip 4.6 ms, bindirme 4.9 ms.

Önceki ölçüm (faz 0, 40 görüntülük sokak seviyesi küme, aynı model): mAP@0.5 0.4145 — x86 geliştirme konteyneri, GitHub Actions x86 ve arm64'te aynı; FPS 63.2 / 24.1 / 23.5 (4018a70).

## Demo videosu

Henüz çekilmedi: kart ve kamera bekleniyor. Senaryo: [gelistirme/demo-senaryosu.md](gelistirme/demo-senaryosu.md) (kartta canlı USB kamera, MJPEG görüntüsünde kutu/iz/TIDL/FPS). Bağlantı çekimden sonra buraya eklenecek.

## Bu yarışmadaki katkı

Proje bu yarışma için sıfırdan geliştirilmiştir. Hazır alınan: TI'nin COCO ön-eğitimli YOLOX-tiny-lite ağırlıkları, TI eğitim (edgeai-mmdetection) ve derleme (edgeai-tidl-tools) araçları, VisDrone eğitim verisi, Mendeley test verisi. Bizim yaptıklarımız:
- VisDrone'dan 640 px parçalı eğitim verisi üretimi ve test setiyle yakın kopya denetimi (`training/visdrone_donustur.py`, `training/ayrim_denetle.py`); Kaggle/Colab/yerel GPU'da aynı tek eğitim betiği (`training/egit.sh`).
- İnce ayar: hazır modele göre test setinde mAP@0.5 0.063 → 0.520 (x86 CPU, 2×1).
- Parçalı tarama (küçük nesneler için) ve TIDL derleme ayarlarının ölçerek seçilmesi: varsayılan INT8 derlemede emülasyon mAP@0.5 0.381 iken asimetrik nicemleme, uç katmanlarda 16 bit, kalibrasyon ve TIDL son işleme eşiklerinin düzeltilmesiyle 0.541 (K-033).
- Kartın TIDL sürümünü T3 paket kaynağından çıkarıp eşleşen derleyici sürümünün seçilmesi (K-031); katman dökümü betiği.
- Uygulama: kamera/video kaynağı, ByteTrack benzeri takip, bindirme, MJPEG ve UDP-JSON çıkışı; hepsi birim testli (70 test), x86 ve arm64 CI'da.

## Kullanılan yapay zekâ araçları

Claude Code (Anthropic): kod, test, belge yazımı ve geliştirme planının yürütülmesi; eğitim Kaggle'da, derleme ve ölçümler geliştirme konteynerinde Claude Code'un çalıştırdığı betiklerle yapıldı. Kararlar `gelistirme/KARARLAR.md`'de gerekçeleriyle. README'deki tüm sayılar betiklerin ürettiği `sonuc.json` / özet JSON'larından alınmıştır; elle girilmiş sonuç yoktur.

## Takım ve lisans

- **Takım:** gemscout
- **Takım Kaptanı:** muskec06
- **Üyeler:** muskec06
- **Danışman:** yok
- **Lisans:** Bu repodaki çalışmalar referans repodaki lisans koşullarına tabidir; [LICENSE](LICENSE) dosyasına bakın.
- **Üçüncü taraf model, veri seti ve kütüphaneler:**
  - TI edgeai-modelzoo YOLOX-tiny-lite ağırlıkları — BSD-3-Clause (Texas Instruments); YOLOX ve MMDetection kodu — Apache-2.0.
  - Eğitimde (repoda değil, betik indirir): TI edgeai-tensorlab — edgeai-mmdetection ve edgeai-mmdeploy (BSD-3-Clause TI + Apache-2.0 OpenMMLab), edgeai-modeloptimization/torchmodelopt (BSD-3-Clause TI); PyTorch (BSD-3-Clause), MMCV/MMEngine (Apache-2.0); VisDrone2019-DET (lisans belirtilmemiş; yalnız eğitim, yayımlanmaz).
  - Test seti: Kömürcü, Kürşat (2024), "Drone Imagery Object Detection - YOLO", Mendeley Data, V1, doi: 10.17632/2x835nv2nh.1 — CC BY 4.0; değişiklikler: kare seçimi, sınıf birleştirme, özgün 1280×720 çözünürlük (K-030) ([test-seti/atif.md](test-seti/atif.md)).
  - Open Images V7 (faz 0 test seti, artık repoda değil; betik `training/test_seti_hazirla.py`) — etiketler CC BY 4.0, görüntüler CC BY 2.0.
  - Hızlandırıcı derlemesi (repoda değil, `training/tidl_kur.sh` indirir): TI edgeai-tidl-tools 11_00_06_00 — tidl_tools ve onnxruntime_tidl tekerleği, "Texas Instruments Text File License" (yeniden dağıtımda telif ve lisans metni korunur; ikili biçim yalnız TI cihazlarıyla kullanılır). Derlenen artefaktlar AM67A içindir.
  - onnxruntime (MIT), NumPy (BSD-3-Clause), OpenCV (Apache-2.0).
