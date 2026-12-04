# codex-05 結果

- **日付**: 2026-12-03
- **対象ファイル**: `docs/issues/feat-031-footnote-nested-fragments/m1-rebuild-footnotes/requirements.md`、`docs/issues/feat-031-footnote-nested-fragments/m1-rebuild-footnotes/design.md`（関連: `roadmap.md`）
- **ストリーム**: `rev-honocr-feat-031`
- **依頼種別**: A: 初回レビュー
- **直前に `/new` を送ったか**: Yes（新しいレビュー単位の開始のため）
- **ゲート状態**: 未実施
- **指摘数**: 高0 / 中1 / 低0
- **収束判定**: 未収束（次: B）
- **トークン実測**: total 357,415（input 355,786 / cached 280,064 / output 1,629）。`~/.codex/sessions/2026/12/03/rollout-2026-12-03T16-44-57-01a23add-17ef-7981-8e34-e1e29080142a.jsonl`

## 依頼文

docs/REVIEW_CRITERIA.md の基準に従い、以下のドキュメントをレビューせよ: docs/issues/feat-031-footnote-nested-fragments/m1-rebuild-footnotes/requirements.md と docs/issues/feat-031-footnote-nested-fragments/m1-rebuild-footnotes/design.md 。関連ドキュメントとして docs/issues/feat-031-footnote-nested-fragments/roadmap.md を参照し、ロードマップの目的・完了条件との整合も確認せよ。

## 結果

• [AGENTS.md適用]

指摘は 中1件です。

- 中：bbox の有効条件が要求・ロードマップと矛盾しています — design.md:37
  設計は「長さ4以上の list」を包含判定に使いますが、要求 FR-001 の受け入れ基準3とロードマップ P5 は「4要素の list」に限定しています。設計どおりでは、5要素以上の bbox も除去対象・包含元となり、要求上は保持する脚注を削除し得ます。
  修正提案： 新設する has_bbox は isinstance(bbox, list) and len(bbox) == 4 としてください。読み順用の既存処理は維持し、5要素の bbox が除去対象にも包含元にもならないテストを追加してください。

案件フォルダの文書構成・配置は feat のステップ5に適合しています。上記以外に、対象文書の必須構成やロードマップの目的・完了条件との整合について、重大な問題は見つかりませんでした。

## 対応

全件反映。`design.md` §1.4.1 の `has_bbox` を `isinstance(bbox, list) and len(bbox) == 4` に変更し、§1.9 に 5 要素の bbox のテスト T5 を追加（追加テストは 5 件、全件 351 件）。線形代数 chap01〜04 の `page_footnote` ブロックの bbox はすべて 4 要素であることを確認し、§1.4.1 の記述をそれに合わせた。
