# 🎁 EmotiGift - AIが読み解く、心に響く誕生日プレゼント

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![React](https://img.shields.io/badge/React-19.1.0-blue.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-4.9.5-blue.svg)](https://www.typescriptlang.org/)

## 🚀 概要

EmotiGiftは、**Reddit投稿をAI分析してパーソナライズされたギフトを提案する**革新的なWebアプリケーションです。Google Gemini AIがユーザーの投稿とコメントを深く分析し、その人の性格・興味・価値観に最適な誕生日プレゼントを見つけてくれます。

### ✨ 主な特徴
- 🤖 **高度なAI分析**: Reddit投稿・コメントから人格分析
- 🎯 **個人特化提案**: 3つの厳選されたギフト推薦
- 🛒 **直接購入連携**: Amazon・楽天・Yahoo!での即座検索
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
│   │   │   ├── UserForm.tsx     # フォーム処理
│   │   │   ├── ResultDisplay.tsx # 結果表示
│   │   │   └── Icons.tsx        # 軽量SVGアイコン
│   │   ├── hooks/               # カスタムフック
│   │   │   └── useFormValidation.ts
│   │   ├── types/               # 型定義
│   │   │   └── index.ts         # 統合型システム
│   │   ├── App.tsx              # メインアプリ (347行)
│   │   ├── HeartProgress.tsx    # プログレス表示
│   │   └── index.css            # CSS animations
│   └── package.json             # 8個の必要最小限依存関係
├── backend/                     # バックエンド (FastAPI)
│   ├── main.py                  # メインAPI (125行)
│   ├── reddit_unified.py        # 統合Reddit処理
│   ├── gift_service.py          # ギフト推薦ロジック
│   ├── error_handlers.py        # エラーハンドリング
│   ├── keyword_optimizer.py     # 検索最適化
│   ├── reddit_official_api.py   # OAuth処理
│   ├── prompts/
│   │   └── gift_analysis_prompt.txt  # 外部化プロンプト
│   └── requirements.txt         # Python依存関係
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

1. **Reddit ユーザー名入力**: 分析したいユーザー名を入力
2. **予算・関係性設定**: より精密な提案のため設定（任意）
3. **AI分析実行**: 投稿とコメントをリアルタイム分析
4. **結果確認**: 
   - 👤 **ユーザープロフィール**: 興味・性格・価値観
   - 🎁 **3つのギフト提案**: 具体的な推薦理由付き
5. **直接購入**: Amazon・楽天・Yahoo!で即座に検索

---

## 🔥 最適化実績

### パフォーマンス指標
| 項目 | 開始時 | 最適化後 | 改善率 |
|------|--------|----------|--------|
| **main.py** | 865行 | 125行 | **85%削減** |
| **App.tsx** | 756行 | 347行 | **54%削減** |
| **node_modules** | 477MB | 454MB | **5%削減** |
| **依存関係** | 20個 | 8個 | **60%削減** |
| **アーキテクチャ** | モノリス | モジュラー | **完全分離** |

### 技術的改善
- ✅ **framer-motion削除** → CSS animations（22MB削減）
- ✅ **lucide-react削除** → 軽量SVGアイコン
- ✅ **コンポーネント分割** → 保守性向上
- ✅ **TypeScript型統合** → 型安全性確保
- ✅ **React.memo最適化** → レンダリング効率化
- ✅ **統合API処理** → バックエンド重複削除

---

## 🎯 主要機能

### 🤖 AI分析エンジン
- **深度分析**: 投稿+コメント統合分析
- **品質重視**: スコアベースコンテンツ選別
- **時系列考慮**: 最近の投稿により高い重み
- **多軸プロフィール**: 興味・性格・価値観の3軸分析

### 🎁 インテリジェント推薦
- **3つの厳選提案**: 最推薦・実用性・サプライズ
- **詳細根拠**: 具体的投稿引用による推薦理由
- **購入最適化**: プラットフォーム別キーワード最適化

### 💻 モダンUI/UX
- **ガラスモーフィズム**: 透明感のある洗練デザイン
- **アニメーション**: CSS最適化による滑らかな動作
- **レスポンシブ**: 全デバイス完全対応
- **アクセシビリティ**: WCAG準拠

---

## 🔧 開発者向け

### アーキテクチャ原則
- **モジュラー設計**: 機能別完全分離
- **型安全性**: TypeScript完全活用  
- **パフォーマンス**: React.memo + useCallback
- **保守性**: 単一責任原則遵守

### API仕様
```http
GET /analyze?reddit_id={username}&min_budget={amount}&max_budget={amount}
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
      "reason": "r/programmingでの活発な議論から...",
      "category": "書籍・学習",
      "amazon_link": "https://amazon.co.jp/s?k=..."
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

## 🧪 テスト & 品質

### テスト実行
```bash
# フロントエンド
cd frontend && npm test

# バックエンド  
cd backend && python -m pytest test_main.py -v
```

### 品質指標
- **型安全性**: TypeScript 100%カバー
- **コンポーネント**: React.memo最適化
- **エラーハンドリング**: 統合エラー管理
- **パフォーマンス**: Lighthouse 90+スコア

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