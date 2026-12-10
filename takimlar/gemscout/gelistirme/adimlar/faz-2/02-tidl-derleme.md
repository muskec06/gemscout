# 02 — İnce ayarlı modelin INT8 TIDL derlemesi

**Amaç:** Varsayılan modeli (`model/yolox_tiny_lite_gemscout.{onnx,prototxt}`) TIDL için INT8
derleyip emülasyonda doğruluğunu ölçmek.

**Yapılacaklar**
- Kalibrasyon verisi yalnız eğitimden: VisDrone 640 px parçalarından belirlenimci seçilmiş
  ~50–100 görüntü (test setinden asla). Seçim betikle, `training/` altında.
- Derleme ayarları (bit derinliği 8, gerekirse karma 16 bit katmanlar) KARARLAR'a.
- Artefaktlar `model/tidl/` altında (100 MB üstüyse HuggingFace/Kaggle + `model/indir.txt`, SHA256).
- `cikarim.py`'nin artefakt dizinini bulması: varsayılan yol `model/tidl/`; ortam değişkeni korunur.
- Emülasyonda test seti: 2×1 ve 3×2 için mAP; CPU (float) ile fark README'de, ortamıyla.

**Bitti sayılır:** Artefaktlar repoda/indirilebilir; emülasyon mAP'i ölçülü; CPU'ya düşüş testi yeşil.

**Kapsam dışı:** kartta FPS (04).
