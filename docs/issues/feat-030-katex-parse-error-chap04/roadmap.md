# feat-030 ロードマップ

- **案件**: feat-030 線形代数 chap04 の md の数式 1 件の KaTeX ParseError の修正
- **版**: 第1版（2026-12-03）
- **状態**: 人レビュー通過（2026-12-03）

## 1. 目標

『プログラミングのための線形代数』chap04 の成果物 md の数式のうち、VS Code の Markdown プレビュー（同梱の KaTeX）で ParseError になる 1 件を、表示できるようにする（ユーザー確定 2026-12-03「chap04のKaTeX エラー、直して。」）。

- **完了条件**: 1 件が ParseError にならなくなり、ほかの箇所は変わらないこと（feat-028・feat-029 と同じ条件）
- 最終出力に対する精度・件数の要求は、上の完了条件のほかに置かない

## 2. 最終出力

### 2.1 最終出力の変数

| # | 変数 | 形 | 次元 | 式 |
|---|---|---|---|---|
| 1 | `md'`（`{BASE3}/ocr/final/chap04/chap04_gray300.md`） | 文字列 | `L'` = `len(md_out)`（1 文字 1 成分） | `md'` = `md_out`（S1 の出力） |
| 2 | `N'_err`（`md'` の数式のうち KaTeX でエラーになる個数） | スカラー | 1 | `N'_err` = `K(md_out)`（`K` は §3 の P6 の検査。S1 の出力） |

- `md_out` は、S1 で `final/` を再構築した後に `{BASE3}/ocr/final/chap04/chap04_gray300.md` から読み戻した文字列（S1 の出力）
- `md`・`L` は修正前の md とその文字数（§5 の入力。§3 の P1）
- `Δ` = Σ_j ( `len(new_j)` − `len(old_j)` )（§3 の P4）

### 2.2 完了条件と変数の対応

- 「1 件が ParseError にならなくなる」: `N'_err` = 0
- 「ほかの箇所は変わらない」: `md'` が文字列 `E` と完全に一致する（`mismatch(md', E)` = 0。`mismatch` は 2 つの文字列が一致しなければ 1、一致すれば 0）。`E` は S1 の出力を使わずに、修正前の `md` に対して定義の順（`j` = 1〜`n`）に `E_j` = `E_{j−1}.replace(old_j, new_j, 1)`（`E_0` = `md`、`E` = `E_n`）として計算する。あわせて、再構築後の `{BASE3}/ocr/final/chap04/` の `chap04_gray300_content_list.json` と `images/` が修正前と同じである（`sha_cl'` = `sha_cl`、`sha_img'` = `sha_img`。§3 の P2）

## 3. 前提

| ID | 内容 | 典拠 |
|---|---|---|
| P1 | 修正前の md の文字数 `L` = 177,480、行数 `R`（改行の個数）= 3,532、SHA-256 = `c8ebf61b02a15c2db91821de150a5a29de0507acfdbb6e45a4975aeef5f6e086` | 調査（2026-12-03。`{BASE3}/ocr/final/chap04/chap04_gray300.md` を Python で `len(text)`・`text.count('\n')`・SHA-256） |
| P2 | `final/chap04/` のコピー元（`build_final.py` の入力）は `{BASE3}/ocr/mineru-full/chap04/run-01-normalized/`（以下 `{NORM}`）。`{NORM}` と `final/chap04/` で、md・`chap04_gray300_content_list.json`・`images/` はいずれも一致する（md はバイト同一、content_list もバイト同一、`images/` は `diff -r` で一致）。`{NORM}` の content_list の SHA-256 `sha_cl` = `331474a13ecd1040ddbb33da4ee335570adf78b21414053b4a5a00da35918b3c`、文字数 `C` = 599,273。`{NORM}/images/` は 73 ファイル（すべて RGB）、画素数×チャネル数の合計 `I` = 15,927,750、ファイル名の昇順に `{名前} {SHA-256}` を改行で連結した文字列（末尾の改行なし）の SHA-256 `sha_img` = `29d7de3277dffd130d670089d9f5cb279ed89f23a29172cb200891d5b76cc4f4`。`build_final.py` は content_list と `images/` を `{NORM}` からバイト単位でコピーし、md 以外の内容を作り変えない | 調査（2026-12-03。Python でバイト比較・計算、`diff -r`）。`build_final.py` の挙動は feat-029 P2 の読解と、feat-029 S1 で `sha_cl'`・`sha_img'` が不変だった実測による |
| P3 | **修正定義 1 件**（`old_1` → `new_1`）。本体は `{BASE3}/ocr/fixes/chap04.json`（書籍本文を含むためリポジトリ外。`scripts/apply_fixes.py` の入力の書式。SHA-256 = `52d6b237032f7440444f05e6ed82bf1e5407926b2f7dd420d9b524b0a5a3e66b`）。`chap04-001` は修正前の md の 3469 行（脚注 \*171 の引用行）のインライン数式の後半で、`old_1` は `\text{を合わせたメンバー」` の直後に数式の終わりの `$` が来る部分文字列、`new_1` はその `」` と `$` の間に `}` を 1 文字足したもの。`old_1` は修正前の md に**ちょうど 1 回**、`new_1` は **0 回**現れる。`old_1`・`new_1` は改行を含まない。`validate_fixes` のエラーは 0 | 調査（2026-12-03。計数は Python。原本 `page-49_2R.tif` の脚注の切り出しを目視し、該当の箇条書きが「…を合わせたメンバー」」で終わることを確認。`}` の欠落は MinerU の生の出力〔`{BASE3}/ocr/mineru-full/chap04/run-01/` の content_list の `page_footnote` ブロック〕の時点で既にある） |
| P4 | 定義の件数 `n` = 1。文字数の増分 `Δ` = +1。定義の文字数 `D` = Σ_j( `len(old_j)` + `len(new_j)` ) = 113 | 調査（2026-12-03。P3 の 1 件から計算） |
| P5 | 修正前の md を P6 の検査にかけたときの値: エラーの個数 `N_err` = 1、エラーの数式の開始行 `Λ` = {3469}。また、P3 の定義を修正前の md にメモリ上で適用した文字列を P6 の検査にかけるとエラーは 0 | 調査（2026-12-03。P8 の `katex_check.cjs` の複製元で計測） |
| P6 | 検査 `K` は VS Code 同梱の `markdown-math` 拡張（`/usr/share/code/resources/app/extensions/markdown-math/dist/extension.js`。SHA-256 = `e7c5fb92c263e1f4a3a93a1411d7c402e18c83165b650e3f19516b82d0730ecf`）が登録する描画関数で md の各数式を描画し、結果に `katex-error` を含む数式を数える。ブロック数式は行全体が `$$` の行で挟まれた範囲、インライン数式はそれ以外の行の正規表現 `\$([^$\n]+?)\$` の一致。**`K` が検査する数式の範囲は、VS Code のプレビューのパーサーが数式として扱う範囲と完全には一致しない**: 修正前の md では `K` の規則で 2,343 件（ブロック 329・インライン 2,014）、プレビューのパーサーで 2,299 件（ブロック 329・インライン 1,970）。修正前のエラーは両方式とも 1 件で、行は 3469（P5 の `Λ`）。P3 の定義をメモリ上で適用した後はどちらもエラー 0 件で、プレビューのパーサーの数式の件数（ブロック 329・インライン 1,970）は適用の前後で変わらない。本案件の完了判定（§2.2）に `K` を使うのは、この固定した修正前後のデータで両方式の結果が一致することによる | 検査器は feat-028 M1 で実証（同じ SHA-256 の `extension.js`。2026-12-03 に再計算して一致）。プレビューのパーサーとの比較は調査（2026-12-03。VS Code 同梱の `markdown-language-features/notebook-out/index.js` が作る markdown-it のインスタンスに同拡張を組み込み、`parse` が返す `math_block`・`math_inline` のトークンを描画して計測） |
| P7 | 修正の手段は既存の `scripts/apply_fixes.py` と `scripts/build_final.py`。`{BASE3}/ocr/fixes/` に本案件より前からある修正定義は `chap01.json`（feat-028）と `chap02.json`（feat-029）で、`chap04` 用は無い | 調査（2026-12-03） |
| P8 | 検査と計測の手段は、feat-029 の実験コード `docs/issues/feat-029-katex-parse-error-chap02/m1-apply-fixes/katex_check.cjs`（SHA-256 = `8b4caa9827d672d1657efce871ce7bcf6fc3163fa47433ac9d97840751882328`。P6 の `K` を実装）と `docs/issues/feat-029-katex-parse-error-chap02/m1-apply-fixes/measure_s2.py`（SHA-256 = `f61c1772ff02609096cf3a06c205d4bfd553d570c99608abbca9cd7e24be70fe`）を、本案件のマイルストーンフォルダに**同一内容で複製**したもの。複製元はコミット `c2b5c29` にあり、feat-029 の S1 で動作した（feat-028 の同名ファイルと同一内容） | feat-029 M1 で実証。複製して使う方式は feat-029 のユーザー確定（2026-12-02「feat-029 のフォルダに複製」）に倣う |
| P9 | `apply_fixes.py` は定義を記載の順に処理し、定義 `j` の処理の直前の md を `m_{j−1}` として、`count(old_j, m_{j−1})` = 1 なら置き換えて applied に数え、`count(old_j, m_{j−1})` = 0 かつ `count(new_j, m_{j−1})` = 1 なら skipped に数える（それ以外はエラー） | feat-029 P9（`scripts/apply_fixes.py` の `apply_fixes` の読解）。2026-12-03 に P3 の定義でメモリ上の適用（applied 1・skipped 0）と再適用（applied 0・skipped 1）を確認 |

## 4. 現状

- `chap04` は 2026-12-03 に `ocr_dir.py --punct-style touten --final` で OCR し、PASS した（100 ページ）。その md を P6 の検査にかけると 1 件がエラーになる（P5）
- 原因は、脚注 \*171 のインライン数式で MinerU が `\text{` の閉じ括弧 `}` を出力しなかったこと（OCR の認識誤り。P3）。KaTeX は `Unexpected end of input in a macro argument, expected '}'` を報告する。OCR の再実行は手段にしない

## 5. 入力の次元

数え方: 文字列は 1 文字 1 成分、画像は 1 画素 1 成分×チャネル数。

| 入力 | 次元（実測） | 典拠 |
|---|---|---|
| `md` | `L` = 177,480 | P1 |
| 修正定義 1 件 | `D` = 113 | P4 |
| `{NORM}` の content_list | `C` = 599,273 | P2 |
| `{NORM}/images/` の 73 ファイル | `I` = 15,927,750 | P2 |

## 6. ステージ表

| ステージ | 処理単位・単位数 | 単位あたりの入力の次元 → 出力の次元 | 手段 | 決める項 | 結合点 |
|---|---|---|---|---|---|
| S1 | 1 章・1 単位 | `L` + `D` + `C` + `I` → 出力ごとに: `md_out` `L` + `Δ`、`N'_err` 1、`Λ'` `N'_err`、`final/` の content_list `C`、`final/images/` `I` | `scripts/apply_fixes.py` ＋ `scripts/build_final.py`（P7）＋ P8 の複製 | `md_out` → 最終出力の変数 1 `md'`、`N'_err` → 変数 2 | 否 |

- `md_out` の次元 `L` + `Δ` は、`md`（`L` 文字）の中の `old_j`（`len(old_j)` 文字）を `new_j`（`len(new_j)` 文字）に置き換えたものである。入力の定義（`D` 文字）は置き換えに使われ、`new_j` の分だけ `Δ` を通じて出力の文字数に効く
- `N'_err` は `md_out` を `K` にかけたエラーの個数、`Λ'` は同じ検査が返すエラーの数式の開始行の列（昇順。長さ `N'_err`）である。`Λ'` は最終出力の変数ではなく、§7 の照合項目である
- `final/` の content_list（`C` 文字）と `images/`（`I` 成分）は、`build_final.py` が `{NORM}` から変えずにコピーする（P2）。最終出力の変数ではなく、§2.2 の「ほかの箇所は変わらない」の照合項目（`sha_cl'`・`sha_img'`）である
- 手段はすべて既存（P7）または動作実績のあるコードの同一内容の複製（P8）であり、単体疎通のステージを置かない。複製が複製元と同一であることは SHA-256 で確かめる（手順はマイルストーン文書に置く）

## 7. ステージごとの想定値

### S1

```
予想値 = 式（入力値）
L'                  = L + Δ
R'                  = R
mismatch(md', E)    = 0
E                   = E_n（E_0 = md、E_j = E_{j−1}.replace(old_j, new_j, 1)。§2.2）
applied             = |{ j : count(old_j, E_{j−1}) = 1 }|
skipped             = |{ j : count(old_j, E_{j−1}) = 0 かつ count(new_j, E_{j−1}) = 1 }|
applied（再適用）    = |{ j : count(old_j, E) = 1 }|（S1 の出力 md_out に同じ定義を再び適用したときの値の予想。P9）
skipped（再適用）    = |{ j : count(old_j, E) = 0 かつ count(new_j, E) = 1 }|
count(old_j, md')   = count(old_j, E)、count(new_j, md') = count(new_j, E)（j = 1〜n）
N'_err              = N_err − n
Λ'                  = Λ から、修正した n 個の数式の開始行を除いた列（昇順）
sha_cl'             = sha_cl（{NORM} の content_list の SHA-256）
sha_img'            = sha_img（{NORM}/images/ の SHA-256）
```

- **入力**:
  - `L`・`R`・`md` — **ロードマップで固定した定数**（P1）
  - `Δ`・`n`・`old_j`・`new_j` と、`count(old_j, md)` = 1・`count(new_j, md)` = 0 — **ロードマップで固定した定数**（P3・P4）
  - `N_err`・`Λ` — **ロードマップで固定した定数**（P5）
  - `sha_cl`・`sha_img` — **ロードマップで固定した定数**（P2）
- **予測値**: `L'` = 177,481、`R'` = 3,532、`mismatch` = 0、`applied` = 1・`skipped` = 0、再適用は `applied` = 0・`skipped` = 1、`count(old_1, md')` = 0・`count(new_1, md')` = 1、`N'_err` = 0、`Λ'` = 空の列、`sha_cl'`・`sha_img'` は P2 の値
- **予測値の導出**: `n` = 1 なので `E_0` = `md` で、`count(old_1, md)` = 1 により初回は applied 1・skipped 0。`new_1` は `old_1` の `」` と `$` の間に `}` を足したもので、`old_1` を部分文字列として含まない（`old_1` の末尾 2 文字 `」$` が `new_1` には現れない）。置き換えで `old_1` の 1 回の出現は `new_1` になり、`md` に `new_1` は無かったので `count(old_1, E)` = 0・`count(new_1, E)` = 1、再適用は skipped 1・applied 0。式はすべて S1 の実行前に固定した入力（`md`・修正定義）から計算でき、実測（再適用の件数、`md'` での出現回数）は再構築後に読み戻した `md_out` で取る。`L'` = 177,480 + 1。`R'` は、`old_1`・`new_1` が改行を含まないので `R` のまま。`sha_cl'`・`sha_img'` は、`build_final.py` が `{NORM}` の content_list と `images/` を変えずにコピーし（P2）、S1 は `{NORM}` の md 以外を書き換えないことによる
- **外れとみなす幅**: **0**（1 つでも一致しなければ外れ）
- **幅を出した計算**: 置き換え・コピー・検査は決定的な操作で、乱数・外部状態を含まない。P3 で `old_1` が修正前の md に 1 回だけ現れ、`new_1` が現れないことを確認しているため、適用の結果は一意である。`N'_err` の式は、エラーの数式と修正定義が 1 対 1 に対応し（P3 の修正箇所は P5 の開始行 3469 の数式の中）、修正後の数式がエラーにならないこと（P5）による

## 8. マイルストーン一覧と順序

| ID | 名称 | フォルダ | ステージ | 状態 |
|---|---|---|---|---|
| M1 | 修正定義の適用と final の再構築 | `m1-apply-fixes/` | S1 | 完了 |

### M1: 修正定義の適用と final の再構築

- **目的**: 修正定義 1 件を適用して `final/` を再構築し、最終出力 `md'`・`N'_err` を得る
- **依存**: 前提 P1〜P9
- **開始条件**: 本ロードマップが人レビューを通過していること
- **完了条件**: `md'` と `N'_err` が出力され、S1 の想定値（§7）との照合が `experiment_log.md` に記録されていること
- **失敗時の扱い**: 照合が外れたら「ロードマップの改訂（再計画）」に従う

## 9. 改訂履歴

| 版 | 日付 | 内容 |
|---|---|---|
| 第1版 | 2026-12-03 | 作成 |
