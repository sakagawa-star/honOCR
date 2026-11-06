# feat-028: 線形代数 chap01 の md の数式 4 件の KaTeX ParseError の修正

- **種別**: feat（機能追加フロー。md のデータ修正）
- **ステータス**: **Closed**（2026-11-06 完了。M1・M2 とも完了）
- **起票日**: 2026-11-06
- **起票の指示**: ユーザー（2026-11-06「登録して適用して」「案件として扱って」）
- **対象データ**: `{BASE3}` = `/home/sakagawa/work/プログラミングのための線形代数`（『プログラミングのための線形代数』。2026-11-06 に旧名 `プログラミングのための線形` から改名）

## 1. 概要

### 目的と完了条件

- **目的**: `{BASE3}/ocr/final/chap01/chap01_gray300.md` の数式のうち、VS Code の Markdown プレビュー（同梱の KaTeX）で ParseError になる 4 件を、表示できるようにする
- **完了条件**: 4 件が ParseError にならなくなり、ほかの箇所は変わらないこと

### 対象

| md の行（数式の開始 `$$`） | 原本 | 原因 | 修正 |
|---|---|---|---|
| 2394 | `page-38_2R.tif` | KaTeX が `\framebox` に未対応（原本も四角囲み） | `\boxed` に置き換え |
| 2583 | `page-40_2R.tif` | `\text` の中の `^{83}`（原本は脚注記号 `*83` の上付き） | `\text` の外の上付き `^{*83}` にする |
| 2833 | `page-45_1L.tif` | 2394 と同じ | 2394 と同じ |
| 2839 | `page-45_1L.tif` | 2394 と同じ | 2394 と同じ |

### 範囲外

- Q&A コラムの本文が 1 つの数式ブロックにまとめられているレイアウトの崩れ（2583 行など。エラーではない）
- `chap02` の OCR と、`chap01` の OCR の再実行
- `{BASE3}/ocr/pdf/chap01_gray300.pdf.manifest.json` に残る改名前のパス（本案件の手順は同ファイルを使わない）

## 2. マイルストーン一覧と状態

計画の内容は `roadmap.md` を参照する。

| ID | 名称 | フォルダ | ステージ | 状態 |
|---|---|---|---|---|
| M1 | KaTeX 検査スクリプトの単体疎通 | `m1-katex-check/` | S1 | 完了 |
| M2 | 修正定義の適用と final の再構築 | `m2-apply-fixes/` | S2 | 完了 |

## 3. 実施記録

表は新しい順に並べる（同じ日付の行も、上ほど後に行ったもの）。

| 日付 | 工程 | 結果 | 判定・承認 | 詳細 |
|---|---|---|---|---|
| 2026-11-06 | ステップ8 完了処理 | BACKLOG・CHANGELOG・PROJECT_KNOWLEDGE を更新。レビューストリームを終了 | ユーザー「承認します」 | `docs/CHANGELOG.md` |
| 2026-11-06 | M2 ステップ7 確認 | 修正箇所（2395・2584・2834・2840 行）をユーザーが確認 | ユーザー「確認しましたokです」「承認します」 | `m2-apply-fixes/experiment_log.md` |
| 2026-11-06 | M2 ステップ6 S2 の実行 | `L'` = 148,987、`R'` = 3,043、`mismatch` = 0、適用 4 件・再適用 0 件、`N'_err` = 0、`Λ'` = 空集合、`sha_cl'`・`sha_img'` 不変。予測と一致（差 0）。修正前は `{BASE3}/ocr/collation/feat-028_before` に退避 | ステップ7 の確認へ | `m2-apply-fixes/experiment_log.md` |
| 2026-11-06 | M2 ステップ6 実装 | Sonnet サブエージェントが `measure_s2.py` を作成。動作確認 3 件が期待どおり、想定外事象なし。346 passed | S2 の実行へ | `tests/results/feat-028_test_result.txt` |
| 2026-11-06 | M2 ステップ5 人レビュー | `requirements.md`・`design.md` を承認 | ユーザー「承認します。」 | `m2-apply-fixes/` |
| 2026-11-06 | M2 ステップ5 Codex レビュー | A（ゼロ。codex-06）→ `/new` → C（中1: S2 の事前確認に `extension.js` の SHA-256 の照合が無い。codex-07）→ B（ゼロ。codex-08）で**収束** | 人レビューへ | `reviews/codex-06〜08.result.md` |
| 2026-11-06 | M2 ステップ4 文書作成 | `m2-apply-fixes/requirements.md`・`design.md` を作成 | ステップ5 のレビューへ | `m2-apply-fixes/` |
| 2026-11-06 | M1 ステップ7 確認 | S1 の出力と照合を確認 | ユーザー「承認します」 | `m1-katex-check/experiment_log.md` |
| 2026-11-06 | M1 ステップ6 S1 の実行 | `N_err` = 4、`Λ_1` = {2394, 2583, 2833, 2839}。予測と一致（差 0）。`md` は不変 | ステップ7 の確認へ | `m1-katex-check/experiment_log.md` |
| 2026-11-06 | M1 ステップ6 実装 | Sonnet サブエージェントが `katex_check.cjs`・動作確認用ファイル 2 個を作成。動作確認 5 件が期待どおり、想定外事象なし。346 passed | S1 の実行へ | `tests/results/feat-028_test_result.txt` |
| 2026-11-06 | M1 ステップ5 人レビュー | `requirements.md`・`design.md` を承認 | ユーザー「承認します。実装を開始してください。」 | `m1-katex-check/` |
| 2026-11-06 | M1 ステップ5 Codex レビュー | A（ゼロ。codex-04）→ `/new` → **C**（ゼロ。codex-05）で**収束** | 人レビューへ | `reviews/codex-04・05.result.md` |
| 2026-11-06 | M1 ステップ4 文書作成 | `m1-katex-check/requirements.md`・`design.md` を作成 | ステップ5 のレビューへ | `m1-katex-check/` |
| 2026-11-06 | ステップ3 人レビュー | `roadmap.md` 第1版を承認 | ユーザー「承認します」 | `roadmap.md` |
| 2026-11-06 | ステップ3 Codex レビュー | A（高1・中2: 実在しないファイル名／S1 と S2 の次元が未接続／S1 の出力の次元と式が不一致。codex-01）→ B（ゼロ。codex-02）→ `/new` → **C**（ゼロ。codex-03）で**収束**。反映: ファイル名の訂正、`md`・修正定義を S1 から S2 へ渡す経路の明記、判定に使わない `B_1`・`I_1` の削除 | 人レビューへ | `reviews/codex-01〜03.result.md` |
| 2026-11-06 | ステップ2 調査・計画 | `roadmap.md` 第1版を作成。修正定義 4 件を `{BASE3}/ocr/fixes/chap01.json` に作成（未適用）。4 件とも修正前の md に `old` 1 回・`new` 0 回 | ステップ3 のレビューへ | `roadmap.md` |
| 2026-11-06 | ステップ1 案件作成 | 案件フォルダ・README を作成し、BACKLOG に追加 | ユーザー指示「案件として扱って」 | 本ファイル §1 |
