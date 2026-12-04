# feat-031 M1 機能設計書: 断片判定の規則の実装と chap01〜04 の作り直し

要求は `requirements.md`、案件全体の計画（想定値を含む）は `../roadmap.md` を参照する（本書は再掲しない）。用語は `requirements.md` §1.2 による。

## 1.1 対応要求マッピング

| 要求 ID | 設計セクション |
|---|---|
| FR-001 | §1.4.1、§1.9 |
| FR-002 | §1.4.2、§1.4.3、§1.9 |
| FR-003 | §1.10 手順4〜8 |
| FR-004 | §1.10 手順9 |

## 1.2 システム構成

| ファイル | 区分 | 担当 |
|---|---|---|
| `scripts/insert_footnotes.py` | 既存（`assemble_notes` を変更。ADR-1） | 入れ子の断片の除去 |
| `tests/test_insert_footnotes.py` | 既存（テストを 5 件追加） | FR-001 のテスト |
| `{M}/katex_check.cjs` | 新設（feat-030 の実験コードの複製。ADR-2） | 検査 `K` |
| `{M}/measure_s1.py` | 新設（実験コード。ADR-2） | S1 の実測値の計測 |
| `{M}/experiment_log.md` | Claude Code 本体が新設 | S1 の予測と実測 |
| `scripts/normalize_punct.py`・`scripts/html_table_to_md.py`・`scripts/apply_fixes.py`・`scripts/build_final.py` | 既存（変更しない） | 正規化、表の変換、修正の適用、final の再構築 |

`{M}` = `docs/issues/feat-031-footnote-nested-fragments/m1-rebuild-footnotes`。

## 1.3 技術スタック

Python 3.12（uv 環境）と Node.js 18.19.1。新しいライブラリは追加しない（`docs/TECH_STACK.md` は変更しない）。本書の Python のコマンドはすべて `uv run --no-sync` で実行し、既存の環境をそのまま使う。依存の不足（`ModuleNotFoundError` 等）でコマンドが失敗したら、インストールせずに中断して報告する。

## 1.4 各機能の詳細設計

### 1.4.1 入れ子の断片の除去（FR-001）

`scripts/insert_footnotes.py` の `assemble_notes` を次のとおり変える。ほかの関数・定数・CLI は変えない。

1. ブロックを `items` に詰める処理で、元のブロックの bbox が「要素がちょうど 4 個の list」（`isinstance(bbox, list) and len(bbox) == 4`）かどうかを各要素に記録する（例: `{"text": …, "bbox": …, "has_bbox": True/False}`）。bbox が無効なときに `[0, 0, 0, 0]` を入れる既存の処理は残す（読み順の並べ替えに使うため）
2. 既存の断片判定のループ（比較キーの包含で `is_fragment[i]` を立てるループ）の直後に、次の判定を足す: `i` = 0〜`n`−1 について、`has_bbox` が真の `i` と、`i` ≠ `j` かつ `has_bbox` が真の `j` の組で、`bj[0] <= bi[0]`・`bj[1] <= bi[1]`・`bi[2] <= bj[2]`・`bi[3] <= bj[3]`（`bi`・`bj` は `items[i]`・`items[j]` の bbox）かつ `area(bj) > area(bi)`（`area(b)` = `(b[2] − b[0]) * (b[3] − b[1])`）を満たす `j` が 1 つでもあれば、`is_fragment[i]` を真にする
3. 以降の処理（重複キーの除去、並べ替え、番号による連結）は変えない
4. 関数の docstring に、断片が「比較キーの包含」と「bbox の包含（入れ子の断片）」の 2 通りであることを 1〜2 行で書き足す（feat-031 と付記）

この変更は、`{EXP}/insert_footnotes_prototype.py`（`../roadmap.md` P5 の試作。既存の判定ループの直後に 14 行を足したもの）と、bbox が有効なブロックについて同じ判定である。試作は bbox が無効なブロックを `[0, 0, 0, 0]` として判定に含めるが、本実装は判定から外す（`requirements.md` FR-001 の受け入れ基準 3）。線形代数 chap01〜04 の `page_footnote` ブロックの bbox はすべて要素がちょうど 4 個の list なので、両者の出力は同じになる（2026-12-03 に確認）。

### 1.4.2 `katex_check.cjs` の複製

```
cp docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/katex_check.cjs docs/issues/feat-031-footnote-nested-fragments/m1-rebuild-footnotes/katex_check.cjs
```

複製後に `sha256sum` で、複製と複製元の SHA-256 がともに `8b4caa9827d672d1657efce871ce7bcf6fc3163fa47433ac9d97840751882328` であることを確かめる。一致しなければ中断して報告する。CLI・処理・出力は `docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/design.md` による。

### 1.4.3 `measure_s1.py`（新設）

S1 の 1 章分の実測値を計測して標準出力に JSON 1 行で出す。読み取りのみで、ファイルを書かない。

- **引数**（すべて必須）: `--after-md`（`{FINAL_c}` の md）、`--expected-md`（`E_c`）、`--before-md`（退避した修正前の md）、`--norm-md`（`{NORM_c}` の md）、`--content-list`、`--images-dir`
- **処理**: ファイルはすべてバイトで読み、md は UTF-8 で文字列にする
  - `L_after` = `len(after)`、`R_after` = `after.count("\n")`
  - `mismatch_E` = `after` と `expected` が一致しなければ 1、一致すれば 0
  - `st(t)` = `t.split("\n")` のうち、`"> "` で始まる行と、`strip()` が空の行を除いた行のリスト。`mismatch_st` = `st(after)` と `st(before)` が一致しなければ 1、一致すれば 0
  - `Q_after` = `after.split("\n")` のうち `"> "` で始まる行の数
  - `norm_same` = `after` と `norm` が一致すれば 1、しなければ 0
  - `sha_cl` = content_list のバイト列の SHA-256
  - `images-dir` 直下のファイル（ディレクトリは除く）をファイル名の昇順に並べ、`{名前} {SHA-256}` を `"\n"` で連結した文字列（末尾の改行なし）を UTF-8 にした SHA-256 を `sha_img`、ファイル数を `n_img` とする
- **出力**: `{"L_after":…,"R_after":…,"mismatch_E":…,"mismatch_st":…,"Q_after":…,"norm_same":…,"sha_cl":"…","sha_img":"…","n_img":…}`（`json.dumps(…, ensure_ascii=False, separators=(",", ":"))`、キーはこの順）
- **終了コード**: 0 = 計測完了。ファイルの読み込みに失敗したら（`OSError`・`UnicodeDecodeError`）、標準エラーに `failed to read: {例外}` を出して 1 で終わる（標準出力は空）

## 1.6 ファイル・ディレクトリ設計

- **作業ディレクトリ**: すべてのコマンドはリポジトリのルート（`/home/sakagawa/git/honOCR`）で実行する。リポジトリ外のパスは絶対パスで渡す
- **リポジトリ内に作る・変えるもの**: `scripts/insert_footnotes.py`・`tests/test_insert_footnotes.py`（§1.4.1・§1.9）、`{M}/katex_check.cjs`・`{M}/measure_s1.py`（§1.4.2・§1.4.3）、`{M}/experiment_log.md`（§1.10）、`tests/results/feat-031_test_result.txt`（§1.9）
- **リポジトリ外で書き換えるもの**（§1.10 だけが行う）: `{NORM_c}/{c}_gray300.md`、`{FINAL_c}` の 3 つ、`{BEFORE}`（新設）、`{W_c}`（新設）
- **書籍本文を含むもの**（`{RAW_c}`、`{EXP}`、`{FIXES_c}`、`{BEFORE}`、`{W_c}`、`{NORM_c}`・`{FINAL_c}` の md）はリポジトリに置かず、`experiment_log.md` にも本文を書かない

## 1.7 インターフェース定義

| CLI | 入力 | 出力（標準出力） | 終了コード |
|---|---|---|---|
| `uv run --no-sync python scripts/normalize_punct.py <md> <content_list> -o <dir> --punct-style touten` | 生の md と content_list | `{名前}: N replaced` と `total: …`（JIS 外漢字の警告は標準エラー） | 0: 成功 |
| `uv run --no-sync python scripts/html_table_to_md.py <md> -o <dir> --overwrite` | md | 変換の要約 | 0: 成功 |
| `uv run --no-sync python scripts/insert_footnotes.py <md> <content_list> -o <dir> --overwrite` | md、content_list | `{名前}: N inserted, M skipped` と `total: N inserted, M skipped`（警告は標準エラー） | 0: 成功 |
| `uv run --no-sync python scripts/apply_fixes.py <md> <fixes> -o <dir> --overwrite` | md、修正定義 | `{名前}: N applied, M skipped` と `total: …` | 0: 成功 |
| `uv run --no-sync python scripts/build_final.py <normalized_dir> -o <final_dir> --overwrite` | `{NORM_c}` | `{名前}: md=1 content_list=1 images=N` と `total: 1 built` | 0: 成功 |
| `node {M}/katex_check.cjs <md> <extension_js>` | md、`{E}` | `{"errors":N,"lines":[...]}` | 0: 検査完了、1: 失敗 |
| `uv run --no-sync python {M}/measure_s1.py --after-md … --expected-md … --before-md … --norm-md … --content-list … --images-dir …` | 6 つのパス | §1.4.3 の JSON 1 行 | 0: 計測完了、1: 読み込み失敗 |

`{E}` = `/usr/share/code/resources/app/extensions/markdown-math/dist/extension.js`。各スクリプトの仕様は `README.md` の各節による。

## 1.8 ログ・デバッグ設計

ログは出力しない。

## 1.9 テストと動作確認

実装の委任では、§1.4.1 の変更、§1.4.2 の複製、§1.4.3 の新設、次のテストと動作確認、全件テストを行う。**実データ（`/home/sakagawa/work/` 配下）は読まず、実行もしない**（S1 は本体が行う。§1.10）。ただし `{EXP}/insert_footnotes_prototype.py`（コードのみで書籍本文を含まない）は、§1.4.1 の参照として読んでよい。

**追加するテスト**（`tests/test_insert_footnotes.py`。既存のテストは変えない。`assemble_notes` を直接呼ぶ）:

| # | 関数名 | 入力のブロック（`text`, `bbox`） | 期待 |
|---|---|---|---|
| T1 | `test_assemble_nested_fragment_removed` | `("\\*7 復習（47 ページ）。", [0, 0, 100, 20])`、`("(47 ページ)", [10, 5, 30, 15])` | `["\\*7 復習（47 ページ）。"]` |
| T2 | `test_assemble_not_nested_block_kept` | `("\\*7 復習（47 ページ）。", [0, 0, 100, 20])`、`("(47 ページ)", [10, 25, 30, 35])` | `["\\*7 復習（47 ページ）。 (47 ページ)"]` |
| T3 | `test_assemble_invalid_bbox_not_nested` | `("\\*7 復習（47 ページ）。", [0, 0, 100, 20])`、bbox キーの無いブロック `("(47 ページ)",)` | `["\\*7 復習（47 ページ）。 (47 ページ)"]` |
| T4 | `test_assemble_same_bbox_not_nested` | `("\\*7 復習（47 ページ）。", [0, 0, 100, 20])`、`("(47 ページ)", [0, 0, 100, 20])` | `["\\*7 復習（47 ページ）。 (47 ページ)"]` |
| T5 | `test_assemble_five_element_bbox_not_nested` | `("\\*7 復習（47 ページ）。", [0, 0, 100, 20])`、`("(47 ページ)", [10, 5, 30, 15, 0])` | `["\\*7 復習（47 ページ）。 (47 ページ)"]` |

（T1〜T5 の `(47 ページ)` は半角の括弧、本文側は全角の括弧で、比較キーの包含では断片にならない。T5 は 2 つ目のブロックの bbox が 5 要素で入れ子の判定から外れ、既存の処理どおり先頭 4 要素で並べ替えられて 1 つ目の後に連結される。T3 は 2 つ目のブロックの bbox が無効で `[0, 0, 0, 0]` として並べ替えられ、1 つ目と並べ替えのキーが同じになるため、入力の順のまま連結される）

**`katex_check.cjs` の動作確認**（`{F28}` = `docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check`。読むだけ）:

| # | コマンド | 期待 |
|---|---|---|
| 1 | `node {M}/katex_check.cjs {F28}/fixture_ok.md {E}` | 終了コード 0。標準出力 `{"errors":0,"lines":[]}` |
| 2 | `node {M}/katex_check.cjs {F28}/fixture_ng.md {E}` | 終了コード 0。標準出力 `{"errors":3,"lines":[3,7,9]}` |

**`measure_s1.py` の動作確認**: Python の `tempfile.TemporaryDirectory` の中に次を作って実行する（`{T}` はその絶対パス）。

- `after.md`・`expected.md`・`norm.md`: `"a\n\n> 1 x\n\nb\n"`
- `before.md`: `"a\n\n> 1 x y\n\n> 2 z\n\nb\n"`
- `cl.json`: `[]`
- `images/b.jpg`: 内容 `B`、`images/a.jpg`: 内容 `A`

| # | 条件 | 期待 |
|---|---|---|
| 3 | `uv run --no-sync python {M}/measure_s1.py --after-md {T}/after.md --expected-md {T}/expected.md --before-md {T}/before.md --norm-md {T}/norm.md --content-list {T}/cl.json --images-dir {T}/images` | 終了コード 0。`L_after` = 12、`R_after` = 5、`mismatch_E` = 0、`mismatch_st` = 0、`Q_after` = 1、`norm_same` = 1、`n_img` = 2。`sha_cl` は `[]` の SHA-256、`sha_img` は Python で `a.jpg` → `b.jpg` の順に計算した値と一致 |
| 4 | #3 の `--expected-md` を `{T}/before.md` に替える | 終了コード 0。`mismatch_E` = 1（ほかは #3 と同じ） |
| 5 | #3 の `--before-md` を、内容 `"a\n\n> 1 x\n\nc\n"` のファイルに替える | 終了コード 0。`mismatch_st` = 1 |
| 6 | #3 の `--content-list` を存在しないパスに替える | 終了コード 1。標準出力は空 |

`uv run --no-sync pytest -v` を全件実行し、出力を `tests/results/feat-031_test_result.txt` に保存する（既存 346 件＋ T1〜T5 の 351 件がすべて成功すること）。

## 1.10 ステージ S1 の実行手順（Claude Code 本体が行う）

実行単位は章ごとの 4 つ（chap01 → chap02 → chap03 → chap04 の順）。手順4〜9 が 1 回の実行である。手順1・2 は 4 章分をまとめて最初に 1 回行う。

1. **事前確認**（`{BASE3}` 配下とリポジトリのファイルに書き込まない）: 4 章すべてについて次が成り立つことを確認する。1 項目でも成り立たない、または確認できない（コマンドが終了コード 0 以外で終わった場合を含む）ときは、理由によらず、何も書き換えずに止まり、該当した項目名、取得できた値または終了コード、本文を含まない要約を案件 `README.md` の実施記録に書いて、ユーザーに報告する。どの再検討に進むかはユーザーが決める（feat-029 のユーザー決定 2026-12-02 と同じ扱い）
   - `{FINAL_c}/{c}_gray300.md` の SHA-256 が `../roadmap.md` P2 の `M_c` の値と一致し、`diff -r {FINAL_c} {NORM_c}` が差分なし
   - `{NORM_c}` の content_list の SHA-256 が P2 の `sha_cl_c` と一致
   - `{RAW_c}` の md と content_list の文字数（Python の `len`）が P1 の `A_c`・`C_c` と一致
   - `{FIXES_c}` の SHA-256 が P4 と一致（chap03 は `{FIXES_c}` が存在しない）
   - `{EXP}/E_{c}_gray300.md` の SHA-256 が P5 と一致
   - `{E}` の SHA-256 が P7 と一致、`{M}/katex_check.cjs` の SHA-256 が §1.4.2 の値と一致
   - 次のコマンドの出力の `sha_img`・`n_img` が P2 の `sha_img_c`・ファイル数と一致（ほかのキーは使わない）

     ```
     uv run --no-sync python {M}/measure_s1.py --after-md "{NORM_c}/{c}_gray300.md" --expected-md "{EXP}/E_{c}_gray300.md" \
       --before-md "{NORM_c}/{c}_gray300.md" --norm-md "{NORM_c}/{c}_gray300.md" \
       --content-list "{NORM_c}/{c}_gray300_content_list.json" --images-dir "{NORM_c}/images"
     ```

   - `{BEFORE}` が存在しない
   - あわせて、実装後の `scripts/insert_footnotes.py` の SHA-256 を記録する（照合には使わない）
2. **退避**: 4 章それぞれについて `mkdir -p "{BEFORE}"`、`cp -a "{FINAL_c}" "{BEFORE}/final_{c}"`、`cp -a "{NORM_c}/{c}_gray300.md" "{BEFORE}/norm_{c}_gray300.md"` を行い、終了コードがすべて 0、`diff -r "{FINAL_c}" "{BEFORE}/final_{c}"` が差分なし、`{BEFORE}/norm_{c}_gray300.md` の SHA-256 が P2 の `M_c` と一致することを確かめる。1 つでも成り立たなければ手順3 以降に進まず、事実を案件 `README.md` の実施記録に書いて「ロードマップの改訂（再計画）」の「設計書どおりに実行できない」に従う

以下、章 `c` ごとに手順3〜10 を行う。

3. **予測の記録**: `../roadmap.md` §7 S1 の式に章 `c` の入力を代入した予測を `{M}/experiment_log.md` に記録し、同ファイルだけをコミットする（`CLAUDE.md`「git 操作の実行方法」の予測記録の例外。メッセージは `feat-031: M1 S1（{c} の作り直し） の予測を記録`）。記録するのは §7 S1 の照合項目の値（数値・ハッシュ）と、代入した入力の値とその出所（前提の番号）に限る。md の本文は記録しない
4. **作り直し**（`{W_c}` = スクラッチパッド内の新しいディレクトリ `feat031/{c}`。存在したら中断）: 次の 4 つを順に実行する（`{n}` = `{c}_gray300`。chap03 は 4 つ目を行わない）

   ```
   uv run --no-sync python scripts/normalize_punct.py "{RAW_c}/{n}.md" "{RAW_c}/{n}_content_list.json" -o "{W_c}" --punct-style touten
   uv run --no-sync python scripts/html_table_to_md.py "{W_c}/{n}.md" -o "{W_c}" --overwrite
   uv run --no-sync python scripts/insert_footnotes.py "{W_c}/{n}.md" "{W_c}/{n}_content_list.json" -o "{W_c}" --overwrite
   uv run --no-sync python scripts/apply_fixes.py "{W_c}/{n}.md" "{FIXES_c}" -o "{W_c}" --overwrite
   ```

   3 つ目の標準出力の `total` 行から挿入件数・スキップ件数、4 つ目から applied・skipped を取る
5. **書き込み前の確認**: `cmp "{W_c}/{n}_content_list.json" "{NORM_c}/{n}_content_list.json"` が一致し、`{W_c}/{n}.md` の SHA-256 が P5 の `E_c` の値と一致すること。成り立たなければ `{NORM_c}`・`{FINAL_c}` に書き込まずに止まり、値を `{M}/experiment_log.md` に記録して「ロードマップの改訂（再計画）」に従う
6. **置き換え**: `cp "{W_c}/{n}.md" "{NORM_c}/{n}.md"`
7. **final の再構築**: `uv run --no-sync python scripts/build_final.py "{NORM_c}" -o "{FINAL_c}" --overwrite`
8. **計測**:

   ```
   uv run --no-sync python {M}/measure_s1.py --after-md "{FINAL_c}/{n}.md" --expected-md "{EXP}/E_{n}.md" \
     --before-md "{BEFORE}/norm_{n}.md" --norm-md "{NORM_c}/{n}.md" \
     --content-list "{FINAL_c}/{n}_content_list.json" --images-dir "{FINAL_c}/images"
   ```

   出力の対応: `L_after` → `L'_c`、`R_after` → `R'_c`、`mismatch_E` → `mismatch(md'_c, E_c)`、`mismatch_st` → `mismatch(st(md'_c), st(M_c))`、`Q_after` → `Q'_c`、`norm_same` → 実行成立の確認（「失敗時の扱い」）、`sha_cl` → `sha_cl'_c`、`sha_img` → `sha_img'_c`
9. **検査**: `node {M}/katex_check.cjs "{FINAL_c}/{n}.md" "{E}"`。`errors` → `N'_err_c`
10. **照合**: 手順4・8・9 の実測を `{M}/experiment_log.md` に記録し、§7 S1 の照合項目ごとに予測値・実測値・差（ハッシュは一致／不一致）を表にして同ファイルに記録する。1 項目でも想定値の幅を外れたら、次の章に進まず「失敗時の扱い」に従う

### 失敗時の扱い

エージェントは復元を行わない（feat-029 のユーザー決定 2026-12-02 と同じ扱い）。

手順4・6・7 のコマンドの終了コードが 0 以外のとき、または手順8 の `norm_same` が 1 でないときは、再実行せず、`{NORM_c}`・`{FINAL_c}`・`{BEFORE}` のどれにもそれ以上書き込まず、その時点で止まる。失敗した手順の番号・終了コード・本文を含まないエラーの要約を `{M}/experiment_log.md` に記録し（標準エラーの原文は本文を含みうるため、記録する場合はスクラッチパッドに置き、リポジトリに入れない）、ユーザーに報告する。修正前の状態に戻すか、どう戻すかはユーザーの指示による（材料は `{BEFORE}`）。そのうえで「ロードマップの改訂（再計画）」の「設計書どおりに実行できない」に従う。

手順8・9 のコマンドの終了コードが 0 以外のときは、それ以上書き込まず、取得済みの値と本文を含まないエラーの要約を記録し、照合未完了として同じく再計画に従う。

実測が想定値の幅を外れたときは、それ以上書き込まず、値を記録して「ロードマップの改訂（再計画）」に従う。

## 1.11 ADR

- **ADR-1: `insert_footnotes.py` の変更はプロダクトコードとする。** 判定: 案件の後も `ocr_dir.py` の脚注挿入で他の書籍・他の章に使う（`CLAUDE.md`「ドキュメント作成ルール」の判定）。却下案: 本案件だけの実験コードとして別スクリプトで作り直す（今後の OCR で同じ断片が残る）
- **ADR-2: `katex_check.cjs`・`measure_s1.py` は本案件の実験コードとする。** 判定: 本案件の S1 の照合でしか使わない。`katex_check.cjs` は feat-029・030 と同じく複製する。`measure_s1.py` は feat-029 の `measure_s2.py` と計測項目が違う（`E_c` との一致、`st` の一致、脚注の行数）ため新設する。却下案: `measure_s2.py` を複製して改造する（複製と内容が違うものを同じ名前で置くことになる）
- **ADR-3: 作り直しは作業ディレクトリで行い、`{NORM_c}` には md だけを書く。** content_list と `images/` は作り直さない（P3・P8）。MinerU とカラー再切出の再実行を避けるため、`ocr_dir.py` は使わない
- **ADR-4: 実行単位は章ごととし、章ごとに予測を記録する。** `CLAUDE.md` 機能追加フローのステップ6（複数の実行の予測をまとめて先に書かない）による
