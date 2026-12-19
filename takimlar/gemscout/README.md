# gemscout

İHA/İKA kamerasından gelen görüntüde araç ve insanları gerçek zamanlı tespit edip izleyen, çıkarımın tamamını T3 Gemstone O1 üzerinde (TIDL hızlandırıcısı, internetsiz) yapan algı modülü.

> Durum: model, TIDL derlemesi ve uygulama hattı tamam; T3 Gemstone O1 üzerinde TIDL ile ölçüldü (mAP@0.5 0.5897, model çağrısı 16.8 FPS; canlı kamera ve web sayfasıyla 25.3 FPS). Ölçüm Desktop v2026.3 imajında yapıldı; canlı USB kamerayla, tam taramada 10 dakikada ortalama 15.8 FPS. Referans Minimal v2026.1 (eMMC) imajında ölçüm henüz yapılmadı.

## Problem ve kullanım senaryosu

İnsansız hava ve kara araçları, keşif, arama-kurtarma ve trafik gözetimi görevlerinde çevresindeki araç ve insanları anlık olarak bilmek zorundadır. Görüntüyü buluta ya da yer istasyonuna göndermek bant genişliği, gecikme ve bağlantı kopması riski taşır; sahada bağlantı çoğu zaman yoktur. Bu yüzden algı, aracın üzerindeki düşük güçlü kartta (uçta) yapılır: T3 Gemstone O1'in C7x/MMA hızlandırıcısı tespiti, CPU ise takip ve uygulama mantığını yürütür. Çıktı: nesne kutuları, iz kimlikleri ve (isteğe bağlı) otopilot/ROS 2 mesajı.

## Donanım düzeneği

Düzenek: T3 Gemstone O1 (TI AM67A: 4× Cortex-A53, C7x/MMA ~4 TOPS) + USB UVC kamera (Logitech C270; MJPG 1280×720) + 5 V güç adaptörü; isteğe bağlı MIPI CSI kamera (GStreamer kaynağı, `--kaynak gst:...`). Kart tüm çıkarımı internetsiz yapar; sonuçlar HDMI ekranda, yerel ağda bir web sayfasında ve UDP-JSON ile verilir. Düzenek fotoğrafı henüz eklenmedi.

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + t3-gem-o1-edgeai 11.0.

Kurulum tamamlandıktan sonra uygulama internet bağlantısı olmadan çalışmalıdır.

```bash
# Kurulum (repo kök dizininden). Model ve TIDL artefaktları repodadır (model/), indirme gerekmez.
pip install -r takimlar/gemscout/requirements.txt
bash takimlar/gemscout/kurulum.sh   # SHA256 ve modül denetimi; TIDL sağlayıcısını bildirir

# Uygulama bilgisi ve kullanılacak çıkarım sağlayıcısı
PYTHONPATH=takimlar/gemscout/src python3 -m gemscout

# Canlı tespit: USB kamera, video dosyası ya da görüntü klasörü. Kartta TIDL için önce:
#   sudo su; source /opt/t3-edgeai-env
PYTHONPATH=takimlar/gemscout/src python3 -m gemscout calistir --kaynak /dev/video2 --sure 60 --ozet ozet.json
#   ek çıktılar: --video demo.mp4 (kutu/iz/FPS bindirmeli), --web 8080 (aynı ağda http://<kart>:8080/),
#   --ekran (HDMI tam ekran; Esc ile çıkılır);
#   --izler iz.csv (kare, iz no, sınıf, kutu, skor); --udp adres:port (kare başına JSON, K-034);
#   --parcalar 1x1|2x1|2x2; --tam-tarama (kamera/videoda her karede iki parça; varsayılan dönüşümlü);
#   --sirali (iş parçacığısız); --ayrinti (ekranda süre dağılımı)

# Canlı demo, tek komut (kartta): kamerayı bulur, TIDL ortamını yükler; web sayfası ya da HDMI ekran
sudo bash takimlar/gemscout/gelistirme/demo.sh web 60
sudo bash takimlar/gemscout/gelistirme/demo.sh ekran 60

# test-seti/ ile değerlendirme (repo kök dizininden; degerlendir.sh'ı çalıştırır)
sudo python3 olcum/calistir.py --takim gemscout
```

`calistir.py` bu iki adımı kendisi yapar (`requirements.txt`, sonra `kurulum.sh`). Kartta TIDL sağlayıcılı onnxruntime referans imajdan gelir; varsayılan modelin `model/tidl/yolox_tiny_lite_gemscout_640/` artefaktları kendiliğinden kullanılır (`GEMSCOUT_TIDL_ARTIFACTS` ile değiştirilebilir). Sağlayıcı yoksa ya da artefakt açılamazsa CPU'ya düşülür ve `sonuc.json` → `ek_metrikler.tidl_kullanildi` = 0 olur.

USB kamera: kullandığımız imajda `uvcvideo` sürücüsü hazır gelmiyor; bir kez kurulur (internet gerekir). Kartta `/dev/video0` ve `/dev/video1` kamera değil VPU'dur; C270 bizde `/dev/video2` oldu (`v4l2-ctl --list-devices` ile bakın, `--kaynak`'a o yolu verin). Loş ışıkta kameranın hızı yarıya düşmesin diye ikinci komut:

```bash
sudo apt install kernel-module-uvcvideo-$(uname -r) && sudo modprobe uvcvideo
v4l2-ctl -d /dev/video2 -c exposure_dynamic_framerate=0
```

Edge AI paketi ilk kez kurulduktan sonra TIDL "IPC init failed" hatası verirse (uygulama CPU'ya düşer, `tidl_kullanildi` = 0) kartı kapatıp gücünü kesin ve yeniden açın: kartımızda yazılımsal yeniden başlatma yetmedi, güç kesilince düzeldi.

Geliştirme ortamı (PC/CI): `bash takimlar/gemscout/gelistirme/kur.sh` ve `bash takimlar/gemscout/gelistirme/denetle.sh`.

## Model

- **Mimari:** YOLOX-tiny-lite, giriş 640×640 (v3; v2 416×416; TI model zoo, TIDL uyumlu "lite" varyantı; NMS grafikte). Yedek: YOLOX-nano-lite.
- **Model biçimi:** ONNX (opset 17, IR 8); hızlandırıcı için TIDL 11_00_06_00 artefaktları (`model/tidl/<model>/`, INT8 + 10 katman 16 bit, 6.9 MB).
- **Model dosyaları:** `model/yolox_tiny_lite_gemscout_640.onnx` (20 MB, ince ayarlı v3, varsayılan; K-036), yedek `model/yolox_tiny_lite_gemscout.onnx` (v2, 416 giriş; kartta hız yetmezse `--model` ile) ve TIDL için `.prototxt`'leri; karşılaştırma için hazır COCO modeli `model/yolox_tiny_lite_416x416_20220217.onnx`. Kaynak ve SHA256: [model/README.md](model/README.md).
- **Görev türü:** Nesne tespiti (sınıflar: insan, araç) + takip (ByteTrack benzeri, `src/gemscout/takip.py`). Uygulama hattı: kaynak (USB/MIPI kamera, video, klasör) → 2×1 parçalı tespit → takip → HDMI ekran / web sayfası / bindirmeli MP4 / UDP-JSON (`python3 -m gemscout calistir`).
- **Başarım metriği ve gerekçesi:** mAP@0.5 (COCO tarzı 101 noktalı AP, sınıf ortalaması). Uçuş/sürüş görevinde önemli olan nesnenin bulunması ve kabaca konumlanmasıdır; 0.5 IoU eşiği küçük ve uzak nesnelerde kutu sınırı belirsizliğini cezalandırmadan tespit kalitesini ölçer. Sınıf ortalaması, sayıca az olan insan sınıfının (491 kutu, araç 6019) sonucu gizlenmesin diye seçildi. Ek metrikler: mAP@0.5:0.95, sınıf başına AP, precision/recall (skor ≥ 0.3), FPS, gecikme. Değerlendirme 2×1 parçalı taramayla yapılır (K-027, K-029): 1280×720 kare iki örtüşen parçaya bölünür; kamera ve video hattında aynı iki parça dönüşümlü, kare başına bir parça taranır (K-045; `--tam-tarama` ile ikisi birden).
- **Eğitim verisi:** VisDrone2019-DET train (doğrulama: val) — İHA'dan çekilmiş kentsel görüntüler; 10 sınıf insan (pedestrian, people) ve araç (car, van, truck, bus, motor) olarak birleştirilir, yok sayılan bölgeler maskelenir (`training/visdrone_donustur.py`, YOLO + COCO JSON). Lisansı belirsiz olduğu için yalnız eğitimde kullanılır, repoda yayımlanmaz; not defteri kendisi indirir. Test setiyle yakın kopya olmadığı `training/ayrim_denetle.py` (algısal özet) ile denetlenir.
- **Test verisi:** `test-seti/`: Mendeley Data "Drone Imagery Object Detection - YOLO" (Litvanya, 13 drone videosu, 45–90 m) kümesinden 193 kare (özgün 1280×720, K-030), sınıflar insan (pedestrian) / araç (car, bus, truck), YOLO etiketleri ([Test Seti Biçimleri](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/test-set-formats)). `training/test_seti_mendeley.py` ile belirlenimci seçilir: her videodan eşit aralıklı kareler, yaya içeren videolarda yaya içeren karelerden iki kat (kutular: 491 insan, 6019 araç). Etiketler kaynaktaki gibidir (K-040): küçük yayalarda kaynak kutuları gevşek ya da birkaç piksel kaymış olabilir, bu yüzden insan AP'si IoU 0.5'te düşük çıkar (x86 CPU, v3 2×1 %20: IoU 0.5'te 0.171, 0.3'te 0.275). Görüntüler gözle denetlendi: 45–90 m'den tepeden çekim, en büyük yaya ~35 px'lik silüet; yüz ve plaka okunmaz. Eğitim verisi (VisDrone, Çin) farklı kaynaktır; `egit.sh` eğitimden önce `training/ayrim_denetle.py` ile yakın kopya denetler. Atıf: [test-seti/atif.md](test-seti/atif.md). Faz 0'daki 40 görüntülük sokak seviyesi küme (`training/test_seti_hazirla.py`, Open Images) yerini buna bıraktı.
- **Eğitim süreci:** `training/egit.sh` (yerel GPU), onu çağıran `training/gemscout_egitim.ipynb` (Colab) ve `training/kaggle_egitim.py` (Kaggle Notebooks): TI edgeai-mmdetection (sabit commit), Python 3.10 sanal ortamı, torch 2.4.0, mmcv 2.2.0; `training/yolox_tiny_lite_gemscout.py` yapılandırmasıyla TI COCO ağırlıklarından 2 sınıfa ince ayar (416×416, çok ölçekli 320–512, 30 epoch, lr 0.002, EMA), `torch2onnx` ile ONNX + TIDL prototxt. Modeller Kaggle T4 GPU'da eğitildi (kurulum ~25 dk). v1: tüm kare (416'ya küçültülmüş), 30 epoch, 2 sa 23 dk; VisDrone test-dev doğrulaması bbox mAP@0.5 0.379. v2 (K-027): VisDrone küçültülmeden 640 px parçalara bölündü (39.581 parça, `PARCA=640`), 8 epoch, 2 sa 5 dk; parçalı test-dev doğrulaması bbox mAP@0.5 0.612, küçük nesne mAP 0.216 (v1: 0.085; doğrulama kümeleri farklı olduğundan doğrudan kıyaslanmaz). v3 (varsayılan, K-035/K-036): aynı parçalar küçültülmeden 640×640 girişle (`GIRDI=640`, çok ölçekli 512–768), 8 epoch, 3 sa 10 dk; parçalı doğrulama bbox mAP@0.5 0.727, küçük nesne mAP 0.307. v1, v2 ve v3'ün üçü de TI COCO ağırlıklarından başlar (biri diğerinin devamı değildir). Eğitim kartta yapılmaz; internet gerektirir.
- **Hızlandırıcıya derleme:** TI edgeai-tidl-tools 11_00_06_00 (kartın PSDK 11.00.00.06 sürümüyle eşleşir, K-031): `bash training/tidl_kur.sh`, `training/kalibrasyon_sec.py` (VisDrone train'den 64 parça), `training/tidl_derle.py` (INT8, asimetrik, uç katmanlar 16 bit; K-033). Artefaktlar `model/tidl/` altında; komutlar [model/README.md](model/README.md).
- **Hızlandırıcıda / CPU'da çalışan kısım:** Modelin tamamı C7x/MMA'da: onnxruntime grafiğinin 269 düğümünün 269'u tek TIDL alt-grafiğinde (121 TIDL katmanı; 84 konvolüsyon işlemin %99.8'i; YOLOX kutu çözme + NMS dahil), çıkarım başına 7.6 GMAC (v3, 640 giriş; v2 3.2 GMAC); 10 katman 16 bit, gerisi INT8. ARM'de yalnız görüntü okuma, parçalara bölme, letterbox ve parça sonuçlarını birleştiren NMS kalır. Ayrıntı: [gelistirme/katman-dokumu.md](gelistirme/katman-dokumu.md) (`training/katman_dokumu.py`, derleme çıktısından). Kod, TIDL sağlayıcısı yoksa CPU'ya düşer ve bunu `sonuc.json` → `ek_metrikler.tidl_kullanildi` ile bildirir.
- **Hazır model kullanıldıysa:** Başlangıç ağırlıkları TI edgeai-modelzoo `yolox_tiny_lite_416x416_20220217` (COCO ön-eğitimli; BSD-3-Clause, Texas Instruments; mimari YOLOX/MMDetection, Apache-2.0). Üzerine VisDrone ile kendi ince ayarımız yapıldı; değerlendirmede ince ayarlı model kullanılır.

## Sonuçlar

Ölçüm: `python3 olcum/calistir.py --takim gemscout` → `sonuc.json`. Ortam yanında yazılıdır. Ham JSON'lar: [docs/kart-olcum/](docs/kart-olcum/README.md).

**Kart — T3 Gemstone O1** (19 Aralık 2026; Desktop v2026.3 imajı SD karttan, Ubuntu 22.04.5, t3-gem-o1-edgeai 11.0-3; referans Minimal v2026.1/eMMC imajı değil). Aynı 193 karelik test seti, %5 örtüşme; FPS ve gecikme yalnız model çağrıları (parçaların toplamı):

| Kart | **v3, 2×1 — varsayılan** (TIDL) | v3, 2×1 (CPU) | v3, 2×2 (TIDL) | v3, 2×2 (CPU) | v2, 2×1 (TIDL) | v2, 2×1 (CPU) | v2, 2×2 (TIDL) | v2, 2×2 (CPU) |
|---|---|---|---|---|---|---|---|---|
| mAP@0.5 | **0.5897** | 0.5826 | 0.5945 | 0.5945 | 0.5407 | 0.5253 | 0.5402 | 0.5411 |
| mAP@0.5:0.95 | 0.3283 | 0.3466 | 0.329 | 0.3427 | 0.3407 | 0.3335 | 0.341 | 0.3318 |
| AP@0.5 insan / araç | 0.2088 / 0.9705 | 0.198 / 0.9673 | 0.2121 / 0.9768 | 0.225 / 0.9639 | 0.1264 / 0.9549 | 0.1072 / 0.9433 | 0.1199 / 0.9604 | 0.1258 / 0.9563 |
| Precision / recall (skor ≥ 0.3, IoU 0.5) | 0.8796 / 0.9214 | 0.8704 / 0.9209 | 0.8665 / 0.9266 | 0.8268 / 0.9226 | 0.8229 / 0.9103 | 0.8409 / 0.9054 | 0.8193 / 0.9072 | 0.8019 / 0.9031 |
| FPS | **16.8** | 0.318 | 9.1 | 0.157 | 28.4 | 0.734 | 16.3 | 0.352 |
| Gecikme ortalama / p95 (ms) | 59.4 / 88.5 | 3142.6 / 3108.6 | 110.2 / 130.1 | 6350.4 / 7166.6 | 35.2 / 65.0 | 1362.5 / 1411.8 | 61.2 / 81.2 | 2837.5 / 3491.5 |
| `tidl_kullanildi` | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |

Varsayılan sütun jüri komutuyla (`sudo python3 olcum/calistir.py --takim gemscout`, temiz klon) alındı; toplam 87 sn. TIDL sütunları K-046 sonrası koddur: parça sınırında kesilip iki kez sayılan nesne artık tek kutudur (aynı tespitlerle 2×1 mAP@0.5 0.5887 → 0.5897; sınıra değen araç kutusu 554 → 452, etiketli 439). CPU sütunları ve aşağıdaki x86/emülasyon tabloları K-046 öncesidir; o kodda v3'ün kart sonuçları PC TIDL emülasyonuyla (0.5887 / 0.5879) ve x86 CPU ile (0.5826 / 0.5945) aynıydı, internetsiz koşu da o kodla yapıldı. Varsayılan ayarda TIDL, kartın kendi CPU'sundan yaklaşık 53 kat hızlıdır (16.841 / 0.318 FPS).

Uygulama hattı kartta uçtan uca (TIDL; test seti kareleri diskten JPEG olarak okunur, **canlı kamera değildir**; görüntü çıktısı kapalı). "Önce", ön/son işleme hızlandırılmadan önceki koddur (275900f); tespitler ve izler iki sürümde dosya düzeyinde aynıdır (K-042):

| Kart, TIDL | **v3, 2×1 paralel (varsayılan)** | v3, 2×1 `--sirali` | v3, 2×1 `--donusumlu` | v3, 2×2 | v2, 2×1 | v2, 2×2 |
|---|---|---|---|---|---|---|
| FPS uçtan uca | **14.8** | 7.5 | 24.2 | 8.4 | 21.7 | 14.9 |
| FPS uçtan uca, önce | 5.4 | 4.8 | 7.3 | 3.9 | 5.6 | 4.2 |
| Yakalama / ön işleme ortalama (ms) | 38.6 / 47.8 | 28.0 / 23.5 | 35.5 / 28.9 | 37.5 / 64.5 | 34.6 / 37.4 | 33.1 / 55.7 |
| Model ortalama (ms) | 65.6 | 59.4 | 35.0 | 117.3 | 40.6 | 65.3 |
| Son işleme / takip ortalama (ms) | 22.7 / 21.0 | 9.2 / 11.7 | 13.6 / 21.4 | 33.3 / 21.9 | 20.6 / 18.8 | 27.6 / 19.3 |

Paralel hatta adımlar eş zamanlı yürür ve dört A53 çekirdeğini paylaşır: tek tek süreleri uzar, hızı en yavaş adım (model) belirler. Varsayılan ayar 15 FPS hedefinin hemen altındadır; v2 hedefi geçer ama mAP@0.5'i 0.05 düşürür, bu yüzden varsayılan v3 2×1 kalır (K-041, K-042). Kamera ve videoda varsayılan dönüşümlü taramadır (öteki parçanın tespitleri bir kare eski kalır; K-045). Klasör kaynağında kareler kuyrukta beklediğinden bu JSON'lardaki `gecikme` canlı gecikmeyi göstermez.

**Canlı kamera** — aynı kart, Logitech C270 (USB, 1280×720 MJPG, 30 FPS; `exposure_dynamic_framerate=0`), 60 sn'lik koşular (CPU 90 sn), görüntü çıktısı kapalı. Gecikme: kare kartta elde edildikten izler çıkana dek geçen süre (sensör ve USB süresi hariç):

| Kart, canlı kamera | v3, 2×1 `--tam-tarama` | v3, 2×1 tam, `--sirali` | **v3, 2×1 dönüşümlü (varsayılan)** | v3, 2×2 | v2, 2×1 | v3, 2×1 (CPU) | v3, 2×2 (CPU) |
|---|---|---|---|---|---|---|---|
| FPS uçtan uca | 14.8 | 7.6 | **26.4** | 8.0 | 25.6 | 0.196 | 0.098 |
| Gecikme ortalama / p95 (ms) | 243 / 276 | 103 / 111 | 111 / 202 | 411 / 433 | 127 / 148 | 14041 / 15097 | 26269 / 29872 |
| Yakalama / ön işleme ortalama (ms) | 35.5 / 46.1 | 28.5 / 23.5 | 36.8 / 25.3 | 38.0 / 60.5 | 35.6 / 36.1 | 222.7 / 96.0 | 405.5 / 163.9 |
| Model ortalama (ms) | 63.4 | 56.1 | 31.9 | 117.0 | 35.1 | 4918 | 9813 |
| Son işleme / takip ortalama (ms) | 20.9 / 17.3 | 9.7 / 13.8 | 14.8 / 13.7 | 33.4 / 9.9 | 20.1 / 9.6 | 45.0 / 33.7 | 74.8 / 26.6 |

Kararlılık (v3 2×1 tam tarama, TIDL, 10 dk kesintisiz): ortalama 15.8 FPS, 9508 kare, gecikme ortalama 241 / p95 267 ms; hız zamanla düşmedi, boş bellek sabit kaldı (~1.68 GB), kart sıcaklığı 80 °C'den 85 °C'ye çıkıp dengelendi. Paralel hat hızı ikiye katlar ama gecikmeyi artırır; en düşük gecikme `--sirali`'dedir. Canlı koşular hız ölçümüdür, sahne etiketli olmadığından doğruluk ölçülmedi.

**İzleme açıkken** — aynı kart ve kamera, v3 2×1 dönüşümlü, 60 sn, sistem OpenCV'si 4.5.4 (yukarıdaki tablo pip OpenCV 4.10 ile; JPEG'i daha hızlı çözer). Görüntü: izleyiciye verilen kare hızı; web'de izleyici kartın kendisindedir, Wi-Fi hızı dahil değildir:

| Kart, izleme | İzleme yok | **Web sayfası** | HDMI ekran | Web, `--tam-tarama` | Web, 720p video dosyası |
|---|---|---|---|---|---|
| Tespit FPS | 25.0 | **25.3** | 19.2 | 14.2 | 24.3 |
| Görüntü FPS | – | **25.3** | 15.2 | 14.2 | 18.3 |
| Görüntü FPS, K-044/K-045 öncesi | – | 11.3 | 11.4 | – | – |
| Gecikme ortalama / p95 (ms) | 147 / 195 | 150 / 184 | 258 / 324 | 363 / 387 | 193 / 222 |

K-046 sonrası kodla, ~20 araçlı otopark sahnesinde web 22.6 FPS'tir (gecikme 271 ms); aynı sahnede önceki kod 25 sn'de 19.8 FPS verdi. Web sayfasında kart, kameranın JPEG karesini yeniden kodlamadan kutu koordinatlarıyla birlikte yollar; kutuları tarayıcı çizer, çıkarım ve takip kartta kalır. HDMI'da çizim ve pencere kartın işlemcisini kullandığından hız düşer. Video dosyası sütununda kaynak, test seti karelerinden üretilmiş MP4'tür ve kareler kartta JPEG'e kodlanır.


Geliştirme ortamı ölçümleri:

| x86 CPU — geliştirme konteyneri (4 çekirdek Xeon) | Hazır COCO modeli, tüm kare | v2 (416), 2×1 %20 | v3 (640), tüm kare | v3, 2×1 %20 | **v3, 2×1 %5 — varsayılan** | v3, 2×2 %5 |
|---|---|---|---|---|---|---|
| mAP@0.5 | 0.0627 | 0.5202 | 0.4367 | 0.5663 | **0.5826** | 0.5945 |
| mAP@0.5:0.95 | 0.0315 | 0.3323 | 0.2694 | 0.3457 | 0.3466 | 0.3427 |
| AP@0.5 insan / araç | 0.0002 / 0.1253 | 0.095 / 0.9454 | 0.1036 / 0.7698 | 0.1709 / 0.9617 | 0.198 / 0.9673 | 0.225 / 0.9639 |
| Precision / recall (skor ≥ 0.3, IoU 0.5) | 0.8483 / 0.0464 | 0.858 / 0.8972 | 0.8577 / 0.7252 | 0.8793 / 0.9169 | 0.8704 / 0.9209 | 0.8268 / 0.9226 |
| FPS | 64.2 | 33.5 | 28.0 | 13.8 | 13.8 | 7.0 |
| Gecikme ortalama / p95 (ms) | 15.6 / 17.9 | 29.9 / 33.0 | 35.8 / 44.2 | 72.4 / 87.9 | 72.5 / 76.8 | 143.4 / 153.8 |
| Hızlandırıcı | yok (`tidl_kullanildi` = 0) | yok | yok | yok | yok | yok |

Test seti: 193 karelik hava kümesi (1280×720); onnxruntime CPU. İnce ayar ve parçalı tarama birlikte mAP@0.5'i 0.063'ten 0.583'e çıkardı; araç AP 0.97. Parça örtüşmesi %20'den %5'e indirildi (K-038): parçalar küçülünce nesneler modelde büyür; test setinde 0.566 → 0.583, bağımsız VisDrone2019-DET val'de (548 görüntü, x86 CPU) 2×1'de fark yok (0.647 / 0.649), 2×2'de 0.655 → 0.667. 2×2 (4 çağrı), eski 3×2'den (6 çağrı) hem iyi hem ucuz olduğundan kalite seçeneği odur. Yayalar küçük (çoğu 15 px civarı) olduğundan insan AP en zayıf sınıf: 640 girişli v3, 416 girişli v2'ye göre 2×1'de 0.095'ten 0.171'e çıkardı (K-036); bedeli model başına ~2.4 kat işlem (7.6 / 3.2 GMAC). 2×2 tarama insanı 0.225'e çıkarıyor ama kare başına 4 model çağrısı gerektiriyor; kart hızı yetmediği için seçilmedi (K-041). Hız seçenekleri, ölçülmüş sırayla (2×1, kare başına işlem → mAP@0.5): v2-416 6.4 GMAC → 0.520; v3 ağırlığı 512 girişle (yeniden eğitimsiz dışa aktarım, K-039) 9.7 GMAC → 0.563; v3-640 15.2 GMAC → 0.583. v2'nin tüm kare ve 3×2 ölçümleri (0.3523 / 0.5632) git geçmişinde. Parçalı taramada gecikme parçaların toplamıdır; yalnız model çağrılarını ölçer (ön/son işleme hariç). Önceki ölçümler (640 px test seti, v1 modeli) git geçmişinde.

PC TIDL emülasyonu — x86 geliştirme konteynerinde C7x benzetimi (TIDL 11_00_06_00, AM67A; INT8, asimetrik nicemleme, uç katmanlar 16 bit; K-031–K-033). v3'te doğruluk kartla aynı çıktı; FPS benzetim hızıdır, kartı temsil etmez:

| PC TIDL emülasyonu (x86) | v2 (416), tüm kare | v2 (416), 2×1 | v2 (416), 3×2 | v3 (640), 2×1 %20 | **v3, 2×1 %5 — varsayılan** | v3, 2×2 %5 (kalite) |
|---|---|---|---|---|---|---|
| mAP@0.5 | 0.4183 | 0.541 | 0.5543 | 0.5829 | **0.5887** | 0.5879 |
| mAP@0.5:0.95 | 0.2206 | 0.3371 | 0.3385 | 0.3277 | 0.326 | 0.3185 |
| AP@0.5 insan / araç | 0.0185 / 0.8181 | 0.1284 / 0.9536 | 0.1469 / 0.9617 | 0.1959 / 0.97 | 0.2088 / 0.9685 | 0.2116 / 0.9641 |
| Precision / recall (skor ≥ 0.3, IoU 0.5) | 0.6682 / 0.8181 | 0.8092 / 0.9089 | 0.7343 / 0.9232 | 0.8573 / 0.9221 | 0.8621 / 0.9212 | 0.8133 / 0.9253 |
| Hızlandırıcı | TIDL (`tidl_kullanildi` = 1), tüm grafik tek alt-graf | TIDL | TIDL | TIDL | TIDL | TIDL |

Emülasyonda 2×2, 2×1'in önüne geçmiyor (0.5879 / 0.5887; CPU'da 0.5945 / 0.5826): iki kat çıkarım maliyetine karşılık kazanç yok. K-046 sonrası kartta 2×2 0.005 önde (0.5945 / 0.5897) ama hızı yarıya yakın (9.1 / 16.8 FPS); varsayılan 2×1 kalır.

TIDL'in algılama son işlemesi (prototxt) ONNX grafiğindekinden ayrı çalışır; skor/NMS eşikleri ONNX'le eşitlendi ve NMS öncesi aday sınırı 200'den 1000'e çıkarıldı (kalabalık sahnelerde karede 150'ye kadar araç). Bu yüzden tüm karede TIDL, CPU'dan yüksek çıkıyor (0.418 / 0.352): CPU grafiğinin aday sınırı ayrıca incelenecek. Hazır COCO modelinin ilk derlemesi (varsayılan ayarlar, 2 kalibrasyon karesi) 2×1'de 0.0749 vermişti (CPU 0.1615).

GitHub Actions (CPU, aynı kod, v2 modeliyle, 09e67f8): x86 (ubuntu-22.04) ve arm64 (ubuntu-22.04-arm, Neoverse) koşuları geliştirme konteyneriyle aynı doğruluğu verir — mAP@0.5 0.5202, insan/araç AP 0.095/0.9454; 2×1 FPS x86 12.9, arm64 11.6 (paylaşımlı sanal makineler; kartın Cortex-A53 CPU'su bundan yavaştır, bu yüzden model kartta C7x/MMA'da çalışır).

Uygulama hattı uçtan uca (`python3 -m gemscout calistir`, özet JSON; x86 CPU, 2×1, v2 modeliyle): test seti kareleriyle 26.2 FPS (kare başına yakalama 4.1 + model 30.1 + takip 0.4 ms); karede ~120 aracın olduğu kalabalık sahnede (kayan pencereyle 60 kare) 19.1 FPS, takip 4.6 ms, bindirme 4.9 ms. Hat paralel çalışır (K-037): kare okuma ve çizim/MP4 kodlama ayrı iş parçacıklarında, model ile eş zamanlı; canlı kamerada eski kare atılır. v3, 2×1, aynı 60 kare + MP4 çıktısı (x86 CPU): sıralı 9.2 FPS, paralel 9.8 FPS (CPU'da model de tüm çekirdekleri kullandığından kazanç küçük; kartta model C7x'te), `--donusumlu` 17.3 FPS (model çağrısı yarıya iner; öteki parçanın tespitleri bir kare eski kalır, takip köprüler).

Önceki ölçüm (faz 0, 40 görüntülük sokak seviyesi küme, aynı model): mAP@0.5 0.4145 — x86 geliştirme konteyneri, GitHub Actions x86 ve arm64'te aynı; FPS 63.2 / 24.1 / 23.5 (4018a70).

## Demo videosu

Henüz çekilmedi. Senaryo: [gelistirme/demo-senaryosu.md](gelistirme/demo-senaryosu.md) (kartta canlı USB kamera; ekranda kutu/iz/TIDL/FPS). Bağlantı çekimden sonra buraya eklenecek.

## Bu yarışmadaki katkı

Proje bu yarışma için sıfırdan geliştirilmiştir. Hazır alınan: TI'nin COCO ön-eğitimli YOLOX-tiny-lite ağırlıkları, TI eğitim (edgeai-mmdetection) ve derleme (edgeai-tidl-tools) araçları, VisDrone eğitim verisi, Mendeley test verisi. Bizim yaptıklarımız:
- VisDrone'dan 640 px parçalı eğitim verisi üretimi ve test setiyle yakın kopya denetimi (`training/visdrone_donustur.py`, `training/ayrim_denetle.py`); Kaggle/Colab/yerel GPU'da aynı tek eğitim betiği (`training/egit.sh`).
- İnce ayar: hazır modele göre test setinde mAP@0.5 0.063 → 0.583 (x86 CPU, 2×1); zayıf sınıf için 640 girişli v3 eğitimi: insan AP 0.095 → 0.171 (x86 CPU), 0.128 → 0.196 (TIDL emülasyonu).
- Parçalı tarama (küçük nesneler için) ve TIDL derleme ayarlarının ölçerek seçilmesi: varsayılan INT8 derlemede emülasyon mAP@0.5 0.381 iken asimetrik nicemleme, uç katmanlarda 16 bit, kalibrasyon ve TIDL son işleme eşiklerinin düzeltilmesiyle 0.541 (v2, K-033); aynı ayarlarla v3 0.583.
- Kartın TIDL sürümünü T3 paket kaynağından çıkarıp eşleşen derleyici sürümünün seçilmesi (K-031); katman dökümü betiği.
- Uygulama: kamera/video kaynağı, ByteTrack benzeri takip, HDMI ekran, web sayfası, MP4 ve UDP-JSON çıkışı; hepsi birim testli, x86 ve arm64 CI'da.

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
