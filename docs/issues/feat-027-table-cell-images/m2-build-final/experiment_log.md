# feat-027 M2 実験ログ（S2）

想定値の式・外れとみなす幅は `../roadmap.md` §7 S2 を参照する（本書は判定基準を書かない）。手順は `design.md` §1.10.2。

## S2: `build_final.py` の実行（実行単位 1 / 1）

### 直前予測（2026-10-15、実行前）

`../roadmap.md` §7 S2 の各式に、同節の入力を代入した値。S1 の出力は `../m1-copy-cell-images/experiment_log.md`「S1 の出力」（`J1`〔19 ファイル名〕・`J1_count` = 19・`d_J1` = 1,292）。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `exit` | 0 | — | 0 |
| `errors` | 0 | — | 0 |
| `images`（標準出力） | `\|J1\|` | `\|J1\|` = 19（S1） | 19 |
| `d(I_f)` | `d(J1)` | `d(J1)` = 1,292（S1） | 1,292 |
| `mismatch(md_f, md_n)` | 0 | `md_n`（P1） | 0 |
| `mismatch(cl_f, cl_n)` | 0 | `cl_n`（P1） | 0 |
| `mismatch(I_f, J1)` | 0 | `J1`（S1） | 0 |
| `mismatch(I_f, A ∪ B)` | 0 | `A`・`B`（P2） | 0 |
| `\|R ∖ I_f\|` | 0 | `R`（P4） | 0 |
| `diff_f` | 0 | S1 の後の `{N}/images/`（S1） | 0 |

外れとみなす幅: 0（`../roadmap.md` §7 S2）。

### 実行（2026-10-15）

- S2: `uv run python scripts/build_final.py "{N}" -o "{F}" --overwrite` → 終了コード 0
  - 標準出力: `マスタリングTCP_IP_gray300: md=1 content_list=1 images=19` / `total: 1 built`
  - 標準エラー: なし（空でない行 0）
- 計測: `measure_s2.py --normalized-dir "{N}" --final-dir "{F}" --j1-log ../m1-copy-cell-images/experiment_log.md` → 終了コード 0
  - 出力: `I_f_count` = 19、`d_I_f` = 1292、`mismatch_md` = 0、`mismatch_cl` = 0、`mismatch_J1` = 0、`mismatch_AB` = 0、`R_minus_I_f` = 0、`diff_f` = 0

### 照合

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `exit` | 0 | 0 | 0 |
| `errors` | 0 | 0 | 0 |
| `images`（標準出力） | 19 | 19 | 0 |
| `d(I_f)` | 1,292 | 1,292 | 0 |
| `mismatch(md_f, md_n)` | 0 | 0 | 0 |
| `mismatch(cl_f, cl_n)` | 0 | 0 | 0 |
| `mismatch(I_f, J1)` | 0 | 0 | 0 |
| `mismatch(I_f, A ∪ B)` | 0 | 0 | 0 |
| `\|R ∖ I_f\|` | 0 | 0 | 0 |
| `diff_f` | 0 | 0 | 0 |
