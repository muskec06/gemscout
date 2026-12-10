# 01 — PC'de TIDL 11.0 araç zinciri

**Amaç:** Kartsız doğrulama katmanı 3'ü (PROJE.md §4) kurmak: TI edgeai-tidl-tools'un
t3-gem-o1-edgeai 11.0 ile uyumlu sürümünü PC'de (x86, bu oturumun konteyneri) kurup hazır
COCO modelini derleyip emülasyonda çalıştırmak.

**Yapılacaklar**
- Kartın TIDL sürümüyle eşleşen edgeai-tidl-tools etiketini bul (11_00_xx; t3gemstone belgeleri ve
  TI sürüm notları). Lisansı oku (TI), README'ye yaz.
- Kurulum betiği: `training/tidl_kur.sh` (Python 3.10 sanal ortamı, osrt araçları, AM67A hedefi).
- Hazır COCO modelini (`model/yolox_tiny_lite_416x416_20220217.onnx` + prototxt) derle; emülasyonda
  `GEMSCOUT_TIDL_ARTIFACTS` ile `degerlendir.py` çalıştır; `tidl_kullanildi` = 1 olmalı.
- Çalışmayan kısmı (sürüm, ağ erişimi, disk) devir notuna yaz; gerekiyorsa 01a/01b'ye böl.

**Bitti sayılır:** PC'de derleme + emülasyon bir modelde çalıştı, sürüm eşleşmesi belgeli.

**Kapsam dışı:** ince ayarlı modelin derlenmesi (02), kart.
