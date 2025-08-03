# 🎁 EmotiGift - AIが読み解く、心に響くプレゼント

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![React](https://img.shields.io/badge/React-19.1.0-blue.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-4.9.5-blue.svg)](https://www.typescriptlang.org/)

## 🚀 概要

EmotiGiftは、**SNS投稿・チャット履歴をAI分析してパーソナライズされたギフトを提案する**革新的なWebアプリケーションです。Google Gemini AIがユーザーの投稿、コメント、チャット内容を深く分析し、その人の性格・興味・価値観に最適なプレゼントを見つけてくれます。

### 💡 EmotiGiftの由来
**Emotion（感情）** と **Gift（ギフト）** を組み合わせた造語です。SNSやチャットに現れる感情や個性をAIが読み取り、心に響くギフトを提案するという想いを込めました。

プレゼント選びに悩む人は多く、「何を贈れば喜んでもらえるか」という悩みは誰もが経験するもの。誕生日、クリスマス、記念日、お祝いなど、あらゆるギフトシーンでの課題をAI技術で解決したいという想いから生まれたプロジェクトです。

### ✨ 主な特徴
- 🤖 **マルチプラットフォーム分析**: Reddit・LINE・WhatsApp対応
- 💬 **高精度チャット分析**: 一対一会話から性格・嗜好を深層学習
- 🎯 **個人特化提案**: 3つの厳選されたギフト推薦
- 👤 **スマート相手選択**: チャット内容から自動判定、2人検出時の選択UI
- 🔍 **検索最適化エンジン**: Amazon・楽天で確実に見つかるキーワード生成
- 🛒 **ワンクリック購入連携**: 最適化されたキーワードで即座検索
- 🛡️ **グループチャット検出**: 3人以上のチャットを自動検出・エラー表示
- 📱 **完全レスポンシブ**: あらゆるデバイスに対応
- ⚡ **高速パフォーマンス**: 最適化済みアーキテクチャ

---

## 🏗️ アーキテクチャ

### 技術スタック
| 分野 | 技術 | バージョン |
|------|------|------------|
| **フロントエンド** | React + TypeScript | 19.1.0 + 4.9.5 |
| **バックエンド** | FastAPI + Python | Latest + 3.8+ |
| **AI分析** | Google Gemini | 1.5 Flash |
| **スタイリング** | CSS + Tailwind | カスタム最適化 |
| **型安全性** | TypeScript | 完全型定義 |

### プロジェクト構造
```
emotigift/
├── frontend/                    # フロントエンド (React)
│   ├── src/
│   │   ├── components/          # 再利用可能コンポーネント
│   │   │   ├── UserForm.tsx     # 統合フォーム処理
│   │   │   ├── ResultDisplay.tsx # 結果表示
│   │   │   ├── ChatUpload.tsx   # チャットファイルアップロード
│   │   │   └── Icons.tsx        # 軽量SVGアイコン
│   │   ├── hooks/               # カスタムフック
│   │   │   └── useFormValidation.ts
│   │   ├── types/               # 型定義
│   │   │   └── index.ts         # 統合型システム
│   │   ├── App.tsx              # メインアプリ (386行) - 統合分析インターフェース
│   │   ├── HeartProgress.tsx    # プログレス表示
│   │   └── index.css            # CSS animations
│   └── package.json             # 10個の最小限依存関係
├── backend/                     # バックエンド (FastAPI)
│   ├── main.py                  # メインAPI (647行) - 統合チャット分析エンジン
│   ├── reddit_unified.py        # 統合Reddit処理
│   ├── gift_service.py          # ギフト推薦ロジック
│   ├── error_handlers.py        # エラーハンドリング
│   ├── keyword_optimizer.py     # 検索キーワード最適化エンジン (196行)
│   ├── reddit_official_api.py   # OAuth処理
│   ├── prompts/
│   │   ├── gift_analysis_prompt.txt     # Reddit分析プロンプト
│   │   └── chat_analysis_prompt.txt     # チャット分析プロンプト
│   └── requirements.txt         # 5個のPython依存関係
└── scripts/                     # 自動化スクリプト
    ├── setup.sh / setup.bat     # ワンクリックセットアップ
    ├── start-backend.sh/.bat    # バックエンド開始
    └── start-frontend.sh/.bat   # フロントエンド開始
```

---

## ⚡ クイックスタート

### 🎯 ワンクリックセットアップ

#### Mac/Linux:
```bash
git clone https://github.com/Pepper161/supporterz-hackathon.git
cd emotigift
chmod +x scripts/*.sh && ./scripts/setup.sh
```

#### Windows:
```cmd
git clone https://github.com/Pepper161/supporterz-hackathon.git
cd emotigift
scripts\setup.bat
```

### 🔑 API設定
1. [Google AI Studio](https://makersuite.google.com/app/apikey) でGemini APIキーを取得
2. `backend/.env`ファイルを作成:
```env
GEMINI_API_KEY=your_api_key_here
```

### 🚀 起動

#### Mac/Linux:
```bash
# バックエンド (ターミナル1)
./scripts/start-backend.sh

# フロントエンド (ターミナル2)
./scripts/start-frontend.sh
```

#### Windows:
```cmd
# バックエンド (ターミナル1)
scripts\start-backend.bat

# フロントエンド (ターミナル2) 
scripts\start-frontend.bat
```

- **フロントエンド**: http://localhost:3000
- **バックエンド**: http://localhost:8000

---

## 💡 使用方法

### 📱 SNS分析 (Reddit)
1. **Reddit ユーザー名入力**: 分析したいユーザー名を入力
2. **予算・関係性設定**: より精密な提案のため設定（任意）
3. **AI分析実行**: 投稿とコメントをリアルタイム分析

### 💬 チャット分析 (LINE・WhatsApp)
1. **分析タイプ選択**: LINE分析またはWhatsApp分析を選択
2. **チャットファイルアップロード**: 
   - **ファイル名は任意** - チャット内容から自動で分析対象を判定
   - **LINE**: .txtファイルをアップロード
   - **WhatsApp**: .txtファイルをアップロード（ZIPを解凍後）
3. **分析対象者の自動判定**: 
   - **1対1チャット**: 自動で相手を分析対象に設定
   - **2人検出**: 🎯分析対象者選択UIで相手を選択
   - **3人以上**: 🛡️グループチャット非対応エラー表示
4. **予算・関係性設定**: より精密な提案のため設定（任意）

### 📊 共通の結果表示
1. **結果確認**: 
   - 👤 **ユーザープロフィール**: 興味・性格・価値観
   - 🎁 **3つのギフト提案**: 具体的な推薦理由付き
2. **直接購入**: Amazon・楽天で即座に検索

### 📄 ファイル準備方法

#### LINE チャット履歴
- **スマホ**: トーク画面 → 右上の「≡」→「その他」→「トーク履歴を送信」
- **PC**: チャットルーム → 右上の「⋯」→「トークを保存」
- **ファイル名**: 任意（内容から自動判定）
- **対応形式**: .txt形式

#### WhatsApp チャット履歴  
- チャット画面 → 設定メニュー → 「チャットをエクスポート」
- **「メディアを含めない」を必ず選択**
- **ファイル名**: 任意（内容から自動判定）
- **対応形式**: .txt形式（ZIPを解凍後）

---

## 🔥 最適化実績

### パフォーマンス指標
| 項目 | 開始時 | 現在 | 改善率 |
|------|--------|----------|--------|
| **main.py** | 865行 | 647行 | **統合最適化完了** |
| **App.tsx** | 756行 | 386行 | **コンポーネント分割完了** |
| **node_modules** | 477MB | 454MB | **5%削減** |
| **keyword_optimizer.py** | 0行 | 196行 | **新機能追加** |
| **依存関係** | 20個 | 10個 | **50%削減** |
| **分析対応** | Redditのみ | 3プラットフォーム | **300%拡張** |

### 技術的改善
- ✅ **framer-motion削除** → CSS animations（22MB削減）
- ✅ **lucide-react削除** → 軽量SVGアイコン
- ✅ **コンポーネント分割** → 保守性向上
- ✅ **TypeScript型統合** → 型安全性確保
- ✅ **React.memo最適化** → レンダリング効率化
- ✅ **統合API処理** → バックエンド重複削除
- ✅ **チャット分析機能** → LINE・WhatsApp対応
- ✅ **スマート相手選択** → 複数人チャット自動検出・選択UI
- ✅ **検索キーワード最適化** → Amazon・楽天向け専用エンジン
- ✅ **エラーハンドリング強化** → 詳細エラーメッセージ
- ✅ **UI統一化** → roseテーマで一貫性確保
- ✅ **共通ロジック抽出** → 重複コード80行削除
- ✅ **内容ベース分析** → ファイル名に依存しない高精度解析
- ✅ **グループチャット検出** → 3人以上の自動検出・エラー表示
- ✅ **LINEパーサー改善** → 汎用パターン削除で誤認識防止

---

## 🎯 主要機能

### 🤖 AI分析エンジン
- **マルチプラットフォーム対応**: Reddit・LINE・WhatsApp統合処理
- **深度分析**: 投稿+コメント+チャット統合分析
- **品質重視**: スコアベースコンテンツ選別
- **時系列考慮**: 最近の投稿により高い重み
- **多軸プロフィール**: 興味・性格・価値観の3軸分析
- **会話パターン解析**: 発言頻度・語彙・感情から性格を読み取り
- **グループチャット検出**: 3人以上の会話を自動検出・警告

### 🎁 インテリジェント推薦
- **3つの厳選提案**: 最推薦・実用性・サプライズ
- **詳細根拠**: 具体的投稿・会話引用による推薦理由
- **検索最適化エンジン**: 196行の専用モジュールで確実に購入可能
- **プラットフォーム別最適化**: Amazon・楽天それぞれに特化したキーワード
- **関係性考慮**: 相手との関係性に基づく最適化
- **代替キーワード提案**: 検索失敗時の自動代替案生成

### 💻 モダンUI/UX
- **ガラスモーフィズム**: 透明感のある洗練デザイン
- **アニメーション**: CSS最適化による滑らかな動作
- **レスポンシブ**: 全デバイス完全対応
- **アクセシビリティ**: WCAG準拠
- **相手選択UI**: 2人検出時の直感的選択インターフェース
- **統一テーマ**: roseカラーによる一貫したデザイン
- **大画面対応**: 2K・4K解像度での最適化表示

### 📄 ファイル処理
- **ドラッグ&ドロップ**: 直感的なファイルアップロード
- **内容ベース解析**: ファイル名に依存しない高精度判定
- **自動対象判定**: チャット参加者を内容から自動検出
- **スマート選択UI**: 2人検出時の直感的選択インターフェース
- **グループチャット検出**: 3人以上を自動検出してエラー表示
- **柔軟フォーマット対応**: 任意のファイル名で確実な内容解析
- **プライバシー保護**: ファイルは一時的処理のみ

---

## 🔧 開発者向け

### アーキテクチャ原則
- **モジュラー設計**: 機能別完全分離
- **型安全性**: TypeScript完全活用  
- **パフォーマンス**: React.memo + useCallback
- **保守性**: 単一責任原則遵守

### API仕様

#### Reddit分析
```http
GET /analyze?reddit_id={username}&min_budget={amount}&max_budget={amount}
```

#### LINE分析
```http
POST /analyze-line
Content-Type: application/json

{
  "chat_content": "分析対象: 相手の名前\n12:34\t太郎\tこんにちは...",
  "min_budget": 5000,
  "max_budget": 15000,
  "relationship": "友人",
  "gender": "男性",
  "age": "20代"
}
```

#### WhatsApp分析
```http
POST /analyze-whatsapp
Content-Type: application/json

{
  "chat_content": "分析対象: 相手の名前\n[21/07/2025, 2:39:34 PM] 太郎: Hello...",
  "min_budget": 5000,
  "max_budget": 15000
}
```

**レスポンス例**:
```json
{
  "user_profile": {
    "interests": ["プログラミング", "ゲーム", "映画"],
    "personality_traits": ["論理的思考", "創造性", "探究心"],
    "values": ["効率性", "品質", "学習"]
  },
  "gift_recommendations": [
    {
      "name": "プログラミング関連書籍",
      "reason": "チャットでの会話「最近Pythonを勉強している」から...",
      "category": "書籍・学習",
      "amazon_keywords": "プログラミング本",
      "rakuten_keywords": "Python 入門書"
    }
  ]
}
```

### 環境設定
```env
# backend/.env
GEMINI_API_KEY=your_gemini_api_key
REDDIT_CLIENT_ID=your_reddit_client_id (optional)
REDDIT_CLIENT_SECRET=your_reddit_secret (optional)
GEMINI_RATE_LIMIT_DELAY=3
MAX_REDDIT_POSTS=50
MAX_TEXT_LENGTH=15000
```

---

## 🆕 最新の機能追加 (v2.2)

### 🛡️ チャット分析機能改善 (NEW!)
- **LINEパーサー強化**: 汎用パターン削除で誤認識を防止
- **相手選択UI改善**: 2人検出時の直感的選択インターフェース
- **グループチャット検出**: 3人以上を確実に検出してエラー表示
- **パーサー安定性向上**: 複雑なチャット形式でも安定動作
- **デバッグ情報強化**: 詳細なパーサー状況を開発者向けに出力

### 🔍 検索最適化エンジン
- **専用キーワード生成**: 196行の高度な最適化モジュール
- **プラットフォーム別最適化**: Amazon・楽天それぞれに特化
- **商品発見率向上**: 具体的すぎる提案を購入可能なキーワードに変換
- **代替キーワード機能**: 検索失敗時の自動代替案生成
- **カテゴリ別マッピング**: 46カテゴリの詳細キーワードデータベース

### 💬 チャット分析機能強化
- **LINE対応**: トーク履歴ファイルからの性格・嗜好分析
- **WhatsApp対応**: プライベートチャットからの深度分析
- **内容ベース判定**: ファイル名に依存しない高精度分析対象特定
- **スマート選択UI**: 1対1は自動、2人は選択UI、3人以上はエラー
- **柔軟ファイル対応**: どんなファイル名でもアップロード可能
- **会話パターン解析**: 発言頻度・語彙選択から性格を深層分析

### 🛡️ エラーハンドリング強化
- **グループチャット検出**: 3人以上のチャットを自動検出・警告
- **パーサー最適化**: 誤った話者検出を防ぐ厳格なパターンマッチング
- **詳細エラーメッセージ**: 問題の原因と解決方法を明示
- **ユーザーフレンドリー**: 分かりやすいエラー表示
- **分析中止機能**: 長時間分析の安全な中止機能

### 🎨 UI/UX改善
- **統一デザインテーマ**: roseカラーで一貫性確保
- **ドラッグ&ドロップ**: 直感的なファイルアップロード
- **詳細入力ガイド**: 追加情報フォームの充実した例示
- **精度向上ヒント**: 「詳しく入力するほど精度が向上」の案内
- **レスポンシブ警告**: モバイル対応の警告メッセージ
- **プライバシー表示**: ファイル処理の安全性を明示
- **進行状況表示**: 分析ステップの詳細可視化
- **大画面最適化**: 2K・4K解像度での美しい表示

### 🔧 技術的改善
- **内容ベース分析**: ファイル名パースから内容解析へ移行
- **モジュラー設計**: チャット解析・検索最適化の独立モジュール化
- **型安全性向上**: TypeScript型定義の拡張
- **パフォーマンス最適化**: ファイル処理の効率化
- **コード品質**: 重複コードの統合・最適化
- **AI精度改善**: プロンプト最適化による提案品質向上
- **統合アーキテクチャ**: 647行の統合メインAPI完成
- **パーサー安定化**: LINEチャット解析の信頼性向上

---

## 🤝 貢献

### 貢献ガイドライン
1. **Fork** → **Branch** → **Commit** → **PR**
2. **コードスタイル**: TypeScript + ESLint準拠
3. **テスト**: 新機能には必須
4. **ドキュメント**: README更新

### Issue報告
[GitHub Issues](https://github.com/Pepper161/supporterz-hackathon/issues) でバグ報告・機能要望をお願いします。

---

## 📄 ライセンス

MIT License - 詳細は [LICENSE](LICENSE) ファイルを参照

---

## 🙏 謝辞

- **Google Gemini AI**: 高精度分析エンジン
- **Reddit API**: データソース提供
- **React Team**: 優秀なフロントエンドフレームワーク
- **FastAPI**: 高速バックエンドフレームワーク

---

⭐ **このプロジェクトが役に立った場合は、ぜひスターをお願いします！**

[![GitHub stars](https://img.shields.io/github/stars/Pepper161/supporterz-hackathon.svg?style=social&label=Star)](https://github.com/Pepper161/supporterz-hackathon)