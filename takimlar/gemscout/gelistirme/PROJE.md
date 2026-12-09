# gemscout — proje tanımı

## 1. Amaç
İHA ya da İKA üzerindeki kameradan gelen görüntüde araç ve insanları gerçek zamanlı tespit
edip izleyen, çıkarımı tamamen T3 Gemstone O1 üzerinde yapan algı modülü. Çıktı: kutular,
iz kimlikleri ve isteğe bağlı olarak MAVLink/ROS 2 mesajı.

## 2. Şartname özeti (esas belge: https://mth.tc/T3GS-EdgeAI)
- Teslim: 20 Aralık 2026 23.59 — fork bağlantısı + 30–90 sn kesintisiz, kurgusuz demo videosu.
- Jüri: referans ortamda `sudo python3 olcum/calistir.py --takim gemscout`; `basarili` şart.
- `degerlendir.sh` internetsiz, süre sınırı 1800 sn; `sonuc.json`: metrik_adi, metrik_degeri
  zorunlu; fps, gecikme_ort_ms, gecikme_p95_ms, ornek_sayisi, ek_metrikler isteğe bağlı.
- Test seti (nesne tespiti): `goruntuler/`, `etiketler/` (YOLO biçimi), `siniflar.txt`;
  dosya adları küçük harf/rakam/tire/alt çizgi; en çok 500 örnek önerilir.
- Puan getirenler: tekrarlanabilirlik; kendi eğitimi/ince ayarı; hızlandırıcı kullanımı ve
  hangi katmanın nerede çalıştığı; metriğin gerekçesi; test verisinin avantaj yaratmaması.
- Repo dışı model yalnız HuggingFace/Kaggle. Belgeler Türkçe. Açık kaynak, MIT.

## 3. Teknik yaklaşım
- Model: TIDL'de desteklenen hafif tespit mimarisi (aday: YOLOX-nano/tiny-lite; karar 02–03.
  adımlarda), ONNX, INT8 nicemleme, TIDL 11.0 artefaktları.
- Çıkarım: onnxruntime; sağlayıcı sırası TIDLExecutionProvider → CPUExecutionProvider.
- Metrik: mAP@0.5 (ana), ek: mAP@0.5:0.95, sınıf bazında AP, precision/recall, FPS, gecikme.
- Takip: tespit üstü hafif izleyici (aday: ByteTrack benzeri IoU eşleme), CPU'da.
- Karşılaştırma: aynı test setinde yalnız-CPU ve TIDL koşuları; README'de tablo.

## 4. Kartsız doğrulama katmanları
1. x86 CI: ruff, birim testleri, kontrol.py, calistir.py (CPU).
2. arm64 CI (ubuntu-22.04-arm): aynı koşu; aarch64 bağımlılık doğrulaması.
3. PC'de TIDL derleme + emülasyon (TI edgeai araçları, Docker/WSL2): nicemlenmiş doğruluk.
   11.0 uyumu doğrulanmadı; faz 2'nin ilk adımı.
4. Uzaktan kart, sonra kendi kartı: gerçek hızlandırıcı, FPS, referans imajda son koşu.

## 5. Fazlar
- Faz 0 Temel: iskelet + CI; veri seti ve lisans kararı; hazır modelle CPU'da uçtan uca
  `sonuc.json`; kapı.
- Faz 1 Model: veri hazırlama ve eğitim/test ayrımı; ince ayar (kişisel GPU ya da Colab);
  ONNX dışa aktarım; test-seti/ (≤500 örnek); HuggingFace'e yükleme + indir.txt; kapı.
- Faz 2 Hızlandırıcı: TIDL araç zinciri kurulumu ve 11.0 doğrulaması; derleme (kalibrasyon
  verisi eğitimden); PC emülasyon doğruluğu; katman dökümü (C7x / CPU); uzaktan kartta
  calistir.py; kurulum.sh; kapı.
- Faz 3 Uygulama: canlı kamera hattı (MIPI CSI / USB); takip; MJPEG ya da ekran çıktısı;
  isteğe bağlı MAVLink/ROS 2 çıkışı; CPU–TIDL karşılaştırması; kapı.
- Faz 4 Teslim: referans imajı sıfırdan kurup calistir.py; README'nin tamamı; düzenek
  fotoğrafı; demo videosu; K-003 dosyasının durumu; başvuru formu.

## 6. Veri planı (K-006…K-009)
| Aşama | Kaynak | Lisans durumu | Kim indirir |
| --- | --- | --- | --- |
| İlk testler (faz 0) | COCO ön-eğitimli hazır tespit modeli + Open Images V7 doğrulama kümesinden Person/Car alt kümesi (20–50 görüntü) | Görseller CC BY 2.0, etiketler CC BY 4.0 olarak listelenir; görüntü başına atıf `test-seti/ATIF.md`'de | Oturum (storage.googleapis.com erişilebilir) |
| Eğitim / ince ayar (faz 1) | VisDrone2019-DET train+val (hava görüntüsü, 10 sınıf → insan, araç) | Depoda açık lisans yok; kopyalarda CC BY-SA 3.0 ve CC BY-NC-SA 3.0 yazıyor. Yalnız eğitimde kullanılır, repoda YAYIMLANMAZ | Colab not defteri kendi indirir |
| Asıl test seti (faz 1) | Öncelik: sahibin kendi çekimi (SAHIP #8). Yoksa: Open Images'tan yüksek açılı sokak görüntüleri + CC BY lisanslı hava kümesi (aday: Mendeley "Drone Imagery Object Detection - YOLO", lisansı doğrulanacak) | Yalnız yeniden dağıtıma açıkça izin veren kaynak | Oturum |
| Sentetik (isteğe bağlı) | gelistirme/sentetik-istemler.md | Yalnız eğitime katkı; test ve demoda yok | Sahip |

Eğitim verisi ile test seti farklı kaynaklardan gelir; bu ayrım README'de ve demo
videosunda gösterilir. Ücretli abonelik gerekmez (Colab ücretsiz katmanı küçük model için
yeterli sayılır; yetmezse dur ve sor).
