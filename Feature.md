# EmotiGift チャット分析機能 仕様書

## 概要
EmotiGiftにLINEとWhatsAppのチャット履歴分析機能を追加しました。この文書では、実装の詳細、ファイル形式、エラーハンドリング、および開発時の注意点を記載します。

## 目次
1. [対応ファイル形式](#対応ファイル形式)
2. [ファイル処理フロー](#ファイル処理フロー)
3. [実装詳細](#実装詳細)
4. [エラーハンドリング](#エラーハンドリング)
5. [UI/UX設計](#uiux設計)
6. [既知の問題と制限事項](#既知の問題と制限事項)
7. [開発時の注意点](#開発時の注意点)

---

## 対応ファイル形式

### LINE チャット履歴

#### サポートされるファイル名
- `Chat history with [名前].txt` (PCエクスポート形式)
- `[LINE][名前].txt` (スマホエクスポート形式)

#### ファイル内容の形式
```
[LINE] Chat history with 太郎
Saved on: 2025.01.21 12:34:56

2025.01.20 Monday
12:34	太郎	こんにちは！
12:35	花子	こんにちは〜
```

**重要な特徴:**
- 時刻とユーザー名はタブ文字で区切られる（PCエクスポート）
- スマホエクスポートではスペース区切りの場合もある
- メタデータ行（日付、保存情報）は分析から除外

### WhatsApp チャット履歴

#### サポートされるファイル名
- `_chat.txt` (デフォルトエクスポート名)
- `WhatsApp Chat with [名前].txt` (カスタム名)

#### ファイル内容の形式

**PC形式:**
```
[21/07/2025, 2:39:34 PM] 太郎: ‎Messages and calls are end-to-end encrypted...
[21/07/2025, 2:40:00 PM] 花子: こんにちは！
```

**スマホ形式:**
```
21/07/2025, 14:39 - 太郎: メッセージ内容
21/07/2025, 14:40 - 花子: 返信メッセージ
```

**特殊文字の処理:**
- WhatsAppは特殊な空白文字を使用: `\u202f`（Narrow No-Break Space）、`\u00a0`（No-Break Space）
- これらの文字を正規表現で適切に処理する必要がある

---

## ファイル処理フロー

### 1. ファイルアップロード（フロントエンド）

```typescript
// frontend/src/components/UserForm.tsx

const handleChatFileUpload = (file: File, platform: 'line' | 'whatsapp') => {
  // 1. ファイルサイズチェック（50MB制限）
  // 2. ファイル形式チェック（.txtのみ）
  // 3. ファイル名から相手の名前を抽出
  // 4. FileReaderでテキスト読み込み
  // 5. 分析対象情報を先頭に追加
};
```

### 2. ターゲット人物の特定

```typescript
const extractTargetName = (fileName: string, platform: 'line' | 'whatsapp'): string => {
  if (platform === 'line') {
    // "Chat history with Saya.txt" -> "Saya"
    // "[LINE]Saya.txt" -> "Saya"
  } else if (platform === 'whatsapp') {
    // "_chat.txt" -> "EXTRACT_FROM_CONTENT"（コンテンツから抽出が必要）
    // "WhatsApp Chat with [名前].txt" -> "[名前]"
  }
  return 'EXTRACT_FROM_CONTENT';
};
```

### 3. バックエンド解析（Python）

```python
# backend/main.py

def parse_line_chat(chat_content: str) -> tuple[str, str]:
    """
    LINEチャット履歴を解析
    
    処理フロー:
    1. ヘッダーから分析対象者名を抽出
    2. 各行をパースして発話者とメッセージを分離
    3. グループチャット（3人以上）を検出・拒否
    4. 2人のチャットの場合、ユーザー選択UIを要求
    5. 分析対象者のメッセージのみを抽出
    """
    
def parse_whatsapp_chat(chat_content: str) -> tuple[str, str]:
    """
    WhatsAppチャット履歴を解析
    
    特殊処理:
    - Unicode空白文字（\u202f, \u00a0）の処理
    - PC/スマホ両形式の対応
    - システムメッセージの除外
    """
```

---

## 実装詳細

### ターゲット人物選択ロジック

#### 問題点と解決策
当初は発言数でターゲット人物を自動判定していましたが、以下の問題がありました：
- 発言数が多い方が必ずしも分析対象とは限らない
- プレゼントを贈る相手の方が発言が多い場合もある

**解決策:** 2人のチャットでは必ずユーザーに選択してもらう

```python
# 2人のチャットの場合
if len(speakers) == 2:
    speakers_list = list(speakers)
    # フロントエンドで選択UIを表示
    raise ValueError(f"TARGET_SELECTION_REQUIRED:{speakers_list[0]}|{speakers_list[1]}")
```

### フロントエンドでの選択UI

```typescript
// 選択UIの表示
{targetPersonOptions && (
  <div className="mt-8 bg-rose-50 border-2 border-rose-200 rounded-2xl p-6">
    <h3>🎯 分析対象者を選択してください</h3>
    {targetPersonOptions.options.map((person) => (
      <button onClick={() => {
        // 選択された人物名をチャット内容の先頭に追加
        const updatedContent = `分析対象: ${person}\n${currentContent}`;
        // 再度分析を実行
      }}>
        👤 {person}
      </button>
    ))}
  </div>
)}
```

### エラーハンドリングの改善

```python
# 詳細なエラーメッセージを提供
except ValueError as e:
    error_message = str(e)
    if "TARGET_SELECTION_REQUIRED:" in error_message:
        raise HTTPException(status_code=400, detail=error_message)
    elif "グループトーク" in error_message:
        raise HTTPException(
            status_code=400, 
            detail="📄 " + error_message + "\n\n💡 ヒント:\n• 必ず一対一の個人トークファイルをアップロードしてください"
        )
    elif "ファイル名" in error_message:
        raise HTTPException(
            status_code=400,
            detail="📄 " + error_message + "\n\n💡 ファイル名の確認:\n• 正しい形式を使用してください"
        )
```

---

## エラーハンドリング

### よくあるエラーと対処法

1. **グループチャットエラー**
   - 原因: 3人以上の参加者がいるチャット
   - 対処: 一対一のチャットのみサポート

2. **ファイル名エラー**
   - 原因: `_chat (1).txt` などの重複番号付きファイル名
   - 対処: 正確なファイル名形式を要求

3. **文字エンコーディングエラー**
   - 原因: WhatsAppの特殊空白文字
   - 対処: 正規表現で `\u202f` と `\u00a0` を含める

### デバッグ時のチェックポイント

```python
# ファイルのヘッダーを確認（最初の10行）
for i, line in enumerate(lines[:10]):
    if line.startswith('分析対象: '):
        target_name = line.replace('分析対象: ', '').strip()
        if target_name and target_name != 'EXTRACT_FROM_CONTENT':
            target_person = target_name
            lines.pop(i)  # 重要: 分析対象行を削除して二重カウントを防ぐ
            break
```

---

## UI/UX設計

### デザイン原則
- **統一されたカラーテーマ**: roseカラーで一貫性を保つ
- **明確な警告メッセージ**: エラーの原因と解決方法を提示
- **直感的なファイルアップロード**: ドラッグ&ドロップ対応

### 警告メッセージのスタイル
```jsx
<div className="bg-rose-50 border-l-4 border-rose-400 p-3 mt-3">
  <div className="flex">
    <div className="flex-shrink-0">
      <span className="text-rose-500">🚫</span>
    </div>
    <div className="ml-3">
      <p className="text-xs text-rose-700">
        <strong>グループトークは対応していません:</strong> 
        必ず一対一の個人トークのみアップロードしてください。
      </p>
    </div>
  </div>
</div>
```

---

## 既知の問題と制限事項

### 1. ファイルサイズ制限
- 最大50MBまで
- 大きなファイルは分析に時間がかかる

### 2. 対応言語
- 日本語と英語のみテスト済み
- 他言語は文字化けの可能性あり

### 3. メディアファイル
- テキストのみ対応
- 画像・動画・音声は無視される

### 4. プライバシー
- ファイルは一時的にメモリ上で処理
- サーバーに保存されない

---

## 開発時の注意点

### 1. 正規表現のテスト
WhatsAppの形式は複雑なため、以下のパターンをテストすること：
```python
# PC形式
r'^\[[\d/,:\s\u202f\u00a0APM]+\]\s*([^~]+?):\s*(.+)$'

# スマホ形式  
r'^[\d/,:\s\u202f\u00a0-]+\s*-\s*([^~]+?):\s*(.+)$'
```

### 2. エッジケース
- 空のチャットファイル
- 1人しか発言していないチャット
- 同じ名前の複数ユーザー（レアケース）

### 3. パフォーマンス考慮
- 大きなファイルは段階的に処理
- 不要なメタデータは早期に除外
- 正規表現は事前コンパイルを検討

### 4. セキュリティ
- ファイルサイズ制限を厳守
- 悪意のあるファイル名をサニタイズ
- チャット内容のXSS対策

### 5. テスト方法
```bash
# サンプルファイルでテスト
# LINE形式
echo -e "12:34\t太郎\tこんにちは\n12:35\t花子\tこんにちは〜" > test_line.txt

# WhatsApp形式（特殊空白文字に注意）
echo "[21/07/2025, 2:39:34 PM] 太郎: テストメッセージ" > test_whatsapp.txt
```

---

## 今後の改善案

1. **バッチ処理**: 複数ファイルの同時アップロード
2. **プログレス表示**: 大きなファイルの処理状況表示
3. **エクスポート機能**: 分析結果のダウンロード
4. **他のチャットアプリ対応**: Telegram、Facebook Messenger等
5. **言語自動検出**: 多言語対応の強化

---

## 変更履歴

- 2025/01/22: 初版作成
- 2025/01/22: ユーザー選択UI実装
- 2025/01/22: エラーハンドリング強化
- 2025/01/22: UIテーマ統一（roseカラー）