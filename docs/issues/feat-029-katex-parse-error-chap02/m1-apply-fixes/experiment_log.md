# feat-029 M1 実験ログ（S1）

想定値の式・外れとみなす幅は `../roadmap.md` §7 S1 を参照する（本書は判定基準を書かない）。手順は `design.md` §1.10。

## S1: 修正定義の適用と final の再構築（実行単位 1 / 1）

### 事前確認（2026-12-03、実行前）

- `{FINAL}` の md の SHA-256 = `076af2d85d60f700bde3c129afa5770f518442c66e1b0e057799ccda276e2904`（P1 と一致）。`{NORM}` の md とバイト同一（`cmp`）
- `{FIXES}` の SHA-256 = `66af3c9af924c17f7448a468af8263e868a1d1e7a2252356e8a5e237eca2d58b`（P3 と一致）
- `{NORM}`・`{FINAL}` の content_list の SHA-256 = `de545b74c03cba035bda7b1361a44c444ec2d157bd34bf88e8843b8972bb4fd3`（ともに P2 の `sha_cl` と一致）
- `{E}` の SHA-256 = `e7c5fb92c263e1f4a3a93a1411d7c402e18c83165b650e3f19516b82d0730ecf`（P6 と一致）
- `{M}/katex_check.cjs` = `8b4caa9827d672d1657efce871ce7bcf6fc3163fa47433ac9d97840751882328`、`{M}/measure_s2.py` = `f61c1772ff02609096cf3a06c205d4bfd553d570c99608abbca9cd7e24be70fe`（P8 と一致）
- `{FINAL}/images` と `{NORM}/images` は `diff -r` で一致
- `measure_s2.py` を `{NORM}` に対して実行（終了コード 0）: `sha_cl` = `de545b74…d3`、`sha_img` = `7e909f929515091cd63bbcc9e7f6631ded5446b67f8e7db1b3e97104577e7ed7`、`n_img` = 72（P2 と一致）
- `{BEFORE}` は不在

### 退避（2026-12-03、実行前）

- `{BEFORE}` = `{BASE3}/ocr/collation/feat-029_before` に `final_chap02/` と `norm_chap02_gray300.md` を作成。3 つのコマンドの終了コードは 0
- `{FINAL}` と `final_chap02/` は `diff -r` で一致。`norm_chap02_gray300.md`・`final_chap02/chap02_gray300.md` の SHA-256 は P1 と一致
- `measure_s2.py` を `final_chap02/` に対して実行（終了コード 0）: `sha_cl`・`sha_img`・`n_img` = P2 の `sha_cl`・`sha_img`・72 と一致

### 直前予測（2026-12-03、実行前）

`../roadmap.md` §7 S1 の各式に、同節の入力を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `L'` | `L + Δ` | `L` = 113,272（P1）、`Δ` = −32（P4） | 113,240 |
| `R'` | `R` | `R` = 2,691（P1） | 2,691 |
| `mismatch(md', E)` | 0 | `md`（P1）、`old_j`・`new_j`（P3） | 0 |
| `applied`・`skipped` | `|{ j : count(old_j, E_{j−1}) = 1 }|`、`|{ j : count(old_j, E_{j−1}) = 0 かつ count(new_j, E_{j−1}) = 1 }|` | `n` = 4、`count(old_j, md)` = 1・`count(new_j, md)` = 0・相互の非包含（P3・P4） | 4、0 |
| 再適用の `applied`・`skipped` | `|{ j : count(old_j, E) = 1 }|`、`|{ j : count(old_j, E) = 0 かつ count(new_j, E) = 1 }|` | 同上（P3・P4） | 0、4 |
| `count(old_j, md')`（`j` = 1〜4） | `count(old_j, E)` | 同上（P3） | 4 件とも 0 |
| `count(new_j, md')`（`j` = 1〜4） | `count(new_j, E)` | 同上（P3） | 4 件とも 1 |
| `N'_err` | `N_err − n` | `N_err` = 4（P5）、`n` = 4（P4） | 0 |
| `Λ'` | `Λ` から修正した `n` 個の数式の開始行を除いた列 | `Λ` = {1713, 1808, 1826, 2178}（P5） | 空の列 |
| `sha_cl'` | `sha_cl` | P2 | `de545b74c03cba035bda7b1361a44c444ec2d157bd34bf88e8843b8972bb4fd3` |
| `sha_img'` | `sha_img` | P2 | `7e909f929515091cd63bbcc9e7f6631ded5446b67f8e7db1b3e97104577e7ed7` |

外れとみなす幅: 0（`../roadmap.md` §7 S1）。

### 実行（2026-12-03）

- 手順4 `apply_fixes.py`: 終了コード 0、`4 applied, 0 skipped`
- 手順5 `build_final.py`: 終了コード 0、`md=1 content_list=1 images=72`
- 手順6 `measure_s2.py`: 終了コード 0。標準出力は次のとおり

  ```json
  {"L_after":113240,"R_after":2691,"mismatch":0,"norm_same":1,"old_counts":{"chap02-001":0,"chap02-002":0,"chap02-003":0,"chap02-004":0},"new_counts":{"chap02-001":1,"chap02-002":1,"chap02-003":1,"chap02-004":1},"sha_cl":"de545b74c03cba035bda7b1361a44c444ec2d157bd34bf88e8843b8972bb4fd3","sha_img":"7e909f929515091cd63bbcc9e7f6631ded5446b67f8e7db1b3e97104577e7ed7","n_img":72}
  ```

- 手順7 `katex_check.cjs`: 終了コード 0。標準出力 `{"errors":0,"lines":[]}`
- 手順8 再適用: 終了コード 0、`0 applied, 4 skipped`
- 実行後の `{FINAL}` の md の SHA-256 = `376c182e2aedb6ce6ec64a4bd203c36e9fabe53670c5c9d3654b5b90b004bc0c`

### 照合（2026-12-03）

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `L'` | 113,240 | 113,240 | 0 |
| `R'` | 2,691 | 2,691 | 0 |
| `mismatch(md', E)` | 0 | 0 | 0 |
| `applied`・`skipped` | 4、0 | 4、0 | 0 |
| 再適用の `applied`・`skipped` | 0、4 | 0、4 | 0 |
| `count(old_j, md')`（`j` = 1〜4） | 4 件とも 0 | 4 件とも 0 | 0 |
| `count(new_j, md')`（`j` = 1〜4） | 4 件とも 1 | 4 件とも 1 | 0 |
| `N'_err` | 0 | 0 | 0 |
| `Λ'` | 空の列 | 空の列 | 一致 |
| `sha_cl'` | `de545b74…b4fd3` | `de545b74…b4fd3` | 一致 |
| `sha_img'` | `7e909f92…77ed7` | `7e909f92…77ed7` | 一致 |
