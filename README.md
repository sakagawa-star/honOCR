# honOCR

スキャンした書籍（PRML: パターン認識と機械学習）を OCR し、LLM に渡して勉強できる形式に変換するプロジェクト。数式を含む書籍のため、数式を LaTeX として認識できる OCR（[MinerU](https://github.com/opendatalab/MinerU)）を用いる。

## 目標

- 書籍のスキャンデータを **LaTeX 数式入り Markdown**（章単位）に変換し、LLM が読める形にする（主目的）
- （任意）OCR の座標付き JSON を使い、閲覧用 PDF に不可視テキスト層を埋め込む（副目的）

## 実行環境・依存条件

- **OS**: Ubuntu 24.04
- **GPU**: NVIDIA GeForce RTX 5060 Ti 16GB（Blackwell 世代, sm_120）。CUDA 12.8 以降のビルドが必須で、古い CUDA 前提のツールは動作しない
- **言語**: Python 3.12（システムの 3.12 系を使用。uv の Python 自動ダウンロードは無効化済み）
- **パッケージ管理**: [uv](https://docs.astral.sh/uv/)
- **主要ライブラリ**: MinerU 3.4.4（OCR 本体）、torch 2.13.0+cu130、img2pdf、pillow、pypdf

詳細は [`docs/TECH_STACK.md`](docs/TECH_STACK.md) を参照。

### セットアップ

```bash
uv sync
```

リポジトリルートで実行すると `.venv` が作成され、全依存が導入される。torch / torchvision は `pyproject.toml` に定義された PyTorch 公式 cu130 インデックスから導入される。

### プロキシ環境での注意

プロキシ必須のネットワークでは、MinerU 実行時に `no_proxy` / `NO_PROXY` へ `localhost,127.0.0.1` を追加すること。追加しないとローカル API のヘルスチェックが 502 で失敗する。

## データ

スキャンデータと OCR 成果物はリポジトリ外のデータディレクトリ（以下 `{BASE}`）に置く。

- **スキャン原本**: `{BASE}/chapNN/out/` の `page-NN_{1L,2R}.tif`（600dpi、RGB、LZW 可逆）。**OCR 入力はこちらを使う**
- **OCR 成果物**: `{BASE}/ocr/` 配下
  - `pdf/` — OCR 入力用 PDF と manifest
  - `mineru-full/chapNN/run-NN{,-normalized}/` — MinerU の実行別出力
  - `final/chapNN/` — 最終成果物（Markdown＋content_list.json＋カラー images/）
  - `fixes/chapNN.json` — 手動修正の定義ファイル。**書籍本文の文字列を含むためリポジトリに置かない・コミットしない**（書式はリポジトリ内 [`fixes/README.md`](fixes/README.md)・[`fixes/template.json`](fixes/template.json) を参照）

## 使い方

### 一括実行（通常はこれだけでよい）

TIF ディレクトリから最終 Markdown 生成までを 1 コマンドで実行する:

```bash
uv run python scripts/ocr_dir.py <TIFディレクトリ>... -o <出力ルート> [--punct-style {comma,touten}] [--fixes-dir <修正定義ディレクトリ>] [--final]
```

処理内容: 入力 PDF 生成 → MinerU → 句読点正規化・字形正規化 → 機械確認 → HTML 表変換 → 脚注挿入 → 修正適用（`--fixes-dir` 指定時のみ）→ カラー再切出・表のセル内画像のコピー・final 構築（`--final` 指定時のみ）。

`--final` を付けると、章の処理が終わるたびにその章の最終成果物 `final/{name}/`（Markdown＋content_list.json＋images/）が作られる。章単位で構築するため、後続の章が失敗しても完成済みの final は残る。付けない場合は正規化済み出力（`run-NN-normalized/`）までで止まり、Markdown と content_list.json だけが置かれる（`![](images/…)` の参照は解決されない）。

主なオプション:

| オプション | 説明 | 既定値 |
|---|---|---|
| `-o, --root` | 出力先ルート（`pdf/`・`mineru-full/` を配下に作る） | 必須 |
| `--name` | 出力 name の明示指定（入力ディレクトリが 1 個のときのみ有効） | ディレクトリ名から導出 |
| `--glob` | 対象 TIF のパターンを単一パターンに変更 | `page-*_{1L,2R}.tif` 相当の 2 パターン |
| `--overwrite-pdf` | 既存の入力 PDF を作り直す | manifest 検証の上で再利用 |
| `--timeout` | MinerU のタイムアウト（分） | 60 |
| `--fixes-dir` | 修正定義ファイルのディレクトリ（`{name}.json` を探す） | なし（修正適用を行わない） |
| `--punct-style` | 書籍の句読点スタイル。`comma` = 「、。」を「，．」へ置換／`touten` = 句読点を置換しない | `comma` |
| `--final` | カラー再切出・表のセル内画像のコピーと `final/{name}/` の構築まで行う | 行わない |

入力 PDF には manifest（TIF のパス・サイズ・mtime）が付き、一致時のみ再利用される。

### 個別スクリプト

一括実行に組み込み済みのため通常は個別実行不要。単体で使う場合のコマンドを示す。各スクリプトとも、出力先の同名ファイルが既存の場合は拒否が既定で、`--overwrite` で上書きする。

#### TIF → OCR 用可逆 PDF 生成（`make_ocr_pdf.py`）

```bash
uv run python scripts/make_ocr_pdf.py <TIF>... -o <出力PDF> [--overwrite]
```

引数のページ順で、300dpi グレースケール・Flate 可逆の PDF を生成する。MinerU の内部処理が 200dpi レンダリングのため、重要なのは可逆（非 JPEG）ソースを渡すこと。

#### 句読点正規化（`normalize_punct.py`）

```bash
uv run python scripts/normalize_punct.py <ファイル>... -o <出力ディレクトリ> [--punct-style {comma,touten}] [--overwrite]
```

MinerU 出力の表記揺れを正す。MinerU 変換後は必ず適用する。

- **句読点**: `--punct-style comma`（既定）で「、→，」「。→．」に全文置換する。原本が「、。」を用いる書籍では `--punct-style touten` を指定し、置換を行わない
- **字形**: MinerU が日本語字のかわりに出力する中国語字 21 種を、句読点スタイルによらず常に置換する（簡体字・繁体字 16 種と旧字体 5 種）
- **警告（旧字体）**: 旧字体を置換した箇所を、置換**前**の文脈つきで標準エラーへ報告する。旧字体は固有名詞では正当な表記になりうるため（例: 社名の「廣済堂」）、報告を確認し、必要なら `apply_fixes.py` で元に戻す
- **警告（JIS 外）**: 置換後も残る JIS X 0208 外の漢字を標準エラーへ報告する（字形の対応関係が成立しない個別の誤認識。`apply_fixes.py` で対処する）

#### HTML 表 → GFM パイプテーブル変換（`html_table_to_md.py`）

```bash
uv run python scripts/html_table_to_md.py <md> -o <出力ディレクトリ> [--overwrite]
```

MinerU が Markdown 中に 1 行の HTML `<table>` として出す表を GFM パイプテーブルへ変換する（HTML ブロック内では `$…$` 数式が描画されないため）。`colspan` 等の複雑な表は壊さずスキップして警告する。

#### 脚注（訳注）挿入（`insert_footnotes.py`）

```bash
uv run python scripts/insert_footnotes.py <md> <content_list> -o <出力ディレクトリ> [--overwrite]
```

MinerU が content_list の `page_footnote` ブロックにのみ出力する脚注を、md の該当ページ本文末尾の直後に blockquote として挿入する。冪等で、content_list は無改変。脚注番号は数字・上付き数字・`*N`・`$^{N}$` の各形式を認識する。

#### 手動修正の適用（`apply_fixes.py`）

```bash
uv run python scripts/apply_fixes.py <md> <fixes.json> -o <出力ディレクトリ> [--overwrite]
```

修正定義ファイルの old→new ペアを md に機械適用する。old 不在・複数一致は全件エラーで出力なし（再 OCR で文面が変わると検出できる）。冪等。OCR の個別誤りは final を直接編集せず、この仕組みで修正を永続化する。

#### 図画像のカラー再切出（`colorize_images.py`）

```bash
uv run python scripts/colorize_images.py <content_list> <TIFディレクトリ> -o <出力ディレクトリ> [--overwrite] [--scale SCALE]
```

content_list の bbox（0–1000 正規化座標）を使い、原本 TIF から図ブロックをカラーで切り出す。縮小率の既定は 1/3（旧画像と同等の表示サイズ）、`--scale 1.0` で原寸。MinerU の生成画像はグレースケール PDF 由来のため必ず適用する。

#### 表のセル内画像のコピー（`copy_table_images.py`）

```bash
uv run python scripts/copy_table_images.py <content_list> <コピー元画像ディレクトリ> -o <コピー先ディレクトリ> [--overwrite]
```

MinerU が表の HTML（content_list の `table_body`）のセル内に `<img src="…">` として埋め込んだ画像を、MinerU の生の出力の `images/` からコピー先へバイト同一でコピーする。セル内画像は bbox を持たないため、カラー再切出の対象にならず、MinerU のグレースケール画像をそのまま使う。図ブロック（`img_path` を持つもの）と同名の画像はコピーしない（カラー再切出の結果を上書きしないため）。

- 標準出力は `refs=… unique=… copied=… outdir=…` の 1 行
- 入力の検証をすべて済ませてからコピーを始めるため、**1件でも不正があれば1件もコピーせずに終了コード 1 を返す**
- `--overwrite` なしでは、コピー先に同名ファイルがあるとエラー

#### content_list のブロックの原本切り出し（`crop_blocks.py`）

```bash
uv run python scripts/crop_blocks.py <content_list> <TIFディレクトリ> -o <出力ディレクトリ> --index <ブロック番号> [--index ...] [--margin MARGIN] [--max-width MAX_WIDTH] [--overwrite]
```

content_list の `bbox`（0–1000 正規化座標）と `page_idx` を使い、指定したブロックの領域を原本 TIF から切り出してグレースケール PNG で保存する。OCR 結果を原本と突き合わせて確認するための道具で、`colorize_images.py` と違い図ブロック以外（本文・数式・コード）も切り出せる。

- `--index` は 0 始まりのブロック番号。複数指定でき、**同じ番号の重複指定はエラー**
- `--margin` は bbox の四方に加える余白（0–1000 正規化単位、既定 8）
- `--max-width` は出力画像の最大幅（ピクセル、既定 1500）。超える場合は縦横比を保って縮小する
- 出力ファイル名は `{content_list の語幹}_b{ブロック番号}_p{page_idx}.png`
- 入力の検証をすべて済ませてから出力を始めるため、**1件でも不正があれば1件も出力せずに終了コード 1 を返す**

#### final ディレクトリの構築（`build_final.py`）

```bash
uv run python scripts/build_final.py <正規化済みディレクトリ> -o <final出力先> [--overwrite]
```

正規化済み出力（`run-NN-normalized/`）の Markdown・content_list.json・`images/` を final ディレクトリへコピーし、3種類の機械検証を行う。

- コピー元とのバイト同一
- Markdown が参照する画像がすべて `images/` に存在すること
- `images/` のファイル集合が、content_list の `img_path` の集合と表のセル内画像（`table_body` の `<img src>`）の集合の和に完全に一致すること

いずれか1つでも不合格なら終了コード 1 を返す。再構築時は `images/` の孤児ファイル（コピー元に無いもの）を削除する。出力先がコピー元と同一・入れ子になる指定や、出力先がシンボリックリンクである場合は、コピー元を壊さないよう書き込み前に拒否する。

## テスト

```bash
uv run pytest -v
```

テストは `tests/` に置き、結果は `tests/results/` に保存する。

## ディレクトリ構成

```
honOCR/
├── CLAUDE.md               # Claude Code 向けプロジェクトガイド
├── pyproject.toml          # uv プロジェクト定義
├── fixes/                  # 修正定義ファイルの書式テンプレートと仕様（実体はリポジトリ外）
├── docs/                   # ドキュメント（開発プロセス基準・案件記録）
├── scripts/                # 各種 CLI スクリプト
└── tests/                  # テスト
```

開発プロセス（案件フロー・レビュー・実装規約）は [`CLAUDE.md`](CLAUDE.md) と `docs/` 配下の基準書を参照。
