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

### 実行（2026-12-04）

- 手順4: 4 つのコマンドとも終了コード 0。`insert_footnotes.py` の `total: 100 inserted, 0 skipped`、`apply_fixes.py` の `total: 4 applied, 0 skipped`
- 手順5: `{W_c}` の content_list は `{NORM_c}` のものと `cmp` で一致。`{W_c}` の md の SHA-256 = `beb7be8e8e21d10ad2145d6a986330ac43de2216012eeefe459b3125a8a9c7df`（P5 の `E_c` と一致）
- 手順6: 終了コード 0
- 手順7 `build_final.py`: 終了コード 0、`md=1 content_list=1 images=131`
- 手順8 `measure_s1.py`: 終了コード 0。標準出力は次のとおり

  ```json
  {"L_after":146755,"R_after":3041,"mismatch_E":0,"mismatch_st":0,"Q_after":100,"norm_same":1,"sha_cl":"5d8bd47912aa93289e85694c290cd052e2ff9e3190ecfe9d537bf23b0e0e0d78","sha_img":"3e889f6b43e37ed678264592548dc9d87b45bffb8ff41995a8b4a55ba234e4c0","n_img":131}
  ```

- 手順9 `katex_check.cjs`: 終了コード 0。標準出力 `{"errors":0,"lines":[]}`

### 照合（2026-12-04）

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `L'` | 146,755 | 146,755 | 0 |
| `R'` | 3,041 | 3,041 | 0 |
| `mismatch(md', E)` | 0 | 0 | 0 |
| `mismatch(st)` | 0 | 0 | 0 |
| `Q'` | 100 | 100 | 0 |
| 挿入件数・スキップ件数 | 100・0 | 100・0 | 0・0 |
| applied・skipped | 4・0 | 4・0 | 0・0 |
| `N'_err` | 0 | 0 | 0 |
| `sha_cl'` | `5d8bd479…e0e0d78` | `5d8bd479…e0e0d78` | 一致 |
| `sha_img'` | `3e889f6b…34e4c0` | `3e889f6b…34e4c0` | 一致 |

## S1 chap02（実行単位 2 / 4）

### 直前予測（2026-12-04、実行前）

`../roadmap.md` §7 S1 の各式に、章 chap02 の入力を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `L'` | `len(E_c)` | 112,522（P5） | 112,522 |
| `R'` | `E_c.count('\n')` | 2,691（P5） | 2,691 |
| `mismatch(md', E)` | 0 | — | 0 |
| `mismatch(st)` | `mismatch(st(E_c), st(M_c))` | 0（P5） | 0 |
| `Q'` | `Q_c` | 77（P5） | 77 |
| 挿入件数・スキップ件数 | P5 の値 | 77・0（P5） | 77・0 |
| applied・skipped | P5 の値 | 4・0（P5） | 4・0 |
| `N'_err` | `K(E_c)` | 0（P7） | 0 |
| `sha_cl'` | `sha_cl_c` | P2 | `de545b74c03cba035bda7b1361a44c444ec2d157bd34bf88e8843b8972bb4fd3` |
| `sha_img'` | `sha_img_c` | P2 | `7e909f929515091cd63bbcc9e7f6631ded5446b67f8e7db1b3e97104577e7ed7` |

外れとみなす幅: 0（`../roadmap.md` §7 S1）。

### 実行（2026-12-04）

- 手順4: 4 つのコマンドとも終了コード 0。`insert_footnotes.py` の `total: 77 inserted, 0 skipped`、`apply_fixes.py` の `total: 4 applied, 0 skipped`
- 手順5: `{W_c}` の content_list は `{NORM_c}` のものと `cmp` で一致。`{W_c}` の md の SHA-256 = `d1b4bb370a9345aa0edf0377f8c915b6a89f1a04fdcd4d4a60d717dbc7cf0135`（P5 の `E_c` と一致）
- 手順6: 終了コード 0
- 手順7 `build_final.py`: 終了コード 0、`md=1 content_list=1 images=72`
- 手順8 `measure_s1.py`: 終了コード 0。標準出力は次のとおり

  ```json
  {"L_after":112522,"R_after":2691,"mismatch_E":0,"mismatch_st":0,"Q_after":77,"norm_same":1,"sha_cl":"de545b74c03cba035bda7b1361a44c444ec2d157bd34bf88e8843b8972bb4fd3","sha_img":"7e909f929515091cd63bbcc9e7f6631ded5446b67f8e7db1b3e97104577e7ed7","n_img":72}
  ```

- 手順9 `katex_check.cjs`: 終了コード 0。標準出力 `{"errors":0,"lines":[]}`

### 照合（2026-12-04）

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `L'` | 112,522 | 112,522 | 0 |
| `R'` | 2,691 | 2,691 | 0 |
| `mismatch(md', E)` | 0 | 0 | 0 |
| `mismatch(st)` | 0 | 0 | 0 |
| `Q'` | 77 | 77 | 0 |
| 挿入件数・スキップ件数 | 77・0 | 77・0 | 0・0 |
| applied・skipped | 4・0 | 4・0 | 0・0 |
| `N'_err` | 0 | 0 | 0 |
| `sha_cl'` | `de545b74…b4fd3` | `de545b74…b4fd3` | 一致 |
| `sha_img'` | `7e909f92…7e77ed7` | `7e909f92…7e77ed7` | 一致 |

## S1 chap03（実行単位 3 / 4）

### 直前予測（2026-12-04、実行前）

`../roadmap.md` §7 S1 の各式に、章 chap03 の入力を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `L'` | `len(E_c)` | 34,614（P5） | 34,614 |
| `R'` | `E_c.count('\n')` | 837（P5） | 837 |
| `mismatch(md', E)` | 0 | — | 0 |
| `mismatch(st)` | `mismatch(st(E_c), st(M_c))` | 0（P5） | 0 |
| `Q'` | `Q_c` | 19（P5） | 19 |
| 挿入件数・スキップ件数 | P5 の値 | 19・0（P5） | 19・0 |
| applied・skipped | P5 の値 | 修正定義なし（P4） | 適用しない |
| `N'_err` | `K(E_c)` | 0（P7） | 0 |
| `sha_cl'` | `sha_cl_c` | P2 | `a5cf1f21f3e4a15dbf57f199f23d9cbfa3f4313109448ec58af670bda433d46e` |
| `sha_img'` | `sha_img_c` | P2 | `867ea8ee0a68c586c0ec9ff5182b079b1c3f1aa4ea2d330e36e56b7f7dbc63be` |

外れとみなす幅: 0（`../roadmap.md` §7 S1）。

### 実行（2026-12-04）

- 手順4: 3 つのコマンド（修正定義が無いため `apply_fixes.py` は行わない）とも終了コード 0。`insert_footnotes.py` の `total: 19 inserted, 0 skipped`
- 手順5: `{W_c}` の content_list は `{NORM_c}` のものと `cmp` で一致。`{W_c}` の md の SHA-256 = `1fcfb3100c9ba72c49a217825a7960dd49769a9f7fcee6f4a9a437ffeefd9243`（P5 の `E_c` と一致）
- 手順6: 終了コード 0
- 手順7 `build_final.py`: 終了コード 0、`md=1 content_list=1 images=11`
- 手順8 `measure_s1.py`: 終了コード 0。標準出力は次のとおり

  ```json
  {"L_after":34614,"R_after":837,"mismatch_E":0,"mismatch_st":0,"Q_after":19,"norm_same":1,"sha_cl":"a5cf1f21f3e4a15dbf57f199f23d9cbfa3f4313109448ec58af670bda433d46e","sha_img":"867ea8ee0a68c586c0ec9ff5182b079b1c3f1aa4ea2d330e36e56b7f7dbc63be","n_img":11}
  ```

- 手順9 `katex_check.cjs`: 終了コード 0。標準出力 `{"errors":0,"lines":[]}`

### 照合（2026-12-04）

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `L'` | 34,614 | 34,614 | 0 |
| `R'` | 837 | 837 | 0 |
| `mismatch(md', E)` | 0 | 0 | 0 |
| `mismatch(st)` | 0 | 0 | 0 |
| `Q'` | 19 | 19 | 0 |
| 挿入件数・スキップ件数 | 19・0 | 19・0 | 0・0 |
| applied・skipped | 適用しない | 適用しない | — |
| `N'_err` | 0 | 0 | 0 |
| `sha_cl'` | `a5cf1f21…a433d46e` | `a5cf1f21…a433d46e` | 一致 |
| `sha_img'` | `867ea8ee…7dbc63be` | `867ea8ee…7dbc63be` | 一致 |

## S1 chap04（実行単位 4 / 4）

### 直前予測（2026-12-04、実行前）

`../roadmap.md` §7 S1 の各式に、章 chap04 の入力を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `L'` | `len(E_c)` | 173,598（P5） | 173,598 |
| `R'` | `E_c.count('\n')` | 3,528（P5） | 3,528 |
| `mismatch(md', E)` | 0 | — | 0 |
| `mismatch(st)` | `mismatch(st(E_c), st(M_c))` | 0（P5） | 0 |
| `Q'` | `Q_c` | 156（P5） | 156 |
| 挿入件数・スキップ件数 | P5 の値 | 156・2（P5） | 156・2 |
| applied・skipped | P5 の値 | 1・0（P5） | 1・0 |
| `N'_err` | `K(E_c)` | 0（P7） | 0 |
| `sha_cl'` | `sha_cl_c` | P2 | `331474a13ecd1040ddbb33da4ee335570adf78b21414053b4a5a00da35918b3c` |
| `sha_img'` | `sha_img_c` | P2 | `29d7de3277dffd130d670089d9f5cb279ed89f23a29172cb200891d5b76cc4f4` |

外れとみなす幅: 0（`../roadmap.md` §7 S1）。

### 実行（2026-12-04）

- 手順4: 4 つのコマンドとも終了コード 0。`insert_footnotes.py` の `total: 156 inserted, 2 skipped`、`apply_fixes.py` の `total: 1 applied, 0 skipped`
- 手順5: `{W_c}` の content_list は `{NORM_c}` のものと `cmp` で一致。`{W_c}` の md の SHA-256 = `a8b0c84b7c95a2406008f966ecaf37144c1774d0816c2a5ecbf5cd08422c0b09`（P5 の `E_c` と一致）
- 手順6: 終了コード 0
- 手順7 `build_final.py`: 終了コード 0、`md=1 content_list=1 images=73`
- 手順8 `measure_s1.py`: 終了コード 0。標準出力は次のとおり

  ```json
  {"L_after":173598,"R_after":3528,"mismatch_E":0,"mismatch_st":0,"Q_after":156,"norm_same":1,"sha_cl":"331474a13ecd1040ddbb33da4ee335570adf78b21414053b4a5a00da35918b3c","sha_img":"29d7de3277dffd130d670089d9f5cb279ed89f23a29172cb200891d5b76cc4f4","n_img":73}
  ```

- 手順9 `katex_check.cjs`: 終了コード 0。標準出力 `{"errors":0,"lines":[]}`

### 照合（2026-12-04）

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `L'` | 173,598 | 173,598 | 0 |
| `R'` | 3,528 | 3,528 | 0 |
| `mismatch(md', E)` | 0 | 0 | 0 |
| `mismatch(st)` | 0 | 0 | 0 |
| `Q'` | 156 | 156 | 0 |
| 挿入件数・スキップ件数 | 156・2 | 156・2 | 0・0 |
| applied・skipped | 1・0 | 1・0 | 0・0 |
| `N'_err` | 0 | 0 | 0 |
| `sha_cl'` | `331474a1…918b3c` | `331474a1…918b3c` | 一致 |
| `sha_img'` | `29d7de32…5b76cc4f4` | `29d7de32…5b76cc4f4` | 一致 |
