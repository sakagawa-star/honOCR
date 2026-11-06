# feat-028 M2 要求仕様書: 修正定義の適用と final の再構築

案件全体の目標・最終出力・ステージ・想定値は `../roadmap.md` を参照する（本書は再掲しない）。本書は M2（ステージ S2）の要求を定める。

## 1.1 プロジェクト概要

- **何を作るのか**: 修正定義 4 件を適用した `chap01` の最終成果物 `md'` と、その検証結果。あわせて、検証の値を計測する実験コード `measure_s2.py`
- **なぜ作るのか**: `md` の数式 4 件が VS Code のプレビューでエラーになるため（案件 `README.md` §1）
- **誰が使うのか**: md を読むユーザー、本案件のステージ S2 を実行する Claude Code 本体
- **どこで使うのか**: 本リポジトリの uv 環境（`docs/TECH_STACK.md`）と Node.js。GPU は使わない

## 1.2 用語定義

本書・`design.md`・コードで同じ用語を使う。

| 用語 | 定義 |
|---|---|
| `{NORM}` | `{BASE3}/ocr/mineru-full/chap01/run-02-normalized` |
| `{FINAL}` | `{BASE3}/ocr/final/chap01` |
| `{FIXES}` | `{BASE3}/ocr/fixes/chap01.json` |
| `{BEFORE}` | 修正前の退避先 `{BASE3}/ocr/collation/feat-028_before` |
| `md`・`md'`・`N'_err`・`Λ'`・`E`・`K`・`old_j`・`new_j`・`n`・`sha_cl`・`sha_img`・`{BASE3}` | `../roadmap.md` と案件 `README.md` の定義による |

## 1.3 機能要求一覧

### FR-001: 修正定義の適用

- **概要**: `{FIXES}` を `{NORM}` の md に適用する
- **入力**: `{NORM}/chap01_gray300.md`、`{FIXES}`
- **出力**: 更新された `{NORM}/chap01_gray300.md`
- **受け入れ基準**:
  1. `applied`・`skipped` が `../roadmap.md` §7 S2 の想定値の幅に収まる
  2. 全 `j` の `count(old_j)`・`count(new_j)` が同節の想定値の幅に収まる

### FR-002: final の再構築

- **概要**: `{NORM}` から `{FINAL}` を再構築する
- **入力**: `{NORM}`
- **出力**: `{FINAL}` の md・content_list・`images/`
- **受け入れ基準**:
  1. `build_final.py` の終了コードが 0 である
  2. `{FINAL}` の md が `{NORM}` の md とバイト同一である
  3. 文字数・行数・`mismatch(md', E)`・`sha_cl'`・`sha_img'` が `../roadmap.md` §7 S2 の想定値の幅に収まる

### FR-003: 修正後の検査

- **概要**: `{FINAL}` の md を M1 の `katex_check.cjs` で検査する
- **入力**: `{FINAL}/chap01_gray300.md`
- **出力**: `N'_err`・`Λ'`
- **受け入れ基準**:
  1. `N'_err`・`Λ'` が `../roadmap.md` §7 S2 の想定値の幅に収まる

### FR-004: 再適用の確認

- **概要**: 適用後の md に同じ定義を再び適用し、修正済みであることを確かめる
- **入力**: `{FINAL}/chap01_gray300.md`、`{FIXES}`
- **出力**: `applied`・`skipped`（出力の md は作業用ディレクトリに置き、`{NORM}`・`{FINAL}` は書き換えない）
- **受け入れ基準**:
  1. 再適用の `applied`・`skipped` が `../roadmap.md` §7 S2 の想定値の幅に収まる

### FR-005: 計測（`measure_s2.py`）

- **概要**: 修正前後の md・定義・content_list・`images/` から、FR-001〜FR-002 の照合に使う値を計測する
- **入力**: 修正前の md、`{FINAL}` の md、`{NORM}` の md、`{FIXES}`、content_list、`images/`
- **出力**: 標準出力の 1 行の JSON。読み取りだけを行う
- **受け入れ基準**:
  1. 合成の入力で、`design.md` §1.9 の期待どおりの値を出力する
  2. 入力のファイルを変更しない
  3. 入力を読めないとき、標準エラーへ理由を出力し、終了コード 1 で終了する

## 1.4 非機能要求

- 処理時間: S2 の全手順は 5 分以内
- 対応環境: 本環境（Linux、Python 3.12、Node.js 18.19.1）
- 信頼性: 実行の前に `{FINAL}` と `{NORM}` の md を `{BEFORE}` に退避し、`apply_fixes.py`・`build_final.py` の失敗時に復元できる

## 1.5 制約条件

- 修正定義・退避したファイルは書籍本文を含むため、リポジトリに置かない
- `scripts/` のコードを変更しない
- MinerU を実行しない
- パッケージをインストールしない
- `content_list.json` を修正しない（`apply_fixes.py` は md のみを対象とする。`docs/PROJECT_KNOWLEDGE.md` の既存の方針）

## 1.6 優先順位

FR-001〜FR-005 はすべて Must。MVP は FR-001〜FR-005 の全体。

### 範囲外

- Q&A コラムのレイアウトの崩れ、他の章の修正、`chap02` の OCR、`{BASE3}/ocr/pdf/` の manifest（案件 `README.md` §1）
