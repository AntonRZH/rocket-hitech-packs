# ROCKET HITECH — пакети лупів

50 двотактових лупів з треків, наданих артистами для роботи над ними, розкладені на 10 пакетів. Кожен пакет — окрема
прошивка [ROCKET HITECH](https://github.com/AntonRZH/rocket-hitech) для M-VAVE FM-1, у якій ці лупи вбудовані: 16 слайсів
на білих клавішах — збивки й фрагменти. Міняєш пакет — прошиваєш інший `.fwsc` (у FM1 Pocket вони вже в бібліотеці).

## Треки

| Пакети | Трек |
| --- | --- |
| 1, 2 | Technical Hitch — Free Love |
| 2 | HydroPhone |
| 3, 4 | Technical Hitch vs Srul — The End |
| 3, 4, 5 | Noove — So Beautiful And Lovely |
| 6, 7 | Kashyyyk 6 — Deja Vu (Legs Perro Mix) |
| 7, 8 | MimicVat vs Heavenoise — Indriya |
| 8, 9, 10 | raMa — Dark Whisper |

Права на записи належать їхнім авторам; лупи тут з їхнього дозволу для цієї роботи.

- `packs.json` — що в якому пакеті (трек, з якої секунди, BPM).
- `loops/` — лупи (44.1 кГц, моно, 2 такти, від удару бочки, на власній сітці темпу трека).
- `cut_loops.py` — як нарізано; `make_pack.py N FW_DIR` — кладе лупи пакета N у checkout ROCKET HITECH.
- `.github/workflows/packs.yml` — збирає всі 10 і кладе в реліз `packs-N`.
