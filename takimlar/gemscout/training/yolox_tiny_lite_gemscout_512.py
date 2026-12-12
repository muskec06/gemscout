# gemscout v3 ağırlıklarının 512×512 girişle dışa aktarımı (K-039): yeniden eğitim yok.
# v3 çok ölçekli (512–768) eğitildiğinden aynı ağırlık 512'de de çalışır; işlem ~%36 azalır.
# Yalnız dışa aktarım için: AGIRLIK=<v3 model.pth> PARCA=640 GIRDI=512 bash egit.sh
_base_ = './yolox_tiny_lite_gemscout_640.py'

img_scale = (512, 512)

test_pipeline = [
    dict(type='LoadImageFromFile'),
    dict(type='Resize', scale=img_scale, keep_ratio=True),
    dict(type='Pad', pad_to_square=True, pad_val=dict(img=(114.0, 114.0, 114.0))),
    dict(type='LoadAnnotations', with_bbox=True),
    dict(type='PackDetInputs',
         meta_keys=('img_id', 'img_path', 'ori_shape', 'img_shape', 'scale_factor'))
]

val_dataloader = dict(dataset=dict(pipeline=test_pipeline))
test_dataloader = val_dataloader
