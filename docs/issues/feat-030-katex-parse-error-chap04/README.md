# feat-030: 線形代数 chap04 の md の数式 1 件の KaTeX ParseError の修正

- **種別**: feat（機能追加フロー。md のデータ修正）
- **ステータス**: **Closed**（2026-12-03 完了。M1 完了）
- **起票日**: 2026-12-03
- **起票の指示**: ユーザー（2026-12-03「chap04のKaTeX エラー、直して。」）
- **対象データ**: `{BASE3}` = `/home/sakagawa/work/プログラミングのための線形代数`（『プログラミングのための線形代数』）

## 1. 概要

### 目的と完了条件

- **目的**: `{BASE3}/ocr/final/chap04/chap04_gray300.md` の数式のうち、VS Code の Markdown プレビュー（同梱の KaTeX）で ParseError になる 1 件を、表示できるようにする
- **完了条件**: 1 件が ParseError にならなくなり、ほかの箇所は変わらないこと

### 範囲外

- `chap04` の OCR の機械確認で報告された事項（content_list の header ブロックの中国語 2 件、HTML 表の変換スキップ 2 件、脚注の挿入スキップ 2 件）
- 対象の行（脚注 \*171）にある、エラーにならない認識誤り（「 を `\lceil` と読んだ箇所、同じ箇条書きが重複して出力された箇所）
- `chap03` の JIS 外漢字「减」2 件
- `chap04` の OCR の再実行

## 2. マイルストーン一覧と状態

計画の内容は `roadmap.md` を参照する。

| ID | 名称 | フォルダ | ステージ | 状態 |
|---|---|---|---|---|
| M1 | 修正定義の適用と final の再構築 | `m1-apply-fixes/` | S1 | 完了 |

## 3. 実施記録

表は新しい順に並べる（同じ日付の行も、上ほど後に行ったもの）。

| 日付 | 工程 | 結果 | 判定・承認 | 詳細 |
|---|---|---|---|---|
| 2026-12-03 | ステップ8 完了処理 | BACKLOG・CHANGELOG・PROJECT_KNOWLEDGE を更新。レビューストリームを終了 | ユーザー「その流れで進めて」 | `docs/CHANGELOG.md` |
| 2026-12-03 | M1 ステップ7 確認 | VS Code のプレビューで 3469 行の数式の表示を確認。脚注 \*148 の末尾に余計な文字が付く問題を指摘され、原因（MinerU の断片の `page_footnote` ブロックが `insert_footnotes.py` で除かれない。chap01〜04 共通）を調査。本案件の範囲外とし、後続案件で扱う | ユーザー「確認した」「その流れで進めて」 | `docs/PROJECT_KNOWLEDGE.md` |
| 2026-12-03 | M1 ステップ6 S1 の実行 | `L'` = 177,481、`R'` = 3,532、`mismatch` = 0、適用 1 件・再適用 0 件（skipped 1）、`N'_err` = 0、`Λ'` = 空の列、`sha_cl'`・`sha_img'` 不変。予測と一致（差 0）。予測は `abead61` で記録。修正前は `{BASE3}/ocr/collation/feat-030_before` に退避 | ステップ7 の確認へ | `m1-apply-fixes/experiment_log.md` |
| 2026-12-03 | M1 ステップ6 実装 | Sonnet サブエージェントが実験コード 2 本を複製（SHA-256 は P8 と一致）。動作確認 5 件が期待どおり、想定外事象なし。346 passed | S1 の実行へ | `tests/results/feat-030_test_result.txt` |
| 2026-12-03 | M1 ステップ6 実装開始 | Sonnet サブエージェントに実験コード 2 本の複製と動作確認を委任 | — | `m1-apply-fixes/design.md` |
| 2026-12-03 | M1 ステップ5 人レビュー | `requirements.md`・`design.md` を承認 | ユーザー「OK, 実装を開始してください」 | `m1-apply-fixes/` |
| 2026-12-03 | M1 ステップ5 Codex レビュー | A（ゼロ。codex-03）→ `/new` → C（ゼロ。codex-04）で**収束** | 人レビューへ | `reviews/codex-03〜04.result.md` |
| 2026-12-03 | M1 ステップ4 文書作成 | `m1-apply-fixes/requirements.md`・`design.md` を作成（feat-029 M1 の文書を本案件の値・複製元に読み替え） | ステップ5 のレビューへ | `m1-apply-fixes/` |
| 2026-12-03 | ステップ3 人レビュー | `roadmap.md` 第1版を承認 | ユーザー「ok, Goです」 | `roadmap.md` |
| 2026-12-03 | ステップ3 Codex レビュー | A（ゼロ。codex-01）→ `/new` → C（ゼロ。codex-02）で**収束** | 人レビューへ | `reviews/codex-01〜02.result.md` |
| 2026-12-03 | ステップ2 調査・計画 | `roadmap.md` 第1版を作成。修正定義 1 件を `{BASE3}/ocr/fixes/chap04.json` に作成（未適用）。修正前の md に `old` 1 回・`new` 0 回。原本 `page-49_2R.tif` の脚注で「…を合わせたメンバー」」の表記を確認。feat-029 の実験コード 2 本は本案件のフォルダに複製して使う（feat-029 と同じ方式） | ステップ3 のレビューへ | `roadmap.md` |
| 2026-12-03 | ステップ1 案件作成 | 案件フォルダ・README を作成し、BACKLOG に追加 | ユーザー指示「chap04のKaTeX エラー、直して。」 | 本ファイル §1 |
