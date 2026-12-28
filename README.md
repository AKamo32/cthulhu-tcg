# クトゥルフTCG — 禁断の祭壇オンライン (Set 1『ダカーポ』v1.3)

オリジナル「クトゥルフTCG」第一弾『ダカーポ — 星辰の再演』（全97枚 `S1-001`〜`S1-097`）のオンラインP2P・CPU対戦対応ブラウザアプリおよびデータ・ルール管理リポジトリです。

- **リポジトリ**: `AKamo32/cthulhu-tcg`
- **GitHub Pages**: `akamo32.github.io/cthulhu-tcg/`

## フォルダ構成

```text
cthulhu-tcg/
├── index.html                  # GitHub Pages 公開用の単一HTMLビルド成果物
├── scripts/
│   └── build_web_app.py        # data/*.json とテンプレートから index.html を再生成
├── data/
│   ├── set1_cards.json         # 第一弾 全97枚カードデータ（41枚のフレーバーテキスト込み）
│   ├── set1_starter_decks.json # 公式スターター3種（各50枚）
│   └── set1_custom_decks.json  # プリセットカスタムデッキ4種（各50枚）
└── docs/
    ├── cthulhu_tcg_rules_v1.md # 第一弾ルールブック v1.3（第0章ストーリー『ダカーポ』込み）
    └── HANDOFF_PROMPT.md       # AI・PC間の引き継ぎ正本
```

## ローカルでの起動・再ビルド手順

### 1. ローカルプレビュー
```powershell
python -m http.server 8000
```
ブラウザで `localhost:8000` を開いて動作確認できます（`index.html` を直接開いてもCPU戦・構築・ルール閲覧が可能です）。

### 2. カードデータやUIを編集したあとの再ビルド
```powershell
python scripts/build_web_app.py
```
ルート直下の `index.html` が上書き更新されます。

### 3. GitHub Pages への反映
```powershell
git add -A
git commit -m "Update Cthulhu TCG"
git push origin main
```
`main` ブランチへプッシュすると、1〜2分で GitHub Pages に自動反映されます。
