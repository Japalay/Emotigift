# 🎁 EmotiGift - AIによるパーソナライズドギフト提案サービス

## 概要
EmotiGiftは、RedditユーザーのアクティビティをAIで分析し、その人に最適なギフトを提案するWebアプリケーションです。

## 必要な環境
- Python 3.8以上
- Node.js 14以上
- npm または yarn

## セットアップ

### 🚀 簡単セットアップ（推奨）

#### Windowsの場合:
```cmd
# リポジトリのクローン
git clone [リポジトリURL]
cd emotigift

# 自動セットアップを実行
scripts\setup.bat
```

#### Mac/Linuxの場合:
```bash
# リポジトリのクローン
git clone [リポジトリURL]
cd emotigift

# 自動セットアップを実行
chmod +x scripts/*.sh
./scripts/setup.sh
```

### 📝 手動セットアップ

### 1. リポジトリのクローン
```bash
git clone [リポジトリURL]
cd emotigift
```

### 2. バックエンドの設定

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
# .envファイルを編集して、GEMINI_API_KEYを設定してください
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
# .envファイルを編集して、GEMINI_API_KEYを設定してください
```

### 3. フロントエンドの設定
```bash
cd ../frontend
npm install
```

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
# .envファイルを編集してGEMINI_API_KEYを設定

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
2. Redditのユーザー名を入力
3. 「プレゼントを提案する」ボタンをクリック
4. AIがユーザーの投稿を分析し、興味・性格・価値観を把握
5. パーソナライズされた3つのギフト提案が表示されます
6. 各提案の「🛒 Amazonで探す」ボタンから直接購入ページに移動可能

## 主要機能

### 🤖 高度なAI分析エンジン
- **品質重視のデータ処理**: 最大150件のReddit投稿から品質スコアで上位50件を選別
- **多様性を考慮した分析**: サブレディットの多様性を確保（同一サブレディットから最大3件）
- **3軸プロフィール生成**: 興味・関心、性格特性、価値観の詳細分析
- **レート制限対応**: Gemini API制限に対応した安全な処理（1分12リクエスト、1日1200リクエスト）

### 🎁 インテリジェントギフト提案
- **厳選された3つの提案**: 分析結果に基づく精密なレコメンデーション
- **詳細な理由説明**: 各提案に投稿内容を根拠とした具体的な推薦理由
- **カテゴリー分類**: テクノロジー、書籍、体験、ホビー、ライフスタイルなど
- **フォールバック機能**: AI処理失敗時の安全な代替案提供

### 🛒 Amazon検索最適化システム（NEW!）
- **スマートキーワード変換**: 体験型ギフトを購入可能な商品キーワードに自動変換
  - 例: 「オリジナルグッズ制作体験」→「手作りキット」
  - 例: 「プログラミング学習コース」→「プログラミング 本」
- **AI生成検索キーワード**: 実際にAmazonで見つかる最適化されたキーワードをAIが生成
- **カテゴリ別最適化**: 50+のカテゴリパターンによる自動キーワード変換
- **購入成功率向上**: 「商品が見つからない」問題を大幅に改善

### 💻 プロフェッショナルUI/UX
- **モダンデザイン**: ガラスモーフィズム効果とグラデーションによる洗練されたデザイン
- **完全レスポンシブ**: スマートフォン・タブレット・デスクトップ完全対応
- **リアルタイム進捗**: 5段階の詳細な処理状況表示とプログレスバー
- **エラーハンドリング**: ユーザーフレンドリーなエラーメッセージと復旧ガイド

### 🔒 セキュリティ & 安定性
- **CORS最適化**: 本番環境向けの厳格なオリジン制限
- **環境変数管理**: 機密情報の安全な管理システム
- **依存関係最新化**: セキュリティ脆弱性の継続的な修正
- **クロスプラットフォーム対応**: Windows・Mac・Linux完全サポート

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
- ポート8000または3000が既に使用されている場合は、他のアプリケーションを終了してください
- 依存関係のインストールでエラーが出る場合は、Python/Node.jsのバージョンを確認してください

### API制限について
- **Gemini API無料枠**: 1分間に15リクエスト、1日1,500リクエスト
- レート制限エラー（429）が発生した場合は数秒待ってから再試行してください
- `.env`ファイルの`GEMINI_RATE_LIMIT_DELAY`で待機時間を調整可能（デフォルト: 4秒）

### エラー対処
- `429 You exceeded your current quota`: API制限に達しました。時間を置いて再試行するか、有料プランへのアップグレードを検討してください
- APIキーが無効な場合は、[Google AI Studio](https://makersuite.google.com/app/apikey)で新しいキーを生成してください

## ライセンス
[ライセンス情報を記載]