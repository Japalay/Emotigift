# Reddit OAuth認証実装について

## 📋 実装概要

このプロジェクトでは、Reddit API の安定性向上のため、OAuth認証機能を実装しました。

## 🔄 マージについて

複数の開発者が同時にOAuth認証を実装していましたが、以下の理由により、より堅牢な実装を採用しました：

### 採用された実装の特徴

1. **フォールバック機能**: OAuth認証が失敗した場合、自動的に従来の方式に切り替わります
2. **モジュール化**: `RedditOfficialAPI`クラスで認証ロジックを分離
3. **環境変数制御**: 認証情報が設定されている場合のみOAuthを使用
4. **トークンキャッシュ**: アクセストークンを1時間キャッシュし、効率的にAPI利用

### 設定方法

#### 1. 環境変数の設定
```env
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=EmotiGift/1.0 by YourRedditUsername
```

#### 2. Reddit App登録
1. https://www.reddit.com/prefs/apps にアクセス
2. "create an app" → "script" を選択
3. Client ID と Client Secret を取得

## 🚀 動作確認

OAuth認証が正しく設定されている場合：
```
Attempting OAuth authentication for user [username]
```

設定されていない場合：
```
Using non-OAuth method for user [username]
```

## 🔧 本番環境設定

### Render (バックエンド)
以下の環境変数を設定してください：
- `REDDIT_CLIENT_ID`
- `REDDIT_CLIENT_SECRET` 
- `REDDIT_USER_AGENT`

### Vercel (フロントエンド)
- `REACT_APP_API_URL=https://emotigift-backend.onrender.com`

## 💡 開発者への注意

- OAuth認証情報は `.env` ファイルに設定し、**絶対にGitにコミットしないでください**
- 本実装では後方互換性を保持しているため、既存の開発環境でも動作します
- より高い API レート制限（60req/min → 600req/min）が利用可能になります

## 🤝 協力開発について

複数の開発者が同じ機能を実装する際は、事前にIssueやDiscussionで調整することを推奨します。
今回は機能的により優れた実装を採用し、他の実装は統合しました。

---
作成日: 2025-08-02
作成者: OAuth実装チーム