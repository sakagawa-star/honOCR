# feat-027: 表のセル内画像を final の images/ に含める

- **種別**: feat（機能追加フロー。`scripts/` のコード変更）
- **ステータス**: **Closed**（2026-10-15 完了。2026-10-14 起票）
- **起票日**: 2026-10-14
- **起票の指示**: ユーザー（2026-10-14「起票して対応してください」）。bug として依頼されたが、下記「種別」のとおり feat とした（ユーザー回答「どっちでもいい」）
- **対象データ**: `{T}` = `/home/sakagawa/work/マスタリングTCP_IP`（『マスタリングTCP/IP』の数ページをテスト用にスキャンしたもの。git 管理外・リポジトリ外）

## 1. 概要

### 発端

2026-10-14、テスト書籍の 12 ページ（`{T}/out/page-{1..6}_{1L,2R}.tif`）を次のコマンドで処理した（ユーザー承認済み）。

```
uv run python scripts/ocr_dir.py "{T}/out" -o "{T}/ocr" --punct-style touten --final
```

MinerU・正規化・HTML 表変換・脚注挿入・カラー再切出までは完了し、final 構築で次のエラーにより FAIL した。

```
マスタリングTCP_IP: FAIL final 構築失敗: missing images referenced by md: ['5bde0eb75bc844286aecc3a67c50a66f1fb713d91a1cc7fb08de329401ce8035.jpg', '64ac715c74e86364fc5f1210337fd6c0722e97c36150b4c8b28f681274d789d3.jpg', '65d4e5fc138793dc07fdaf661b25212fe9d856a68506eb20f439d9ad2c3737e3.jpg', '7231724280832cd1727d88e366cb5761ae6afabc96d85ba8b841c73083a97c31.jpg', 'c6f1d4c38ee0474a8ec8bbd9bd2ae82d37079e91e61e8b7d955d8ad523621566.jpg'] ...
```

### 原因（調査 2026-10-14）

- MinerU は表（図 1.19、content_list の `type=table`・`page_idx=3`）の `table_body`（HTML）のセル内に、図の部分を切り出した画像を `<img src="images/{hex}.jpg"/>` として **7 枚**埋め込んだ。md 側でもこの表は HTML のまま残り（`html_table_to_md.py` は `<img>` を含むセルを変換せずスキップする）、同じ 7 つの参照を持つ
- 7 枚の画像の実体は MinerU の生の出力 `{T}/ocr/mineru-full/マスタリングTCP_IP/run-01/マスタリングTCP_IP_gray300/hybrid_auto/images/` にある
- `final/` に置かれる画像は、`colorize_images.py` が content_list の `img_path` を持つブロック（図ブロック）だけを原本 TIF から切り出し直したものである。7 枚は `img_path` を持たないため作られず、`build_final.py` の検証2（md の画像参照がすべて `images/` に存在する）で FAIL した
- 7 枚を `images/` に入れると、今度は `build_final.py` の検証3（`images/` のファイル名の集合が content_list の `img_path` の集合と完全に一致する）で FAIL する。現行の要求仕様（feat-012 `requirements.md` FR-003）では、検証2 と検証3 を同時に満たす置き方が無い

### 種別（feat とした理由）

feat-012 の要求仕様書 FR-003 は検証3 で「`images/` = `img_path` の集合」を要求しており、表のセル内画像の扱いはどの要求仕様にも書かれていない。今回の FAIL は仕様どおりの検証が仕様の想定外の入力を弾いたものであり、直すには要求（検証3）自体を変える必要がある。`docs/BUGFIX_STANDARD.md`「適用範囲」の「要求仕様書に該当する記述がない場合（仕様未定義の不具合）は機能追加（feat-XXX）として扱う」に従った。

### 既存の成果物への影響（調査 2026-10-14）

PRML（8 章）・確率統計（10 章）の `final/` の content_list では、表の `table_body` 内の `<img>` は 0 件である。

## 2. マイルストーン一覧と状態

計画の内容は `roadmap.md` を参照する。

| ID | 名称 | フォルダ | ステージ | 状態 |
|---|---|---|---|---|
| M1 | 表のセル内画像のコピー | `m1-copy-cell-images/` | S1 | **完了**（2026-10-15 承認） |
| M2 | 検証3 を改めた final の構築 | `m2-build-final/` | S2 | **完了**（2026-10-15 承認） |

## 3. 実施記録

表は新しい順に並べる（同じ日付の行も、上ほど後に行ったもの）。

| 日付 | 工程 | 結果 | 判定・承認 | 詳細 |
|---|---|---|---|---|
| 2026-10-15 | ステップ8 完了処理 | BACKLOG を Closed に、CHANGELOG・`docs/PROJECT_KNOWLEDGE.md`・ルートの `README.md` を更新。Codex ストリームを終了 | — | — |
| 2026-10-15 | M2 ステップ7 手動テスト | S2 の照合（全 10 項目 差 0）と final の成果物。手動テストで図 2.8 が表として処理されている件、図とキャプションの位置ずれの指摘があり、本案件の範囲外とした | **承認**（ユーザー「feat-027は完了でいい。」） | `m2-build-final/experiment_log.md` |
| 2026-10-15 | M2 ステップ6 S2 の実行 | 予測を記録・コミット（12e6eab）→ `build_final.py --overwrite` を実行。終了コード 0、`images=19`、`d(I_f)` = 1,292、`mismatch`（md・cl・`J1`・`A ∪ B`）・`\|R ∖ I_f\|`・`diff_f` = 0。全 10 項目が予測と一致（差 0） | ステップ7 の手動テストへ | `m2-build-final/experiment_log.md` |
| 2026-10-15 | M2 ステップ6 実装完了 | `build_final.py` の検証3 を変更、テスト 6 件追加、`measure_s2.py` 作成。`uv run pytest -v` 346 passed | — | `tests/results/feat-027_test_result.txt` |
| 2026-10-15 | M2 ステップ6 実装開始 | Sonnet サブエージェントに実装を委任（ステージの実行は含めない） | — | `m2-build-final/design.md` |
| 2026-10-15 | M2 ステップ5 人レビュー | `requirements.md`・`design.md` | **承認**（ユーザー「実装を開始してください。」） | `m2-build-final/` |
| 2026-10-15 | M2 ステップ5 Codex レビュー | A（中1: S2 が失敗したときに計測・照合の手順が成立しない。codex-07）→ B（ゼロ。codex-08）→ `/new` → **C**（ゼロ。codex-09）で**収束** | **収束**（人レビュー待ち） | `m2-build-final/` / `reviews/codex-07〜09.result.md` |
| 2026-10-15 | M2 ステップ4 文書作成 | `m2-build-final/requirements.md`・`design.md` を作成 | ステップ5 のレビューへ | `m2-build-final/` |
| 2026-10-15 | M1 ステップ7 手動テスト | S1 の照合（全 8 項目 差 0）と成果物 | **承認**（ユーザー「M1完了を承認します。」） | `m1-copy-cell-images/experiment_log.md` |
| 2026-10-15 | M1 ステップ6 S1 の実行 | 予測を記録・コミット（d37ce27）→ `copy_table_images.py` を実行。`refs=7 unique=7 copied=7`、`\|J1\|` = 19、`d(J1)` = 1,292、`mismatch`・`diff_B`・`diff_A` = 0。全 8 項目が予測と一致（差 0） | ステップ7 の手動テストへ | `m1-copy-cell-images/experiment_log.md` |
| 2026-10-15 | M1 ステップ6 実装完了 | `copy_table_images.py` 新設、`ocr_dir.py` に組み込み、`measure_s1.py` 作成。`uv run pytest -v` 340 passed | — | `tests/results/feat-027_test_result.txt` |
| 2026-10-15 | M1 ステップ6 実装開始 | Sonnet サブエージェントに実装を委任（ステージの実行は含めない） | — | `m1-copy-cell-images/design.md` |
| 2026-10-15 | M1 ステップ5 人レビュー | `requirements.md`・`design.md` | **承認**（ユーザー「okです。実装を開始してください。」） | `m1-copy-cell-images/` |
| 2026-10-14 | M1 ステップ5 Codex レビュー | A（高1・中1: `measure_s1.py` が `J1` の一覧を出さず M2 に渡せない／不正な文字コードの content_list が未処理例外になる。codex-04）→ B（ゼロ。codex-05）→ `/new` → **C**（ゼロ。codex-06）で**収束** | **収束**（人レビュー待ち） | `m1-copy-cell-images/` / `reviews/codex-04〜06.result.md` |
| 2026-10-14 | M1 ステップ4 文書作成 | `m1-copy-cell-images/requirements.md`・`design.md` を作成 | ステップ5 のレビューへ | `m1-copy-cell-images/` |
| 2026-10-14 | ステップ3 人レビュー | `roadmap.md` 第1版 | **承認**（ユーザー「進んでください」） | `roadmap.md` |
| 2026-10-14 | ステップ3 Codex レビュー | A（高1・中2: S2 に final の画像のバイト同一性の照合が無い／ファイル名の集合の次元を件数で数えている／最終出力の式が定数だけで決まり決める項が被覆しない。codex-01）→ B（ゼロ。codex-02）→ `/new` → **C**（ゼロ。codex-03）で**収束**。反映: S2 に `diff_f`、次元 `d(X)` = Σ len(x)、S1 の出力 `J1` を置き `I_f` = `J1`、S2 の決める項を「無し（単体疎通）」に | **収束**（人レビュー待ち） | `roadmap.md` / `reviews/codex-01〜03.result.md` |
| 2026-10-14 | ステップ2 調査・計画 | `roadmap.md` 第1版を作成 | ステップ3 のレビューへ | `roadmap.md` |
| 2026-10-14 | ステップ1 案件作成 | 案件フォルダ・README を作成し、BACKLOG に追加 | ユーザー指示「起票して対応してください」 | 本ファイル §1 |
