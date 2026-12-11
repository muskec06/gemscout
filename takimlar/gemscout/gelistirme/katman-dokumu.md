# Katman dökümü — hangi katman nerede çalışıyor

`training/katman_dokumu.py` ile derleme çıktısından üretildi; elle düzenlemeyin.

## Özet

| | Değer |
|---|---|
| ONNX düğümü (özgün model) | 269 |
| onnxruntime grafiği düğümü (optimizasyon sonrası) | 269 |
| TIDL alt-grafiği (C7x/MMA) | 1 |
| C7x/MMA'da çalışan düğüm | 269 (%100.0) |
| ARM CPU'da kalan düğüm | 0 |
| TIDL katmanı | 121 |
| 16 bit katman (geri kalanı INT8) | 10 |
| Çıkarım başına işlem | 7.575 GMAC |

## TIDL katman türleri

| Tür | Sayı | GMAC | Pay |
|---|---|---|---|
| Convolution | 84 | 7.559 | %99.8 |
| Concat | 16 | 0.006 | %0.1 |
| EltWise | 7 | 0.002 | %0.0 |
| Pooling | 6 | 0.004 | %0.1 |
| Data | 3 | 0.000 | %0.0 |
| Resize | 2 | 0.004 | %0.0 |
| OdOutputReformat | 2 | 0.000 | %0.0 |
| DetectionOutput | 1 | 0.000 | %0.0 |

## Özgün ONNX düğüm türleri

| ONNX op | Sayı |
|---|---|
| Conv | 84 |
| Relu | 74 |
| Concat | 23 |
| Gather | 14 |
| Transpose | 12 |
| Add | 11 |
| Reshape | 10 |
| Unsqueeze | 7 |
| MaxPool | 6 |
| Mul | 4 |
| Split | 3 |
| Resize | 2 |
| Sigmoid | 2 |
| Slice | 2 |
| Div | 2 |
| Sub | 2 |
| Squeeze | 2 |
| TopK | 2 |
| Exp | 1 |
| ReduceMax | 1 |
| NonMaxSuppression | 1 |
| Flatten | 1 |
| Shape | 1 |
| Less | 1 |
| Where | 1 |

## TIDL katmanları (sırayla)

| # | Tür | Çıktı | Giriş C×H×W | Çıkış C×H×W | MMAC | Bit |
|---|---|---|---|---|---|---|
| 0 | Data | input | 0×0×0 | 3×640×640 | 0.0 | 8 |
| 1 | Convolution | 1 | 3×640×640 | 12×320×320 | 33.2 | 16 |
| 2 | Convolution | 3 | 12×320×320 | 24×320×320 | 265.4 | 8 |
| 3 | Convolution | 5 | 24×320×320 | 48×160×160 | 265.4 | 8 |
| 4 | Convolution | 9 | 48×160×160 | 24×160×160 | 29.5 | 8 |
| 5 | Convolution | 7 | 48×160×160 | 24×160×160 | 29.5 | 8 |
| 6 | Convolution | 11 | 24×160×160 | 24×160×160 | 14.7 | 8 |
| 7 | Convolution | 13 | 24×160×160 | 24×160×160 | 132.7 | 8 |
| 8 | EltWise | 14 | 24×160×160 | 24×160×160 | 0.6 | 8 |
| 9 | Concat | 15 | 24×160×160 | 48×160×160 | 1.2 | 8 |
| 10 | Convolution | 17 | 48×160×160 | 48×160×160 | 59.0 | 8 |
| 11 | Convolution | 19 | 48×160×160 | 96×80×80 | 265.4 | 8 |
| 12 | Convolution | 23 | 96×80×80 | 48×80×80 | 29.5 | 8 |
| 13 | Convolution | 21 | 96×80×80 | 48×80×80 | 29.5 | 8 |
| 14 | Convolution | 25 | 48×80×80 | 48×80×80 | 14.7 | 8 |
| 15 | Convolution | 27 | 48×80×80 | 48×80×80 | 132.7 | 8 |
| 16 | EltWise | 28 | 48×80×80 | 48×80×80 | 0.3 | 8 |
| 17 | Convolution | 30 | 48×80×80 | 48×80×80 | 14.7 | 8 |
| 18 | Convolution | 32 | 48×80×80 | 48×80×80 | 132.7 | 8 |
| 19 | EltWise | 33 | 48×80×80 | 48×80×80 | 0.3 | 8 |
| 20 | Convolution | 35 | 48×80×80 | 48×80×80 | 14.7 | 8 |
| 21 | Convolution | 37 | 48×80×80 | 48×80×80 | 132.7 | 8 |
| 22 | EltWise | 38 | 48×80×80 | 48×80×80 | 0.3 | 8 |
| 23 | Concat | 39 | 48×80×80 | 96×80×80 | 0.6 | 8 |
| 24 | Convolution | 41 | 96×80×80 | 96×80×80 | 59.0 | 8 |
| 25 | Convolution | 43 | 96×80×80 | 192×40×40 | 265.4 | 8 |
| 26 | Convolution | 47 | 192×40×40 | 96×40×40 | 29.5 | 8 |
| 27 | Convolution | 45 | 192×40×40 | 96×40×40 | 29.5 | 8 |
| 28 | Convolution | 49 | 96×40×40 | 96×40×40 | 14.7 | 8 |
| 29 | Convolution | 51 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 30 | EltWise | 52 | 96×40×40 | 96×40×40 | 0.2 | 8 |
| 31 | Convolution | 54 | 96×40×40 | 96×40×40 | 14.7 | 8 |
| 32 | Convolution | 56 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 33 | EltWise | 57 | 96×40×40 | 96×40×40 | 0.2 | 8 |
| 34 | Convolution | 59 | 96×40×40 | 96×40×40 | 14.7 | 8 |
| 35 | Convolution | 61 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 36 | EltWise | 62 | 96×40×40 | 96×40×40 | 0.2 | 8 |
| 37 | Concat | 63 | 96×40×40 | 192×40×40 | 0.3 | 8 |
| 38 | Convolution | 65 | 192×40×40 | 192×40×40 | 59.0 | 8 |
| 39 | Convolution | 67 | 192×40×40 | 384×20×20 | 265.4 | 8 |
| 40 | Convolution | 69 | 384×20×20 | 192×20×20 | 29.5 | 8 |
| 41 | Pooling | 70 | 192×20×20 | 192×20×20 | 0.7 | 8 |
| 42 | Pooling | 71 | 192×20×20 | 192×20×20 | 0.7 | 8 |
| 43 | Pooling | 72 | 192×20×20 | 192×20×20 | 0.7 | 8 |
| 44 | Pooling | 73 | 192×20×20 | 192×20×20 | 0.7 | 8 |
| 45 | Pooling | 74 | 192×20×20 | 192×20×20 | 0.7 | 8 |
| 46 | Pooling | 75 | 192×20×20 | 192×20×20 | 0.7 | 8 |
| 47 | Concat | 76 | 192×20×20 | 768×20×20 | 0.3 | 8 |
| 48 | Convolution | 78 | 768×20×20 | 384×20×20 | 118.0 | 8 |
| 49 | Convolution | 82 | 384×20×20 | 192×20×20 | 29.5 | 8 |
| 50 | Convolution | 80 | 384×20×20 | 192×20×20 | 29.5 | 8 |
| 51 | Convolution | 84 | 192×20×20 | 192×20×20 | 14.7 | 8 |
| 52 | Convolution | 86 | 192×20×20 | 192×20×20 | 132.7 | 8 |
| 53 | Concat | 87 | 192×20×20 | 384×20×20 | 0.2 | 8 |
| 54 | Convolution | 89 | 384×20×20 | 384×20×20 | 59.0 | 8 |
| 55 | Convolution | 91 | 384×20×20 | 192×20×20 | 29.5 | 8 |
| 56 | Resize | 93 | 192×20×20 | 192×40×40 | 1.2 | 8 |
| 57 | Concat | 94 | 192×40×40 | 384×40×40 | 0.6 | 8 |
| 58 | Convolution | 98 | 384×40×40 | 96×40×40 | 59.0 | 8 |
| 59 | Convolution | 96 | 384×40×40 | 96×40×40 | 59.0 | 8 |
| 60 | Convolution | 100 | 96×40×40 | 96×40×40 | 14.7 | 8 |
| 61 | Convolution | 102 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 62 | Concat | 103 | 96×40×40 | 192×40×40 | 0.3 | 8 |
| 63 | Convolution | 105 | 192×40×40 | 192×40×40 | 59.0 | 8 |
| 64 | Convolution | 107 | 192×40×40 | 96×40×40 | 29.5 | 8 |
| 65 | Resize | 109 | 96×40×40 | 96×80×80 | 2.5 | 8 |
| 66 | Concat | 110 | 96×80×80 | 192×80×80 | 1.2 | 8 |
| 67 | Convolution | 114 | 192×80×80 | 48×80×80 | 59.0 | 8 |
| 68 | Convolution | 112 | 192×80×80 | 48×80×80 | 59.0 | 8 |
| 69 | Convolution | 116 | 48×80×80 | 48×80×80 | 14.7 | 8 |
| 70 | Convolution | 118 | 48×80×80 | 48×80×80 | 132.7 | 8 |
| 71 | Concat | 119 | 48×80×80 | 96×80×80 | 0.6 | 8 |
| 72 | Convolution | 121 | 96×80×80 | 96×80×80 | 59.0 | 8 |
| 73 | Convolution | 123 | 96×80×80 | 96×40×40 | 132.7 | 8 |
| 74 | Convolution | 151 | 96×80×80 | 96×80×80 | 59.0 | 8 |
| 75 | Concat | 124 | 96×40×40 | 192×40×40 | 0.3 | 8 |
| 76 | Convolution | 157 | 96×80×80 | 96×80×80 | 530.8 | 8 |
| 77 | Convolution | 161 | 96×80×80 | 96×80×80 | 530.8 | 8 |
| 78 | Convolution | 128 | 192×40×40 | 96×40×40 | 29.5 | 8 |
| 79 | Convolution | 126 | 192×40×40 | 96×40×40 | 29.5 | 8 |
| 80 | Convolution | 159 | 96×80×80 | 96×80×80 | 530.8 | 8 |
| 81 | Convolution | 163 | 96×80×80 | 96×80×80 | 530.8 | 8 |
| 82 | Convolution | 130 | 96×40×40 | 96×40×40 | 14.7 | 8 |
| 83 | Convolution | 164 | 96×80×80 | 2×80×80 | 1.2 | 16 |
| 84 | Convolution | 165 | 96×80×80 | 4×80×80 | 2.5 | 16 |
| 85 | Convolution | 166 | 96×80×80 | 1×80×80 | 0.6 | 16 |
| 86 | Convolution | 132 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 87 | Concat | 167 | 4×80×80 | 7×80×80 | 0.0 | 8 |
| 88 | Concat | 133 | 96×40×40 | 192×40×40 | 0.3 | 8 |
| 89 | Convolution | 135 | 192×40×40 | 192×40×40 | 59.0 | 8 |
| 90 | Convolution | 137 | 192×40×40 | 192×20×20 | 132.7 | 8 |
| 91 | Convolution | 153 | 192×40×40 | 96×40×40 | 29.5 | 8 |
| 92 | Concat | 138 | 192×20×20 | 384×20×20 | 0.2 | 8 |
| 93 | Convolution | 171 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 94 | Convolution | 175 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 95 | Convolution | 142 | 384×20×20 | 192×20×20 | 29.5 | 8 |
| 96 | Convolution | 140 | 384×20×20 | 192×20×20 | 29.5 | 8 |
| 97 | Convolution | 173 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 98 | Convolution | 177 | 96×40×40 | 96×40×40 | 132.7 | 8 |
| 99 | Convolution | 144 | 192×20×20 | 192×20×20 | 14.7 | 8 |
| 100 | Convolution | 178 | 96×40×40 | 2×40×40 | 0.3 | 16 |
| 101 | Convolution | 179 | 96×40×40 | 4×40×40 | 0.6 | 16 |
| 102 | Convolution | 180 | 96×40×40 | 1×40×40 | 0.2 | 16 |
| 103 | Convolution | 146 | 192×20×20 | 192×20×20 | 132.7 | 8 |
| 104 | Concat | 181 | 4×40×40 | 7×40×40 | 0.0 | 8 |
| 105 | Concat | 147 | 192×20×20 | 384×20×20 | 0.2 | 8 |
| 106 | Convolution | 149 | 384×20×20 | 384×20×20 | 59.0 | 8 |
| 107 | Convolution | 155 | 384×20×20 | 96×20×20 | 14.7 | 8 |
| 108 | Convolution | 184 | 96×20×20 | 96×20×20 | 33.2 | 8 |
| 109 | Convolution | 188 | 96×20×20 | 96×20×20 | 33.2 | 8 |
| 110 | Convolution | 186 | 96×20×20 | 96×20×20 | 33.2 | 8 |
| 111 | Convolution | 190 | 96×20×20 | 96×20×20 | 33.2 | 8 |
| 112 | Convolution | 191 | 96×20×20 | 2×20×20 | 0.1 | 16 |
| 113 | Convolution | 192 | 96×20×20 | 4×20×20 | 0.2 | 16 |
| 114 | Convolution | 193 | 96×20×20 | 1×20×20 | 0.0 | 16 |
| 115 | Concat | 194 | 4×20×20 | 7×20×20 | 0.0 | 8 |
| 116 | DetectionOutput | dets_det | 7×80×80 | 1×1×1405 | 0.0 | 8 |
| 117 | OdOutputReformat | dets | 1×1×1405 | 1×200×5 | 0.0 | 8 |
| 118 | OdOutputReformat | labels | 1×1×1405 | 1×1×200 | 0.0 | 8 |
| 119 | Data | dets | 1×200×5 | 0×0×0 | 0.0 | 8 |
| 120 | Data | labels | 1×1×200 | 0×0×0 | 0.0 | 8 |

## ARM CPU'da (Cortex-A53) çalışan kısım

Modelin tamamı (omurga, boyun, baş ve YOLOX kutu çözme + NMS = `DetectionOutput`) tek TIDL
alt-grafiğinde C7x/MMA'da çalışır. ARM'de yalnız model dışı adımlar kalır (`src/gemscout/`):

| Adım | Nerede | Not |
|---|---|---|
| Görüntü okuma / kamera karesi | ARM (OpenCV) | |
| Parçalara bölme (2×1, %20 örtüşme) | ARM (`tespit.parca_kutulari`) | yalnız dilimleme |
| Letterbox 416×416, BGR float | ARM (`veri.letterbox`) | TIDL girişte INT8'e çevirir |
| Model (121 TIDL katmanı) | **C7x/MMA** | parça başına bir çağrı |
| Parça kutularını kareye taşıma + NMS | ARM (`Dedektor._birlestir`) | en çok 2×200 kutu |
