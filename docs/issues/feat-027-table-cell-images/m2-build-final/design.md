# feat-027 M2 機能設計書: 検証3 を改めた final の構築

要求は `requirements.md`、案件全体の計画（想定値を含む）は `../roadmap.md` を参照する（本書は再掲しない）。用語は `requirements.md` §1.2 による。

## 1.1 対応要求マッピング

| 要求 ID | 設計セクション |
|---|---|
| FR-001 | §1.4.1 |
| FR-002 | §1.9 |
| FR-003 | §1.10 |

## 1.2 システム構成

| ファイル | 区分 | 担当 |
|---|---|---|
| `scripts/build_final.py` | 変更 | 検証3 の期待集合にセル内画像を加える（FR-001） |
| `tests/test_build_final.py` | 変更（テストの追加のみ） | FR-001 のテスト |
| `docs/issues/feat-027-table-cell-images/m2-build-final/measure_s2.py` | 新設（実験コード） | S2 の実測値の計測（§1.10） |

- 呼び出し方向: `build_final.py` → (import) → `copy_table_images.py` の `extract_cell_image_names`（ADR-1）。`ocr_dir.py` → (subprocess) → `build_final.py` は変えない
- `measure_s2.py` は他のスクリプトを import しない（計測を実装と独立させるため）
- `scripts/ocr_dir.py`・`scripts/copy_table_images.py` は変更しない

## 1.3 技術スタック

Python 3.12（uv 環境）。標準ライブラリのみ使う（`build_final.py` は既存の import に変更なし。`measure_s2.py` は `argparse`・`json`・`re`・`sys`・`pathlib`）。新しいライブラリは追加しない（`docs/TECH_STACK.md` は変更しない）。

## 1.4 各機能の詳細設計

### 1.4.1 検証3 の期待集合の変更（FR-001）

#### import の追加

`build_final.py` の既存の import 群（`from pathlib import Path` の後）に次の 1 行を加える。

```python
from copy_table_images import extract_cell_image_names
```

- `build_final.py` は `scripts/build_final.py` のパスで実行される（`ocr_dir.py` の `build_final` 関数・`uv run python scripts/build_final.py`）ため、`sys.path[0]` が `scripts/` になり、同じディレクトリの `copy_table_images.py` を import できる。テストは既存どおり `sys.path.insert(0, … / "scripts")` で `scripts/` を加えている
- `extract_cell_image_names(data: list) -> list[str]` は M1 で実装済みの関数で、表ブロック（`type == "table"` かつ `table_body` が `str`）の `table_body` から `CELL_IMG_RE` で `src` を抽出し、空でないベース名を出現順（重複あり）に返す（M1 `design.md` §1.4.1 手順 2）

#### `verify` の変更

`verify` 関数の「検証3: img_path 集合の一致」のブロックで、`expected` を作る `for` ループの後（`if expected != actual_names:` の直前）に次を加える。

```python
        expected |= set(extract_cell_image_names(cl_data))
```

- 挿入位置は `if isinstance(cl_data, list):` のブロックの内側（`for block in cl_data:` ループと同じインデント）とする。`cl_data` が `list` でない場合は `expected` は空のまま（現行と同じ）
- コメント `# 検証3: img_path 集合の一致` を `# 検証3: img_path とセル内画像の集合の一致（feat-027）` に改める
- 不合格時のメッセージ（`images missing (in content_list, not in images/): …`・`images extra (in images/, not in content_list): …`）は変えない。セル内画像も content_list に現れる名前なので、文言はそのまま当てはまる
- `verify` の docstring の 1 行目 `"""FR-003 の3項目を検証し、エラーメッセージのリストを返す（空 = 合格）。"""` の後に、2 行目として空行、3 行目として `検証3 の期待集合は img_path とセル内画像の和集合（feat-027 M2 design.md §1.4.1）。` を加える
- それ以外（検証1・検証2、`validate_inputs`、`copy_atomic`、`main` のコピー・孤児削除・標準出力）は変えない

#### 境界条件

| 入力 | 期待集合 |
|---|---|
| 表ブロックが無い content_list | `img_path` のベース名の集合（現行と同じ） |
| 表ブロックの `table_body` に `<img src="images/c.jpg">` | `img_path` の集合 ∪ {`c.jpg`} |
| セル内画像の参照が図ブロックの画像と同名 | 和集合なので 1 つ（重複しない） |
| 表以外の要素の文字列に `<img src="…">` | 加えない |
| `src=""`、`table_body` が無い／`str` でない表ブロック | 加えない |

## 1.5 状態遷移

該当なし（ステートレスな CLI）。

## 1.6 ファイル・ディレクトリ設計

| ファイル | パス | 形式 |
|---|---|---|
| S2 の入力 | `{N}`（md・`マスタリングTCP_IP_gray300_content_list.json`・`images/`） | `build_final.py` の入力（feat-012） |
| S2 の出力 | `{F}`（同上の 3 点） | `build_final.py` の出力（feat-012） |
| S1 の出力 `J1` の記録 | `docs/issues/feat-027-table-cell-images/m1-copy-cell-images/experiment_log.md`（「S1 の出力」節のコードブロック） | 1 行 1 ファイル名 |

## 1.7 インターフェース定義

`build_final.py` の関数のシグネチャは変えない。モジュールの docstring の「詳細は docs/issues/feat-012-build-final/design.md を参照。」の行の後に「検証3 の変更は docs/issues/feat-027-table-cell-images/m2-build-final/design.md を参照。」の 1 行を加える。

## 1.8 ログ・デバッグ設計

変更なし（標準出力 `{base}: md=1 content_list=1 images={n}` と `total: 1 built`、エラーは標準エラーに 1 件 1 行）。

## 1.9 テスト（FR-002）

`tests/test_build_final.py` の既存のテストは変更しない。既存のヘルパー `_make_normalized_dir` を使い、`# --- FR-003: 構築後検証 ---` の節の最後（`test_md_without_image_refs_ok` の後）に次のテストを追加する。各テストは `build_final.main([str(normalized_dir), "-o", str(outdir)])` の戻り値を確認し、エラーメッセージを確認するテストは `capsys` で標準エラーを読む。表ブロックは `{"type": "table", "table_body": "<table><tr><td><img src=\"images/c.jpg\"/></td></tr></table>", "page_idx": 0}` の形で作る。

| # | テスト | 入力 | 確認すること | 対応 |
|---|---|---|---|---|
| 1 | `test_verify_accepts_cell_images` | 図ブロック `a.jpg`、表ブロックのセル内画像 `c.jpg`、images `{a.jpg, c.jpg}`、md が両方を参照 | 戻り値 0。`outdir/images` のファイル名の集合が `{a.jpg, c.jpg}` | FR-001-1 |
| 2 | `test_verify_detects_missing_cell_image` | 図ブロック `a.jpg`、セル内画像 `c.jpg`、images `{a.jpg}`、md は `a.jpg` だけを参照 | 戻り値 1。標準エラーに `images missing (in content_list, not in images/)` と `c.jpg` を含む行がある | FR-001-2 |
| 3 | `test_verify_detects_extra_with_cell_images` | 図ブロック `a.jpg`、セル内画像 `c.jpg`、images `{a.jpg, c.jpg, extra.jpg}`、md は `a.jpg` だけを参照 | 戻り値 1。標準エラーに `images extra (in images/, not in content_list)` と `extra.jpg` を含む行がある | FR-001-3 |
| 4 | `test_verify_ignores_img_in_non_table_block` | 図ブロック `a.jpg`、`{"type": "text", "text": "<img src=\"images/c.jpg\"/>", "page_idx": 0}`、images `{a.jpg, c.jpg}`、md は `a.jpg` だけを参照 | 戻り値 1。標準エラーに `images extra` と `c.jpg` を含む行がある | FR-001-4 |
| 5 | `test_verify_ignores_empty_src_and_missing_table_body` | 図ブロック `a.jpg`、`table_body` が `<table><tr><td><img src=""/></td></tr></table>` の表ブロック、`table_body` キーの無い表ブロック、images `{a.jpg}` | 戻り値 0 | FR-001-5 |
| 6 | `test_verify_cell_image_same_name_as_figure` | 図ブロック `a.jpg`、セル内画像 `a.jpg`（同名）、images `{a.jpg}` | 戻り値 0 | FR-001-1・境界条件 |

- FR-001-6（セル内画像の参照が 0 件なら判定が変わらない）と FR-001-7（他の振る舞いが変わらない）は、表ブロックを含まない既存のテスト（`test_verify_detects_img_path_mismatch`・`test_verify_detects_img_path_missing` ほか）が変更なしで合格することで確認する

### 1.9.1 実行と保存

`uv run pytest -v` を実行し、出力をそのまま `tests/results/feat-027_test_result.txt` に保存する（M1 の結果を上書きする）。全件合格であること。

## 1.10 テスト書籍での S2 の実行（FR-003）

本節の実行（実データの投入）は Claude Code 本体が行う（実装の委任には含めない。`CLAUDE.md` 機能追加フローのステップ6）。パスは `../roadmap.md` の `{N}`・`{F}` を展開して使う。

### 1.10.1 `measure_s2.py`（実験コード）の仕様

`docs/issues/feat-027-table-cell-images/m2-build-final/measure_s2.py`。

```
uv run python docs/issues/feat-027-table-cell-images/m2-build-final/measure_s2.py --normalized-dir <N> --final-dir <F> --j1-log <M1 の experiment_log.md>
```

- `<N>` 直下の `*_content_list.json` がちょうど 1 つであることを確認し（そうでなければ標準エラーに `content list not unique: <N>` を出して終了コード 1）、その名前から末尾の `_content_list.json` を除いたものを `base` とする。md は `base + ".md"`。`<F>` の md・content_list は同名のファイルとする
- 次を計算し、1 つの JSON オブジェクト（キーは下の順。`indent=2`・`ensure_ascii=False`）を標準出力に出して終了コード 0
  - `I_f`: `<F>/images` 直下のファイル（`is_file()`）の名前の集合（`<F>/images` が無ければ空集合）
  - `J1`: `--j1-log` のファイルを UTF-8 で読み、行末の改行を除いた各行のうち正規表現 `^[0-9a-f]{64}\.jpg$` に完全一致する行の集合（M1 の `experiment_log.md` の「S1 の出力」節のコードブロックの 19 行。同ファイルの他の箇所にこの形の行は無い）
  - `A`・`B`: `<N>` の content_list から M1 `measure_s1.py` と同じ規則で求める（`A` = `img_path` が `str` の要素の `Path(img_path).name` の集合。`B` = `type == "table"` かつ `table_body` が `str` の要素の `table_body` に `re.compile(r'<img\b[^>]*?\bsrc="([^"]*)"')` の `findall` を適用し、空でない `Path(src).name` の集合）
  - `R`: `<F>` の md を UTF-8 で読み、`re.compile(r"images/[^\s)\"'<>]+")` の `findall` の各一致の `Path(m).name` の集合（`build_final.py` の `IMAGE_REF_RE` と同じ文字列を本スクリプトに書く）。`<F>` の md がファイルでなければ `R` は空集合とする（このとき `mismatch_md` = 1）
  - 出力キー:
    - `"I_f_count"` = `|I_f|`
    - `"d_I_f"` = Σ_{x∈I_f} `len(x)`
    - `"mismatch_md"` = `<F>` の md と `<N>` の md のバイト列が等しければ 0、異なれば（`<F>` 側が無い場合を含む）1
    - `"mismatch_cl"` = content_list について同じ
    - `"mismatch_J1"` = `I_f == J1` なら 0、そうでなければ 1
    - `"mismatch_AB"` = `I_f == A ∪ B` なら 0、そうでなければ 1
    - `"R_minus_I_f"` = `|R ∖ I_f|`
    - `"diff_f"` = `I_f` の各 `x` について `<N>/images/x` がファイルでないか、`<F>/images/x` とバイト列が異なる件数
- 標準ライブラリのみ使い、他のスクリプトを import しない

### 1.10.2 手順

S2 の実行単位は 1 つ（手順 3 の `build_final.py` の 1 回の実行）である。

1. `uv run pytest -v` が全件合格していることを確認する（§1.9.1 の結果ファイル）
2. **予測の記録とコミット**: `m2-build-final/experiment_log.md` に S2 の直前予測を記録する。予測は `../roadmap.md` §7 S2 の各式に同節の入力（S1 の出力 `J1`・`|J1|`・`d(J1)`〔`../m1-copy-cell-images/experiment_log.md`〕と P1・P2・P4 の定数）を代入した値とし、代入した値の出所を書く。記録したら、`experiment_log.md` の 1 ファイルだけを、メッセージ `feat-027: M2 S2（build_final.py の実行） の予測を記録` でコミットする（`CLAUDE.md`「git 操作の実行方法」の予測記録の例外）
3. **S2 の実行**: `uv run python scripts/build_final.py "{N}" -o "{F}" --overwrite`。終了コードと標準出力・標準エラーを記録する
4. 計測: `uv run python docs/issues/feat-027-table-cell-images/m2-build-final/measure_s2.py --normalized-dir "{N}" --final-dir "{F}" --j1-log docs/issues/feat-027-table-cell-images/m1-copy-cell-images/experiment_log.md`
5. **照合**: 手順 3 の終了コード（`exit`）・標準エラーの空でない行の数（`errors`）・標準出力の `images=` の値（`images`）と、手順 4 の出力（`d_I_f` → `d(I_f)`、`mismatch_md` → `mismatch(md_f, md_n)`、`mismatch_cl` → `mismatch(cl_f, cl_n)`、`mismatch_J1` → `mismatch(I_f, J1)`、`mismatch_AB` → `mismatch(I_f, A ∪ B)`、`R_minus_I_f` → `|R ∖ I_f|`、`diff_f`）を、手順 2 の予測と項目ごとに並べ、差を `experiment_log.md` に記録する。外れた項目があれば `CLAUDE.md`「ロードマップの改訂（再計画）」に従う（`experiment_log.md` に書いてよいものは同節の「書いてよいもの」に限る）

- 手順 3 が終了コード 0 以外で終わった場合は、`build_final.py` が要約行（`images=`）を出さず、失敗した段階（入力検証・コピー・構築後検証）によって `{F}` の状態が定まらないため、手順 4 を行わない。手順 3 の終了コード・標準出力・標準エラーをそのまま `experiment_log.md` に記録し、手順 5 では `exit`・`errors` の予測と実測の差を記録し、その他の項目の実測は「取得できず」と書く。そのうえで「ロードマップの改訂（再計画）」に入る
- `measure_s2.py` は `<F>` の md・content_list・`images/` が欠けていても例外で止まらず、上の各キーの規則（欠けている側は不一致、`R` は空集合、`I_f` は空集合）で値を出す

## 1.11 設計判断の記録（ADR）

- **ADR-1: セル内画像の抽出は `copy_table_images.py` の `extract_cell_image_names` を import して使う（採用）／`build_final.py` に同じ正規表現を書く（却下）**。理由: コピーする集合（M1）と検証で期待する集合（M2）の抽出規則が食い違うと、コピーしたのに検証で弾かれる不整合が起きる。規則を 1 か所に置けば、片方だけを直す誤りを防げる。`scripts/` のスクリプトは同じディレクトリから実行されるため import できる（§1.4.1）
- **ADR-2: 期待集合を和集合にする（採用）／セル内画像を別の検証項目に分ける（却下）**。理由: `../roadmap.md` §2.2 の検証3 の式 `I_f` = `A ∪ B` をそのまま実装する。不合格時のメッセージの書式を変えずに済む
- **ADR-3: feat-012 の `requirements.md` / `design.md` は書き換えない（採用）**。理由: feat-012 は完了済みの案件であり、検証3 の変更の要求は本案件の M2 `requirements.md` FR-001 に置く。`build_final.py` の docstring から本書を参照する（§1.7）
- **ADR-4: `measure_s2.py` は実験コードとしてマイルストーンフォルダに置く**。理由: S2 の計測のためだけのもので、案件の完了後は使わない（`CLAUDE.md`「ドキュメント作成ルール」の判定）
- **ADR-5: `J1` は M1 の `experiment_log.md` から読む（採用）／`{N}/images` の現在の一覧を使う（却下）**。理由: `../roadmap.md` §7 S2 の入力 `J1` は「前のステージの出力（`experiment_log.md` に記録した値）」であり、記録した値と照合する
