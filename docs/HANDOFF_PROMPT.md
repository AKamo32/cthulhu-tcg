# クトゥルフTCG 引き継ぎ正本 (HANDOFF_PROMPT)

- **最終更新**: 2026-12-28
- **リポジトリ**: `AKamo32/cthulhu-tcg`
- **GitHub Pages**: `akamo32.github.io/cthulhu-tcg/`
- **ローカルプロジェクトパス (Orca)**: `C:\Users\kamo0\orca\projects\cthulhu-tcg`
- **ビルドコマンド**: `python scripts/build_web_app.py`（`data/*.json` → ルート `index.html` を生成）

---

## 1. 完了したこと
- 第一弾『ダカーポ — 星辰の再演』全97枚（`S1-001`〜`S1-097`）のデータ整備と v1.3 公式バランス調整（1,500戦検証済・3すくみ成立）。
- オンラインP2P（PeerJS）・CPU対戦・デッキ構築・ルール閲覧を備えた単一HTMLアプリ `index.html` を作成し、GitHub Pages（`AKamo32/cthulhu-tcg`）で公開設定済み。
- UI配色を澄んだ黒鉛グレー（`#0f1115` / `#181c22`）・純白テキスト・ゴールド/紅/翡翠のフラット構成へ刷新。ルールタブはモノクロ＋ゴールド単色アクセントに統一し、免疫表記を `免疫：○○` へ整理。
- SEエンジンを物理フォーリー系Web Audio 3プリセット＋効果音ラボ（`soundeffect-lab.info`）おすすめ10種のカテゴリリンク・ローカルMP3一括ドロップ自動振り分け（IndexedDB保存）に対応。
- ストーリー案B（王道コズミック・ホラー路線『ダカーポ — 星辰の再演』）を `docs/cthulhu_tcg_rules_v1.md`、アプリ内ルールタブ、主要41枚のカード `flavor` へ反映。
- カスタムデッキの万能インポート（Base64コード / JSON / テキスト一覧）・JSON保存・CPUカスタムデッキ対戦に対応し、プリセットカスタムデッキ4種を同梱。
- `S1-085 信仰のファンファーレ` をランダム除外から「手札から1枚任意選択して除外→2ドロー」モーダル処理へ修正。

## 2. 確定済みの仕様・制約
- **用語統一**: 常に **「マナ」** を使用する（「マテ」「マテリアル」は禁止）。
- **ゴッド効果と免疫**: ゴッド効果は無効化せず `免疫：ゴッド効果` で保護する設計。ルール解説は `免疫：○○` のパラメータ表記を使用。
- **イラスト不使用**: アプリ内にAI生成イラストは入れず、幾何学SVG紋章・能力アイコン・タイポグラフィ構成を維持する。
- **配色方針**: AIっぽい紫黒ネオン・虹色グラデーションおよび濁った茶・オリーブ系は避け、澄んだ黒鉛グレー＋純白テキスト＋控えめなゴールド/紅/翡翠を維持する。
- **効果音ラボ規約遵守**: `soundeffect-lab.info` のMP3直リンクは禁止。カテゴリリンク案内＋ユーザー手元MP3のローカル一括登録（IndexedDB）を維持する。
- **単一HTML配布**: GitHub Pages でサーバー不要のまま動かすため、`scripts/build_web_app.py` 実行でルート `index.html` 1ファイルに完結させる構成を維持する。

## 3. 進行中・未決事項
- `C:\Users\kamo0\orca\projects\cthulhu-tcg` を既存リモート `AKamo32/cthulhu-tcg` に紐付けて初回同期（`scripts/`, `data/`, `docs/`, `README.md` のプッシュ）。
- GitHub Pages 公開URLでの実機オンラインP2P対戦（招待URL接続・同期・各カード挙動）の通し確認。
- 他のカード効果で「ランダム処理になっているが任意選択にすべきもの」がないかの実戦チェック（例：`S1-056 戯曲『黄衣の王』` 等）。

## 4. 次にやること
1. Orcaで `C:\Users\kamo0\orca\projects\cthulhu-tcg` を開き、`git` リモート（`AKamo32/cthulhu-tcg`）へ紐付けてソース一式（`scripts/`, `data/`, `docs/`, `README.md`）をプッシュする。
2. GitHub Pages で友人とのP2Pオンライン対戦をテストし、挙動の違和感や改善点を洗い出す。
3. 必要に応じて `data/set1_cards.json` や `scripts/build_web_app.py` を編集し、`python scripts/build_web_app.py` で `index.html` を再生成してプッシュする。

## 5. 主な変更ファイル
- `index.html` — GitHub Pages公開用の最新ビルド成果物
- `scripts/build_web_app.py` — リポジトリ相対パス対応の単一HTMLジェネレーター
- `data/set1_cards.json` — 第一弾全97枚カード定義＋41枚フレーバー
- `data/set1_starter_decks.json` — スターターデッキ3種（各50枚）
- `data/set1_custom_decks.json` — プリセットカスタムデッキ4種（各50枚）
- `docs/cthulhu_tcg_rules_v1.md` — 第一弾ルールブック v1.3（第0章ストーリー込み）
- `docs/HANDOFF_PROMPT.md` — 本引き継ぎ正本
- `README.md` — プロジェクト概要・起動/再ビルド手順
