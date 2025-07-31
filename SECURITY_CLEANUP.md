# Git履歴からの機密情報削除手順

## 重要な警告
以下の作業は**Git履歴を書き換える**ため、既にリモートリポジトリに公開されている場合は、チームメンバーと調整が必要です。

## 削除対象
1. `backend/.env` ファイル
2. ハードコードされたAPIキー: `AIzaSyBJQgmQOnq_VL7c2v3fV8Xh-2bgE1HOSww`

## 手順

### 1. 現在の作業を保存
```bash
git stash  # 未コミットの変更がある場合
```

### 2. BFG Repo-Cleanerを使用する方法（推奨）

#### BFGのインストール
```bash
# macOS
brew install bfg

# または直接ダウンロード
wget https://repo1.maven.org/maven2/com/madgag/bfg/1.14.0/bfg-1.14.0.jar
```

#### 実行
```bash
# リポジトリのミラークローンを作成
cd ..
git clone --mirror emotigift emotigift-mirror
cd emotigift-mirror

# .envファイルを削除
bfg --delete-files .env

# APIキーを含む文字列を削除
echo "AIzaSyBJQgmQOnq_VL7c2v3fV8Xh-2bgE1HOSww" > ../passwords.txt
bfg --replace-text ../passwords.txt

# クリーンアップ
git reflog expire --expire=now --all && git gc --prune=now --aggressive

# 元のリポジトリに戻る
cd ../emotigift
```

### 3. git filter-branchを使用する方法（代替）

```bash
# .envファイルを履歴から削除
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch backend/.env" \
  --prune-empty --tag-name-filter cat -- --all

# APIキーを含むファイルを修正
git filter-branch --force --tree-filter \
  "find . -type f -exec sed -i '' 's/AIzaSyBJQgmQOnq_VL7c2v3fV8Xh-2bgE1HOSww/REDACTED/g' {} +" \
  --tag-name-filter cat -- --all
```

### 4. 強制プッシュ（チームと調整後）
```bash
git push origin --force --all
git push origin --force --tags
```

### 5. ローカルリポジトリのクリーンアップ
```bash
rm -rf .git/refs/original/
git reflog expire --expire=now --all
git gc --prune=now --aggressive
```

## 今後の対策
1. `.gitignore`に`.env`が含まれていることを確認 ✓
2. `.env.example`を使用 ✓
3. APIキーは環境変数から読み込む ✓
4. pre-commitフックでAPIキーの検出を設定（オプション）

## 注意事項
- この作業を行う前に、必ずバックアップを取ってください
- 既に公開されたAPIキーは、**必ず無効化して新しいものに置き換えてください**
- Google Cloud ConsoleでGemini APIキーを再生成することを強く推奨します