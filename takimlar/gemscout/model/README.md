# model/

| Dosya | İçerik | SHA256 |
| --- | --- | --- |
| `yolox_tiny_lite_gemscout.onnx` | **Varsayılan.** İnce ayarlı YOLOX-tiny-lite, 2 sınıf (0 insan, 1 arac), giriş 1×3×416×416 (BGR, 0–255), NMS grafikte; çıktı `dets` [1,N,5], `labels` [1,N] | `9329823fb57b07b70095647178bd20e947ed1172498c65c8e201b8fb38bbec32` |
| `yolox_tiny_lite_gemscout.prototxt` | TIDL meta-mimari tanımı (ince ayarlı model) | `0a384c171e1fa178fe08c0bc65e4c37d0b77c5f2cd77054a2026085ff6eee2f1` |
| `yolox_tiny_lite_416x416_20220217.onnx` | YOLOX-tiny-lite, COCO ön-eğitimli, giriş 1×3×416×416 (BGR, 0–255), NMS grafikte | `c9d2a3fdb21bed079a74029441d83235ddd910c82f1e7b9de5a2a5998bc3eeca` |
| `yolox_tiny_lite_416x416_20220217.prototxt` | TIDL nesne tespiti meta-mimari tanımı (faz 2'de derleme için) | `bd8d5558af8c982da135579cd84851f9d95382aab6f089df7a49edacb846f142` |

İnce ayarlı model: `training/egit.sh` ile Kaggle Notebooks T4 GPU'da (`training/kaggle_egitim.py`), 2026-12-10;
TI COCO ağırlıklarından VisDrone2019-DET eğitim bölümünün 640 px parçalarıyla 8 epoch (v2, `PARCA=640`; K-023, K-025, K-027). v1 (tüm kare, 30 epoch) git geçmişinde. Eğitim kodu
TI edgeai-mmdetection (BSD-3-Clause + Apache-2.0); ağırlıklar bu reponun lisansıyla.

Hazır model kaynağı: [TI edgeai-modelzoo](https://github.com/TexasInstruments/edgeai-tensorlab/tree/main/edgeai-modelzoo)
(`models/vision/detection/coco/edgeai-mmdet/`), sürüm 11_02_00. Yeniden indirme: `bash training/model_indir.sh`.

Lisans: Texas Instruments'ın eğittiği edgeai-modelzoo modelleri BSD-3-Clause
(Copyright (c) 2018-2021, Texas Instruments Incorporated); YOLOX mimarisi ve MMDetection kodu
Apache-2.0. BSD-3-Clause bildirimi: [LICENSE-ti-modelzoo.txt](LICENSE-ti-modelzoo.txt) (edgeai-modelzoo `LICENSE.md`).
Apache-2.0 metni: https://www.apache.org/licenses/LICENSE-2.0
