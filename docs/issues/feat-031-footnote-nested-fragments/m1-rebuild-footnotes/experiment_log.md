# feat-031 M1 実験ログ（S1）

想定値の式・外れとみなす幅は `../roadmap.md` §7 S1 を参照する（本書は判定基準を書かない）。手順は `design.md` §1.10。本書に md の本文は書かない。

## 事前確認（2026-12-04、実行前。4 章分）

| 項目 | chap01 | chap02 | chap03 | chap04 |
|---|---|---|---|---|
| `{FINAL_c}` の md の SHA-256（P2 の `M_c`） | `4d1c1c8f…64f287` 一致 | `376c182e…004bc0c` 一致 | `561c6ccf…d8d85a6` 一致 | `29c383de…51bb1301` 一致 |
| `diff -r {FINAL_c} {NORM_c}` | 差分なし | 差分なし | 差分なし | 差分なし |
| `{NORM_c}` の content_list の SHA-256（P2 の `sha_cl_c`） | 一致 | 一致 | 一致 | 一致 |
| `{RAW_c}` の md・content_list の文字数（P1 の `A_c`・`C_c`） | 134,064・452,555 一致 | 103,129・374,808 一致 | 33,129・99,756 一致 | 146,924・599,273 一致 |
| `{FIXES_c}` の SHA-256（P4） | 一致 | 一致 | 不在（P4 のとおり） | 一致 |
| `{EXP}/E_{c}_gray300.md` の SHA-256（P5） | 一致 | 一致 | 一致 | 一致 |
| `measure_s1.py`（`{NORM_c}` に対して。終了コード 0）の `sha_img`・`n_img`（P2） | `3e889f6b…34e4c0`・131 一致 | `7e909f92…7e77ed7`・72 一致 | `867ea8ee…7dbc63be`・11 一致 | `29d7de32…5b76cc4f4`・73 一致 |

- `{E}` の SHA-256 = `e7c5fb92c263e1f4a3a93a1411d7c402e18c83165b650e3f19516b82d0730ecf`（P7 と一致）
- `{M}/katex_check.cjs` の SHA-256 = `8b4caa9827d672d1657efce871ce7bcf6fc3163fa47433ac9d97840751882328`（§1.4.2 と一致）
- `{BEFORE}` は不在
- 実装後の `scripts/insert_footnotes.py` の SHA-256 = `0ac163eb7173a484c04222488e215d9afe8479110579667123c48fe0dde9b548`（記録のみ）

## 退避（2026-12-04、実行前）

- 4 章とも `mkdir -p`・`cp -a`（final）・`cp -a`（norm の md）の終了コードは 0
- 4 章とも `diff -r {FINAL_c} {BEFORE}/final_{c}` は差分なし。`{BEFORE}/norm_{c}_gray300.md` の SHA-256 は P2 の `M_c` と一致

## S1 chap01（実行単位 1 / 4）

### 直前予測（2026-12-04、実行前）

`../roadmap.md` §7 S1 の各式に、章 chap01 の入力を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `L'` | `len(E_c)` | 146,755（P5） | 146,755 |
| `R'` | `E_c.count('\n')` | 3,041（P5） | 3,041 |
| `mismatch(md', E)` | 0 | — | 0 |
| `mismatch(st)` | `mismatch(st(E_c), st(M_c))` | 0（P5） | 0 |
| `Q'` | `Q_c` | 100（P5） | 100 |
| 挿入件数・スキップ件数 | P5 の値 | 100・0（P5） | 100・0 |
| applied・skipped | P5 の値 | 4・0（P5） | 4・0 |
| `N'_err` | `K(E_c)` | 0（P7） | 0 |
| `sha_cl'` | `sha_cl_c` | P2 | `5d8bd47912aa93289e85694c290cd052e2ff9e3190ecfe9d537bf23b0e0e0d78` |
| `sha_img'` | `sha_img_c` | P2 | `3e889f6b43e37ed678264592548dc9d87b45bffb8ff41995a8b4a55ba234e4c0` |

外れとみなす幅: 0（`../roadmap.md` §7 S1）。
