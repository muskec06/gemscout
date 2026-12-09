# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-0/01-iskelet](adimlar/faz-0/01-iskelet.md)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | etkin |
| 1 | Model | 13 Ara | bekliyor |
| 2 | Hızlandırıcı | 16 Ara | bekliyor |
| 3 | Uygulama | 18 Ara | bekliyor |
| 4 | Teslim | 20 Ara | bekliyor |

## Faz 0 — Temel

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-iskelet](adimlar/faz-0/01-iskelet.md) | bekliyor | |
| [02-veri-ve-lisans](adimlar/faz-0/02-veri-ve-lisans.md) | bekliyor | |
| [03-cpu-referans-hatti](adimlar/faz-0/03-cpu-referans-hatti.md) | bekliyor | |
| [04-faz0-kapisi](adimlar/faz-0/04-faz0-kapisi.md) | bekliyor | |

## Açık konular (sahibine hatırlat)

- Kart siparişi ve teslim tarihi; kamera (MIPI CSI ya da USB) seçimi.
- Uzaktan erişim talebi: support@t3gemstone.org (takım adı: gemscout).
- T3 Gemstone Forum üyeliği ve profil bağlantısı (başvuru formu ister).
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?
- `kontrol.py`, model ve test seti gelene kadar HATA verir; 03. adımda yeşile döner.

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)

## Devir notları (son 3)
