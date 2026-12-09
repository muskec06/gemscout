# 02 — Veri ve model kaynakları

**Amaç:** PROJE.md §6'daki veri planını doğrulanmış kaynaklara bağlamak ve temel modeli seçmek.

**Yapılacaklar**
- Open Images V7: lisans ifadesini resmî sayfadan oku; doğrulama kümesinden Person ve Car
  kutulu 20–50 görüntüyü seçen ve YOLO biçimine çeviren `training/test_seti_hazirla.py`
  (görüntü kimliği, yazar, lisans, özgün bağlantı → `test-seti/ATIF.md`). Yakın plan yüz ve
  okunabilir plaka içeren, çocuk görünen görüntüleri ele (kural + gözle denetim).
- Temel model: TIDL 11.0'da desteklenen, COCO ön-eğitimli hafif tespit modeli (öncelik TI
  model zoo'daki YOLOX-nano/tiny-lite ONNX; ağırlık ve kod lisansını oku). Giriş boyutu ve
  COCO → {insan, araç} sınıf eşlemesi.
- VisDrone: lisans durumunu kaynağından bir kez daha kontrol et; K-007 değişmiyorsa not düş.
- Asıl test seti için CC BY lisanslı hava kümesi adayını (PROJE.md §6) doğrula ya da ele.
- Sonuç: gelistirme/veri-ve-model.md (en çok 40 satır) + KARARLAR.md satırları.

**Bitti sayılır:** Kaynaklar ve lisansları yazıldı; test seti betiği çalışıyor.

**Kapsam dışı:** eğitim, VisDrone indirme.
