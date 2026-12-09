# model/

| Dosya | İçerik | SHA256 |
| --- | --- | --- |
| `yolox_tiny_lite_416x416_20220217.onnx` | YOLOX-tiny-lite, COCO ön-eğitimli, giriş 1×3×416×416 (BGR, 0–255), NMS grafikte | `c9d2a3fdb21bed079a74029441d83235ddd910c82f1e7b9de5a2a5998bc3eeca` |
| `yolox_tiny_lite_416x416_20220217.prototxt` | TIDL nesne tespiti meta-mimari tanımı (faz 2'de derleme için) | `bd8d5558af8c982da135579cd84851f9d95382aab6f089df7a49edacb846f142` |

Kaynak: [TI edgeai-modelzoo](https://github.com/TexasInstruments/edgeai-tensorlab/tree/main/edgeai-modelzoo)
(`models/vision/detection/coco/edgeai-mmdet/`), sürüm 11_02_00. Yeniden indirme: `bash training/model_indir.sh`.

Lisans: Texas Instruments'ın eğittiği edgeai-modelzoo modelleri BSD-3-Clause
(Copyright (c) 2018-2021, Texas Instruments Incorporated); YOLOX mimarisi ve MMDetection kodu
Apache-2.0. BSD-3-Clause bildirimi: [LICENSE-ti-modelzoo.txt](LICENSE-ti-modelzoo.txt) (edgeai-modelzoo `LICENSE.md`).
Apache-2.0 metni: https://www.apache.org/licenses/LICENSE-2.0
