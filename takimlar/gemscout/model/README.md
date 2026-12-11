# model/

| Dosya | İçerik | SHA256 |
| --- | --- | --- |
| `yolox_tiny_lite_gemscout.onnx` | **Varsayılan.** İnce ayarlı YOLOX-tiny-lite, 2 sınıf (0 insan, 1 arac), giriş 1×3×416×416 (BGR, 0–255), NMS grafikte; çıktı `dets` [1,N,5], `labels` [1,N] | `d8f9eb04d47eda137e293c478e82e79028b9ad5747dbdf6aa74a8f0cc971f601` |
| `yolox_tiny_lite_gemscout.prototxt` | TIDL meta-mimari tanımı (ince ayarlı model) | `0a384c171e1fa178fe08c0bc65e4c37d0b77c5f2cd77054a2026085ff6eee2f1` |
| `yolox_tiny_lite_416x416_20220217.onnx` | YOLOX-tiny-lite, COCO ön-eğitimli, giriş 1×3×416×416 (BGR, 0–255), NMS grafikte | `c9d2a3fdb21bed079a74029441d83235ddd910c82f1e7b9de5a2a5998bc3eeca` |
| `yolox_tiny_lite_416x416_20220217.prototxt` | TIDL nesne tespiti meta-mimari tanımı (faz 2'de derleme için) | `bd8d5558af8c982da135579cd84851f9d95382aab6f089df7a49edacb846f142` |
| `tidl/yolox_tiny_lite_gemscout/` | **TIDL artefaktları (AM67A, TIDL 11_00_06_00).** Tüm grafik tek alt-grafta (girdi → `dets`, `labels`): `subgraph_0_tidl_net.bin` `9b81da4ef2690c50a16e459de5fe2c22d8bbd97e1b36b45d9f32811f6afd0efb`, `subgraph_0_tidl_io_1.bin` `f342b26224bad2576fd3315dde43e388a3fa1b60f7ae355c6a1e85dab7285d70`, `allowedNode.txt`, `onnxrtMetaData.txt` | (dosya başına) |

TIDL artefaktları PC'de derlendi (K-031, K-033): `bash training/tidl_kur.sh`, `source ~/.cache/gemscout-tidl/ortam.sh`,
`python training/kalibrasyon_sec.py --dizin <VisDrone2019-DET-train/images> --cikti /tmp/kal --sayi 64`, ardından
`python training/tidl_derle.py --model model/yolox_tiny_lite_gemscout.onnx --kalibrasyon /tmp/kal --cikti model/tidl/yolox_tiny_lite_gemscout --kare 64 --yineleme 20 --asimetrik --bit16 1,164,165,166,178,179,180,191,192,193`
(`tempDir/` hata ayıklama çıktısıdır, repoya alınmaz). Tüm özetler `SHA256SUMS`'ta; `kurulum.sh` denetler (yeniden derlemeden sonra güncelleyin). `cikarim.oturum_ac` bu dizini kendiliğinden bulur; `GEMSCOUT_TIDL_ARTIFACTS` önceliklidir.

İnce ayarlı model: `training/egit.sh` ile Kaggle Notebooks T4 GPU'da (`training/kaggle_egitim.py`), 2026-12-10;
TI COCO ağırlıklarından VisDrone2019-DET eğitim bölümünün 640 px parçalarıyla 8 epoch (v2, `PARCA=640`; K-023, K-025, K-027). v1 (tüm kare, 30 epoch) git geçmişinde. Eğitim kodu
TI edgeai-mmdetection (BSD-3-Clause + Apache-2.0); ağırlıklar bu reponun lisansıyla.

Hazır model kaynağı: [TI edgeai-modelzoo](https://github.com/TexasInstruments/edgeai-tensorlab/tree/main/edgeai-modelzoo)
(`models/vision/detection/coco/edgeai-mmdet/`), sürüm 11_02_00. Yeniden indirme: `bash training/model_indir.sh`.

Lisans: Texas Instruments'ın eğittiği edgeai-modelzoo modelleri BSD-3-Clause
(Copyright (c) 2018-2021, Texas Instruments Incorporated); YOLOX mimarisi ve MMDetection kodu
Apache-2.0. BSD-3-Clause bildirimi: [LICENSE-ti-modelzoo.txt](LICENSE-ti-modelzoo.txt) (edgeai-modelzoo `LICENSE.md`).
Apache-2.0 metni: https://www.apache.org/licenses/LICENSE-2.0

**Varsayılan model v3 (K-035, K-036):** `yolox_tiny_lite_gemscout_640.onnx` + `.prototxt` — 640×640 giriş, VisDrone 640 px parçalarıyla TI COCO ağırlıklarından 8 epoch (Kaggle T4, 2026-12-11, eğitim ~3 sa 10 dk; `GIRDI=640`, `training/yolox_tiny_lite_gemscout_640.py`). TIDL artefaktları `tidl/yolox_tiny_lite_gemscout_640/`, aynı komutlarla `--girdi-boyutu 640` ve kalibrasyon parçaları 640 px. v2 (`yolox_tiny_lite_gemscout.onnx`, 416 giriş) ve artefaktları yedek olarak kalır: kartta hız yetmezse `--model model/yolox_tiny_lite_gemscout.onnx`.
