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
| Çıkarım başına işlem | 3.201 GMAC |

## TIDL katman türleri

| Tür | Sayı | GMAC | Pay |
|---|---|---|---|
| Convolution | 84 | 3.194 | %99.8 |
| Concat | 16 | 0.003 | %0.1 |
| EltWise | 7 | 0.001 | %0.0 |
| Pooling | 6 | 0.002 | %0.1 |
| Data | 3 | 0.000 | %0.0 |
| Resize | 2 | 0.002 | %0.0 |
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
| 0 | Data | input | 0×0×0 | 3×416×416 | 0.0 | 8 |
| 1 | Convolution | 1 | 3×416×416 | 12×208×208 | 14.0 | 16 |
| 2 | Convolution | 3 | 12×208×208 | 24×208×208 | 112.1 | 8 |
| 3 | Convolution | 5 | 24×208×208 | 48×104×104 | 112.1 | 8 |
| 4 | Convolution | 9 | 48×104×104 | 24×104×104 | 12.5 | 8 |
| 5 | Convolution | 7 | 48×104×104 | 24×104×104 | 12.5 | 8 |
| 6 | Convolution | 11 | 24×104×104 | 24×104×104 | 6.2 | 8 |
| 7 | Convolution | 13 | 24×104×104 | 24×104×104 | 56.1 | 8 |
| 8 | EltWise | 14 | 24×104×104 | 24×104×104 | 0.3 | 8 |
| 9 | Concat | 15 | 24×104×104 | 48×104×104 | 0.5 | 8 |
| 10 | Convolution | 17 | 48×104×104 | 48×104×104 | 24.9 | 8 |
| 11 | Convolution | 19 | 48×104×104 | 96×52×52 | 112.1 | 8 |
| 12 | Convolution | 23 | 96×52×52 | 48×52×52 | 12.5 | 8 |
| 13 | Convolution | 21 | 96×52×52 | 48×52×52 | 12.5 | 8 |
| 14 | Convolution | 25 | 48×52×52 | 48×52×52 | 6.2 | 8 |
| 15 | Convolution | 27 | 48×52×52 | 48×52×52 | 56.1 | 8 |
| 16 | EltWise | 28 | 48×52×52 | 48×52×52 | 0.1 | 8 |
| 17 | Convolution | 30 | 48×52×52 | 48×52×52 | 6.2 | 8 |
| 18 | Convolution | 32 | 48×52×52 | 48×52×52 | 56.1 | 8 |
| 19 | EltWise | 33 | 48×52×52 | 48×52×52 | 0.1 | 8 |
| 20 | Convolution | 35 | 48×52×52 | 48×52×52 | 6.2 | 8 |
| 21 | Convolution | 37 | 48×52×52 | 48×52×52 | 56.1 | 8 |
| 22 | EltWise | 38 | 48×52×52 | 48×52×52 | 0.1 | 8 |
| 23 | Concat | 39 | 48×52×52 | 96×52×52 | 0.3 | 8 |
| 24 | Convolution | 41 | 96×52×52 | 96×52×52 | 24.9 | 8 |
| 25 | Convolution | 43 | 96×52×52 | 192×26×26 | 112.1 | 8 |
| 26 | Convolution | 47 | 192×26×26 | 96×26×26 | 12.5 | 8 |
| 27 | Convolution | 45 | 192×26×26 | 96×26×26 | 12.5 | 8 |
| 28 | Convolution | 49 | 96×26×26 | 96×26×26 | 6.2 | 8 |
| 29 | Convolution | 51 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 30 | EltWise | 52 | 96×26×26 | 96×26×26 | 0.1 | 8 |
| 31 | Convolution | 54 | 96×26×26 | 96×26×26 | 6.2 | 8 |
| 32 | Convolution | 56 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 33 | EltWise | 57 | 96×26×26 | 96×26×26 | 0.1 | 8 |
| 34 | Convolution | 59 | 96×26×26 | 96×26×26 | 6.2 | 8 |
| 35 | Convolution | 61 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 36 | EltWise | 62 | 96×26×26 | 96×26×26 | 0.1 | 8 |
| 37 | Concat | 63 | 96×26×26 | 192×26×26 | 0.1 | 8 |
| 38 | Convolution | 65 | 192×26×26 | 192×26×26 | 24.9 | 8 |
| 39 | Convolution | 67 | 192×26×26 | 384×13×13 | 112.1 | 8 |
| 40 | Convolution | 69 | 384×13×13 | 192×13×13 | 12.5 | 8 |
| 41 | Pooling | 70 | 192×13×13 | 192×13×13 | 0.3 | 8 |
| 42 | Pooling | 71 | 192×13×13 | 192×13×13 | 0.3 | 8 |
| 43 | Pooling | 72 | 192×13×13 | 192×13×13 | 0.3 | 8 |
| 44 | Pooling | 73 | 192×13×13 | 192×13×13 | 0.3 | 8 |
| 45 | Pooling | 74 | 192×13×13 | 192×13×13 | 0.3 | 8 |
| 46 | Pooling | 75 | 192×13×13 | 192×13×13 | 0.3 | 8 |
| 47 | Concat | 76 | 192×13×13 | 768×13×13 | 0.1 | 8 |
| 48 | Convolution | 78 | 768×13×13 | 384×13×13 | 49.8 | 8 |
| 49 | Convolution | 82 | 384×13×13 | 192×13×13 | 12.5 | 8 |
| 50 | Convolution | 80 | 384×13×13 | 192×13×13 | 12.5 | 8 |
| 51 | Convolution | 84 | 192×13×13 | 192×13×13 | 6.2 | 8 |
| 52 | Convolution | 86 | 192×13×13 | 192×13×13 | 56.1 | 8 |
| 53 | Concat | 87 | 192×13×13 | 384×13×13 | 0.1 | 8 |
| 54 | Convolution | 89 | 384×13×13 | 384×13×13 | 24.9 | 8 |
| 55 | Convolution | 91 | 384×13×13 | 192×13×13 | 12.5 | 8 |
| 56 | Resize | 93 | 192×13×13 | 192×26×26 | 0.5 | 8 |
| 57 | Concat | 94 | 192×26×26 | 384×26×26 | 0.3 | 8 |
| 58 | Convolution | 98 | 384×26×26 | 96×26×26 | 24.9 | 8 |
| 59 | Convolution | 96 | 384×26×26 | 96×26×26 | 24.9 | 8 |
| 60 | Convolution | 100 | 96×26×26 | 96×26×26 | 6.2 | 8 |
| 61 | Convolution | 102 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 62 | Concat | 103 | 96×26×26 | 192×26×26 | 0.1 | 8 |
| 63 | Convolution | 105 | 192×26×26 | 192×26×26 | 24.9 | 8 |
| 64 | Convolution | 107 | 192×26×26 | 96×26×26 | 12.5 | 8 |
| 65 | Resize | 109 | 96×26×26 | 96×52×52 | 1.0 | 8 |
| 66 | Concat | 110 | 96×52×52 | 192×52×52 | 0.5 | 8 |
| 67 | Convolution | 114 | 192×52×52 | 48×52×52 | 24.9 | 8 |
| 68 | Convolution | 112 | 192×52×52 | 48×52×52 | 24.9 | 8 |
| 69 | Convolution | 116 | 48×52×52 | 48×52×52 | 6.2 | 8 |
| 70 | Convolution | 118 | 48×52×52 | 48×52×52 | 56.1 | 8 |
| 71 | Concat | 119 | 48×52×52 | 96×52×52 | 0.3 | 8 |
| 72 | Convolution | 121 | 96×52×52 | 96×52×52 | 24.9 | 8 |
| 73 | Convolution | 123 | 96×52×52 | 96×26×26 | 56.1 | 8 |
| 74 | Convolution | 151 | 96×52×52 | 96×52×52 | 24.9 | 8 |
| 75 | Concat | 124 | 96×26×26 | 192×26×26 | 0.1 | 8 |
| 76 | Convolution | 157 | 96×52×52 | 96×52×52 | 224.3 | 8 |
| 77 | Convolution | 161 | 96×52×52 | 96×52×52 | 224.3 | 8 |
| 78 | Convolution | 128 | 192×26×26 | 96×26×26 | 12.5 | 8 |
| 79 | Convolution | 126 | 192×26×26 | 96×26×26 | 12.5 | 8 |
| 80 | Convolution | 159 | 96×52×52 | 96×52×52 | 224.3 | 8 |
| 81 | Convolution | 163 | 96×52×52 | 96×52×52 | 224.3 | 8 |
| 82 | Convolution | 130 | 96×26×26 | 96×26×26 | 6.2 | 8 |
| 83 | Convolution | 164 | 96×52×52 | 2×52×52 | 0.5 | 16 |
| 84 | Convolution | 165 | 96×52×52 | 4×52×52 | 1.0 | 16 |
| 85 | Convolution | 166 | 96×52×52 | 1×52×52 | 0.3 | 16 |
| 86 | Convolution | 132 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 87 | Concat | 167 | 4×52×52 | 7×52×52 | 0.0 | 8 |
| 88 | Concat | 133 | 96×26×26 | 192×26×26 | 0.1 | 8 |
| 89 | Convolution | 135 | 192×26×26 | 192×26×26 | 24.9 | 8 |
| 90 | Convolution | 137 | 192×26×26 | 192×13×13 | 56.1 | 8 |
| 91 | Convolution | 153 | 192×26×26 | 96×26×26 | 12.5 | 8 |
| 92 | Concat | 138 | 192×13×13 | 384×13×13 | 0.1 | 8 |
| 93 | Convolution | 171 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 94 | Convolution | 175 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 95 | Convolution | 142 | 384×13×13 | 192×13×13 | 12.5 | 8 |
| 96 | Convolution | 140 | 384×13×13 | 192×13×13 | 12.5 | 8 |
| 97 | Convolution | 173 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 98 | Convolution | 177 | 96×26×26 | 96×26×26 | 56.1 | 8 |
| 99 | Convolution | 144 | 192×13×13 | 192×13×13 | 6.2 | 8 |
| 100 | Convolution | 178 | 96×26×26 | 2×26×26 | 0.1 | 16 |
| 101 | Convolution | 179 | 96×26×26 | 4×26×26 | 0.3 | 16 |
| 102 | Convolution | 180 | 96×26×26 | 1×26×26 | 0.1 | 16 |
| 103 | Convolution | 146 | 192×13×13 | 192×13×13 | 56.1 | 8 |
| 104 | Concat | 181 | 4×26×26 | 7×26×26 | 0.0 | 8 |
| 105 | Concat | 147 | 192×13×13 | 384×13×13 | 0.1 | 8 |
| 106 | Convolution | 149 | 384×13×13 | 384×13×13 | 24.9 | 8 |
| 107 | Convolution | 155 | 384×13×13 | 96×13×13 | 6.2 | 8 |
| 108 | Convolution | 184 | 96×13×13 | 96×13×13 | 14.0 | 8 |
| 109 | Convolution | 188 | 96×13×13 | 96×13×13 | 14.0 | 8 |
| 110 | Convolution | 186 | 96×13×13 | 96×13×13 | 14.0 | 8 |
| 111 | Convolution | 190 | 96×13×13 | 96×13×13 | 14.0 | 8 |
| 112 | Convolution | 191 | 96×13×13 | 2×13×13 | 0.0 | 16 |
| 113 | Convolution | 192 | 96×13×13 | 4×13×13 | 0.1 | 16 |
| 114 | Convolution | 193 | 96×13×13 | 1×13×13 | 0.0 | 16 |
| 115 | Concat | 194 | 4×13×13 | 7×13×13 | 0.0 | 8 |
| 116 | DetectionOutput | dets_det | 7×52×52 | 1×1×1405 | 0.0 | 8 |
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
