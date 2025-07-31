# 変更履歴

## [Unreleased] - 2025-07-31

### セキュリティ改善
- ハードコードされたAPIキーを環境変数に移行
- `.env`ファイルをGit管理から除外
- `.gitignore`ファイルを追加し、機密情報の漏洩を防止

### 追加
- `.gitignore`ファイル - Python/Node.js/IDE/OS関連ファイルを除外
- `.env.example`ファイル - 環境変数のテンプレート（プロジェクトルートとbackend/）
- Docker対応 - `Dockerfile`と`docker-compose.yml`を追加
- `SECURITY_CLEANUP.md` - Git履歴から機密情報を削除する手順書

### 変更
- `backend/main.py` - APIキーを環境変数から読み込むように変更
- `backend/simple_main.py` - APIキーを環境変数から読み込むように変更
- `README.md` - プロジェクト構成の説明追加、セットアップ手順の改善

### 削除
- `frontend/README.md` - Create React Appのデフォルトファイルを削除

### 技術的詳細
- 環境変数の必須化により、`GEMINI_API_KEY`が設定されていない場合はエラーを表示
- Docker Composeによる開発環境の統一化オプションを提供
- セキュリティベストプラクティスに準拠した構成に改善

## [Initial] - 2025-07-27

### 追加
- EmotiGift MVPの初期実装
- FastAPIバックエンド（Reddit API統合）
- Gemini AIによるギフト推薦エンジン
- React TypeScriptフロントエンド
- カスタムCSSスタイリング