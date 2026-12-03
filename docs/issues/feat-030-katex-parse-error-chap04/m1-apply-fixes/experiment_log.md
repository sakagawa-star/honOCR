# feat-030 M1 実験ログ（S1）

想定値の式・外れとみなす幅は `../roadmap.md` §7 S1 を参照する（本書は判定基準を書かない）。手順は `design.md` §1.10。

## S1: 修正定義の適用と final の再構築（実行単位 1 / 1）

### 事前確認（2026-12-03、実行前）

- `{FINAL}` の md の SHA-256 = `c8ebf61b02a15c2db91821de150a5a29de0507acfdbb6e45a4975aeef5f6e086`（P1 と一致）。`{NORM}` の md とバイト同一（`cmp`）
- `{FIXES}` の SHA-256 = `52d6b237032f7440444f05e6ed82bf1e5407926b2f7dd420d9b524b0a5a3e66b`（P3 と一致）
- `{NORM}`・`{FINAL}` の content_list の SHA-256 = `331474a13ecd1040ddbb33da4ee335570adf78b21414053b4a5a00da35918b3c`（ともに P2 の `sha_cl` と一致）
- `{E}` の SHA-256 = `e7c5fb92c263e1f4a3a93a1411d7c402e18c83165b650e3f19516b82d0730ecf`（P6 と一致）
- `{M}/katex_check.cjs` = `8b4caa9827d672d1657efce871ce7bcf6fc3163fa47433ac9d97840751882328`、`{M}/measure_s2.py` = `f61c1772ff02609096cf3a06c205d4bfd553d570c99608abbca9cd7e24be70fe`（P8 と一致）
- `{FINAL}/images` と `{NORM}/images` は `diff -r` で一致
- `measure_s2.py` を `{NORM}` に対して実行（終了コード 0）: `sha_cl` = `331474a1…918b3c`、`sha_img` = `29d7de3277dffd130d670089d9f5cb279ed89f23a29172cb200891d5b76cc4f4`、`n_img` = 73（P2 と一致）
- `{BEFORE}` は不在

### 退避（2026-12-03、実行前）

- `{BEFORE}` = `{BASE3}/ocr/collation/feat-030_before` に `final_chap04/` と `norm_chap04_gray300.md` を作成。3 つのコマンドの終了コードは 0
- `{FINAL}` と `final_chap04/` は `diff -r` で一致。`norm_chap04_gray300.md`・`final_chap04/chap04_gray300.md` の SHA-256 は P1 と一致
- `measure_s2.py` を `final_chap04/` に対して実行（終了コード 0）: `sha_cl`・`sha_img`・`n_img` = P2 の `sha_cl`・`sha_img`・73 と一致

### 直前予測（2026-12-03、実行前）

`../roadmap.md` §7 S1 の各式に、同節の入力を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `L'` | `L + Δ` | `L` = 177,480（P1）、`Δ` = +1（P4） | 177,481 |
| `R'` | `R` | `R` = 3,532（P1） | 3,532 |
| `mismatch(md', E)` | 0 | `md`（P1）、`old_1`・`new_1`（P3） | 0 |
| `applied`・`skipped` | `|{ j : count(old_j, E_{j−1}) = 1 }|`、`|{ j : count(old_j, E_{j−1}) = 0 かつ count(new_j, E_{j−1}) = 1 }|` | `n` = 1、`count(old_1, md)` = 1・`count(new_1, md)` = 0（P3・P4） | 1、0 |
| 再適用の `applied`・`skipped` | `|{ j : count(old_j, E) = 1 }|`、`|{ j : count(old_j, E) = 0 かつ count(new_j, E) = 1 }|` | 同上（P3・P4） | 0、1 |
| `count(old_1, md')` | `count(old_1, E)` | 同上（P3） | 0 |
| `count(new_1, md')` | `count(new_1, E)` | 同上（P3） | 1 |
| `N'_err` | `N_err − n` | `N_err` = 1（P5）、`n` = 1（P4） | 0 |
| `Λ'` | `Λ` から修正した `n` 個の数式の開始行を除いた列 | `Λ` = {3469}（P5） | 空の列 |
| `sha_cl'` | `sha_cl` | P2 | `331474a13ecd1040ddbb33da4ee335570adf78b21414053b4a5a00da35918b3c` |
| `sha_img'` | `sha_img` | P2 | `29d7de3277dffd130d670089d9f5cb279ed89f23a29172cb200891d5b76cc4f4` |

外れとみなす幅: 0（`../roadmap.md` §7 S1）。

### 実行（2026-12-03）

- 手順4 `apply_fixes.py`: 終了コード 0、`1 applied, 0 skipped`
- 手順5 `build_final.py`: 終了コード 0、`md=1 content_list=1 images=73`
- 手順6 `measure_s2.py`: 終了コード 0。標準出力は次のとおり

  ```json
  {"L_after":177481,"R_after":3532,"mismatch":0,"norm_same":1,"old_counts":{"chap04-001":0},"new_counts":{"chap04-001":1},"sha_cl":"331474a13ecd1040ddbb33da4ee335570adf78b21414053b4a5a00da35918b3c","sha_img":"29d7de3277dffd130d670089d9f5cb279ed89f23a29172cb200891d5b76cc4f4","n_img":73}
  ```

- 手順7 `katex_check.cjs`: 終了コード 0。標準出力 `{"errors":0,"lines":[]}`
- 手順8 再適用: 終了コード 0、`0 applied, 1 skipped`
- 実行後の `{FINAL}` の md の SHA-256 = `29c383dede9f73b7ad075a2f562da17c88358fbaa10cf7961759f3b051bb1301`

### 照合（2026-12-03）

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `L'` | 177,481 | 177,481 | 0 |
| `R'` | 3,532 | 3,532 | 0 |
| `mismatch(md', E)` | 0 | 0 | 0 |
| `applied`・`skipped` | 1、0 | 1、0 | 0 |
| 再適用の `applied`・`skipped` | 0、1 | 0、1 | 0 |
| `count(old_1, md')` | 0 | 0 | 0 |
| `count(new_1, md')` | 1 | 1 | 0 |
| `N'_err` | 0 | 0 | 0 |
| `Λ'` | 空の列 | 空の列 | 一致 |
| `sha_cl'` | `331474a1…918b3c` | `331474a1…918b3c` | 一致 |
| `sha_img'` | `29d7de32…6cc4f4` | `29d7de32…6cc4f4` | 一致 |
