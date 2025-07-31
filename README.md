# 🎁 EmotiGift - AIによるパーソナライズドギフト提案サービス

## 概要
EmotiGiftは、RedditユーザーのアクティビティをAIで分析し、その人に最適なギフトを提案するWebアプリケーションです。

## 必要な環境
- Python 3.8以上
- Node.js 14以上
- npm または yarn

## セットアップ

### 1. リポジトリのクローン
```bash
git clone [リポジトリURL]
cd emotigift
```

### 2. バックエンドの設定
```bash
cd backend

# 仮想環境の作成（推奨）
python -m venv venv
source venv/bin/activate  # Windowsの場合: venv\Scripts\activate

# 依存関係のインストール
pip install -r requirements.txt

# 環境変数の設定
cp .env.example .env
# .envファイルを編集して、GEMINI_API_KEYを設定してください
```

### 3. フロントエンドの設定
```bash
cd ../frontend
npm install
```

## 起動方法

### 方法1: Docker Composeを使用（推奨）
```bash
# プロジェクトルートで
cp .env.example .env
# .envファイルを編集してGEMINI_API_KEYを設定

docker-compose up -d
```
- フロントエンド: http://localhost:3000
- バックエンド: http://localhost:8000

### 方法2: 手動起動

#### 1. バックエンドサーバーの起動
```bash
cd backend
source venv/bin/activate  # 仮想環境を有効化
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
3. 「分析する」ボタンをクリック
4. AIがユーザーの興味・関心を分析し、おすすめのギフトを提案します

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
│   ├── requirements.txt   # Python依存関係
│   ├── Dockerfile        # Dockerコンテナ設定
│   ├── .env              # 環境変数（.gitignore対象）
│   └── .env.example      # 環境変数のテンプレート
├── frontend/             # フロントエンド (React)
│   ├── src/              # ソースコード
│   ├── public/           # 静的ファイル
│   ├── package.json      # Node.js依存関係
│   ├── tsconfig.json     # TypeScript設定
│   └── Dockerfile        # Dockerコンテナ設定
├── docker-compose.yml    # Docker Compose設定
├── .gitignore           # Git除外設定
├── .env.example         # プロジェクト全体の環境変数テンプレート
└── README.md            # このファイル

## 技術スタック
- **バックエンド**: FastAPI (Python)
- **フロントエンド**: React + TypeScript
- **スタイリング**: Tailwind CSS
- **AI分析**: Google Gemini API
- **コンテナ化**: Docker & Docker Compose

## トラブルシューティング
- ポート8000または3000が既に使用されている場合は、他のアプリケーションを終了してください
- 依存関係のインストールでエラーが出る場合は、Python/Node.jsのバージョンを確認してください

## ライセンス
[ライセンス情報を記載]