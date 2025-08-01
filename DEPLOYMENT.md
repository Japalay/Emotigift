# 本番環境デプロイメントガイド

## 🚨 デプロイ前チェックリスト

### 1. セキュリティ設定
- [ ] 新しいGemini APIキーを取得
- [ ] 本番用APIキーを安全な場所に保存
- [ ] `.env`ファイルが`.gitignore`に含まれていることを確認
- [ ] 本番ドメインを確定

### 2. 環境設定ファイル

#### バックエンド (`backend/.env.production`)
```bash
GEMINI_API_KEY=your_production_api_key
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ENVIRONMENT=production
DEBUG=false
```

#### フロントエンド (`frontend/.env.production`)
```bash
REACT_APP_API_URL=https://your-api-domain.com
NODE_ENV=production
```

### 3. デプロイ手順

#### バックエンド
```bash
# 本番環境ファイルをコピー
cp backend/.env.production backend/.env

# 依存関係インストール
cd backend
pip install -r requirements.txt

# サーバー起動
uvicorn main:app --host 0.0.0.0 --port 8000
```

#### フロントエンド
```bash
# 本番環境ファイルをコピー
cp frontend/.env.production frontend/.env

# ビルド
cd frontend
npm install
npm run build

# 静的ファイルをWebサーバーにデプロイ
```

### 4. SSL/HTTPS設定
- Nginx/Apache等でリバースプロキシ設定
- Let's Encryptで無料SSL証明書取得
- HTTPからHTTPSへのリダイレクト設定

### 5. セキュリティ強化
- APIレート制限の監視
- アクセスログの設定
- 定期的なAPIキーローテーション
- 依存関係のセキュリティアップデート

## 推奨デプロイ環境
- Docker + Docker Compose
- Vercel (フロントエンド) + Railway/Heroku (バックエンド)
- AWS/GCP/Azure等のクラウドサービス