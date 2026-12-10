# gemscout: parçalı eğitim (K-027). VisDrone görüntüleri küçültülmeden 640 px'lik örtüşen
# parçalara bölünür (visdrone_donustur.py --parca 640); yayalar eğitimde çıkarımdaki parçalı
# taramaya yakın ölçekte görülür. Veri ~7 kat büyüdüğü için epoch sayısı azaltıldı.
_base_ = './yolox_tiny_lite_gemscout.py'

max_epochs = 8
num_last_epochs = 2
base_lr = 0.002
interval = 2

train_cfg = dict(max_epochs=max_epochs, val_interval=interval)
param_scheduler = [
    dict(type='mmdet.QuadraticWarmupLR', by_epoch=True, begin=0, end=1,
         convert_to_iter_based=True),
    dict(type='CosineAnnealingLR', eta_min=base_lr * 0.05, begin=1,
         T_max=max_epochs - num_last_epochs - 1, end=max_epochs - num_last_epochs,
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
