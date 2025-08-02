# 🎁 EmotiGift - AIが読み解く、心に響く誕生日プレゼント

## 概要
EmotiGiftは、Reddit投稿から興味・価値観を分析し、パーソナライズされたギフトを提案するWebアプリケーションです。AIがユーザーの投稿内容を深く分析し、その人の性格や趣味に最適な誕生日プレゼントを見つけてくれます。

## 必要な環境
- Python 3.8以上
- Node.js 14以上
- npm または yarn

## セットアップ

### 🚀 簡単セットアップ（推奨）

#### Windowsの場合:
```cmd
# リポジトリのクローン
git clone https://github.com/Pepper161/supporterz-hackathon.git
cd emotigift

# 自動セットアップを実行
scripts\setup.bat
```

#### Mac/Linuxの場合:
```bash
# リポジトリのクローン
git clone https://github.com/Pepper161/supporterz-hackathon.git
cd emotigift

# 自動セットアップを実行
chmod +x scripts/*.sh
./scripts/setup.sh
```

### 📝 手動セットアップ

### 1. リポジトリのクローン
```bash
git clone https://github.com/Pepper161/supporterz-hackathon.git
cd emotigift
```

### 2. Gemini API キーの取得

**GEMINI_API_KEYの取得手順:**
1. [Google AI Studio](https://makersuite.google.com/app/apikey) にアクセス
2. Googleアカウントでログイン
3. 「Create API Key」をクリック
4. 「Create API key in new project」を選択
5. 生成されたAPIキーをコピー（このキーは再表示されないため必ず保存してください）
6. 月間の無料枠: 1分間15リクエスト、1日1,500リクエスト

### 3. バックエンドの設定

#### Macの場合:
```bash
cd backend

# 仮想環境の作成（推奨）
python -m venv venv
source venv/bin/activate

# 依存関係のインストール
pip install -r requirements.txt

# 環境変数の設定
cp .env.example .env
# .envファイルを編集して、上記で取得したGEMINI_API_KEYを設定してください
# GEMINI_API_KEY=your_actual_api_key_here
```

#### Windowsの場合:
```cmd
cd backend

# 仮想環境の作成（推奨）
python -m venv venv
venv\Scripts\activate

# 依存関係のインストール
pip install -r requirements.txt

# 環境変数の設定
copy .env.example .env
# .envファイルを編集して、上記で取得したGEMINI_API_KEYを設定してください
# GEMINI_API_KEY=your_actual_api_key_here
```

### 4. フロントエンドの設定
```bash
cd ../frontend
npm install
```

> **⚠️ 重要な注意事項**
> 
> もし `npm start` で以下のようなエラーが発生した場合：
> ```
> Invalid options object. Dev Server has been initialized using an options object that does not match the API schema.
> - options has an unknown property 'onAfterSetupMiddleware'
> ```
> 
> 以下の手順で解決してください：
> 1. `rm -rf node_modules package-lock.json` でキャッシュクリア
> 2. `npm install` で再インストール
> 
> これは webpack-dev-server のバージョン競合によるもので、react-scripts 5.0.1 との互換性問題です。

## 起動方法

### 🚀 簡単起動（推奨）

#### Windowsの場合:
```cmd
# バックエンド起動（ターミナル1）
scripts\start-backend.bat

# フロントエンド起動（ターミナル2） 
scripts\start-frontend.bat
```

#### Mac/Linuxの場合:
```bash
# バックエンド起動（ターミナル1）
./scripts/start-backend.sh

# フロントエンド起動（ターミナル2）
./scripts/start-frontend.sh
```

- フロントエンド: http://localhost:3000
- バックエンド: http://localhost:8000

### 🐳 Docker Compose使用
```bash
# プロジェクトルートで
cp .env.example .env
# .envファイルを編集して上記で取得したGEMINI_API_KEYを設定

docker-compose up -d
```

### 📝 手動起動

#### 1. バックエンドサーバーの起動

**Macの場合:**
```bash
cd backend
source venv/bin/activate  # 仮想環境を有効化
uvicorn main:app --reload
```

**Windowsの場合:**
```cmd
cd backend
venv\Scripts\activate
uvicorn main:app --reload
```

バックエンドは http://localhost:8000 で起動します。

#### 2. フロントエンドの起動
新しいターミナルを開いて：
```bash
cd frontend
npm start
```
フロントエンドは http://localhost:3000 で起動します。

## 使い方
1. ブラウザで http://localhost:3000 を開く
2. Redditのユーザー名を入力（例: spez）
3. 「プレゼントを提案してもらう 🎁」ボタンをクリック
4. AIがReddit投稿を分析し、興味・性格特性・価値観を詳細に把握
5. 分析結果とパーソナライズされた3つのギフト提案が表示されます
6. 各提案の「🛒 Amazonで探す」「🛍 楽天で探す」ボタンから直接購入ページに移動可能
7. 提案理由も詳しく説明されるので、自信を持ってプレゼントを選べます

## 主要機能

### 🤖 高度なAI分析エンジン
- **品質重視のデータ処理**: 最大150件のReddit投稿から品質スコアで上位50件を選別
- **個人の特徴を最大限反映**: 頻繁に投稿するサブレディットを重視（メイン3つから最大10件、その他から最大2件）
- **3軸プロフィール生成**: 興味・関心、性格特性、価値観の詳細分析
- **レート制限対応**: Gemini API制限に対応した安全な処理（1分13リクエスト、1日1200リクエスト）
- **透明性の高いエラーハンドリング**: エラー時は明確なメッセージを表示（偽の提案は行わない）
- **データ不足検知**: 投稿が3件未満または500文字未満の場合は適切にユーザーに通知

### 🎁 インテリジェントギフト提案
- **厳選された3つの提案**: 分析結果に基づく精密なレコメンデーション（🥇🥈🥉順位付き表示）
- **詳細な理由説明**: 各提案に投稿内容を根拠とした具体的な推薦理由（段落分けで読みやすく表示）
- **カテゴリー分類**: テクノロジー、書籍、体験、ホビー、ライフスタイルなど

### 🛒 マルチプラットフォーム購入サポート
- **Amazon・楽天連携**: 各提案から直接商品検索ページに移動可能
- **インテリジェントキーワード最適化**: AIによる検索キーワードの自動最適化システム
- **プラットフォーム別最適化**: Amazon・楽天それぞれに最適化されたキーワード生成
- **視覚的な区別**: Amazonはオレンジ、楽天は赤の一般的なブランドカラーで表示
- **適切な間隔**: ボタン間に十分な余白を確保し、誤クリックを防止
- **購入成功率向上**: 実際に商品が見つかりやすいキーワードに自動変換

### 💻 プロフェッショナルUI/UX
- **ギフトテーマのデザイン**: 温かみのあるオレンジ・ローズゴールド系カラーパレット
- **ガラスモーフィズムスタイル**: 透明感とグラデーションによる洗練されたモダンデザイン
- **完全レスポンシブ**: スマートフォン・タブレット・デスクトップ完全対応
- **スクロール最適化**: GPU加速とレイヤー最適化によるスムーズなスクロール体験
- **パフォーマンス向上**: will-change、containプロパティによる描画最適化
- **ユーザビリティ改善**: ホバーエフェクトの最適化と適切な余白設計
- **ビジュアルローディング効果**: ロゴがグラデーションで色づいていくアニメーション付きプログレス表示
- **リアルタイム進捗**: 5段階の詳細な処理状況表示とキラキラエフェクト
- **エラーハンドリング**: ユーザーフレンドリーなエラーメッセージと復旧ガイド

### 🔒 セキュリティ & 安定性
- **CORS最適化**: 本番環境向けの厳格なオリジン制限
- **環境変数管理**: 機密情報の安全な管理システム
- **依存関係最新化**: webpack-dev-server競合問題の解決と脆弱性修正
- **クロスプラットフォーム対応**: Windows・Mac・Linux完全サポート
- **開発環境安定化**: package-lock.json管理の最適化とキャッシュ問題の解決
- **堅牢なエラーハンドリング**: 存在しないユーザー名、プライベートアカウント、API制限等の適切な処理と分かりやすいエラーメッセージ表示

## テストの実行

### フロントエンドテスト
```bash
cd frontend
npm test
```

### バックエンドテスト
```bash
cd backend
python -m pytest test_main.py -v
```

## API仕様
### ユーザー分析エンドポイント
- **URL**: `GET /analyze?id={reddit_username}`
- **パラメータ**: 
  - `id`: Redditのユーザー名（必須）
- **レスポンス**: 
  - ユーザーの興味・関心の分析結果
  - おすすめギフトのリスト

## プロジェクト構成

```
emotigift/
├── backend/               # バックエンドAPI (FastAPI)
│   ├── main.py           # メインアプリケーション
│   ├── test_main.py      # バックエンドテスト
│   ├── requirements.txt   # Python依存関係
│   ├── Dockerfile        # Dockerコンテナ設定
│   ├── .env              # 環境変数（.gitignore対象）
│   └── .env.example      # 環境変数のテンプレート
├── frontend/             # フロントエンド (React)
│   ├── src/              # ソースコード
│   │   ├── App.tsx       # メインアプリケーション
│   │   ├── App.test.tsx  # フロントエンドテスト
│   │   └── App.css       # カスタムスタイル
│   ├── public/           # 静的ファイル
│   ├── package.json      # Node.js依存関係
│   ├── tsconfig.json     # TypeScript設定
│   └── Dockerfile        # Dockerコンテナ設定
├── scripts/              # 自動化スクリプト
│   ├── setup.sh/.bat     # 自動セットアップ
│   ├── start-backend.sh/.bat  # バックエンド起動
│   └── start-frontend.sh/.bat # フロントエンド起動
├── docker-compose.yml    # Docker Compose設定
├── .gitignore           # Git除外設定
├── .env.example         # プロジェクト全体の環境変数テンプレート
└── README.md            # このファイル

## 技術スタック
- **バックエンド**: FastAPI (Python)
- **フロントエンド**: React + TypeScript
- **スタイリング**: カスタムCSS（モダンデザイン、ガラスモーフィズム）
- **AI分析**: Google Gemini 1.5 Flash API
- **外部API**: Reddit Public API、Amazon検索連携
- **テスト**: pytest（バックエンド）、React Testing Library（フロントエンド）
- **コンテナ化**: Docker & Docker Compose

## トラブルシューティング

### 🔧 よくある問題と解決方法

#### フロントエンド関連
- **ポート3000が既に使用されている場合**: 他のアプリケーションを終了してください
- **webpack-dev-serverエラー**: 上記「重要な注意事項」を参照
- **依存関係エラー**: Node.js 14以上があることを確認し、`npm cache clean --force` を実行

#### バックエンド関連  
- **ポート8000が既に使用されている場合**: 他のアプリケーションを終了してください
- **Python依存関係エラー**: Python 3.8以上があることを確認し、仮想環境を使用
- **GEMINI_API_KEYエラー**: `.env`ファイルが正しく設定されているか確認

### API制限について
- **Gemini API無料枠**: 1分間に15リクエスト、1日1,500リクエスト
- レート制限エラー（429）が発生した場合は数秒待ってから再試行してください
- `.env`ファイルの`GEMINI_RATE_LIMIT_DELAY`で待機時間を調整可能（デフォルト: 4秒）

### エラー対処
- `429 You exceeded your current quota`: API制限に達しました。時間を置いて再試行するか、有料プランへのアップグレードを検討してください
- APIキーが無効な場合は、[Google AI Studio](https://makersuite.google.com/app/apikey)で新しいキーを生成してください

## 🤝 貢献

### 貢献方法
1. このリポジトリをフォーク
2. 新しいブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add some amazing feature'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

### 開発ガイドライン
- コードスタイル: Prettier、ESLintの設定に従ってください
- テスト: 新機能には適切なテストを追加してください
- ドキュメント: 重要な機能変更はREADMEも更新してください

### Issue報告
バグ報告や機能要望は [Issues](https://github.com/Pepper161/supporterz-hackathon/issues) でお願いします。

## 📸 スクリーンショット

<!-- TODO: スクリーンショットを追加予定 -->
*アプリケーションのスクリーンショットは近日公開予定です*

## 🌐 デモサイト

<!-- TODO: デモサイトのURLを追加予定 -->
*デモサイトは近日公開予定です*

## ライセンス

MIT License - 詳細は [LICENSE](LICENSE) ファイルを参照してください。

## 📞 サポート

質問やサポートが必要な場合は、以下の方法でお気軽にお問い合わせください：
- [GitHub Issues](https://github.com/Pepper161/supporterz-hackathon/issues)
- [GitHub Discussions](https://github.com/Pepper161/supporterz-hackathon/discussions)

---

⭐ このプロジェクトが役に立った場合は、ぜひスターをお願いします！# Trigger redeploy
