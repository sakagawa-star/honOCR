# feat-031 ロードマップ

- **案件**: feat-031 脚注の断片ブロックが md の脚注の末尾に付く問題の修正
- **版**: 第1版（2026-12-03）
- **状態**: 人レビュー通過（2026-12-03）

## 1. 目標

`scripts/insert_footnotes.py` の断片判定に「同じページの他の脚注ブロックの bbox の内側にあるブロックは断片とする」規則を加え、『プログラミングのための線形代数』chap01〜04 の成果物 md を作り直して、脚注の末尾に付いた断片を取り除く（ユーザー確定 2026-12-03「起票を始めて」、対象範囲は「1」= 線形代数 chap01〜04 のみ）。

- **完了条件**: chap01〜04 の md が、新しい規則で組み立てた脚注を持つ md（§3 P5 の `E_c`）と完全に一致し、脚注以外の行は変わらず、KaTeX のエラーが 0 件のままであること
- 最終出力に対する精度・件数の要求は、上の完了条件のほかに置かない

## 2. 最終出力

章 `c` ∈ {chap01, chap02, chap03, chap04}。

### 2.1 最終出力の変数

| # | 変数 | 形 | 次元 | 式 |
|---|---|---|---|---|
| 1 | `md'_c`（`{BASE3}/ocr/final/{c}/{c}_gray300.md`。4 章で 4 変数） | 文字列 | `L'_c` = `len(md_out_c)`（1 文字 1 成分）。章ごとに書き、足し合わせない | `md'_c` = `md_out_c`（S1 の出力） |
| 2 | `N'_err_c`（`md'_c` の数式のうち KaTeX でエラーになる個数。4 章で 4 変数） | スカラー | 1（章ごと） | `N'_err_c` = `K(md_out_c)`（`K` は P7 の検査。S1 の出力） |

- `md_out_c` は、S1 で `final/` を再構築した後に `{BASE3}/ocr/final/{c}/{c}_gray300.md` から読み戻した文字列（S1 の出力）
- `M_c` は修正前の md（P2）、`E_c` は新しい規則で作り直した md の期待値（P5）

### 2.2 完了条件と変数の対応

- 「新しい規則で組み立てた脚注を持つ md と完全に一致する」: `mismatch(md'_c, E_c)` = 0（`mismatch` は 2 つの文字列が一致しなければ 1、一致すれば 0）
- 「脚注以外の行は変わらない」: `mismatch(st(md'_c), st(M_c))` = 0。`st(t)` は `t` を改行で分けた行のうち、`> ` で始まる行（脚注の行）と空白だけの行を除いた行の列
- 「KaTeX のエラーが 0 件のまま」: `N'_err_c` = 0
- あわせて、再構築後の `final/{c}/` の content_list と `images/` が修正前と同じである（`sha_cl'_c` = `sha_cl_c`、`sha_img'_c` = `sha_img_c`。P2）

## 3. 前提

| ID | 内容 | 典拠 |
|---|---|---|
| P1 | 章ごとの run と、MinerU の生の出力。`{RAW_c}` = `{BASE3}/ocr/mineru-full/{c}/{r_c}/{c}_gray300/hybrid_auto/`、`{NORM_c}` = `{BASE3}/ocr/mineru-full/{c}/{r_c}-normalized/`、`r_c` は chap01 が `run-02`、chap02〜04 が `run-01`。生の md の文字数 `A_c`: chap01 134,064・chap02 103,129・chap03 33,129・chap04 146,924。生の content_list の文字数 `C_c`: chap01 452,555・chap02 374,808・chap03 99,756・chap04 599,273 | 調査（2026-12-03。Python の `len`） |
| P2 | 修正前の状態。`{FINAL_c}` = `{BASE3}/ocr/final/{c}/` は 4 章とも `{NORM_c}` と `diff -r` で一致。修正前の md `M_c` の文字数 `L_c`・改行の個数 `R_c`・SHA-256: chap01 148,987・3,043・`4d1c1c8f9d40e4290581fd2249c10202927950bfbefae02c62e8ad212664f287`、chap02 113,240・2,691・`376c182e2aedb6ce6ec64a4bd203c36e9fabe53670c5c9d3654b5b90b004bc0c`、chap03 34,641・837・`561c6ccff07a9f6c64bb0b6951863a9a072141afcb8920c7148c7516db8d85a6`、chap04 177,481・3,532・`29c383dede9f73b7ad075a2f562da17c88358fbaa10cf7961759f3b051bb1301`。content_list の SHA-256 `sha_cl_c`: chap01 `5d8bd47912aa93289e85694c290cd052e2ff9e3190ecfe9d537bf23b0e0e0d78`、chap02 `de545b74c03cba035bda7b1361a44c444ec2d157bd34bf88e8843b8972bb4fd3`、chap03 `a5cf1f21f3e4a15dbf57f199f23d9cbfa3f4313109448ec58af670bda433d46e`、chap04 `331474a13ecd1040ddbb33da4ee335570adf78b21414053b4a5a00da35918b3c`。`images/` のファイル数・画素数×チャネル数の合計 `I_c`・SHA-256 `sha_img_c`（feat-029 P2 と同じ計算: ファイル名の昇順に `{名前} {SHA-256}` を改行で連結した文字列〔末尾の改行なし〕の SHA-256）: chap01 131・32,720,901・`3e889f6b43e37ed678264592548dc9d87b45bffb8ff41995a8b4a55ba234e4c0`、chap02 72・24,808,008・`7e909f929515091cd63bbcc9e7f6631ded5446b67f8e7db1b3e97104577e7ed7`、chap03 11・3,340,794・`867ea8ee0a68c586c0ec9ff5182b079b1c3f1aa4ea2d330e36e56b7f7dbc63be`、chap04 73・15,927,750・`29d7de3277dffd130d670089d9f5cb279ed89f23a29172cb200891d5b76cc4f4` | 調査（2026-12-03。Python で計算、`diff -r`） |
| P3 | **作り直しの再現性**。`ocr_dir.py` が MinerU の後に行う処理のうち md を作る 4 つ（句読点の正規化〔句読点スタイル touten〕→ HTML 表の変換 → 脚注の挿入 → 修正定義があれば修正の適用。`normalize_punct.py`・`html_table_to_md.py`・`insert_footnotes.py`・`apply_fixes.py`）を、`{RAW_c}` の md と content_list を入力として、修正前の `scripts/`（`insert_footnotes.py` の SHA-256 = `737316c476e8f7b8f712b236cfa77f1d6f6640955ece14420a03d5846c63dda7`）で作業ディレクトリに実行すると、4 章とも md が `M_c` と、content_list が `{NORM_c}` の content_list とバイト同一になる。MinerU とカラー再切出は再実行しない（`images/` は `{NORM_c}` のものを変えずに使う） | 調査（2026-12-03。スクラッチパッドで 4 章とも実行して `cmp` で一致。`scripts/ocr_dir.py` の `process_dir` を読解） |
| P4 | 修正定義 `{FIXES_c}` = `{BASE3}/ocr/fixes/{c}.json`。chap01 4 件（SHA-256 `f7bf46d6028a539418b051e065e2e4d93faba0df89d2a47bfd3d70f7ba7d4c3e`、文字数 `D` = 2,794）、chap02 4 件（`66af3c9af924c17f7448a468af8263e868a1d1e7a2252356e8a5e237eca2d58b`、1,178）、chap03 なし（0）、chap04 1 件（`52d6b237032f7440444f05e6ed82bf1e5407926b2f7dd420d9b524b0a5a3e66b`、113）。chap04 の 1 件（feat-030）は脚注 \*171 の中にあるが、新しい規則の後も適用できる（P5） | 調査（2026-12-03） |
| P5 | **新しい規則と期待値 `E_c`**。規則: 同じページの `page_footnote` ブロックのうち、bbox（4 要素の list のもの）が別のブロックの bbox の内側にあり（`x0`・`y0` が以上、`x1`・`y1` が以下）、かつ面積が真に小さいものを断片として除く（既存の比較キーの包含による判定と併用。どちらかに当たれば断片）。この規則を `insert_footnotes.py` に足した試作（`{BASE3}/ocr/collation/feat-031_expected/insert_footnotes_prototype.py`、SHA-256 = `6bfcf1c71886cb4667a4fd5107ad47e03f34359c5f8ecc44c6d7530490e57d9b`。既存の断片判定のループの直後に 14 行を足しただけ）で P3 の 4 つの処理を実行した md を `E_c` とし、`{BASE3}/ocr/collation/feat-031_expected/E_{c}_gray300.md` に置いた。`E_c` の文字数・改行の個数・SHA-256: chap01 146,755・3,041・`beb7be8e8e21d10ad2145d6a986330ac43de2216012eeefe459b3125a8a9c7df`、chap02 112,522・2,691・`d1b4bb370a9345aa0edf0377f8c915b6a89f1a04fdcd4d4a60d717dbc7cf0135`、chap03 34,614・837・`1fcfb3100c9ba72c49a217825a7960dd49769a9f7fcee6f4a9a437ffeefd9243`、chap04 173,598・3,528・`a8b0c84b7c95a2406008f966ecaf37144c1774d0816c2a5ecbf5cd08422c0b09`。そのときの `insert_footnotes.py` の挿入件数・スキップ件数: chap01 100・0、chap02 77・0、chap03 19・0、chap04 156・2。`apply_fixes.py` の applied・skipped: chap01 4・0、chap02 4・0、chap04 1・0。`E_c` の `> ` で始まる行の数 `Q_c`: chap01 100（`M_c` は 101）、chap02 77（77）、chap03 19（19）、chap04 156（158）。4 章とも `st(E_c)` = `st(M_c)`（§2.2） | 調査（2026-12-03。スクラッチパッドで実行） |
| P6 | **新しい規則で除かれるブロックが重複であること**。既存の判定で除かれず新しい規則で除かれるブロックは chap01 47・chap02 23・chap03 2・chap04 130（計 202）。無作為に抜き出した 16 件はすべて外側のブロックの一部の読み直しだった。202 件の文字の重なり（外側のブロックの文字と共通する文字の割合。`\boldsymbol` 等の命令・括弧・空白を除いて数えた多重集合の比）は 0.6 以上が 179 件、0.8 以上が 145 件。低いもの（0.09〜0.5）も「 を `\Gamma`・`\lceil` と読んだ断片のような短い誤読だった。脚注の行が丸ごと消えるのは 3 件（chap01 \*96、chap04 \*63・\*126）で、いずれも同じ番号の全文の脚注が別に残る重複 | 調査（2026-12-03。計数は Python、抜き出しと消える行は目視） |
| P7 | 検査 `K` は feat-030 P6 と同じ（VS Code 同梱の `markdown-math` 拡張。`extension.js` の SHA-256 = `e7c5fb92c263e1f4a3a93a1411d7c402e18c83165b650e3f19516b82d0730ecf`）。`E_c` を `K` にかけるとエラーは 4 章とも 0。`M_c` も 4 章とも 0 | feat-028・029・030 で実証。`E_c` は調査（2026-12-03。`docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/katex_check.cjs` で計測） |
| P8 | `build_final.py` は `{NORM_c}` の md・content_list・`images/` を `{FINAL_c}` にバイト単位でコピーし、md 以外を作り変えない | feat-029 P2、feat-029・030 の S1 の実測 |
| P9 | `insert_footnotes.py` の変更は今後のすべての書籍の OCR に効く。PRML の final には新しい規則で除かれるブロックが 0 件、確率統計の final には 85 件ある（確率統計は本案件で作り直さない） | 調査（2026-12-03。各書籍の final の content_list で計数） |

## 4. 現状

- 線形代数 chap01〜04 は OCR 済みで、chap01・02・04 は KaTeX エラーを修正済み（feat-028〜030）。4 章とも md の脚注の末尾に断片が付いている（例: chap04 の \*148・\*171）
- 原因は、MinerU が全文の `page_footnote` ブロックの bbox の内側に、読みの違う断片を別のブロックとして出力し、`insert_footnotes.py` の断片判定（比較キーの包含。feat-009・feat-011）がそれを除かないこと（案件 `README.md` §1）

## 5. 入力の次元

数え方: 文字列は 1 文字 1 成分、画像は 1 画素 1 成分×チャネル数。修正定義は、出力に効く `old`・`new` の文字列だけを入力とし（`id`・`reason` は出力に効かない）、`D_c` = Σ_j( `len(old_j)` + `len(new_j)` ) と数える（JSON ファイル全体の文字数ではない。feat-029・030 と同じ数え方）。

| 入力 | 次元（実測） | 典拠 |
|---|---|---|
| 生の md（章ごと） | `A_c`: 134,064 / 103,129 / 33,129 / 146,924 | P1 |
| 生の content_list（章ごと） | `C_c`: 452,555 / 374,808 / 99,756 / 599,273 | P1 |
| 修正定義の `old`・`new`（章ごと） | `D_c`: 2,794 / 1,178 / 0 / 113 | P4 |
| `{NORM_c}/images/`（章ごと） | `I_c`: 32,720,901 / 24,808,008 / 3,340,794 / 15,927,750 | P2 |
| 修正前の md（照合にだけ使う） | `L_c`: 148,987 / 113,240 / 34,641 / 177,481 | P2 |

## 6. ステージ表

| ステージ | 処理単位・単位数 | 単位あたりの入力の次元 → 出力の次元 | 手段 | 決める項 | 結合点 |
|---|---|---|---|---|---|
| S1 | 1 章・4 単位 | `A_c` + `C_c` + `D_c` + `I_c` → 出力ごとに: `md_out_c` `len(E_c)`、`N'_err_c` 1、`final/` の content_list `C_c`、`final/images/` `I_c` | 既存の `normalize_punct.py`・`html_table_to_md.py`・`insert_footnotes.py`（P5 の規則を足す）・`apply_fixes.py`・`build_final.py` | `md_out_c` → 最終出力の変数 1 `md'_c`、`N'_err_c` → 変数 2 | 否 |

- `md_out_c` の次元 `len(E_c)` は、生の md（`A_c` 文字）に正規化・表の変換・脚注の挿入（生の content_list `C_c` 文字から組み立てた脚注）・修正定義（`D_c` 文字）の置き換えを順に施した文字列の長さで、値は P5 の `E_c` の文字数である（4 つの処理の合成は P3。変換は P5 の試作で実測）
- content_list（`C_c` 文字）は正規化で文字数を変えずに作られ（P1・P2 で生と正規化後の文字数が同じ）、`build_final.py` が `{NORM_c}` から変えずにコピーする。`images/`（`I_c` 成分）は作り直さず `{NORM_c}` のものをコピーする（P3・P8）。いずれも最終出力の変数ではなく、§2.2 の照合項目
- **単体疎通のステージを置かない理由**: 手段はすべて既存のスクリプトで、新しいスクリプト・モジュール・外部ツール連携・実行環境を足さない。`insert_footnotes.py` への変更は既存の断片判定に条件を 1 つ足すもので、その動作は試作で 4 章に通して実測し（P5）、実装ではテストで確かめる（手順はマイルストーン文書に置く）

## 7. ステージごとの想定値

### S1（章ごと、`c` = chap01〜04）

```
予想値 = 式（入力値）
L'_c                          = len(E_c)
R'_c                          = E_c.count('\n')
mismatch(md'_c, E_c)          = 0
mismatch(st(md'_c), st(M_c))  = mismatch(st(E_c), st(M_c))
Q'_c（md'_c の `> ` で始まる行の数） = Q_c（E_c の値）
挿入件数・スキップ件数         = P5 の章 c の値
applied・skipped              = P5 の章 c の値（chap03 は修正定義が無く、適用しない）
N'_err_c                      = K(E_c)
sha_cl'_c                     = sha_cl_c
sha_img'_c                    = sha_img_c
```

- **入力**: `E_c`・`len(E_c)`・`E_c.count('\n')`・`Q_c`・件数・`mismatch(st(E_c), st(M_c))` = 0 — **ロードマップで固定した定数**（P5）。`M_c`・`sha_cl_c`・`sha_img_c` — **ロードマップで固定した定数**（P2）。`K(E_c)` = 0 — **ロードマップで固定した定数**（P7）
- **予測値**:

  | 章 | `L'` | `R'` | `mismatch(md', E)` | `mismatch(st)` | `Q'` | 挿入・スキップ | applied・skipped | `N'_err` | `sha_cl'`・`sha_img'` |
  |---|---|---|---|---|---|---|---|---|---|
  | chap01 | 146,755 | 3,041 | 0 | 0 | 100 | 100・0 | 4・0 | 0 | P2 の値 |
  | chap02 | 112,522 | 2,691 | 0 | 0 | 77 | 77・0 | 4・0 | 0 | P2 の値 |
  | chap03 | 34,614 | 837 | 0 | 0 | 19 | 19・0 | （適用しない） | 0 | P2 の値 |
  | chap04 | 173,598 | 3,528 | 0 | 0 | 156 | 156・2 | 1・0 | 0 | P2 の値 |

- **予測値の導出**: P5 の試作と同じ規則を同じ入力に同じ 4 つの処理（P3）で施すので作業ディレクトリの md は `E_c` に一致し、それを `{NORM_c}` の md に置き換えて `build_final.py` でコピーするので `md'_c` = `E_c`（P8）。content_list と `images/` は `{NORM_c}` のものを変えないので P2 の値のまま
- **外れとみなす幅**: **0**（1 つでも一致しなければ外れ）
- **幅を出した計算**: 正規化・表の変換・脚注の組み立て・置き換え・コピーは決定的な処理で、乱数・外部状態を含まない（P3 で修正前のコードが 4 章とも同じ出力をバイト単位で再現した）

## 8. マイルストーン一覧と順序

| ID | 名称 | フォルダ | ステージ | 状態 |
|---|---|---|---|---|
| M1 | 断片判定の規則の実装と chap01〜04 の作り直し | `m1-rebuild-footnotes/` | S1 | 未着手 |

### M1: 断片判定の規則の実装と chap01〜04 の作り直し

- **目的**: `insert_footnotes.py` に P5 の規則を実装し、4 章の md を作り直して `{NORM_c}` の md を置き換え、`final/` を再構築して最終出力 `md'_c`・`N'_err_c` を得る
- **依存**: 前提 P1〜P9
- **開始条件**: 本ロードマップが人レビューを通過していること
- **完了条件**: 4 章の `md'_c`・`N'_err_c` が出力され、S1 の想定値（§7）との照合が `experiment_log.md` に記録されていること
- **失敗時の扱い**: 照合が外れたら「ロードマップの改訂（再計画）」に従う

## 9. 改訂履歴

| 版 | 日付 | 内容 |
|---|---|---|
| 第1版 | 2026-12-03 | 作成 |
