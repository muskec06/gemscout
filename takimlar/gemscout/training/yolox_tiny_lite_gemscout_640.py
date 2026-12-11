# gemscout v3: 640×640 girişli parçalı eğitim (K-035). VisDrone'un 640 px parçaları
# küçültülmeden modele girer; kartta 2×1 taramada 716×720 parça 640'a (×0.89) iner. 416 girişte
# küçük yayalar 4–9 piksele düşüyordu (insan AP'nin düşüklüğünün ana nedeni).
# Ağ tamamen evrişimli olduğundan TI'nin 416 COCO ağırlıklarından başlanır. Boru hatları
# img_scale'i ana yapılandırmada çözdüğü için burada yeniden tanımlanır.
_base_ = './yolox_tiny_lite_gemscout_parca.py'

img_scale = (640, 640)

model = dict(
    data_preprocessor=dict(batch_augments=[
        dict(type='BatchSyncRandomResize', random_size_range=(512, 768),
             size_divisor=32, interval=10)
    ]))

train_pipeline = [
    dict(type='Mosaic', img_scale=img_scale, pad_val=114.0),
    dict(type='RandomAffine', scaling_ratio_range=(0.5, 1.5),
         border=(-img_scale[0] // 2, -img_scale[1] // 2)),
    dict(type='YOLOXHSVRandomAug'),
    dict(type='RandomFlip', prob=0.5),
    dict(type='Resize', scale=img_scale, keep_ratio=True),
    dict(type='Pad', pad_to_square=True, pad_val=dict(img=(114.0, 114.0, 114.0))),
    dict(type='FilterAnnotations', min_gt_bbox_wh=(1, 1), keep_empty=False),
    dict(type='PackDetInputs')
]

test_pipeline = [
    dict(type='LoadImageFromFile'),
    dict(type='Resize', scale=img_scale, keep_ratio=True),
    dict(type='Pad', pad_to_square=True, pad_val=dict(img=(114.0, 114.0, 114.0))),
    dict(type='LoadAnnotations', with_bbox=True),
    dict(type='PackDetInputs',
         meta_keys=('img_id', 'img_path', 'ori_shape', 'img_shape', 'scale_factor'))
]

train_dataloader = dict(dataset=dict(pipeline=train_pipeline))
val_dataloader = dict(dataset=dict(pipeline=test_pipeline))
test_dataloader = val_dataloader
