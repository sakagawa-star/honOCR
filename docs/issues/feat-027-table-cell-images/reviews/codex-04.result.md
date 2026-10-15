# codex-04: M1 文書の初回レビュー（A）

- **日付**: 2026-10-14
- **対象ファイル**: `docs/issues/feat-027-table-cell-images/m1-copy-cell-images/requirements.md`、`docs/issues/feat-027-table-cell-images/m1-copy-cell-images/design.md`（関連: `roadmap.md`）
- **ストリーム名**: `rev-honocr-feat-027`
- **依頼種別**: **A**（初回レビュー）
- **直前に `/new` を送ったか**: No
- **ゲート状態**: **未実施**（M1 文書のレビュー単位）
- **指摘数**: 高 **1** / 中 **1** / 低 **0**
- **収束判定**: **未収束（次: 全件反映 → B）**
- **トークン実測**: `total_tokens` = 983,759（input 978,549 / cached_input 877,568 / output 5,210 / reasoning 925。codex-03 と同じ会話の累積値）
- **rollout jsonl**: `/home/sakagawa/.codex/sessions/2026/10/14/rollout-2026-10-14T14-13-04-01a138d4-1121-7770-9ece-bc0b1acc7553.jsonl`

## レビュー結果（回収した内容）

[AGENTS.md適用] 高1件・中1件です。レビューは未収束です。

1. **高：M2 に渡す J1 の一覧が計測出力に定義されていない**（design.md:260、design.md:273）
   check 出力は件数・次元・差分だけですが、手順6は「手順5の J1 のファイル名の一覧」をログへ記録するよう要求しています。設計どおりに実装すると、この一覧を取得できません。ロードマップで S2 の入力とする測定値 J1 の引き渡しが成立しません。
   修正案： check の出力に "J1": sorted(J1) を追加し、その一覧と件数・次元を experiment_log.md に記録すると明記してください。
2. **中：文字コード不正の content_list が規定のエラー処理から漏れる**（design.md:86）
   読み込み失敗として OSError・json.JSONDecodeError だけを扱っています。不正な文字コードでは UnicodeDecodeError が発生し、どちらにも該当しません。そのため、FR-002 が要求する入力不正時のエラーメッセージではなく、未処理例外になります。
   修正案： 読み込みを UTF-8 と明記し、UnicodeDecodeError も同じエラー処理に含め、対応テストを追加してください。

文書配置・必須構成、およびコピー対象 B ∖ A、既存図画像の保持、組み込み順序、S1 の予測・照合とロードマップとの対応には、ほかに重大な問題は見つかりませんでした。
