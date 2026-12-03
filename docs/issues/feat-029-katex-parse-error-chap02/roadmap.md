# feat-029 ロードマップ

- **案件**: feat-029 線形代数 chap02 の md の数式 4 件の KaTeX ParseError の修正
- **版**: 第1版（2026-12-02）
- **状態**: 人レビュー通過（2026-12-02）

## 1. 目標

『プログラミングのための線形代数』chap02 の成果物 md の数式のうち、VS Code の Markdown プレビュー（同梱の KaTeX）で ParseError になる 4 件を、表示できるようにする（ユーザー確定 2026-12-02「KaTeX エラー 4 件を新しい案件で修正する」）。

- **完了条件**: 4 件が ParseError にならなくなり、ほかの箇所は変わらないこと（ユーザー確定 2026-12-02。feat-028 と同じ条件）
- 最終出力に対する精度・件数の要求は、上の完了条件のほかに置かない

## 2. 最終出力

### 2.1 最終出力の変数

| # | 変数 | 形 | 次元 | 式 |
|---|---|---|---|---|
| 1 | `md'`（`{BASE3}/ocr/final/chap02/chap02_gray300.md`） | 文字列 | `L'` = `len(md_out)`（1 文字 1 成分） | `md'` = `md_out`（S1 の出力） |
| 2 | `N'_err`（`md'` の数式のうち KaTeX でエラーになる個数） | スカラー | 1 | `N'_err` = `K(md_out)`（`K` は §3 の P6 の検査。S1 の出力） |

- `md_out` は、S1 で `final/` を再構築した後に `{BASE3}/ocr/final/chap02/chap02_gray300.md` から読み戻した文字列（S1 の出力）
- `md`・`L` は修正前の md とその文字数（§5 の入力。§3 の P1）
- `Δ` = Σ_j ( `len(new_j)` − `len(old_j)` )（§3 の P4）

### 2.2 完了条件と変数の対応

- 「4 件が ParseError にならなくなる」: `N'_err` = 0
- 「ほかの箇所は変わらない」: `md'` が文字列 `E` と完全に一致する（`mismatch(md', E)` = 0。`mismatch` は 2 つの文字列が一致しなければ 1、一致すれば 0）。`E` は S1 の出力を使わずに、修正前の `md` に対して定義の順（`j` = 1〜4）に `E_j` = `E_{j−1}.replace(old_j, new_j, 1)`（`E_0` = `md`、`E` = `E_4`）として計算する。あわせて、再構築後の `{BASE3}/ocr/final/chap02/` の `chap02_gray300_content_list.json` と `images/` が修正前と同じである（`sha_cl'` = `sha_cl`、`sha_img'` = `sha_img`。§3 の P2）

## 3. 前提

| ID | 内容 | 典拠 |
|---|---|---|
| P1 | 修正前の md の文字数 `L` = 113,272、行数 `R`（改行の個数）= 2,691、SHA-256 = `076af2d85d60f700bde3c129afa5770f518442c66e1b0e057799ccda276e2904` | 調査（2026-12-02。`{BASE3}/ocr/final/chap02/chap02_gray300.md` を Python で `len(text)`・`text.count('\n')`・SHA-256） |
| P2 | `final/chap02/` のコピー元（`build_final.py` の入力）は `{BASE3}/ocr/mineru-full/chap02/run-01-normalized/`（以下 `{NORM}`）。`{NORM}` と `final/chap02/` で、md・`chap02_gray300_content_list.json`・`images/` はいずれも一致する（md はバイト同一、content_list の SHA-256 も同一、`images/` は `diff -r` で一致）。`{NORM}` の content_list の SHA-256 `sha_cl` = `de545b74c03cba035bda7b1361a44c444ec2d157bd34bf88e8843b8972bb4fd3`、文字数 `C` = 374,808。`{NORM}/images/` は 72 ファイル（すべて RGB）、画素数×チャネル数の合計 `I` = 24,808,008、ファイル名の昇順に `{名前} {SHA-256}` を改行で連結した文字列（末尾の改行なし）の SHA-256 `sha_img` = `7e909f929515091cd63bbcc9e7f6631ded5446b67f8e7db1b3e97104577e7ed7`。`build_final.py` は content_list と `images/` を `{NORM}` からバイト単位でコピーし、md 以外の内容を作り変えない | 調査（2026-12-02。`cmp`、`diff -r`、Python で計算。`scripts/build_final.py` を読解） |
| P3 | **修正定義 4 件**（`old_j` → `new_j`）。本体は `{BASE3}/ocr/fixes/chap02.json`（書籍本文を含むためリポジトリ外。`scripts/apply_fixes.py` の入力の書式。SHA-256 = `66af3c9af924c17f7448a468af8263e868a1d1e7a2252356e8a5e237eca2d58b`）。4 件とも、`\framebox {` を `\boxed{` に置き換えた数式 1 行全体（`chap02-001` は修正前の md の 1714 行、`002` は 1809 行、`003` は 1827 行〔`\framebox` 5 個〕、`004` は 2179 行）。各 `old_j` は修正前の md に**ちょうど 1 回**、各 `new_j` は **0 回**現れる。`j` ≠ `k` のどの組でも、`old_k`・`new_k` は `old_j`・`new_j` の部分文字列でない。どの `old_j`・`new_j` も改行を含まない | 調査（2026-12-02。4 件とも計数し、相互の包含を全組で確認。`apply_fixes.validate_fixes` のエラー 0。四角囲みが原本どおりであることを、原本 `page-25_1L`・`page-25_2R`・`page-30_2R` の TIF の切り出しで目視） |
| P4 | 定義の件数 `n` = 4。文字数の増分 `Δ` = −32（`chap02-001` −4・`002` −4・`003` −20・`004` −4）。定義の文字数 `D` = Σ_j( `len(old_j)` + `len(new_j)` ) = 1,178 | 調査（2026-12-02。P3 の 4 件から計算） |
| P5 | 修正前の md を P6 の検査にかけたときの値: エラーの個数 `N_err` = 4、エラーの数式の開始行 `Λ` = {1713, 1808, 1826, 2178}。また、P3 の 4 件の `new_j` をそれぞれ 1 つのブロック数式にした md を P6 の検査にかけるとエラーは 0（`old_j` で同じことをすると 4） | 調査（2026-12-02。P8 の `katex_check.cjs` の複製元で計測） |
| P6 | 検査 `K` は VS Code 同梱の `markdown-math` 拡張（`/usr/share/code/resources/app/extensions/markdown-math/dist/extension.js`。KaTeX 0.16.21。SHA-256 = `e7c5fb92c263e1f4a3a93a1411d7c402e18c83165b650e3f19516b82d0730ecf`）が登録する描画関数で md の各数式を描画し、結果に `katex-error` を含む数式を数える。ブロック数式は行全体が `$$` の行で挟まれた範囲、インライン数式はそれ以外の行の正規表現 `\$([^$\n]+?)\$` の一致。**`K` が検査する数式の範囲は、VS Code のプレビュー（Markdown パーサーに同拡張を組み込んだもの）が数式として描画する範囲と完全には一致しない**: 修正前の md では `K` の規則で 948 件（ブロック 235・インライン 713）、プレビューのパーサーで 944 件で、差は 1371 行の 2 件と 2005・2007 行の各 1 件（いずれも `K` でエラーにならない行。P5）。修正前のエラーの開始行は両方式で同じ 4 行（P5 の `Λ`）で、P3 の 4 件を置き換えた後はどちらもエラー 0 件。対象の 4 件はいずれも行全体が `$$` の行で挟まれたブロック数式で、置き換えの後も両方式で数式として扱われる。本案件の完了判定（§2.2）に `K` を使うのは、この固定した修正前後のデータで両方式の結果が一致することによる | 検査器は feat-028 M1 で実証（同じ SHA-256 の `extension.js`。2026-12-02 に再計算して一致）。プレビューのパーサーとの比較は調査（2026-12-02。`reviews/codex-04.result.md` のレビューで、VS Code 同梱の Markdown パーサーと `markdown-math` を既定設定で組み合わせて計測。`K` の規則の 948 件〔ブロック 235・インライン 713〕は本体が Python で再計数して一致） |
| P7 | 修正の手段は既存の `scripts/apply_fixes.py` と `scripts/build_final.py`。`{BASE3}/ocr/fixes/` に本案件より前からある修正定義は `chap01.json`（feat-028）のみで、`chap02` 用は無い | 調査（2026-12-02） |
| P8 | 検査と計測の手段は、feat-028 の実験コード `docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/katex_check.cjs`（SHA-256 = `8b4caa9827d672d1657efce871ce7bcf6fc3163fa47433ac9d97840751882328`。P6 の `K` を実装）と `docs/issues/feat-028-katex-parse-error-chap01/m2-apply-fixes/measure_s2.py`（SHA-256 = `f61c1772ff02609096cf3a06c205d4bfd553d570c99608abbca9cd7e24be70fe`）を、本案件のマイルストーンフォルダに**同一内容で複製**したもの。複製元はコミット `38132fd` にあり、feat-028 の S1・S2 で動作した | ユーザー確定（2026-12-02「feat-029 のフォルダに複製」）、feat-028 M1・M2 で実証 |

| P9 | `apply_fixes.py` は定義を記載の順に処理し、定義 `j` の処理の直前の md を `m_{j−1}` として、`count(old_j, m_{j−1})` = 1 なら置き換えて applied に数え、`count(old_j, m_{j−1})` = 0 かつ `count(new_j, m_{j−1})` = 1 なら skipped に数える（それ以外はエラー） | 調査（2026-12-02。`scripts/apply_fixes.py` の `apply_fixes` を読解） |

## 4. 現状

- `chap02` は 2026-12-02 より前に `ocr_dir.py --punct-style touten --final` で OCR し、PASS した（76 ページ）。その md を P6 の検査にかけると 4 件がエラーになる（P5）
- 4 件とも原因は `\framebox`（KaTeX の未対応コマンド）で、OCR の認識誤りではない（P3。feat-028 の `chap01` と同じ原因）。OCR の再実行は手段にしない

## 5. 入力の次元

数え方: 文字列は 1 文字 1 成分、画像は 1 画素 1 成分×チャネル数。

| 入力 | 次元（実測） | 典拠 |
|---|---|---|
| `md` | `L` = 113,272 | P1 |
| 修正定義 4 件 | `D` = 1,178 | P4 |
| `{NORM}` の content_list | `C` = 374,808 | P2 |
| `{NORM}/images/` の 72 ファイル | `I` = 24,808,008 | P2 |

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
E                   = E_4（E_0 = md、E_j = E_{j−1}.replace(old_j, new_j, 1)。§2.2）
applied             = |{ j : count(old_j, E_{j−1}) = 1 }|
skipped             = |{ j : count(old_j, E_{j−1}) = 0 かつ count(new_j, E_{j−1}) = 1 }|
applied（再適用）    = |{ j : count(old_j, E) = 1 }|（S1 の出力 md_out に同じ定義を再び適用したときの値の予想。P9）
skipped（再適用）    = |{ j : count(old_j, E) = 0 かつ count(new_j, E) = 1 }|
count(old_j, md')   = count(old_j, E)、count(new_j, md') = count(new_j, E)（j = 1〜4。E では count(old_j, md) − 1 と count(new_j, md) + 1）
N'_err              = N_err − n
Λ'                  = Λ から、修正した n 個の数式の開始行を除いた列（昇順）
sha_cl'             = sha_cl（{NORM} の content_list の SHA-256）
sha_img'            = sha_img（{NORM}/images/ の SHA-256）
```

- **入力**:
  - `L`・`R`・`md` — **ロードマップで固定した定数**（P1）
  - `Δ`・`n`・`old_j`・`new_j` と、`count(old_j, md)` = 1・`count(new_j, md)` = 0・相互の非包含 — **ロードマップで固定した定数**（P3・P4）
  - `N_err`・`Λ` — **ロードマップで固定した定数**（P5）
  - `sha_cl`・`sha_img` — **ロードマップで固定した定数**（P2）
- **予測値**: `L'` = 113,240、`R'` = 2,691、`mismatch` = 0、`applied` = 4・`skipped` = 0、再適用は `applied` = 0・`skipped` = 4、`count(old_j, md')` = 0・`count(new_j, md')` = 1（4 件とも）、`N'_err` = 0、`Λ'` = 空の列、`sha_cl'`・`sha_img'` は P2 の値
- **予測値の導出**: 相互の非包含（P3）により、`E_{j−1}` での `old_j`・`new_j` の出現回数は `md` での回数と同じ（`old_j` が 1、`new_j` が 0）なので、初回はすべての `j` が applied（4）、skipped は 0。置き換えで `old_j` は 1 回減り `new_j` は 1 回増え、ほかの定義の置き換えは互いの出現回数を変えないので、`count(old_j, E)` = 0・`count(new_j, E)` = 1 で、再適用はすべての `j` が skipped（4）、applied は 0。式はすべて S1 の実行前に固定した入力（`md`・修正定義）から計算でき、実測（再適用の件数、`md'` での出現回数）は再構築後に読み戻した `md_out` で取る。`L'` = 113,272 − 32。`R'` は、どの `old_j`・`new_j` も改行を含まない（各定義は数式 1 行全体）ので `R` のまま。`sha_cl'`・`sha_img'` は、`build_final.py` が `{NORM}` の content_list と `images/` を変えずにコピーし（P2）、S1 は `{NORM}` の md 以外を書き換えないことによる
- **外れとみなす幅**: **0**（1 つでも一致しなければ外れ）
- **幅を出した計算**: 置き換え・コピー・検査は決定的な操作で、乱数・外部状態を含まない。P3 で各 `old_j` が修正前の md に 1 回だけ現れ、どの `new_j` も現れず、定義が相互に包含しないことを確認しているため、適用の結果は定義の順によらず一意である。`N'_err` の式は、エラーの数式と修正定義が 1 対 1 に対応し（P3 の 4 行は P5 の 4 つの開始行の次の行）、修正後の数式がエラーにならないこと（P5）による

## 8. マイルストーン一覧と順序

| ID | 名称 | フォルダ | ステージ | 状態 |
|---|---|---|---|---|
| M1 | 修正定義の適用と final の再構築 | `m1-apply-fixes/` | S1 | 完了 |

### M1: 修正定義の適用と final の再構築

- **目的**: 修正定義 4 件を適用して `final/` を再構築し、最終出力 `md'`・`N'_err` を得る
- **依存**: 前提 P1〜P9
- **開始条件**: 本ロードマップが人レビューを通過していること
- **完了条件**: `md'` と `N'_err` が出力され、S1 の想定値（§7）との照合が `experiment_log.md` に記録されていること
- **失敗時の扱い**: 照合が外れたら「ロードマップの改訂（再計画）」に従う

## 9. 改訂履歴

| 版 | 日付 | 内容 |
|---|---|---|
| 第1版 | 2026-12-02 | 作成 |
