# feat-028 M2 機能設計書: 修正定義の適用と final の再構築

要求は `requirements.md`、案件全体の計画（想定値を含む）は `../roadmap.md` を参照する（本書は再掲しない）。用語は `requirements.md` §1.2 による。

## 1.1 対応要求マッピング

| 要求 ID | 設計セクション |
|---|---|
| FR-001 | §1.10 手順4 |
| FR-002 | §1.10 手順5 |
| FR-003 | §1.10 手順7 |
| FR-004 | §1.10 手順8 |
| FR-005 | §1.4.1、§1.9 |

## 1.2 システム構成

| ファイル | 区分 | 担当 |
|---|---|---|
| `docs/issues/feat-028-katex-parse-error-chap01/m2-apply-fixes/measure_s2.py` | 新設（実験コード。ADR-1） | S2 の実測値の計測（FR-005） |
| `docs/issues/feat-028-katex-parse-error-chap01/m2-apply-fixes/experiment_log.md` | Claude Code 本体が新設 | S2 の予測と実測 |
| `scripts/apply_fixes.py`・`scripts/build_final.py` | 既存（変更しない） | 修正の適用、final の再構築 |
| `docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/katex_check.cjs` | 既存（変更しない） | 検査 `K` |

`measure_s2.py` は他のスクリプトを import しない。

## 1.3 技術スタック

Python 3.12（uv 環境）。標準ライブラリ `argparse`・`hashlib`・`json`・`sys`・`pathlib` のみ使う。新しいライブラリは追加しない（`docs/TECH_STACK.md` は変更しない）。

## 1.4 各機能の詳細設計

### 1.4.1 `measure_s2.py`（FR-005）

#### CLI

```
uv run python docs/issues/feat-028-katex-parse-error-chap01/m2-apply-fixes/measure_s2.py \
  --before-md <path> --after-md <path> --norm-md <path> --fixes <path> --content-list <path> --images-dir <path>
```

6 つの引数はすべて必須のパス。

| 引数 | 内容 |
|---|---|
| `--before-md` | 修正前の md（`md`） |
| `--after-md` | `{FINAL}` の md（`md'`） |
| `--norm-md` | `{NORM}` の md |
| `--fixes` | 修正定義ファイル |
| `--content-list` | `{FINAL}` の content_list |
| `--images-dir` | `{FINAL}/images` |

#### 処理手順

1. `--before-md`・`--after-md`・`--norm-md` を `read_bytes().decode("utf-8")` で読む
2. `--fixes` を UTF-8 の JSON として読み、`fixes` 配列を得る
3. `E` を作る: `E` = 修正前の md とし、配列の順に `E = E.replace(old, new, 1)` を行う
4. 次の値を求める
   - `L_after` = `len(after)`、`R_after` = `after.count("\n")`
   - `mismatch` = `after != E` なら 1、等しければ 0
   - `norm_same` = `after == norm` なら 1、異なれば 0
   - `old_counts` = 各定義の `id` をキーにした `after.count(old)`、`new_counts` = 同じく `after.count(new)`
   - `sha_cl` = `--content-list` の SHA-256（16 進小文字）
   - `sha_img` = `--images-dir` 直下のファイルをファイル名の昇順に並べ、各行 `{名前} {SHA-256}` を改行 `\n` で連結した文字列（末尾の改行なし）を UTF-8 で符号化した SHA-256（`../roadmap.md` P2 の計算と同じ）
   - `n_img` = `--images-dir` 直下のファイル数
5. 次のキーの順に JSON を標準出力へ 1 行で出す（`ensure_ascii=False`。`id` の順は定義の順）。終了コード 0

```json
{"L_after":0,"R_after":0,"mismatch":0,"norm_same":1,"old_counts":{},"new_counts":{},"sha_cl":"","sha_img":"","n_img":0}
```

#### エラーハンドリング

| エラー | 検出 | 動作 |
|---|---|---|
| ファイルを読めない、UTF-8 として不正、JSON として不正、`fixes` キーが無い | `OSError`・`UnicodeDecodeError`・`json.JSONDecodeError`・`KeyError` | 標準エラーに `failed to read: {例外のメッセージ}` を出し、標準出力へ何も出さず、終了コード 1 |

#### 境界条件

- `fixes` が空の配列: `E` = 修正前の md、`old_counts`・`new_counts` は `{}`
- `--images-dir` が空: `n_img` = 0、`sha_img` は空文字列の SHA-256

## 1.8 ログ・デバッグ設計

ログは出力しない。出力は §1.4.1 の標準出力の 1 行と標準エラーのみ。

## 1.9 テストと動作確認

`measure_s2.py` は実験コードであり、`tests/` にテストを置かない（ADR-1）。実装の委任では、次の動作確認と全件テストを行う。**実データ（`/home/sakagawa/work/` 配下）は読まず、実行もしない**（S2 は本体が行う。§1.10）。

Python の `tempfile.TemporaryDirectory` の中に次の合成の入力を作って実行する。

- `before.md`: `a old1 b\nold2\n`
- `after.md`・`norm.md`: `a new1 b\nnew2\n`
- `fixes.json`: `{"fixes":[{"id":"x1","reason":"r","old":"old1","new":"new1"},{"id":"x2","reason":"r","old":"old2","new":"new2"}]}`
- `cl.json`: `[]`
- `images/b.jpg`: 内容 `B`、`images/a.jpg`: 内容 `A`

| # | 条件 | 期待 |
|---|---|---|
| 1 | 上の入力 | 終了コード 0。`L_after` = 14、`R_after` = 2、`mismatch` = 0、`norm_same` = 1、`old_counts` = `{"x1":0,"x2":0}`、`new_counts` = `{"x1":1,"x2":1}`、`n_img` = 2。`sha_img` は Python で `a.jpg` → `b.jpg` の順に計算した値と一致 |
| 2 | `after.md` の末尾に `x` を足す | 終了コード 0。`mismatch` = 1、`norm_same` = 0 |
| 3 | `--fixes` に存在しないパス | 終了コード 1。標準出力は空 |

`uv run pytest -v` を全件実行し、出力を `tests/results/feat-028_test_result.txt` に上書き保存する。

## 1.10 ステージ S2 の実行手順（Claude Code 本体が行う）

実行単位は 1 つ。手順4〜9 が 1 回の実行である。

1. **事前確認**（書き込みなし）: 次がすべて成り立つことを確認する。1 つでも成り立たなければ何も書き換えず、「ロードマップの改訂（再計画）」の前提が覆った場合に従う
   - `{FINAL}/chap01_gray300.md` の SHA-256 が `../roadmap.md` P1 と一致し、`{NORM}/chap01_gray300.md` とバイト同一である
   - `{FIXES}` の SHA-256 が P3 と一致する
   - `{FINAL}/chap01_gray300_content_list.json` の SHA-256 が P2 の `sha_cl` と一致する
   - `/usr/share/code/resources/app/extensions/markdown-math/dist/extension.js` の SHA-256 が P6 と一致する
   - `{FINAL}/images` と `{NORM}/images` が `diff -r` で一致する
   - `{BEFORE}` が存在しない
2. **退避**: `mkdir -p "{BEFORE}"`、`cp -a "{FINAL}" "{BEFORE}/final_chap01"`、`cp -a "{NORM}/chap01_gray300.md" "{BEFORE}/norm_chap01_gray300.md"`
3. **予測の記録**: `../roadmap.md` §7 S2 の式に入力を代入した予測を `experiment_log.md` に記録し、同ファイルだけをコミットする（`CLAUDE.md`「git 操作の実行方法」の予測記録の例外。メッセージは `feat-028: M2 S2（修正定義の適用と final の再構築） の予測を記録`）。`N_err`・`Λ_1` は `../m1-katex-check/experiment_log.md` の実測を代入する
4. **適用**:

   ```
   uv run python scripts/apply_fixes.py "{NORM}/chap01_gray300.md" "{FIXES}" -o "{NORM}" --overwrite
   ```

5. **final の再構築**:

   ```
   uv run python scripts/build_final.py "{NORM}" -o "{FINAL}" --overwrite
   ```

6. **計測**:

   ```
   uv run python docs/issues/feat-028-katex-parse-error-chap01/m2-apply-fixes/measure_s2.py \
     --before-md "{BEFORE}/norm_chap01_gray300.md" --after-md "{FINAL}/chap01_gray300.md" \
     --norm-md "{NORM}/chap01_gray300.md" --fixes "{FIXES}" \
     --content-list "{FINAL}/chap01_gray300_content_list.json" --images-dir "{FINAL}/images"
   ```

7. **検査**: `{E}` = `/usr/share/code/resources/app/extensions/markdown-math/dist/extension.js` として、

   ```
   node docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/katex_check.cjs "{FINAL}/chap01_gray300.md" "{E}"
   ```

8. **再適用**: `{SCRATCH}` は Claude Code のセッションのスクラッチパッド内の新しいディレクトリとする。

   ```
   uv run python scripts/apply_fixes.py "{FINAL}/chap01_gray300.md" "{FIXES}" -o "{SCRATCH}"
   ```

9. **照合**: 手順4〜8 の実測を `experiment_log.md` に記録し、予測と照合する

### 失敗時の復元

手順4 または手順5 の終了コードが 0 以外のときだけ、再実行せずに次を行う。手順1 の不一致では復元しない。

| 失敗した手順 | 復元対象 | コマンド |
|---|---|---|
| 手順4 | `{NORM}` の md | `cp -a "{BEFORE}/norm_chap01_gray300.md" "{NORM}/chap01_gray300.md"` |
| 手順5 | `{NORM}` の md と `{FINAL}` | 上のコマンドに加えて `rm -rf "{FINAL}"`、`cp -a "{BEFORE}/final_chap01" "{FINAL}"` |

復元の後は `sha256sum` で md が P1 と一致することを確認し、「ロードマップの改訂（再計画）」に従う。

手順6〜8 の値が想定値の幅を外れたときは、復元せず、値を `experiment_log.md` に記録して「ロードマップの改訂（再計画）」に従う。

## 1.11 ADR

- **ADR-1: `measure_s2.py` は実験コードとする。** 判定: 本案件の S2 の照合でしか使わない（`CLAUDE.md`「ドキュメント作成ルール」の判定）。却下案: `scripts/` に置く（他で使う計画が無いため）
- **ADR-2: 修正前の状態は `{BEFORE}` に残す。** 復元と `E` の計算に使う。書籍本文を含むためリポジトリに置かず、案件の完了後も `{BASE3}/ocr/collation/` に残す。却下案: 再適用で `old` に戻す（`apply_fixes.py` に逆適用の機能が無いため）
- **ADR-3: 適用先は `{NORM}` とし、`{FINAL}` は `build_final.py` で作る。** 既存の手順（feat-023）と同じであり、`final` を直接編集しない
