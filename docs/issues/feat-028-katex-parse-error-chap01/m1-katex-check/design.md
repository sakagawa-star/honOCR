# feat-028 M1 機能設計書: KaTeX 検査スクリプトの単体疎通

要求は `requirements.md`、案件全体の計画（想定値を含む）は `../roadmap.md` を参照する（本書は再掲しない）。用語は `requirements.md` §1.2 による。

## 1.1 対応要求マッピング

| 要求 ID | 設計セクション |
|---|---|
| FR-001 | §1.4.1、§1.9 |
| FR-002 | §1.4.2 |

## 1.2 システム構成

| ファイル（`docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/` 配下） | 区分 | 担当 |
|---|---|---|
| `katex_check.cjs` | 新設（ジョブスクリプト。ADR-1） | 検査（FR-001・FR-002） |
| `fixture_ok.md` | 新設（動作確認用） | エラーの数式を含まない Markdown |
| `fixture_ng.md` | 新設（動作確認用） | エラーの数式を含む Markdown |
| `experiment_log.md` | Claude Code 本体が新設 | S1 の予測と実測 |

- 呼び出し方向: `katex_check.cjs` → VS Code の `extension.js`（`require`）。逆方向の呼び出しは無い

## 1.3 技術スタック

Node.js 18.19.1（`/usr/bin/node`）。標準モジュール `fs`・`module` のみ使う。新しいライブラリは追加しない（`docs/TECH_STACK.md` は変更しない）。

## 1.4 各機能の詳細設計

### 1.4.1 検査の処理（FR-001）

#### CLI

```
node docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/katex_check.cjs <md> <extension_js>
```

| 引数 | 型 | 説明 |
|---|---|---|
| `md` | パス（位置引数） | 検査する Markdown ファイル（UTF-8） |
| `extension_js` | パス（位置引数） | `markdown-math` 拡張の `dist/extension.js` |

#### 処理手順

1. `process.argv.slice(2)` の個数が 2 でなければ FR-002 のエラーにする
2. `console.warn` を何もしない関数に置き換える（KaTeX の `unicodeTextInMathMode` の警告を出さないため。警告はエラーの数式の判定に使わない）
3. `Module._load` を差し替え、要求が `'vscode'` のとき次の代用オブジェクトを返し、それ以外は元の関数に委ねる
   - `workspace.getConfiguration()` は `{ get: (key, dflt) => dflt }` を返す
   - `workspace.onDidChangeConfiguration()` は `{ dispose() {} }` を返す
   - `commands.executeCommand()` は何もしない
4. `require(extension_js)` を読み込み、`await ext.activate({ subscriptions: [] })` の戻り値を `api` とする
5. 代用の markdown-it オブジェクト `fakeMd` を作り、`api.extendMarkdownIt(fakeMd)` を呼ぶ
   - `fakeMd.use(plugin, options)` は `plugin(fakeMd, options)` を呼んで `fakeMd` を返す
   - `fakeMd.inline.ruler`・`fakeMd.inline.ruler2`・`fakeMd.block.ruler`・`fakeMd.core.ruler` は、メソッド `after`・`before`・`push`・`at` がいずれも何もしないオブジェクト
   - `fakeMd.renderer.rules` は空のオブジェクト（拡張が描画関数を登録する）
6. `rules.math_block` と `rules.math_inline` が関数でなければ FR-002 のエラーにする
7. `md` を UTF-8 で読み、`split('\n')` で行に分ける。行番号は 1 から数える
8. `i` = 0 から行を順に見る
   - `L[i].trim() === '$$'` のとき: `j` = `i + 1` から `L[j].trim() === '$$'` の行または配列の末尾まで進め、`L.slice(i + 1, j).join('\n')` を `rules.math_block([{ content }], 0)` で描画する。結果に `katex-error` を含めば `i + 1` を記録する。`i` を `j` にして次の行へ進む（閉じる `$$` が無いときは末尾までをブロック数式として扱い、走査を終える）
   - それ以外のとき: `L[i].matchAll(/\$([^$\n]+?)\$/g)` の各一致の第 1 グループを `rules.math_inline([{ content }], 0)` で描画する。結果に `katex-error` を含めば `i + 1` を記録する（同じ行に 2 個あれば 2 回記録する）
9. 記録した行番号を昇順に並べ、標準出力に次の 1 行を出して終了コード 0 で終わる

```json
{"errors":4,"lines":[2394,2583,2833,2839]}
```

- `errors` は記録の個数（`N_err`）、`lines` は開始行の配列（`Λ_1`）
- エラーの数式があっても終了コードは 0 である（判定は `experiment_log.md` の照合で行う）

#### 境界条件

- 数式が 1 個も無いファイル: `{"errors":0,"lines":[]}`
- 空のファイル: 同上
- ファイルの末尾の行が `$$` で閉じていないとき: 手順 8 のとおり末尾までを 1 個のブロック数式として描画する

### 1.4.2 入力エラーの処理（FR-002）

| エラー | 検出 | 動作 |
|---|---|---|
| 引数の個数が 2 でない | 手順 1 | 標準エラーに `usage: katex_check.cjs <md> <extension_js>` を出し、終了コード 1 |
| Markdown を読めない | 手順 7 の例外 | 標準エラーに `cannot read md: {パス}: {例外のメッセージ}` を出し、終了コード 1 |
| 拡張を読み込めない | 手順 4 の例外 | 標準エラーに `cannot load extension: {パス}: {例外のメッセージ}` を出し、終了コード 1 |
| 描画関数が無い | 手順 6 | 標準エラーに `extension did not register math_block and math_inline` を出し、終了コード 1 |

手順 5 の `extendMarkdownIt` の例外も「拡張を読み込めない」として扱う。標準出力には何も出さない。

## 1.6 ファイル・ディレクトリ設計

`fixture_ok.md` の内容（行番号を含まない）:

```
本文 $x + y$ です。

$$
\boxed{1} + 2
$$
```

`fixture_ng.md` の内容（行番号を含まない。1 行目から）:

```
本文 $x + y$ です。

$$
\framebox {1} + 2
$$

本文 $\framebox {2}$ です。

$$
\text {a ^{83}}
$$
```

## 1.7 インターフェース定義

`katex_check.cjs` はモジュールとして使わない。CLI のみ（§1.4.1）。

## 1.8 ログ・デバッグ設計

ログは出力しない。出力は §1.4.1 の標準出力の 1 行と §1.4.2 の標準エラーのみ。

## 1.9 テストと動作確認

`katex_check.cjs` はジョブスクリプトであり、`tests/` にテストを置かない（ADR-1）。実装の委任では、次の動作確認と全件テストを行う。**実データの `md` は実行しない**（S1 は本体が行う。§1.10）。

`{E}` = `/usr/share/code/resources/app/extensions/markdown-math/dist/extension.js`

| # | コマンドの引数 | 期待 |
|---|---|---|
| 1 | `fixture_ok.md {E}` | 終了コード 0。標準出力 `{"errors":0,"lines":[]}` |
| 2 | `fixture_ng.md {E}` | 終了コード 0。標準出力 `{"errors":3,"lines":[3,7,9]}` |
| 3 | （引数なし） | 終了コード 1。標準出力は空 |
| 4 | `存在しないファイル.md {E}` | 終了コード 1。標準出力は空 |
| 5 | `fixture_ok.md 存在しないファイル.js` | 終了コード 1。標準出力は空 |

コードを `scripts/` に足さないが、「テスト」のルールに従い `uv run pytest -v` を全件実行し、出力を `tests/results/feat-028_test_result.txt` に保存する。

FR-002 の基準 4（拡張が描画関数を登録しない）は、§1.9 の表の対象にしない。実物の拡張では発生せず、S1 の実行で描画関数が登録されることを確認できるため。

## 1.10 ステージ S1 の実行手順（Claude Code 本体が行う）

実行単位は 1 つ（`md` 1 ファイル）。

1. `sha256sum` で `md` と `{E}` の SHA-256 が `../roadmap.md` の P1・P6 と一致することを確認する。一致しなければ実行せず、「ロードマップの改訂（再計画）」の前提が覆った場合に従う
2. `../roadmap.md` §7 S1 の式に入力を代入した予測を `experiment_log.md` に記録し、同ファイルだけをコミットする（`CLAUDE.md`「git 操作の実行方法」の予測記録の例外。メッセージは `feat-028: M1 S1（katex_check.cjs の実行） の予測を記録`）
3. 次を実行する

```
node docs/issues/feat-028-katex-parse-error-chap01/m1-katex-check/katex_check.cjs "{BASE3}/ocr/final/chap01/chap01_gray300.md" "{E}"
```

4. 実測（終了コード・標準出力）を `experiment_log.md` に記録し、予測と照合する
5. `sha256sum` で `md` が P1 のままであることを確認し、`experiment_log.md` に記録する

## 1.11 ADR

- **ADR-1: `katex_check.cjs` はジョブスクリプトとする。** 判定: 使うのは本案件の S1・S2 だけであり、案件の完了後に使う計画が無い（`CLAUDE.md`「ドキュメント作成ルール」の判定）。却下案: `scripts/` に置く（他の書籍で使う要求が無く、VS Code の内部構造に依存するコードを保守対象に増やすため）
- **ADR-2: VS Code 同梱の拡張の描画関数を使う。** ユーザーがエラーを見た環境と同じ描画関数で測れるため。却下案: npm で `katex` を入れる（環境の変更が要り、VS Code と版がずれうる）
- **ADR-3: 代用の `fakeMd` を使い、markdown-it を読み込まない。** VS Code の同梱の markdown-it は単体で読み込む形になっておらず、検査に必要なのは拡張が登録する描画関数だけであるため。数式の切り出しは P6 の規則で行う
