# Kararlar

`K-NNN | tarih | adım | karar | gerekçe`

K-001 | 2026-12-09 | kurulum | Proje: İHA/İKA için araç-insan tespiti + takip; görev türü nesne tespiti | Şartnamedeki örnek alan; TIDL'de kanıtlı model ailesi; 11 günde yapılabilir
K-002 | 2026-12-09 | kurulum | Geliştirme belgeleri takım klasöründe (`gelistirme/`), repodaki her şey Türkçe | Şartname md. 3; takımlar yalnız kendi klasöründe değişiklik yapar
K-003 | 2026-12-09 | kurulum | Tek klasör dışı dosya: `.github/workflows/gemscout-test.yml` | Kart gelmeden x86 + arm64'te calistir.py koşusu; kural ihlali sayılırsa faz 4'te kaldırılır (forumda sorulacak)
K-004 | 2026-12-09 | kurulum | Kod, hızlandırıcı yoksa CPU'ya düşer; tek kod yolu | Aynı yazılım CI, emülasyon ve kartta çalışsın
K-005 | 2026-12-09 | kurulum | LICENSE: MIT, telif sahibi "gemscout" | Referans repo lisansı; repoda kişi adı bulunmaz (şartname md. 8)
K-006 | 2026-12-10 | gözden geçirme | İlk testler: COCO ön-eğitimli hazır model + Open Images V7 Person/Car alt kümesi | Görseller CC BY 2.0, etiketler CC BY 4.0; atıfla repoda yayımlanabilir; oturumdan indirilebiliyor
K-007 | 2026-12-10 | gözden geçirme | VisDrone yalnız eğitimde; görüntüleri repoya ve test-seti/'ne girmez | Depoda açık lisans yok, kopyalarda çelişkili lisans; yeniden dağıtım riski alınmaz
K-008 | 2026-12-10 | gözden geçirme | Sentetik (üretici model) görüntüler yalnız eğitime katkı; test ve demoda kullanılmaz | Şartname gerçek ortam ister; sentetik testle ölçülen başarım inandırıcı değil
K-009 | 2026-12-10 | gözden geçirme | Sahibe yalnız SAHIP.md'deki işler için başvurulur; lisans metni yeniden dağıtıma açıkça izin veriyorsa oturum kendisi karar verir | Sahip en az müdahale istiyor
K-010 | 2026-12-10 | gözden geçirme | Model dosyası 100 MB altındaysa repoda `model/` altında tutulur | HuggingFace hesabı gerektirmez; kurulum internetsiz de çalışır
K-011 | 2026-12-10 | faz-0/01 | Sağlayıcı bilgisi `ek_metrikler.tidl_kullanildi` (1/0) ile bildirilir; TIDL yalnız `GEMSCOUT_TIDL_ARTIFACTS` dizini varsa denenir, oturum hatasında CPU'ya düşülür | ek_metrikler yalnız sayı kabul eder; derlenmemiş modelle TIDL denemesi anlamsız
K-012 | 2026-12-10 | faz-0/01 | Geliştirme bağımlılıkları (ruff, pytest, onnx...) requirements.txt'ye değil kur.sh'ye yazılır; CI'daki calistir.py adımı 03'e kadar continue-on-error | requirements.txt jürinin kartında kurulur; model/test seti 03'te gelir
K-013 | 2026-12-10 | faz-0/02 | Temel model TI model zoo yolox_tiny_lite_416x416 (COCO); yedek yolox_nano_lite | TIDL uyumlu "lite" + prototxt hazır; BSD-3 yeniden dağıtıma izin verir; tiny küçük nesnede nano'dan güçlü, 20 MB < 100 MB
K-014 | 2026-12-10 | faz-0/02 | Test setinde yalnız yazar adı kullanıcı adı olan (kişi adı olmayan) CC BY 2.0 görüntüler; atıf bu adla | CC BY yazar adı ister, şartname md. 8 repoda ad soyad istemez; ikisini birden sağlar
K-015 | 2026-12-10 | faz-0/02 | Şüphede ele: çocuk olabilecek, yakın yüz, okunur plaka/tescil, filigranda ad içeren görüntü gözle elenir (training/test_seti_elenen.txt); görüntüler 640 px | 18 yaş altı veri yasağı ve md. 8; düşük çözünürlük uzak yüz/plakayı okunmaz kılar
K-016 | 2026-12-10 | faz-0/02 | İlk test seti Open Images validation+test bölümlerinden 40 görüntü (sokak seviyesi); hava görüntülü asıl test seti faz 1'e | Takma ad + mahremiyet filtreleri havuzu 97+30 adaya indirdi; Mendeley adayı bu oturumda doğrulanamadı
K-017 | 2026-12-10 | faz-0/03 | requirements.txt'ye yalnız opencv-python-headless==4.10.0.84; onnxruntime ve numpy yazılmaz | onnxruntime yazılırsa kartta TIDL'li sürümü gölgeler; referans ortamda cv2 doğrulanamadı, abi3 aarch64 tekerleği var
K-018 | 2026-12-10 | faz-0/03 | Metrik: COCO tarzı 101 noktalı AP; mAP@0.5 ana, gerçeği olmayan sınıf ortalamaya girmez; P/R skor ≥ 0.3, IoU 0.5; gecikme yalnız model çağrısı, 3 ısınma çağrısı hariç | Yaygın, karşılaştırılabilir; ön/son işleme süresi uygulama ölçümünde (faz 3) ayrı verilir
K-019 | 2026-12-10 | faz-0/03 | COCO→gemscout eşlemesinden sonra sınıf bazında NMS (IoU 0.65); ham model eşiği 0.01 (grafikte) | car+truck gibi çift kutular araçta yanlış pozitif olmasın; düşük eşik mAP için gerekli
K-020 | 2026-12-10 | faz-1/01 | Asıl (hava) test seti ertelendi: kaynak SAHIP #8 kendi çekimi ya da lisansı doğrulanmış küme; o zamana dek faz 0 kümesi | Open Images'ta hava etiketli + hedefli 23 görüntünün hiçbiri takma ad/mahremiyet kurallarını geçmiyor; Mendeley sorgusu oturumda izin almadı
K-021 | 2026-12-10 | faz-1/02 | VisDrone eşlemesi: insan = pedestrian, people; arac = car, van, truck, bus, motor; bisiklet/üç teker/diğer etiketsiz; yok sayılan bölgeler ve skor 0 kutular 114 griyle maskelenir; çıktı YOLO + COCO JSON | COCO_ESLEME ile tutarlı (motorcycle araç); maskeleme belirsiz bölgelerin yanlış negatif öğretmesini önler; COCO JSON mmdet/YOLOX eğitimi için
