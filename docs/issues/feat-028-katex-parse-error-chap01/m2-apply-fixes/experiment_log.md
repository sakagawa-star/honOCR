# feat-028 M2 実験ログ（S2）

想定値の式・外れとみなす幅は `../roadmap.md` §7 S2 を参照する（本書は判定基準を書かない）。手順は `design.md` §1.10。

## S2: 修正定義の適用と final の再構築（実行単位 1 / 1）

### 事前確認（2026-11-06、実行前）

- `{FINAL}` の md の SHA-256 = `a5d1484f6f2e49baae63ea98f784a7f84e972ecc9a7c7de01699ef572e2fc679`（P1 と一致）。`{NORM}` の md とバイト同一（`cmp`）
- `{FIXES}` の SHA-256 = `f7bf46d6028a539418b051e065e2e4d93faba0df89d2a47bfd3d70f7ba7d4c3e`（P3 と一致）
- `{FINAL}` の content_list の SHA-256 = `5d8bd47912aa93289e85694c290cd052e2ff9e3190ecfe9d537bf23b0e0e0d78`（P2 の `sha_cl` と一致）
- `extension.js` の SHA-256 = `e7c5fb92c263e1f4a3a93a1411d7c402e18c83165b650e3f19516b82d0730ecf`（P6 と一致）
- `{FINAL}/images` と `{NORM}/images` は `diff -r` で一致（131 ファイル）
- `{BEFORE}` は不在

### 退避（2026-11-06、実行前）

- `{BEFORE}` = `{BASE3}/ocr/collation/feat-028_before` に `final_chap01/` と `norm_chap01_gray300.md` を作成。退避後の両 md の SHA-256 は P1 と一致、`{FINAL}` と `final_chap01/` は `diff -r` で一致

### 直前予測（2026-11-06、実行前）

`../roadmap.md` §7 S2 の各式に、同節の入力を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `L'` | `L + Δ` | `L` = 149,059（P1）、`Δ` = −72（P4） | 148,987 |
| `R'` | `R` | `R` = 3,043（P1） | 3,043 |
| `mismatch(md', E)` | 0 | `md`（P1）、`old_j`・`new_j`（P3） | 0 |
| `applied`・`skipped` | `n`、0 | `n` = 4（P4） | 4、0 |
| 再適用の `applied`・`skipped` | 0、`n` | `n` = 4（P4） | 0、4 |
| `count(old_j)`（`j` = 1〜4） | 0 | P3 | 4 件とも 0 |
| `count(new_j)`（`j` = 1〜4） | 1 | P3 | 4 件とも 1 |
| `N'_err` | `N_err − n` | `N_err` = 4（`../m1-katex-check/experiment_log.md` の実測）、`n` = 4（P4） | 0 |
| `Λ'` | `Λ_1` から修正した `n` 個の数式の開始行を除いた集合 | `Λ_1` = {2394, 2583, 2833, 2839}（同上） | 空集合 |
| `sha_cl'` | `sha_cl` | P2 | `5d8bd47912aa93289e85694c290cd052e2ff9e3190ecfe9d537bf23b0e0e0d78` |
| `sha_img'` | `sha_img` | P2 | `3e889f6b43e37ed678264592548dc9d87b45bffb8ff41995a8b4a55ba234e4c0` |

外れとみなす幅: 0（`../roadmap.md` §7 S2）。

### 実行（2026-11-06）

- 手順4 `apply_fixes.py`: 終了コード 0、`4 applied, 0 skipped`
- 手順5 `build_final.py`: 終了コード 0、`md=1 content_list=1 images=131`
- 手順6 `measure_s2.py`: 終了コード 0。標準出力は次のとおり

  ```json
  {"L_after":148987,"R_after":3043,"mismatch":0,"norm_same":1,"old_counts":{"chap01-001":0,"chap01-002":0,"chap01-003":0,"chap01-004":0},"new_counts":{"chap01-001":1,"chap01-002":1,"chap01-003":1,"chap01-004":1},"sha_cl":"5d8bd47912aa93289e85694c290cd052e2ff9e3190ecfe9d537bf23b0e0e0d78","sha_img":"3e889f6b43e37ed678264592548dc9d87b45bffb8ff41995a8b4a55ba234e4c0","n_img":131}
  ```

- 手順7 `katex_check.cjs`: 終了コード 0。標準出力 `{"errors":0,"lines":[]}`
- 手順8 再適用: 終了コード 0、`0 applied, 4 skipped`
- 実行後の `{FINAL}` の md の SHA-256 = `4d1c1c8f9d40e4290581fd2249c10202927950bfbefae02c62e8ad212664f287`

### 照合（2026-11-06）

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `L'` | 148,987 | 148,987 | 0 |
| `R'` | 3,043 | 3,043 | 0 |
| `mismatch(md', E)` | 0 | 0 | 0 |
| `applied`・`skipped` | 4、0 | 4、0 | 0 |
| 再適用の `applied`・`skipped` | 0、4 | 0、4 | 0 |
| `count(old_j)`（`j` = 1〜4） | 4 件とも 0 | 4 件とも 0 | 0 |
| `count(new_j)`（`j` = 1〜4） | 4 件とも 1 | 4 件とも 1 | 0 |
| `N'_err` | 0 | 0 | 0 |
| `Λ'` | 空集合 | 空集合 | なし |
| `sha_cl'` | `5d8bd479…0d78` | `5d8bd479…0d78` | なし |
| `sha_img'` | `3e889f6b…c0` | `3e889f6b…c0` | なし |
