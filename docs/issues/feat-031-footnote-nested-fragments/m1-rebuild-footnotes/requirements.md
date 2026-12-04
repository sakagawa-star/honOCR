# feat-031 M1 要求仕様書: 断片判定の規則の実装と chap01〜04 の作り直し

案件全体の目標・最終出力・ステージ・想定値は `../roadmap.md` を参照する（本書は再掲しない）。本書は M1（ステージ S1）の要求を定める。

## 1.1 プロジェクト概要

- **何を作るのか**:
  - `scripts/insert_footnotes.py` の断片判定への、bbox の包含による規則（`../roadmap.md` P5）の追加とそのテスト
  - 規則を使って作り直した『プログラミングのための線形代数』chap01〜04 の最終成果物 `md'_c` と、その検証結果
  - 検証に使う実験コード 2 本
- **なぜ作るのか**: md の脚注の末尾に、MinerU が出力した読みの違う断片が付いているため（案件 `README.md` §1）
- **誰が使うのか**: md を読むユーザー、今後の OCR（`ocr_dir.py` の脚注挿入）、本案件のステージ S1 を実行する Claude Code 本体
- **どこで使うのか**: 本リポジトリの uv 環境（`docs/TECH_STACK.md`）と Node.js。GPU は使わない

## 1.2 用語定義

本書・`design.md` で同じ用語を使う。

| 用語 | 定義 |
|---|---|
| `c` | 章。chap01・chap02・chap03・chap04 |
| `{RAW_c}`・`{NORM_c}`・`{FINAL_c}`・`{FIXES_c}`・`r_c` | `../roadmap.md` P1・P2・P4 の定義による |
| `{EXP}` | `{BASE3}/ocr/collation/feat-031_expected`（`E_c` と試作コードの置き場。`../roadmap.md` P5） |
| `{BEFORE}` | 修正前の退避先 `{BASE3}/ocr/collation/feat-031_before` |
| `{W_c}` | 章 `c` の作業ディレクトリ（スクラッチパッド内の新しいディレクトリ） |
| 入れ子の断片 | 同じページの `page_footnote` ブロックのうち、bbox が別のブロックの bbox の内側にあり、面積が真に小さいもの（`../roadmap.md` P5 の規則） |
| `md'_c`・`md_out_c`・`M_c`・`E_c`・`st`・`Q_c`・`K`・`N'_err_c`・`sha_cl_c`・`sha_img_c`・`{BASE3}` | `../roadmap.md` と案件 `README.md` の定義による |

## 1.3 機能要求一覧

### FR-001: 入れ子の断片の除去

- **概要**: `insert_footnotes.py` の脚注の組み立て（`assemble_notes`）で、既存の断片判定（比較キーの包含）に加えて、入れ子の断片も断片として除く
- **入力**: 1 ページ分の `page_footnote` ブロック
- **出力**: 組み立て済みの脚注のリスト
- **受け入れ基準**:
  1. 入れ子の断片は、比較キーが他のブロックの部分文字列でなくても除かれる
  2. 入れ子でないブロックの扱い（既存の断片判定、重複の除去、bbox の読み順、番号の無いブロックの連結）は変わらない
  3. bbox が 4 要素の list でないブロックは、入れ子の判定で除く側にも、包む側にもならない
  4. bbox が同じブロックどうしは、入れ子の判定では除かれない（面積が真に小さくないため）
  5. 既存のテストを含む全件のテストが成功する

### FR-002: 実験コード

- **概要**: S1 の計測に使う実験コード 2 本を本フォルダに置く
- **入力**: `docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/katex_check.cjs`（複製元）
- **出力**: 本フォルダの `katex_check.cjs`（複製）と `measure_s1.py`（新設）
- **受け入れ基準**:
  1. `katex_check.cjs` の SHA-256 が複製元と一致する（`8b4caa9827d672d1657efce871ce7bcf6fc3163fa47433ac9d97840751882328`）
  2. `measure_s1.py` が、合成の入力で `design.md` §1.9 の期待どおりに動く

### FR-003: chap01〜04 の作り直し

- **概要**: 章ごとに、`{RAW_c}` から md を作業ディレクトリで作り直し、`{NORM_c}` の md を置き換えて `{FINAL_c}` を再構築する
- **入力**: `{RAW_c}` の md と content_list、`{FIXES_c}`（chap03 は無し）、`{NORM_c}` の content_list と `images/`
- **出力**: `{FINAL_c}` の md（`md_out_c`）・content_list・`images/`
- **受け入れ基準**:
  1. 章ごとに、`L'_c`・`R'_c`・`mismatch(md'_c, E_c)`・`mismatch(st(md'_c), st(M_c))`・`Q'_c`・挿入件数とスキップ件数・applied と skipped・`sha_cl'_c`・`sha_img'_c` が `../roadmap.md` §7 S1 の想定値の幅に収まる

### FR-004: 作り直した後の検査

- **概要**: `{FINAL_c}` の md を `katex_check.cjs` で検査する
- **入力**: `{FINAL_c}/{c}_gray300.md`
- **出力**: `N'_err_c`
- **受け入れ基準**:
  1. 章ごとに、`N'_err_c` が `../roadmap.md` §7 S1 の想定値の幅に収まる

## 1.4 非機能要求

- 対応環境: 本環境（Linux、Python 3.12、Node.js 18.19.1）
- 信頼性: 実行の前に `{FINAL_c}` と `{NORM_c}` の md を `{BEFORE}` に退避し、失敗時に修正前の状態へ戻す材料を残す（戻すかどうか・どう戻すかはユーザーの指示による。feat-029 と同じ扱い）
- 保守性: FR-001 の変更は `assemble_notes` の断片判定の部分に限る

## 1.5 制約条件

- `{RAW_c}`・`{EXP}`・修正定義・退避したファイルは書籍本文を含むため、リポジトリに置かない
- `scripts/` で変更するのは `insert_footnotes.py` だけとし、ほかのスクリプトと、feat-030 の案件フォルダのファイルを変更しない
- MinerU とカラー再切出を実行しない。`{NORM_c}` の content_list と `images/` を書き換えない
- パッケージをインストールしない
- `content_list.json` を修正しない（既存の方針）

## 1.6 優先順位

FR-001〜FR-004 はすべて Must。MVP は FR-001〜FR-004 の全体。

### 範囲外

- 確率統計・PRML の md の作り直し、脚注の全文のブロック自体の認識誤り、脚注の挿入スキップ（案件 `README.md` §1）
