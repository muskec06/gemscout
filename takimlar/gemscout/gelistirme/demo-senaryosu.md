# Demo videosu senaryosu (sahip çeker; SAHIP #9)

Şartname: 30–90 sn, **kesintisiz ve kurgusuz** tek çekim; YouTube bağlantısı README "Demo videosu"
bölümüne ve başvuru formuna. Çekimde yüz/plaka seçilmeyecek uzaklık; 18 yaş altı kimse yok; ekranda
parola, IP adresi dışı erişim bilgisi, e-posta görünmez.

## Hazırlık (çekimden önce, kayıt dışı)
1. Kart açık, referans imaj, repo `~/gemscout`'ta; `sudo python3 olcum/calistir.py --takim gemscout`
   bir kez `basarili` geçmiş olsun (kurulum internetle; sonra kablo/Wi-Fi internetini kesin, yerel ağ kalsın).
2. USB kamera karta takılı (`v4l2-ctl --list-devices`; `/dev/video0-1` VPU'dur, C270 bizde `/dev/video2`).
   Sürücü yoksa README "Kurulum"; ardından `v4l2-ctl -d /dev/video2 -c exposure_dynamic_framerate=0`. Kamera bir pencereden/yüksek noktadan otoparka ya da
   yola baksın (10 m+ yükseklik idealdir; model hava görüntüsüyle eğitildi).
3. Terminalde kayıttan önce (TIDL root ister; parola ekranda görünmesin): `sudo su`,
   `source /opt/t3-edgeai-env`, `cd /home/<kullanici>/gemscout`, `export PYTHONPATH=takimlar/gemscout/src`.
4. Dizüstünde tarayıcı açık: `http://<kart-adresi>:8080/` (henüz boş).

## Çekim (tek plan, ~60 sn)
| Süre | Görüntü | Ne gösterilir |
|---|---|---|
| 0–8 sn | Kart + kamera + güç (geniş plan), kartın ağ kablosu dışında internet bağlantısı olmadığı | Donanım düzeneği |
| 8–20 sn | Kartın terminali (SSH ya da HDMI): komut yazılıp çalıştırılır | `python3 -m gemscout` → "seçilecek: TIDLExecutionProvider"; ardından `python3 -m gemscout calistir --kaynak /dev/video2 --mjpeg 8080 --sure 50` |
| 20–55 sn | Tarayıcıdaki MJPEG görüntüsü (kamera dış sahneye bakarken) | Kutular, iz numaraları (aynı araç aynı no), sol üstte "TIDL" ve FPS; mümkünse yürüyen bir yaya |
| 55–60 sn | Terminal: komut biter, özet JSON | `fps_uctan_uca`, `model_ort_ms`, `saglayici: TIDLExecutionProvider` |

İsteğe bağlı (süre kalırsa): `GEMSCOUT_TIDL_ARTIFACTS=cpu` ile aynı komut → FPS farkı (TIDL ↔ CPU).

## Kart yoksa
Kurgusuz koşulu nedeniyle PC'de çekilen video "kartta çalışıyor" gibi gösterilmez. Kart gelmezse
README'de bunu açıkça yazıp PC'de (CPU) aynı komutun kayıtlı video kaynağıyla çalıştığı gösterilebilir:
`--kaynak <video.mp4>`; FPS'in kartı temsil etmediği ekranda söylenir.

## Sonra
- YouTube'a "liste dışı" ya da herkese açık yükle; bağlantıyı oturuma ver → README "Demo videosu".
