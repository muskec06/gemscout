# 01b — İnsan tespitini güçlendirme: 640 girişli model (v3)

**Amaç:** Zayıf noktayı (insan AP@0.5: CPU 0.095, TIDL emülasyon 0.128; 2×1) gidermek. Neden ölçülü:
test setindeki yayalar 7–15 px; 416 girişte 2×1 parça ×0.58 küçülür. 3×2 tarama (küçültme yok)
insan AP'yi 0.163'e çıkarıyor (x86 CPU) — çözünürlük darboğaz.

**Yapılacaklar**
- `training/yolox_tiny_lite_gemscout_640.py` (640×640, parçalı, 8 epoch); `GIRDI=640 PARCA=640 egit.sh`, Kaggle T4.
- Ek veri: Roboflow "Search and rescue" (CC BY 4.0) incelendi — görüntülerin %94'ü VisDrone kopyası
  (dosya adları), kullanılmadı. VisDrone dışı insan kümesi (ör. SARD) v3 sonucu yetmezse değerlendirilir.
- v3'ü x86 CPU'da 2×1 ölç; TIDL derle (giriş 640), emülasyonda ölç; katman dökümü ve GMAC.
- Karar: mAP@0.5 ve insan AP v2'den iyi ve kart hızı makul (GMAC ≈ 2.4×) ise varsayılan v3; değilse v2.

**Bitti sayılır:** v3 ölçüldü; karar KARARLAR'da; README sayıları sonuc.json'dan.

**Kapsam dışı:** mimari değişikliği (YOLOX-s vb.).
