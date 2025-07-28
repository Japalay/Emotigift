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
pip install -r requirements.txt
```

### 3. フロントエンドの設定
```bash
cd ../frontend
npm install
```

## 起動方法

### 1. バックエンドサーバーの起動
```bash
cd backend
uvicorn main:app --reload
```
バックエンドは http://localhost:8000 で起動します。

### 2. フロントエンドの起動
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

## 技術スタック
- **バックエンド**: FastAPI (Python)
- **フロントエンド**: React + TypeScript
- **スタイリング**: Tailwind CSS
- **AI分析**: OpenAI API

## トラブルシューティング
- ポート8000または3000が既に使用されている場合は、他のアプリケーションを終了してください
- 依存関係のインストールでエラーが出る場合は、Python/Node.jsのバージョンを確認してください

## ライセンス
[ライセンス情報を記載]