# 🔧 開発者向け情報

## 依存関係に関する重要な注意事項

### webpack-dev-server エラーについて

**問題**: `npm start` 実行時に以下のエラーが発生する場合があります：
```
Invalid options object. Dev Server has been initialized using an options object that does not match the API schema.
- options has an unknown property 'onAfterSetupMiddleware'
```

**原因**: 
- `react-scripts 5.0.1` は内部的に `webpack-dev-server 4.x` を使用
- 古い設定API（`onAfterSetupMiddleware`）が新しいバージョンで廃止された
- package.jsonに明示的に `webpack-dev-server` を指定すると競合が発生

**解決方法**:
1. `webpack-dev-server` をdevDependenciesから削除（react-scriptsに含まれているため）
2. キャッシュをクリアして再インストール：
   ```bash
   rm -rf node_modules package-lock.json
   npm install
   ```

### 依存関係管理のベストプラクティス

#### ✅ 推奨
- `react-scripts` に含まれる webpack 関連パッケージは明示的に指定しない
- `package-lock.json` は .gitignore に含める（環境差異を防ぐため）
- 新しい環境では必ず `npm install` から始める

#### ❌ 避けるべき
- `webpack-dev-server` の明示的な指定
- 古いキャッシュを残したままでの開発
- package-lock.json のコミット（このプロジェクトでは）

## セットアップ手順の詳細

### 初回セットアップ
```bash
# 1. リポジトリクローン
git clone [repository-url]
cd emotigift

# 2. バックエンドセットアップ
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# .envファイルを編集してGEMINI_API_KEYを設定

# 3. フロントエンドセットアップ
cd ../frontend
npm install

# 4. 動作確認
npm start  # フロントエンド
# 別ターミナルで:
cd ../backend && python main.py  # バックエンド
```

### トラブルシューティング時の手順
```bash
# フロントエンドで問題が発生した場合
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
npm start

# バックエンドで問題が発生した場合
cd backend
rm -rf venv
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 開発時の注意点

### エラーハンドリング
- フロントエンドのwebpack関連エラーは大抵依存関係の問題
- バックエンドのAPI制限エラーは `.env` ファイルの確認が必要
- CORS エラーが発生した場合は、バックエンドが正常に起動しているか確認

### 環境の一貫性
- Node.js 14以上、Python 3.8以上を使用
- 仮想環境の使用を強く推奨
- 環境変数ファイル（.env）の設定は必須

## コントリビューション時の注意

1. **package-lock.json は含めない**（.gitignoreに含まれています）
2. **依存関係の追加時は十分テスト**を行う
3. **READMEの更新**も忘れずに
4. **Cross-platform対応**を考慮する（Windows/Mac/Linux）