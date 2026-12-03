# feat-030 M1 機能設計書: 修正定義の適用と final の再構築

要求は `requirements.md`、案件全体の計画（想定値を含む）は `../roadmap.md` を参照する（本書は再掲しない）。用語は `requirements.md` §1.2 による。

## 1.1 対応要求マッピング

| 要求 ID | 設計セクション |
|---|---|
| FR-001 | §1.4.1、§1.9 |
| FR-002 | §1.10 手順4 |
| FR-003 | §1.10 手順5・6 |
| FR-004 | §1.10 手順7 |
| FR-005 | §1.10 手順8 |

## 1.2 システム構成

| ファイル | 区分 | 担当 |
|---|---|---|
| `docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/katex_check.cjs` | 新設（feat-029 の実験コードの複製。ADR-1） | 検査 `K` |
| `docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/measure_s2.py` | 新設（同上） | S1 の実測値の計測 |
| `docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/experiment_log.md` | Claude Code 本体が新設 | S1 の予測と実測 |
| `scripts/apply_fixes.py`・`scripts/build_final.py` | 既存（変更しない） | 修正の適用、final の再構築 |

`measure_s2.py` のファイル名は複製元のまま変えない（内容を同一に保つため。名前の `s2` は feat-028 のステージ名で、feat-029 と同じく本案件では S1 で使う）。

## 1.3 技術スタック

Python 3.12（uv 環境）と Node.js 18.19.1。新しいライブラリは追加しない（`docs/TECH_STACK.md` は変更しない）。

本書の Python のコマンドはすべて `uv run --no-sync` で実行し、既存の環境をそのまま使う（`uv run` の自動同期によるパッケージのインストールを起こさない。`requirements.md` §1.5）。依存の不足（`ModuleNotFoundError` 等）でコマンドが失敗したら、インストールせずに中断して報告する。

## 1.4 各機能の詳細設計

### 1.4.1 実験コードの複製（FR-001）

1. 次の 2 つのコマンドで複製する

   ```
   cp docs/issues/feat-029-katex-parse-error-chap02/m1-apply-fixes/katex_check.cjs docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/katex_check.cjs
   cp docs/issues/feat-029-katex-parse-error-chap02/m1-apply-fixes/measure_s2.py docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes/measure_s2.py
   ```

2. `sha256sum` で、複製 2 ファイルと複製元 2 ファイルの SHA-256 が `../roadmap.md` P8 の値と一致することを確かめる。一致しなければ中断して報告する

2 本の CLI・処理・出力は feat-028 の設計による（feat-029 の 2 本は feat-028 のものと同一内容の複製）: `katex_check.cjs` は `docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/design.md`、`measure_s2.py` は `docs/issues/feat-028-katex-parse-error-chap01/m2-apply-fixes/design.md` §1.4.1。

## 1.6 ファイル・ディレクトリ設計

- **作業ディレクトリ**: すべてのコマンドはリポジトリのルート（`/home/sakagawa/git/honOCR`）で実行する。リポジトリ内のパスはルートからの相対パス、リポジトリ外のパス（`{BASE3}` 配下、スクラッチパッド、一時ディレクトリ）は絶対パスで渡す
- **リポジトリ内に作るもの**: `{M}/katex_check.cjs`・`{M}/measure_s2.py`（§1.4.1）、`{M}/experiment_log.md`（§1.10 手順3・9）、`tests/results/feat-030_test_result.txt`（§1.9）。`{M}` = `docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes`
- **リポジトリ外で書き換えるもの**（§1.10 だけが行う）: `{NORM}/chap04_gray300.md`（手順4）、`{FINAL}` の 3 つ（手順5）、`{BEFORE}`（手順2 で新設）、スクラッチパッド内の新しいディレクトリ `{SCRATCH}`（手順8）
- **書籍本文を含むもの**（`{FIXES}`、`{BEFORE}`、`{NORM}`・`{FINAL}` の md、`E`）はリポジトリに置かず、`experiment_log.md` にも書かない（§1.10 手順3）

## 1.7 インターフェース定義

| CLI | 入力 | 出力（標準出力） | 終了コード | 仕様の参照先 |
|---|---|---|---|---|
| `node {M}/katex_check.cjs <md> <extension_js>` | md、`{E}` | `{"errors":N,"lines":[...]}`（1 行） | 0: 検査完了、1: 引数不足・読み込み失敗（標準出力は空） | `docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/design.md` |
| `uv run --no-sync python {M}/measure_s2.py --before-md --after-md --norm-md --fixes --content-list --images-dir` | 6 つのパス | `{"L_after":…,"R_after":…,"mismatch":…,"norm_same":…,"old_counts":{…},"new_counts":{…},"sha_cl":"…","sha_img":"…","n_img":…}`（1 行） | 0: 計測完了、1: 読み込み失敗（標準出力は空） | `docs/issues/feat-028-katex-parse-error-chap01/m2-apply-fixes/design.md` §1.4.1 |
| `uv run --no-sync python scripts/apply_fixes.py <md> <fixes> -o <outdir> [--overwrite]` | md、修正定義 | `{名前}: N applied, M skipped` と `total: N applied, M skipped` | 0: 成功、0 以外: 失敗 | `README.md` の `apply_fixes.py` の節 |
| `uv run --no-sync python scripts/build_final.py <normalized_dir> -o <final_dir> --overwrite` | `{NORM}` | `{名前}: md=1 content_list=1 images=N` と `total: 1 built` | 0: 成功、0 以外: 失敗 | `README.md` の `build_final.py` の節 |

## 1.8 ログ・デバッグ設計

ログは出力しない。2 本の出力は標準出力の 1 行の JSON と標準エラーのみ。

## 1.9 テストと動作確認

複製は実験コードであり、`tests/` にテストを置かない（ADR-1）。実装の委任では、§1.4.1 の複製と SHA-256 の確認、次の動作確認、全件テストを行う。**実データ（`/home/sakagawa/work/` 配下）は読まず、実行もしない**（S1 は本体が行う。§1.10）。

`{本フォルダ}` = `{M}`（§1.6）、`{E}` = `/usr/share/code/resources/app/extensions/markdown-math/dist/extension.js`、`{F28}` = `docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check`（動作確認の入力として読むだけで、変更しない）。

| # | コマンド | 期待 |
|---|---|---|
| 1 | `node {本フォルダ}/katex_check.cjs {F28}/fixture_ok.md {E}` | 終了コード 0。標準出力 `{"errors":0,"lines":[]}` |
| 2 | `node {本フォルダ}/katex_check.cjs {F28}/fixture_ng.md {E}` | 終了コード 0。標準出力 `{"errors":3,"lines":[3,7,9]}` |
| 3 | `node {本フォルダ}/katex_check.cjs`（引数なし） | 終了コード 1。標準出力は空 |

`measure_s2.py` は、Python の `tempfile.TemporaryDirectory` の中に次の合成の入力を作って実行する。

- `before.md`: `a old1 b\nold2\n`
- `after.md`・`norm.md`: `a new1 b\nnew2\n`
- `fixes.json`: `{"fixes":[{"id":"x1","reason":"r","old":"old1","new":"new1"},{"id":"x2","reason":"r","old":"old2","new":"new2"}]}`
- `cl.json`: `[]`
- `images/b.jpg`: 内容 `B`、`images/a.jpg`: 内容 `A`

| # | 条件 | 期待 |
|---|---|---|
| 4 | リポジトリのルートで `uv run --no-sync python {本フォルダ}/measure_s2.py --before-md {T}/before.md --after-md {T}/after.md --norm-md {T}/norm.md --fixes {T}/fixes.json --content-list {T}/cl.json --images-dir {T}/images`（`{T}` は一時ディレクトリの絶対パス） | 終了コード 0。`L_after` = 14、`R_after` = 2、`mismatch` = 0、`norm_same` = 1、`old_counts` = `{"x1":0,"x2":0}`、`new_counts` = `{"x1":1,"x2":1}`、`n_img` = 2。`sha_img` は Python で `a.jpg` → `b.jpg` の順に計算した値と一致 |
| 5 | #4 の `--fixes` を `{T}/nope.json`（存在しないパス）に替える | 終了コード 1。標準出力は空 |

`uv run --no-sync pytest -v` を全件実行し、出力を `tests/results/feat-030_test_result.txt` に保存する。

## 1.10 ステージ S1 の実行手順（Claude Code 本体が行う）

実行単位は 1 つ。手順4〜8 が 1 回の実行である。`{E}` は §1.9 と同じ。`{M}` = `docs/issues/feat-030-katex-parse-error-chap04/m1-apply-fixes`。

1. **事前確認**（`{BASE3}` 配下〔`{NORM}`・`{FINAL}`・`{FIXES}`〕とリポジトリのファイルに書き込まない。`uv` が自身のキャッシュを初期化することはこの対象に含めない）: 次がすべて成り立つことを確認する。1 項目でも成り立たない、または確認できない（コマンドが終了コード 0 以外で終わった場合を含む）ときは、理由によらず同じ扱いとする: 何も書き換えずに止まり、該当した項目名、取得できた値または終了コード、本文を含まない要約を案件 `README.md` の実施記録に書いて、ユーザーに報告する。どの再検討（「ロードマップの改訂（再計画）」）に進むかはユーザーが決める（feat-029 のユーザー決定 2026-12-02 と同じ扱い）
   - `{FINAL}/chap04_gray300.md` の SHA-256 が `../roadmap.md` P1 と一致し、`{NORM}/chap04_gray300.md` とバイト同一である
   - `{FIXES}` の SHA-256 が P3 と一致する
   - `{NORM}/chap04_gray300_content_list.json` と `{FINAL}/chap04_gray300_content_list.json` の SHA-256 がともに P2 の `sha_cl` と一致する
   - `{E}` の SHA-256 が P6 と一致する
   - `{M}/katex_check.cjs`・`{M}/measure_s2.py` の SHA-256 が P8 と一致する
   - `{FINAL}/images` と `{NORM}/images` が `diff -r` で一致する
   - 次のコマンド（対象のデータは読み取りのみ）の出力の `sha_cl` が P2 の `sha_cl`、`sha_img` が P2 の `sha_img`、`n_img` が 73 である（ほかのキーは使わない）

     ```
     uv run --no-sync python {M}/measure_s2.py \
       --before-md "{NORM}/chap04_gray300.md" --after-md "{NORM}/chap04_gray300.md" \
       --norm-md "{NORM}/chap04_gray300.md" --fixes "{FIXES}" \
       --content-list "{NORM}/chap04_gray300_content_list.json" --images-dir "{NORM}/images"
     ```

   - `{BEFORE}` が存在しない
2. **退避**: `mkdir -p "{BEFORE}"`、`cp -a "{FINAL}" "{BEFORE}/final_chap04"`、`cp -a "{NORM}/chap04_gray300.md" "{BEFORE}/norm_chap04_gray300.md"` を行い、次をすべて確かめる: 3 つのコマンドの終了コードが 0、`diff -r "{FINAL}" "{BEFORE}/final_chap04"` が差分なし、`{BEFORE}/norm_chap04_gray300.md` と `{BEFORE}/final_chap04/chap04_gray300.md` の SHA-256 が P1 と一致、次のコマンド（対象のデータは読み取りのみ）の出力の `sha_cl`・`sha_img`・`n_img` が P2 の `sha_cl`・`sha_img`・73 と一致。

   ```
   uv run --no-sync python {M}/measure_s2.py \
     --before-md "{BEFORE}/final_chap04/chap04_gray300.md" --after-md "{BEFORE}/final_chap04/chap04_gray300.md" \
     --norm-md "{BEFORE}/final_chap04/chap04_gray300.md" --fixes "{FIXES}" \
     --content-list "{BEFORE}/final_chap04/chap04_gray300_content_list.json" --images-dir "{BEFORE}/final_chap04/images"
   ```

   1 つでも成り立たなければ手順3 以降に進まず（`{NORM}`・`{FINAL}` は書き換えていない）、事実を案件 `README.md` の実施記録に書いて、「ロードマップの改訂（再計画）」の「設計書どおりに実行できない」に従う
3. **予測の記録**: `../roadmap.md` §7 S1 の式に入力を代入した予測を `{M}/experiment_log.md` に記録し、同ファイルだけをコミットする（`CLAUDE.md`「git 操作の実行方法」の予測記録の例外。メッセージは `feat-030: M1 S1（修正定義の適用と final の再構築） の予測を記録`）。記録するのは `../roadmap.md` §7 S1 の「予測値」に挙げた照合項目の値（数値、ハッシュ、空の列）と、代入した入力の値（数値・ハッシュ）とその出所（前提の番号）に限る。md の本文、`old_j`・`new_j` の文字列、`E` は、計算にだけ使い、記録しない
4. **適用**:

   ```
   uv run --no-sync python scripts/apply_fixes.py "{NORM}/chap04_gray300.md" "{FIXES}" -o "{NORM}" --overwrite
   ```

5. **final の再構築**:

   ```
   uv run --no-sync python scripts/build_final.py "{NORM}" -o "{FINAL}" --overwrite
   ```

6. **計測**（`md_out` の値）:

   ```
   uv run --no-sync python {M}/measure_s2.py \
     --before-md "{BEFORE}/norm_chap04_gray300.md" --after-md "{FINAL}/chap04_gray300.md" \
     --norm-md "{NORM}/chap04_gray300.md" --fixes "{FIXES}" \
     --content-list "{FINAL}/chap04_gray300_content_list.json" --images-dir "{FINAL}/images"
   ```

   出力の対応: `L_after` → `L'`、`R_after` → `R'`、`mismatch` → `mismatch(md', E)`（`E` は修正前の md に定義の順で置き換えた文字列で、`../roadmap.md` §2.2 の計算と同じ）、`norm_same` → 実行成立の確認（`{FINAL}` の md が `{NORM}` の md とバイト同一であること。「失敗時の扱い」）、`old_counts`・`new_counts` → `count(old_j, md')`・`count(new_j, md')`、`sha_cl` → `sha_cl'`、`sha_img` → `sha_img'`

7. **検査**:

   ```
   node {M}/katex_check.cjs "{FINAL}/chap04_gray300.md" "{E}"
   ```

   出力の対応: `errors` → `N'_err`、`lines` → `Λ'`

8. **再適用**: `{SCRATCH}` は Claude Code のセッションのスクラッチパッド内の新しいディレクトリとする。

   ```
   uv run --no-sync python scripts/apply_fixes.py "{FINAL}/chap04_gray300.md" "{FIXES}" -o "{SCRATCH}"
   ```

9. **照合**: 手順4〜8 の実測（手順4・8 は標準出力の `applied`・`skipped`）を `{M}/experiment_log.md` に記録し、`../roadmap.md` §7 S1 の「予測値」の照合項目（手順4 の `applied`・`skipped` を含む）ごとに、予測値・実測値・差（ハッシュと集合は一致／不一致）を表にして同ファイルに記録する。1 項目でも想定値の幅を外れたら「失敗時の扱い」に従う

### 失敗時の扱い

エージェントは復元を行わない（feat-029 のユーザー決定 2026-12-02 と同じ扱い）。

手順4 または手順5 の終了コードが 0 以外のとき、または手順6 の `norm_same` が 1 でないとき（`build_final.py` が `{NORM}` の md をそのまま写していない）は、再実行せず、`{NORM}`・`{FINAL}`・`{BEFORE}` のどれにも書き込まず（移動・コピー・削除をしない）、その時点で止まる。失敗した手順の番号・終了コード・本文を含まないエラーの要約を `{M}/experiment_log.md` に記録し（標準エラーの原文の扱いは次の段落と同じ）、ユーザーに報告する。`{NORM}` と `{FINAL}` を修正前の状態に戻すか、どう戻すかはユーザーの指示による。戻すための材料として、手順2 で P1・P2 の固定値と照合した `{BEFORE}` が残っている。そのうえで「ロードマップの改訂（再計画）」の「設計書どおりに実行できない」に従う。

手順6〜8 のコマンドの終了コードが 0 以外のときは、`{NORM}`・`{FINAL}` に書き込まず、取得済みの値（数値・ハッシュ）と、失敗した手順の番号・終了コード・本文を含まないエラーの要約（例: 「apply_fixes.py が old not found を報告」）を `{M}/experiment_log.md` に記録し（標準エラーの原文は修正定義の本文を含みうるため、記録する場合は `{SCRATCH}` に `stderr_step{N}.txt` として置き、リポジトリに入れない）、照合未完了として「ロードマップの改訂（再計画）」の「設計書どおりに実行できない」に従う。

手順4〜8 の実測（手順4・8 の `applied`・`skipped`、手順6・7 の値）が想定値の幅を外れたときは、`{NORM}`・`{FINAL}` に書き込まず、値を `{M}/experiment_log.md` に記録して「ロードマップの改訂（再計画）」に従う。

## 1.11 ADR

- **ADR-1: 2 本は本案件の実験コードとして複製する。** 判定: 本案件の S1 の照合でしか使わない（`CLAUDE.md`「ドキュメント作成ルール」の判定）。feat-029 の案件フォルダのファイルを直接使うと、案件の終了後も使うことになり同判定に反するため、本フォルダに複製する（feat-029 のユーザー選択 2026-12-02「feat-029 のフォルダに複製」と同じ方式。`../roadmap.md` P8）。却下案: `scripts/` に昇格させる（そのためのステージが増え、案件が大きくなる）、feat-029 のものを参照する（上の判定に反する）
- **ADR-2: 修正前の状態は `{BEFORE}` に残す。** `E` の計算と、失敗時にユーザーの指示で戻すための材料に使う。書籍本文を含むためリポジトリに置かず、案件の完了後も `{BASE3}/ocr/collation/` に残す。却下案: 再適用で `old` に戻す（`apply_fixes.py` に逆適用の機能が無いため）
- **ADR-3: 適用先は `{NORM}` とし、`{FINAL}` は `build_final.py` で作る。** 既存の手順（feat-023・feat-028・feat-029）と同じであり、`final` を直接編集しない
