# Audit AIT-ADS

[Sumber dan lisensi dataset](https://zenodo.org/records/8263181). fastlog dikeluarkan dari analisis. hit menghitung fase dengan laporan utama yang waktunya beririsan dan selesai ditinjau sebelum tenggat. Kredit ini tidak membuktikan bahwa alarm disebabkan oleh serangan. Tidak ada evaluasi dampak aset nyata.

## Inventaris per skenario

| scenario | role | Suricata | fastlog | Wazuh | AMiner |
| --- | --- | --- | --- | --- | --- |
| santos | dev | 44112 | 44112 | 38289 | 4266 |
| fox | dev | 11084 | 11084 | 440355 | 10581 |
| wardbeck | dev | 24510 | 24510 | 39184 | 3053 |
| russellmitchell | dev | 9186 | 9186 | 23116 | 4056 |
| shaw | test | 16692 | 16708 | 35139 | 2243 |
| wheeler | test | 68629 | 68674 | 466636 | 12222 |
| wilson | test | 65038 | 65038 | 495227 | 8943 |
| harrison | test | 67384 | 67411 | 448959 | 10194 |

## Evaluasi waktu per fase yang diringkas per skenario

| scenario | mode | policy | alerts | groups | shared | phases | visible | hit | reviews |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shaw | within | 8 | 54074 | 2938 | 0 | 10 | 10 | 5 | 2781 |
| shaw | within | 19 | 54074 | 2938 | 0 | 10 | 10 | 5 | 2780 |
| shaw | within | 13 | 54074 | 2938 | 0 | 10 | 10 | 8 | 8 |
| shaw | across | 8 | 54074 | 2866 | 71 | 10 | 10 | 6 | 2714 |
| shaw | across | 19 | 54074 | 2866 | 71 | 10 | 10 | 7 | 2715 |
| shaw | across | 13 | 54074 | 2866 | 71 | 10 | 10 | 8 | 8 |
| wheeler | within | 8 | 547487 | 5540 | 0 | 9 | 9 | 5 | 3740 |
| wheeler | within | 19 | 547487 | 5540 | 0 | 9 | 9 | 5 | 3722 |
| wheeler | within | 13 | 547487 | 5540 | 0 | 9 | 9 | 7 | 7 |
| wheeler | across | 8 | 547487 | 5418 | 113 | 9 | 9 | 5 | 3638 |
| wheeler | across | 19 | 547487 | 5418 | 113 | 9 | 9 | 5 | 3619 |
| wheeler | across | 13 | 547487 | 5418 | 113 | 9 | 9 | 7 | 7 |
| wilson | within | 8 | 569208 | 5115 | 0 | 10 | 10 | 5 | 3456 |
| wilson | within | 19 | 569208 | 5115 | 0 | 10 | 10 | 5 | 3455 |
| wilson | within | 13 | 569208 | 5115 | 0 | 10 | 10 | 8 | 8 |
| wilson | across | 8 | 569208 | 4993 | 115 | 10 | 10 | 5 | 3465 |
| wilson | across | 19 | 569208 | 4993 | 115 | 10 | 10 | 5 | 3475 |
| wilson | across | 13 | 569208 | 4993 | 115 | 10 | 10 | 7 | 7 |
| harrison | within | 8 | 526537 | 5588 | 0 | 10 | 10 | 4 | 3159 |
| harrison | within | 19 | 526537 | 5588 | 0 | 10 | 10 | 4 | 3150 |
| harrison | within | 13 | 526537 | 5588 | 0 | 10 | 10 | 9 | 9 |
| harrison | across | 8 | 526537 | 5478 | 105 | 10 | 10 | 7 | 3234 |
| harrison | across | 19 | 526537 | 5478 | 105 | 10 | 10 | 7 | 3224 |
| harrison | across | 13 | 526537 | 5478 | 105 | 10 | 10 | 9 | 9 |

## Proporsi label waktu, rerata skor dan Brier per sensor

| scenario | sensor | n | rate | estimate | brier |
| --- | --- | --- | --- | --- | --- |
| shaw | AMiner | 2243 | 0,432011 | 0,729158 | 0,312476 |
| shaw | Suricata | 16692 | 0,012221 | 0,013252 | 0,012073 |
| shaw | Wazuh | 35139 | 0,158172 | 0,171753 | 0,012282 |
| wheeler | AMiner | 12222 | 0,928899 | 0,863718 | 0,035253 |
| wheeler | Suricata | 68629 | 0,010039 | 0,013252 | 0,009949 |
| wheeler | Wazuh | 466636 | 0,899200 | 0,900896 | 0,000592 |
| wilson | AMiner | 8943 | 0,886280 | 0,813298 | 0,037395 |
| wilson | Suricata | 65038 | 0,026062 | 0,013252 | 0,025547 |
| wilson | Wazuh | 495227 | 0,865849 | 0,865499 | 0,003705 |
| harrison | AMiner | 10194 | 0,933098 | 0,855390 | 0,032920 |
| harrison | Suricata | 67384 | 0,033420 | 0,013252 | 0,032710 |
| harrison | Wazuh | 448959 | 0,929876 | 0,926877 | 0,004391 |
