# feat-030 M1 要求仕様書: 修正定義の適用と final の再構築

案件全体の目標・最終出力・ステージ・想定値は `../roadmap.md` を参照する（本書は再掲しない）。本書は M1（ステージ S1）の要求を定める。

## 1.1 プロジェクト概要

- **何を作るのか**: 修正定義 1 件を適用した `chap04` の最終成果物 `md'` と、その検証結果。あわせて、検証に使う feat-029 の実験コード 2 本の、本マイルストーンフォルダへの複製
- **なぜ作るのか**: `md` の数式 1 件が VS Code のプレビューでエラーになるため（案件 `README.md` §1）
- **誰が使うのか**: md を読むユーザー、本案件のステージ S1 を実行する Claude Code 本体
- **どこで使うのか**: 本リポジトリの uv 環境（`docs/TECH_STACK.md`）と Node.js。GPU は使わない

## 1.2 用語定義

本書・`design.md` で同じ用語を使う。

| 用語 | 定義 |
|---|---|
| `{NORM}` | `{BASE3}/ocr/mineru-full/chap04/run-01-normalized` |
| `{FINAL}` | `{BASE3}/ocr/final/chap04` |
| `{FIXES}` | `{BASE3}/ocr/fixes/chap04.json` |
| `{BEFORE}` | 修正前の退避先 `{BASE3}/ocr/collation/feat-030_before` |
| 複製 | `../roadmap.md` P8 の 2 ファイルを、本フォルダに同じファイル名・同じ内容で置いたもの（`katex_check.cjs`・`measure_s2.py`） |
| `md`・`md_out`・`md'`・`N_err`・`N'_err`・`Λ`・`Λ'`・`E`・`K`・`old_j`・`new_j`・`n`・`sha_cl`・`sha_img`・`{BASE3}` | `../roadmap.md` と案件 `README.md` の定義による |

## 1.3 機能要求一覧

### FR-001: 実験コードの複製

- **概要**: `../roadmap.md` P8 の 2 ファイルを本フォルダに複製する
- **入力**: `docs/issues/feat-029-katex-parse-error-chap02/m1-apply-fixes/katex_check.cjs`、`docs/issues/feat-029-katex-parse-error-chap02/m1-apply-fixes/measure_s2.py`
- **出力**: 本フォルダの `katex_check.cjs`・`measure_s2.py`
- **受け入れ基準**:
  1. 2 ファイルの SHA-256 が `../roadmap.md` P8 の値と一致する
  2. 複製元の 2 ファイルが変更されていない（SHA-256 が P8 の値のまま）
  3. 複製した 2 ファイルが、合成の入力で `design.md` §1.9 の期待どおりに動く

### FR-002: 修正定義の適用

- **概要**: `{FIXES}` を `{NORM}` の md に適用する
- **入力**: `{NORM}/chap04_gray300.md`、`{FIXES}`
- **出力**: 更新された `{NORM}/chap04_gray300.md`
- **受け入れ基準**:
  1. `applied`・`skipped` が `../roadmap.md` §7 S1 の想定値の幅に収まる

### FR-003: final の再構築

- **概要**: `{NORM}` から `{FINAL}` を再構築する
- **入力**: `{NORM}`
- **出力**: `{FINAL}` の md（`md_out`）・content_list・`images/`
- **受け入れ基準**:
  1. 文字数・行数・`mismatch(md', E)`・全 `j` の `count(old_j, md')`・`count(new_j, md')`・`sha_cl'`・`sha_img'` が `../roadmap.md` §7 S1 の想定値の幅に収まる

### FR-004: 修正後の検査

- **概要**: `{FINAL}` の md を複製の `katex_check.cjs` で検査する
- **入力**: `{FINAL}/chap04_gray300.md`
- **出力**: `N'_err`・`Λ'`
- **受け入れ基準**:
  1. `N'_err`・`Λ'` が `../roadmap.md` §7 S1 の想定値の幅に収まる

### FR-005: 再適用の確認

- **概要**: 適用後の md に同じ定義を再び適用し、修正済みであることを確かめる
- **入力**: `{FINAL}/chap04_gray300.md`、`{FIXES}`
- **出力**: `applied`・`skipped`（出力の md は作業用ディレクトリに置き、`{NORM}`・`{FINAL}` は書き換えない）
- **受け入れ基準**:
  1. 再適用の `applied`・`skipped` が `../roadmap.md` §7 S1 の想定値の幅に収まる

## 1.4 非機能要求

- 対応環境: 本環境（Linux、Python 3.12、Node.js 18.19.1）
- 信頼性: 実行の前に `{FINAL}` と `{NORM}` の md を `{BEFORE}` に退避し、`apply_fixes.py`・`build_final.py` の失敗時に修正前の状態へ戻す材料を残す（戻すかどうか・どう戻すかはユーザーの指示による）

## 1.5 制約条件

- 修正定義・退避したファイルは書籍本文を含むため、リポジトリに置かない
- `scripts/` のコードと、feat-028・feat-029 の案件フォルダのファイルを変更しない
- 複製は内容を変えない（変える必要が出たら、`CLAUDE.md`「ロードマップの改訂（再計画）」に従う）
- MinerU を実行しない
- パッケージをインストールしない
- `content_list.json` を修正しない（`apply_fixes.py` は md のみを対象とする。`docs/PROJECT_KNOWLEDGE.md` の既存の方針）

## 1.6 優先順位

FR-001〜FR-005 はすべて Must。MVP は FR-001〜FR-005 の全体。

### 範囲外

- 案件 `README.md` §1 の範囲外の事項（`chap04` の OCR の機械確認で報告された事項、対象の行にあるエラーにならない認識誤り、他の章の修正、OCR の再実行）
