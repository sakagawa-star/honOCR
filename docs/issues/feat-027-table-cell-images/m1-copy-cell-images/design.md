# feat-027 M1 機能設計書: 表のセル内画像のコピー

要求は `requirements.md`、案件全体の計画（想定値を含む）は `../roadmap.md` を参照する（本書は再掲しない）。用語は `requirements.md` §1.2 による。

## 1.1 対応要求マッピング

| 要求 ID | 設計セクション |
|---|---|
| FR-001 | §1.4.1 |
| FR-002 | §1.4.2 |
| FR-003 | §1.4.3 |
| FR-004 | §1.9 |
| FR-005 | §1.10 |

## 1.2 システム構成

| ファイル | 区分 | 担当 |
|---|---|---|
| `scripts/copy_table_images.py` | 新設（プロダクトコード） | セル内画像の抽出・検証・コピー（FR-001・FR-002） |
| `scripts/ocr_dir.py` | 変更 | `--final` 時に `copy_table_images.py` を subprocess で呼ぶ（FR-003） |
| `tests/test_copy_table_images.py` | 新設 | FR-001・FR-002 のテスト |
| `tests/test_ocr_dir.py` | 変更 | FR-003 のテスト |
| `docs/issues/feat-027-table-cell-images/m1-copy-cell-images/measure_s1.py` | 新設（実験コード） | S1 の実測値の計測（§1.10） |

- 呼び出し方向: `ocr_dir.py` → (subprocess) → `copy_table_images.py`。`copy_table_images.py` は他のスクリプトを import しない。`measure_s1.py` は他のスクリプトを import しない
- `ocr_dir.py` の既存のステップ（PDF 生成〜カラー再切出、final 構築）の処理内容は変えない

## 1.3 技術スタック

Python 3.12（uv 環境）。標準ライブラリ `argparse`・`hashlib`・`json`・`re`・`shutil`・`sys`・`pathlib` のみ使う。新しいライブラリは追加しない（`docs/TECH_STACK.md` は変更しない）。

## 1.4 各機能の詳細設計

### 1.4.1 `copy_table_images.py` のコピー処理（FR-001）

#### CLI

```
uv run python scripts/copy_table_images.py <content_list> <src_images_dir> -o <outdir> [--overwrite]
```

| 引数 | 型 | 既定 | 説明 |
|---|---|---|---|
| `content_list` | パス（位置引数） | — | content_list の JSON ファイル |
| `src_images_dir` | パス（位置引数） | — | コピー元ディレクトリ |
| `-o` / `--outdir` | パス（必須） | — | コピー先ディレクトリ（存在しなければ作成する） |
| `--overwrite` | フラグ | 指定なし | コピー先の同名ファイルを上書きする（指定なしなら FR-002 基準5 のエラー） |

#### データフロー

1. content_list を UTF-8 のテキストとして読み（`Path.read_text(encoding="utf-8")`）、`json.loads` で解析する（JSON 配列）
2. **セル内画像の参照の抽出**: 配列の要素を先頭から順に見て、`dict` であり `type == "table"` かつ `table_body` が `str` である要素について、`table_body` に正規表現 `CELL_IMG_RE = re.compile(r'<img\b[^>]*?\bsrc="([^"]*)"')` の `findall` を適用する。得た各 `src` について `Path(src).name` を求め、空文字列なら捨てる。残ったものを出現順に並べたリストを `refs_names`（重複あり）とする
3. **図ブロックの画像の集合**: 配列の要素のうち `dict` であり `img_path` が `str` である要素の `Path(img_path).name` の集合を `figure_names` とする
4. `unique_names` = `refs_names` から重複を除いたリスト（最初の出現順）
5. `to_copy` = `unique_names` のうち `figure_names` に含まれないもの（順序は `unique_names` のまま）
6. 検証（§1.4.2）。エラーがあれば終了
7. `outdir.mkdir(parents=True, exist_ok=True)` を行い、`to_copy` の各 `name` について `shutil.copyfile(src_images_dir / name, outdir / name)` を行う（バイト単位のコピー。メタデータは複製しない）
8. 標準出力に次の 1 行を出して終了コード 0 で終わる

```
refs={len(refs_names)} unique={len(unique_names)} copied={len(to_copy)} outdir={outdir}
```

- `figure_names` に含まれる名前はコピーしない（`colorize_images.py` がカラーで作った図ブロックの画像を上書きしないため。FR-001 基準3）
- 表ブロック以外の要素（`type` が `"table"` でない要素）の文字列に `<img` があっても扱わない
- `to_copy` が空のときはコピー元ディレクトリを参照しない（存在しなくてもよい。FR-001 基準6）。このとき手順 7 の `mkdir` も行わない
- 正規表現は `src` をダブルクォートで囲んだ形だけを抽出する（MinerU の `table_body` の実出力の形。ADR-2）

#### 境界条件

| 入力 | 振る舞い |
|---|---|
| content_list が空配列 | `refs=0 unique=0 copied=0`、終了コード 0 |
| 表ブロックはあるが `<img` が無い | 同上 |
| 同じ `src` が 2 回以上現れる | `refs` は出現回数、`unique`・`copied` は 1 件として数える |
| 参照の全件が `figure_names` に含まれる | `copied=0`、終了コード 0。コピー元ディレクトリを参照しない |
| `table_body` が無い／`str` でない表ブロック | その要素を無視する |

### 1.4.2 入力検証とエラー処理（FR-002）

`main` は次の順に検証する。1〜2 は検出した時点でそのメッセージを標準エラーに出して終了コード 1 で終わる。3〜5 はすべてを検査してエラーメッセージをリストに集め、1 件以上あれば全件を 1 行ずつ標準エラーに出して終了コード 1 で終わる。いずれの場合もコピー（§1.4.1 手順 7）は行わない。

| # | 条件 | メッセージ |
|---|---|---|
| 1 | `content_list` が存在しない（`is_file()` が偽） | `content list not found: {content_list}` |
| 2 | 読み込み・解析で `OSError`・`UnicodeDecodeError`・`json.JSONDecodeError` のいずれかが起きる（UTF-8 として不正なバイト列を含む場合を含む）、または最上位が `list` でない | `content list unreadable: {content_list} ({例外メッセージ})`（最上位が配列でない場合の例外メッセージは `content list is not an array: {content_list}`） |
| 3 | `to_copy` が 1 件以上で、`src_images_dir` がディレクトリでない | `source images dir not found: {src_images_dir}`（このとき 4 は検査しない） |
| 4 | `to_copy` の名前 `name` について `src_images_dir / name` がファイルでない | `source image not found: {src_images_dir / name}`（該当する名前ごとに 1 件） |
| 5 | `--overwrite` なしで、`to_copy` の名前 `name` について `outdir / name` が存在する | `output exists: {outdir / name} (use --overwrite)`（該当する名前ごとに 1 件） |

- コピー中の `OSError`（手順 7）は `copy failed: {例外メッセージ}` を標準エラーに出して終了コード 1 で終わる（それまでにコピーしたファイルは残る）

### 1.4.3 `ocr_dir.py --final` への組み込み（FR-003）

#### 追加する関数

```python
def parse_copy_table_summary(stdout: str) -> tuple[int, int, int] | None:
    """copy_table_images.py の出力から (refs, unique, copied) を読み取る。"""
```

- 正規表現 `^refs=(\d+) unique=(\d+) copied=(\d+) outdir=.+$`（`re.MULTILINE`）で `re.search` し、一致しなければ `None`、一致すれば 3 つの整数のタプルを返す

```python
def copy_table_images(
    normalized_content_list: Path, src_images_dir: Path, images_dir: Path
) -> tuple[list[str], int]:
    """正規化済み content_list の表のセル内画像を MinerU の生の出力からコピーする。

    戻り値は (エラーメッセージのリスト, コピー件数)。
    """
```

- 次のコマンドを `subprocess.run(cmd, capture_output=True, text=True)` で実行する

```python
cmd = [
    sys.executable,
    str(SCRIPTS_DIR / "copy_table_images.py"),
    str(normalized_content_list),
    str(src_images_dir),
    "-o",
    str(images_dir),
    "--overwrite",
]
```

- 終了コードが 0 でなければ `([f"セル内画像コピー失敗: {proc.stderr.strip()}"], 0)` を返す
- `parse_copy_table_summary(proc.stdout)` が `None` なら `([f"セル内画像コピー失敗: summary parse failed: {proc.stdout.strip()}"], 0)` を返す
- `proc.stderr.strip()` が空でなければ、その内容を標準エラーへ出力する
- `([], copied)` を返す
- 関数の配置は既存の `colorize_images` 関数の直後とする（`parse_copy_table_summary` はその直前）

#### `process_dir` の変更

`if args.final:` のブロック内、カラー再切出の `cz_errors` の判定の直後、`print(f"[{name}] final 構築中...")` の直前に次を挿入する（意図の伝達用のコード例）。

```python
        print(f"[{name}] セル内画像コピー中...")
        ct_errors, copied = copy_table_images(
            normalized_content_list, hybrid_dir / "images", images_dir
        )
        if ct_errors:
            return _fail(name, ct_errors, start, pages=page_count, blocks=blocks,
                         replaced_md=replaced_md, replaced_json=replaced_json)
        images += copied
```

- `hybrid_dir` は `process_dir` の既存の変数（`run_dir / stem / "hybrid_auto"`）、`images_dir` は既存の変数（`normalized_dir / "images"`）
- `images += copied` により、PASS のサマリ行の `images=` はカラー再切出の生成枚数とセル内画像のコピー件数の和になる（`DirResult.images` の型・サマリ行の書式は変えない）
- `--final` を指定しない場合の処理は変えない

## 1.5 状態遷移

該当なし（ステートレスな CLI）。

## 1.6 ファイル・ディレクトリ設計

| ファイル | パス | 形式 |
|---|---|---|
| 入力 content_list | `ocr_dir.py` からは `{run-NN}-normalized/{stem}_content_list.json` | MinerU の content_list（JSON 配列） |
| コピー元 | `{run-NN}/{stem}/hybrid_auto/images/` | MinerU の生成画像（JPEG） |
| コピー先 | `{run-NN}-normalized/images/` | コピー元と同名・バイト同一 |
| S1 の事前スナップショット | `docs/issues/feat-027-table-cell-images/m1-copy-cell-images/s1_snapshot.json` | §1.10.2 |

## 1.7 インターフェース定義

`scripts/copy_table_images.py` に次の関数を置く（テストから import して使う）。

| 関数 | シグネチャ | 責務 |
|---|---|---|
| `extract_cell_image_names` | `(data: list) -> list[str]` | §1.4.1 手順 2 の `refs_names` を返す |
| `figure_image_names` | `(data: list) -> set[str]` | §1.4.1 手順 3 の `figure_names` を返す |
| `plan_copies` | `(data: list) -> tuple[list[str], list[str], list[str]]` | `(refs_names, unique_names, to_copy)` を返す |
| `validate` | `(to_copy: list[str], src_images_dir: Path, outdir: Path, overwrite: bool) -> list[str]` | §1.4.2 の 3〜5 のエラーメッセージのリストを返す（空 = 合格） |
| `copy_images` | `(to_copy: list[str], src_images_dir: Path, outdir: Path) -> int` | §1.4.1 手順 7 を行い、コピー件数を返す |
| `parse_args` | `(argv: list[str] \| None = None) -> argparse.Namespace` | CLI 引数の解析 |
| `main` | `(argv: list[str] \| None = None) -> int` | 全体制御。終了コードを返す |

- モジュール定数: `CELL_IMG_RE`（§1.4.1）
- モジュールの docstring に「詳細は docs/issues/feat-027-table-cell-images/m1-copy-cell-images/design.md を参照。」と書く（既存スクリプトの書式に合わせる）
- 末尾は `if __name__ == "__main__": sys.exit(main())`

## 1.8 ログ・デバッグ設計

- 正常時の標準出力は §1.4.1 の要約 1 行のみ
- エラーは標準エラーに §1.4.2 のメッセージを 1 件 1 行で出す
- `ocr_dir.py` は進捗行 `[{name}] セル内画像コピー中...` を標準出力に出す

## 1.9 テスト（FR-004）

テストは既存の書式（`sys.path.insert` で `scripts/` を加えて import、`tmp_path`・`monkeypatch`・`capsys` を使う）に従う。content_list はテスト内で `json.dumps` して書き、画像ファイルは任意のバイト列（例: `b"\xff\xd8cell-1"`）で作る。

### 1.9.1 `tests/test_copy_table_images.py`（新設）

| # | テスト | 確認すること | 対応 |
|---|---|---|---|
| 1 | 表 1 つにセル内画像 2 件 | 2 ファイルがコピー先にでき、要約行が `refs=2 unique=2 copied=2 outdir=…`、終了コード 0 | FR-001-1 |
| 2 | 表 2 つに分かれたセル内画像 | 両方の表の参照がコピーされる | FR-001-1 |
| 3 | コピーしたファイルの中身 | コピー元とバイト同一 | FR-001-2 |
| 4 | 図ブロックの画像と同名の参照 | その名前はコピーされず、コピー先の既存ファイル（図ブロックの画像として置いた別のバイト列）は変わらない。`copied` に数えない | FR-001-3 |
| 5 | 同じ `src` が 2 回 | `refs=2 unique=1 copied=1` | FR-001-4 |
| 6 | content_list とコピー元の不変 | 実行前後で content_list・コピー元の各ファイルの SHA-256 が同じ | FR-001-5 |
| 7 | 表ブロックが無い content_list、コピー元ディレクトリ無し | `refs=0 unique=0 copied=0`、終了コード 0 | FR-001-6 |
| 8 | 表以外の要素の文字列に `<img src="…">` | 抽出されない（`refs=0`） | §1.4.1 |
| 9 | `src=""` の参照 | 捨てられる（`refs` に数えない） | §1.4.1 |
| 10 | content_list が存在しない | 終了コード 1、コピー先が作られない | FR-002-1 |
| 11 | content_list が不正な JSON | 終了コード 1、コピー先が作られない | FR-002-2 |
| 12 | content_list の最上位がオブジェクト | 終了コード 1、コピー先が作られない | FR-002-2 |
| 12a | content_list が UTF-8 として不正なバイト列（例: `b"\xff\xfe["`） | 終了コード 1、`content list unreadable` を出力し、コピー先が作られない | FR-002-2 |
| 13 | 参照ありでコピー元ディレクトリ無し | 終了コード 1、`source images dir not found` を出力 | FR-002-3 |
| 14 | 参照 2 件のうち 1 件がコピー元に無い | 終了コード 1、`source image not found` を出力し、もう 1 件もコピーされない | FR-002-4 |
| 15 | コピー先に同名ファイルあり・`--overwrite` なし | 終了コード 1、`output exists` を出力し、既存ファイルが変わらない | FR-002-5 |
| 16 | コピー先に同名ファイルあり・`--overwrite` あり | 終了コード 0、コピー元のバイト列で置き換わる | FR-002-5 |

### 1.9.2 `tests/test_ocr_dir.py`（追加・更新）

既存のテストの変更:

- `_stub_subprocess_run_with_final`: `colorize_images.py` の分岐の後に、`len(cmd) > 1 and "copy_table_images.py" in cmd[1]` の分岐を加える。`calls.append(cmd)` を行い、`stdout` を `f"refs=0 unique=0 copied=0 outdir={cmd[cmd.index('-o') + 1]}\n"` とした結果を返す
- `test_process_dir_final_invokes_both`: `len(calls) == 3`、`calls[0][1]` に `colorize_images.py`、`calls[1][1]` に `copy_table_images.py`、`calls[2][1]` に `build_final.py` を含み、3 つとも `--overwrite` を含むことを確認するように改める
- `test_process_dir_final_output_paths`: `build_final_cmd = calls[2]` に改める
- `test_process_dir_final_disabled_by_default`: `copy_table_images` も `monkeypatch` で計数する関数に差し替え、`called == {"colorize": 0, "copy": 0, "final": 0}` を確認するように改める
- `test_process_dir_final_failure_fails_dir`: `monkeypatch.setattr(ocr_dir, "copy_table_images", lambda *a, **k: ([], 0))` を加える（加えないと `_setup_process_dir_env` の stub が要約行を返さず、セル内画像コピーで先に FAIL するため）

追加するテスト:

| # | テスト | 確認すること | 対応 |
|---|---|---|---|
| 1 | `test_parse_copy_table_summary` | `"refs=7 unique=7 copied=7 outdir=/x\n"` → `(7, 7, 7)` | §1.4.3 |
| 2 | `test_parse_copy_table_summary_no_match` | `"blocks=0 unique=0 outdir=/x\n"` → `None` | §1.4.3 |
| 3 | `test_copy_table_images_wrapper_success` | stub の stdout が要約行のとき `([], copied)`。コマンドに 3 つの位置・`-o`・`--overwrite` が §1.4.3 の順で入る | §1.4.3 |
| 4 | `test_copy_table_images_wrapper_nonzero_fail` | 非 0 終了で `セル内画像コピー失敗:` で始まるエラー 1 件・件数 0 | FR-003-3 |
| 5 | `test_copy_table_images_wrapper_summary_missing_fail` | 要約行が無いとき `summary parse failed` を含むエラー 1 件 | FR-003-3 |
| 6 | `test_process_dir_copy_table_images_paths` | `--final` 時の `copy_table_images.py` の呼び出しの引数が、content_list = `root/mineru-full/chap00/run-01-normalized/chap00_gray300_content_list.json`、コピー元 = `root/mineru-full/chap00/run-01/chap00_gray300/hybrid_auto/images`、`-o` = `root/mineru-full/chap00/run-01-normalized/images` | FR-003-2 |
| 7 | `test_process_dir_copy_table_failure_fails_dir` | `copy_table_images` が `(["セル内画像コピー失敗: boom"], 0)` を返すと FAIL になり、理由に `セル内画像コピー失敗` を含み、`build_final` が呼ばれない（計数 0） | FR-003-3 |
| 8 | `test_process_dir_images_include_copied` | `colorize_images` が `([], 3)`、`copy_table_images` が `([], 2)`、`build_final` が `[]` を返すとき `result.images == 5` | FR-003 出力 |

### 1.9.3 実行と保存

`uv run pytest -v` を実行し、出力をそのまま `tests/results/feat-027_test_result.txt` に保存する。全件合格であること。

## 1.10 テスト書籍での S1 の実行（FR-005）

本節の実行（実データの投入）は Claude Code 本体が行う（実装の委任には含めない。`CLAUDE.md` 機能追加フローのステップ6）。パスは `../roadmap.md` の `{N}`・`{RAW}` を展開して使う。`{N}` の content_list は `{N}/マスタリングTCP_IP_gray300_content_list.json`。

### 1.10.1 `measure_s1.py`（実験コード）の仕様

`docs/issues/feat-027-table-cell-images/m1-copy-cell-images/measure_s1.py`。サブコマンドを 2 つ持つ。

```
uv run python docs/issues/feat-027-table-cell-images/m1-copy-cell-images/measure_s1.py snapshot --images-dir <dir> -o <json>
uv run python docs/issues/feat-027-table-cell-images/m1-copy-cell-images/measure_s1.py check --content-list <json> --raw-dir <dir> --images-dir <dir> --snapshot <json>
```

- `snapshot`: `<dir>` 直下のファイル（`is_file()`）ごとに SHA-256（16 進小文字）を求め、`{"files": {ファイル名: sha256, …}}`（キーは名前の辞書順）を UTF-8・`ensure_ascii=False`・`indent=2` で `<json>` に書く。`<json>` が既に存在する場合は書かずに標準エラーへ `snapshot exists: <json>` を出して終了コード 1
- `check`: 次を計算し、1 つの JSON オブジェクト（キーは下の順）を標準出力に出して終了コード 0
  - `A`: content_list の `img_path` を持つ要素の `Path(img_path).name` の集合（§1.4.1 手順 3 と同じ規則）
  - `B`: 表ブロックの `table_body` から `CELL_IMG_RE` と同じ正規表現で抽出したベース名の集合（空文字列を除く）
  - `J1`: `--images-dir` 直下のファイル名の集合
  - 出力キー: `"J1"` = `J1` のファイル名を辞書順に並べたリスト、`"J1_count"` = `|J1|`、`"d_J1"` = Σ_{x∈J1} `len(x)`、`"mismatch"` = `J1 == A ∪ B` なら 0・そうでなければ 1、`"diff_B"` = `B ∖ A` の各 `x` について `--images-dir/x` が存在しないか `--raw-dir/x` とバイト列が異なる件数、`"diff_A"` = `A` の各 `x` について `--images-dir/x` が存在しないか SHA-256 がスナップショットの `files[x]` と異なる（スナップショットに `x` が無い場合を含む）件数
- `copy_table_images.py` を import しない（計測を実装と独立させるため。正規表現は同じ文字列を本スクリプトに書く）
- 標準ライブラリのみ使う

### 1.10.2 手順

S1 の実行単位は 1 つ（手順 3 の `copy_table_images.py` の 1 回の実行）である。

1. `uv run pytest -v` が全件合格していることを確認する（§1.9.3 の結果ファイル）
2. **予測の記録とコミット**: `m1-copy-cell-images/experiment_log.md` に S1 の直前予測を記録する。予測は `../roadmap.md` §7 S1 の各式に同節の入力（P1〜P3 の定数）を代入した値とし、代入した値の出所（前提の番号）を書く。記録したら、`experiment_log.md` の 1 ファイルだけを、メッセージ `feat-027: M1 S1（copy_table_images.py の実行） の予測を記録` でコミットする（`CLAUDE.md`「git 操作の実行方法」の予測記録の例外）
3. 事前スナップショット: `measure_s1.py snapshot --images-dir "{N}/images" -o docs/issues/feat-027-table-cell-images/m1-copy-cell-images/s1_snapshot.json`
4. **S1 の実行**: `uv run python scripts/copy_table_images.py "{N}/マスタリングTCP_IP_gray300_content_list.json" "{RAW}" -o "{N}/images"`（`--overwrite` は付けない）。終了コードと標準出力・標準エラーを記録する
5. 計測: `measure_s1.py check --content-list "{N}/マスタリングTCP_IP_gray300_content_list.json" --raw-dir "{RAW}" --images-dir "{N}/images" --snapshot docs/issues/feat-027-table-cell-images/m1-copy-cell-images/s1_snapshot.json`
6. **照合**: 手順 4 の要約行（`refs`・`unique`・`copied`）と手順 5 の出力（`J1_count`・`d_J1`・`mismatch`・`diff_B`・`diff_A`）を、手順 2 の予測と項目ごとに並べ、差を `experiment_log.md` に記録する。あわせて、手順 5 の出力の `J1`（ファイル名の一覧）・`J1_count`・`d_J1` を、M2（S2）の入力となる S1 の出力として `experiment_log.md` に記録する。外れた項目があれば `CLAUDE.md`「ロードマップの改訂（再計画）」に従う（`experiment_log.md` に書いてよいものは同節の「書いてよいもの」に限る）

- 手順 4 が FR-002 のエラーで終了した場合はコピーが行われていないため、手順 5 以降を行わず、出力をそのまま記録して「ロードマップの改訂（再計画）」に入る

## 1.11 設計判断の記録（ADR）

- **ADR-1: コピーを独立した CLI にする（採用）／`ocr_dir.py` の関数として内蔵する（却下）**。理由: S1 を MinerU を再実行せずに既存の `{N}` に対して実行するため（`../roadmap.md` §6 の注記）。既存の `colorize_images.py`・`build_final.py` と同じく subprocess で呼ぶ構成に揃う
- **ADR-2: `src` はダブルクォートの形だけを抽出する（採用）／シングルクォート・引用符なしも抽出する（却下）**。理由: MinerU の `table_body` の実出力（テスト書籍の 7 件）はすべてダブルクォートである。抽出漏れがあれば `build_final.py` の検証2（md の画像参照の解決）で FAIL として検出される
- **ADR-3: 図ブロックの画像と同名の参照はコピーしない（採用）／常にコピーする（却下）**。理由: 同名のファイルは `colorize_images.py` がカラーで切り出し直したものであり、MinerU のグレースケール画像で上書きすると feat-007 のカラー化が失われる
- **ADR-4: `ocr_dir.py` では `--overwrite` を付ける（採用）**。理由: `ocr_dir.py` は同じ正規化済みディレクトリに対して再実行されうる（`colorize_images.py` の呼び出しも `--overwrite` を付けている）
- **ADR-5: `copy_table_images.py` は `scripts/` 配下のプロダクトコードとする**。理由: 案件の完了後も `ocr_dir.py --final` から他の書籍の処理で使う（`CLAUDE.md`「ドキュメント作成ルール」の判定）。`measure_s1.py` は S1 の計測のためだけのものなので実験コードとしてマイルストーンフォルダに置く
- **ADR-6: サマリ行の `images=` にコピー件数を足す（採用）／別の項目 `cell_images=` を足す（却下）**。理由: `images=` は final の `images/` に置かれる画像の枚数を表す項目であり（feat-012 FR-005）、セル内画像もそこに置かれる。サマリ行の書式（項目の並び）を変えずに済む
