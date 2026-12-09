# Eğitim çerçevesi araştırması (faz-1/03a, 2026-12-10)

Kaynak: TexasInstruments/edgeai-tensorlab (main) → `edgeai-mmdetection/` (BSD-3-Clause TI +
MMDetection Apache-2.0; LICENSE dosyası okundu).

- Kurulum (`setup.sh`): Python 3.10 (README: pyenv), pip 24.2, numpy 1.23.0, torch 2.4.0 +
  torchvision 0.19.0 (cu124), openmim → mmengine, `mmcv>=2.2.0`, `pip install -e .`,
  `../edgeai-modeloptimization/torchmodelopt` (model surgery: "lite" dönüşümü), onnx 1.14.0.
- Yapılandırma: `configs_edgeailite/yolox/yolox_tiny_lite.py` = `configs/yolox/yolox_tiny_8xb8-300e_coco.py`
  + `convert_to_lite_model = dict(model_surgery=1)` + backbone/neck/head `act_cfg=ReLU`.
  Bizim için: num_classes=2, sınıf adları (insan, arac), veri kökü + COCO JSON (visdrone_donustur.py
  çıktısı), img_scale 416, epoch Colab'a göre (ör. 30–50), `load_from` = TI checkpoint.
- Başlangıç ağırlığı: modelzoo 11_02_00 `yolox_tiny_lite_416x416_20220217_checkpoint.pth`
  (software-dl.ti.com/.../edgeai-mmdet/). 2022'de mmdet 2.x ile üretildi; mmdet 3.x'te anahtar
  uyumu denenmeli (uyuşmayan anahtarlar raporlanır; head 80→2 sınıf zaten yeniden başlar).
- Eğitim: `python tools/train.py <config>`; dışa aktarım: `edgeai-mmdeploy` gerekli,
  `python ./tools/torch2onnx.py ../edgeai-mmdeploy/configs/mmdet/detection/detection_onnxruntime_static.py
  <config> <checkpoint> demo/demo.jpg --work-dir work_dirs/onnx_exports --simplify` → .onnx + .prototxt (TIDL).
- Riskler: Colab varsayılanı Python 3.12 (README 3.10 ister; Colab'da 3.10 sanal ortamı ya da
  uyumlu sürümler denenmeli); mmcv>=2.2 tekerleği torch 2.4/cu124 için yoksa derleme uzun sürer;
  çıktı ONNX'in mevcut `tespit.py` arayüzüyle (dets N×5, labels N) aynı olduğu doğrulanmalı.
- 03b için oturum gereksinimi: github.com (ya da codeload.github.com) erişimi ile edgeai-tensorlab
  klonu; CPU'da torch + mmcv kurulumu; 2 görüntü/1 iterasyon kuru koşu + ONNX dışa aktarım.
