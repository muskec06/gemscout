# gemscout: YOLOX-tiny-lite ince ayarı (insan, arac), 416×416, TI edgeai-mmdetection yapılandırması.
# egit.sh bu dosyayı edgeai-mmdetection/configs_edgeailite/gemscout/ altına kopyalar.
# Veri: training/visdrone_donustur.py çıktısı → <data_root>/{train,val}/{images,coco.json}.
# Ortam değişkeniyle değil, egit.sh'ın --cfg-options parametreleriyle ayarlanır (epoch, batch).
_base_ = '../yolox/yolox_tiny_lite.py'

data_root = 'data/gemscout/'
dataset_type = 'CocoDataset'
metainfo = dict(classes=('insan', 'arac'), palette=[(220, 20, 60), (0, 128, 255)])
img_scale = (416, 416)  # genişlik, yükseklik (kartta kullanılan giriş)

# TI model zoo COCO ağırlıkları; sınıflandırma katmanı 80→2 olduğundan yeniden başlar.
load_from = ('https://software-dl.ti.com/jacinto7/esd/modelzoo/11_02_00/models/vision/'
             'detection/coco/edgeai-mmdet/yolox_tiny_lite_416x416_20220217_checkpoint.pth')

model = dict(
    data_preprocessor=dict(batch_augments=[
        dict(type='BatchSyncRandomResize', random_size_range=(320, 512),
             size_divisor=32, interval=10)
    ]),
    bbox_head=dict(num_classes=2))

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

train_dataloader = dict(
    batch_size=16,
    num_workers=2,
    dataset=dict(
        type='MultiImageMixDataset',
        dataset=dict(
            type=dataset_type,
            data_root=data_root,
            metainfo=metainfo,
            ann_file='train/coco.json',
            data_prefix=dict(img='train/images/'),
            pipeline=[dict(type='LoadImageFromFile'),
                      dict(type='LoadAnnotations', with_bbox=True)],
            filter_cfg=dict(filter_empty_gt=False, min_size=4)),
        pipeline=train_pipeline))

val_dataloader = dict(
    batch_size=8,
    num_workers=2,
    dataset=dict(
        type=dataset_type,
        data_root=data_root,
        metainfo=metainfo,
        ann_file='val/coco.json',
        data_prefix=dict(img='val/images/'),
        test_mode=True,
        pipeline=test_pipeline))
test_dataloader = val_dataloader

val_evaluator = dict(type='CocoMetric', ann_file=data_root + 'val/coco.json', metric='bbox')
test_evaluator = val_evaluator

# Colab ücretsiz T4'e sığacak süre (VisDrone train ≈ 6.5 bin görüntü).
max_epochs = 30
num_last_epochs = 5
base_lr = 0.002  # ince ayar: COCO eğitiminin (0.01) beşte biri
interval = 5

train_cfg = dict(max_epochs=max_epochs, val_interval=interval)
optim_wrapper = dict(optimizer=dict(lr=base_lr))
param_scheduler = [
    dict(type='mmdet.QuadraticWarmupLR', by_epoch=True, begin=0, end=2,
         convert_to_iter_based=True),
    dict(type='CosineAnnealingLR', eta_min=base_lr * 0.05, begin=2,
         T_max=max_epochs - num_last_epochs, end=max_epochs - num_last_epochs,
         by_epoch=True, convert_to_iter_based=True),
    dict(type='ConstantLR', by_epoch=True, factor=1, begin=max_epochs - num_last_epochs,
         end=max_epochs)
]
default_hooks = dict(checkpoint=dict(interval=interval, max_keep_ckpts=2, save_best='auto'))
custom_hooks = [
    dict(type='YOLOXModeSwitchHook', num_last_epochs=num_last_epochs, priority=48),
    dict(type='SyncNormHook', priority=48),
    dict(type='EMAHook', ema_type='ExpMomentumEMA', momentum=0.0001,
         update_buffers=True, priority=49)
]
auto_scale_lr = dict(enable=False, base_batch_size=64)
