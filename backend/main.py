from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import google.generativeai as genai
import os
from dotenv import load_dotenv
from typing import List, Dict
import json
import time
import asyncio
import urllib.parse
from datetime import datetime, timedelta
from keyword_optimizer import KeywordOptimizer

load_dotenv()

# API制限管理用のグローバル変数
last_request_time = None
daily_request_count = 0
daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)

# キーワード最適化用のインスタンス
keyword_optimizer = KeywordOptimizer()

app = FastAPI()

# CORS設定 - セキュリティ向上のため具体的なオリジンを指定
allowed_origins = [
    "http://localhost:3000",  # 開発環境
    "http://127.0.0.1:3000",  # 開発環境（別IP）
    # 本番環境用のドメインを追加する場合は以下に追記
    # "https://yourdomain.com",
    # "https://www.yourdomain.com",
]

# 環境変数でCORSオリジンを上書き可能
env_origins = os.getenv("CORS_ORIGINS")
if env_origins:
    allowed_origins.extend(env_origins.split(","))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],  # 必要なメソッドのみ許可
    allow_headers=["Content-Type", "Authorization"],  # 必要なヘッダーのみ許可
)

# Configure Gemini API
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set. Please check your .env file.")

genai.configure(api_key=api_key)

def optimize_search_keywords(gift_name: str, category: str = "", platform: str = "amazon") -> str:
    """
    ギフト名を実際に購入可能な検索キーワードに最適化する
    KeywordOptimizerクラスを使用して、Amazon・楽天で検索しやすいキーワードに変換
    
    Args:
        gift_name: 元のギフト名
        category: ギフトのカテゴリ（任意）
        platform: 検索プラットフォーム ("amazon" or "rakuten")
    
    Returns:
        最適化されたキーワード文字列
    """
    try:
        result = keyword_optimizer.optimize_keywords(gift_name, category)
        
        if platform == "rakuten":
            optimized = result["rakuten_keywords"]
        else:
            optimized = result["amazon_keywords"]
        
        print(f"🔧 キーワード最適化: '{gift_name}' → '{optimized}' (platform: {platform})")
        
        # 空の場合は元の名前をフォールバック
        if not optimized.strip():
            optimized = gift_name
            
        return optimized
        
    except Exception as e:
        print(f"⚠️ キーワード最適化エラー: {str(e)}")
        # エラー時は元の名前を返す
        return gift_name

def generate_amazon_search_url(gift_name: str, category: str = "") -> str:
    """
    ギフト名からAmazon検索URLを生成する（最適化されたキーワードを使用）
    """
    # キーワードを最適化
    optimized_keywords = optimize_search_keywords(gift_name, category, "amazon")
    
    # URLエンコードしてAmazon検索URLを作成
    encoded_keywords = urllib.parse.quote(optimized_keywords)
    amazon_url = f"https://www.amazon.co.jp/s?k={encoded_keywords}&__mk_ja_JP=%E3%82%AB%E3%82%BF%E3%82%AB%E3%83%8A&ref=nb_sb_noss"
    
    return amazon_url

def generate_rakuten_search_url(gift_name: str, category: str = "") -> str:
    """
    ギフト名から楽天検索URLを生成する（最適化されたキーワードを使用）
    """
    optimized_keywords = optimize_search_keywords(gift_name, category, "rakuten")
    encoded_keywords = urllib.parse.quote(optimized_keywords)
    rakuten_url = f"https://search.rakuten.co.jp/search/mall/{encoded_keywords}/"
    return rakuten_url

def create_fallback_result() -> Dict:
    """
    AI生成エラー時のフォールバック結果を作成する
    """
    fallback_result = {
        "user_profile": {
            "interests": ["詳細な分析が必要", "投稿内容の確認が必要", "趣味の特定が必要"],
            "personality_traits": ["分析中", "データ不足", "追加情報が必要"],
            "values": ["価値観の分析中", "詳細確認が必要"]
        },
        "gift_recommendations": [
            {
                "name": "マルチカテゴリギフトカード",
                "reason": "様々な趣味・興味に対応できる汎用性の高いギフトカードで、受け取った方が自由に選べます",
                "category": "ギフトカード",
                "amazon_keywords": "Amazonギフトカード"
            },
            {
                "name": "体験ギフトカタログ", 
                "reason": "多様な体験から選べるカタログギフトで、新しい趣味や興味を見つけるきっかけになります",
                "category": "体験・カタログギフト",
                "amazon_keywords": "体験ギフト カタログ"
            },
            {
                "name": "セレクトギフトボックス",
                "reason": "幅広いジャンルから厳選されたアイテムの詰め合わせで、様々な好みに対応できます",
                "category": "ギフトセット",
                "amazon_keywords": "ギフトボックス セット"
            }
        ]
    }
    
    # Amazon, 楽天リンクを追加
    for gift in fallback_result["gift_recommendations"]:
        amazon_search_keywords = gift.get("amazon_keywords", gift["name"])
        rakuten_search_keywords = gift.get("rakuten_keywords", gift["name"])
        category = gift.get("category", "")
        gift["amazon_link"] = generate_amazon_search_url(amazon_search_keywords, category)
        gift["rakuten_link"] = generate_rakuten_search_url(rakuten_search_keywords, category)

    return fallback_result

@app.get("/")
async def root():
    return {"message": "EmotiGift API is running"}

@app.get("/analyze")
async def analyze_reddit_user(id: str):
    if not id:
        raise HTTPException(status_code=400, detail="Reddit ID is required")
    
    try:
        reddit_posts = await fetch_reddit_posts(id)
        
        if not reddit_posts:
            raise HTTPException(status_code=404, detail="No posts found for this user")
        
        recommendations = await generate_gift_recommendations(reddit_posts, id)
        
        return recommendations
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def fetch_reddit_posts(username: str) -> str:
    headers = {'User-Agent': 'EmotiGift/1.0'}
    # 環境変数で制御可能なReddit取得件数
    fetch_limit = int(os.getenv("REDDIT_FETCH_LIMIT", "150"))
    url = f"https://www.reddit.com/user/{username}/submitted.json?limit={fetch_limit}"
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        # Check if response is JSON
        try:
            data = response.json()
        except ValueError:
            # If we can't parse JSON, Reddit likely returned HTML
            print(f"⚠️ Reddit returned HTML instead of JSON. Response content type: {response.headers.get('content-type', 'unknown')}")
            print(f"Response status: {response.status_code}")
            print(f"Response length: {len(response.text)}")
            raise HTTPException(status_code=503, detail="Reddit API is not accessible. The service may be temporarily unavailable or blocking automated requests.")
        
        posts = data.get('data', {}).get('children', [])
        
        # 投稿を品質でソートし、上位のみを選択
        quality_posts = []
        for post in posts:
            post_data = post.get('data', {})
            title = post_data.get('title', '')
            selftext = post_data.get('selftext', '')
            subreddit = post_data.get('subreddit', '')
            score = post_data.get('score', 0)
            num_comments = post_data.get('num_comments', 0)
            
            # より精密な品質スコア計算
            text_quality = min(len(selftext) / 20, 50)  # テキスト長ボーナス（最大50点）
            engagement_score = min(score * 2, 100)       # エンゲージメント（最大100点）
            discussion_score = min(num_comments * 3, 75) # 議論活発度（最大75点）
            
            quality_score = engagement_score + discussion_score + text_quality
            
            # 最低品質基準をクリアした投稿のみ
            if title and (selftext or score > 0) and quality_score > 0:
                quality_posts.append({
                    'text': f"Subreddit: r/{subreddit}\nTitle: {title}\nContent: {selftext}\nEngagement: {score}↑ {num_comments}💬\n---",
                    'quality': quality_score,
                    'length': len(title) + len(selftext),
                    'subreddit': subreddit
                })
        
        # 品質順でソートし、多様性も考慮して選択
        quality_posts.sort(key=lambda x: x['quality'], reverse=True)
        max_posts = int(os.getenv("MAX_REDDIT_POSTS", "50"))
        
        # 個人の特徴を最大限反映させる選択
        selected_posts = []
        used_subreddits = {}
        
        # 最も頻繁に投稿しているサブレディットを特定
        subreddit_counts = {}
        for post in quality_posts:
            sub = post.get('subreddit', 'unknown')
            subreddit_counts[sub] = subreddit_counts.get(sub, 0) + 1
        
        # 頻度順にソート
        top_subreddits = sorted(subreddit_counts.items(), key=lambda x: x[1], reverse=True)
        
        # メインのサブレディット（上位3つ）からは多めに取得を許可
        main_subreddits = [sub[0] for sub in top_subreddits[:3]] if top_subreddits else []
        
        for post in quality_posts:
            if len(selected_posts) >= max_posts:
                break
                
            subreddit = post.get('subreddit', 'unknown')
            
            # メインのサブレディットからは最大10件、その他は最大2件
            if subreddit in main_subreddits:
                max_from_sub = 10
            else:
                max_from_sub = 2
                
            if used_subreddits.get(subreddit, 0) < max_from_sub:
                selected_posts.append(post)
                used_subreddits[subreddit] = used_subreddits.get(subreddit, 0) + 1
        
        # テキスト長を制限しながら投稿をまとめる
        post_texts = []
        total_length = 0
        max_length = int(os.getenv("MAX_TEXT_LENGTH", "15000"))
        
        for post in selected_posts:
            if total_length + post['length'] <= max_length:
                post_texts.append(post['text'])
                total_length += post['length']
            else:
                break
        
        result_text = "\n".join(post_texts)
        
        # 詳細なログ出力
        unique_subreddits = len(set(post.get('subreddit', 'unknown') for post in selected_posts))
        avg_quality = sum(post['quality'] for post in selected_posts) / len(selected_posts) if selected_posts else 0
        
        print(f"📊 Data Processing Summary:")
        print(f"   • Total fetched: {len(posts)} posts")
        print(f"   • Quality filtered: {len(quality_posts)} posts")
        print(f"   • Finally selected: {len(selected_posts)} posts")
        print(f"   • Unique subreddits: {unique_subreddits}")
        print(f"   • Average quality score: {avg_quality:.1f}")
        print(f"   • Final text length: {len(result_text):,} characters")
        
        return result_text
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Request error: {str(e)}")
        raise HTTPException(status_code=503, detail="Reddit service is currently unavailable. Please try again later.")
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred while fetching Reddit data.")

async def generate_gift_recommendations(posts: str, username: str) -> Dict:
    global last_request_time, daily_request_count, daily_reset_time
    
    # 日次制限のリセットチェック
    now = datetime.now()
    if now >= daily_reset_time:
        daily_request_count = 0
        daily_reset_time = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        print("🔄 Daily API limit reset")
    
    # 日次制限チェック（1日1500リクエスト制限、安全のため1200に設定）
    if daily_request_count >= 1200:
        raise HTTPException(status_code=429, detail="Daily API limit reached. Please try again tomorrow.")
    
    # 分間制限チェック（1分間15リクエスト制限、安全のため13リクエストに設定）
    if last_request_time:
        time_since_last = (now - last_request_time).total_seconds()
        min_interval = 60 / 13  # 約4.6秒間隔で安全確保
        if time_since_last < min_interval:
            wait_time = min_interval - time_since_last
            print(f"⏱️ Rate limit protection: waiting {wait_time:.1f} seconds")
            await asyncio.sleep(wait_time)
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    # レート制限対策: リクエスト間隔を制御（バランス重視：速度と安全性の最適化）
    rate_limit_delay = float(os.getenv("GEMINI_RATE_LIMIT_DELAY", "3"))
    await asyncio.sleep(rate_limit_delay)
    
    # リクエスト時刻を記録
    last_request_time = datetime.now()
    daily_request_count += 1
    
    print(f"🔢 API Request #{daily_request_count} (Daily limit: 1200)")
    
    prompt = f"""
    あなたは優秀なプレゼント選びの専門家です。以下のRedditユーザー「{username}」の投稿内容を詳細に分析し、
    その人だけの個性と特徴を深く理解した上で、本当に喜んでもらえそうな誕生日プレゼントを3つ提案してください。
    
    Reddit投稿データ:
    {posts}
    
    **分析の重要なポイント:**
    1. 投稿している特定のサブレディット（コミュニティ）から、その人の実際の趣味・専門分野を特定する
    2. 投稿の文体・トーン・内容から、その人独特の性格や価値観を読み取る
    3. 投稿で言及している具体的な商品・ブランド・活動・場所などの固有名詞に注目する
    4. その人が抱えている課題や悩み、目標や憧れを投稿から推測する
    5. コメントの内容から、人との関わり方や社会性を分析する

    **出力フォーマット (※ 必ずJSON形式で、ダブルクォート使用)**
    出力は以下のJSON形式に従ってください：
    - 出力はJSONオブジェクト本体のみです。
    - 前置き・後置きのテキスト、コメント、Markdown記法（例：```json）は絶対に使わないでください。
    - JSON内の文字列はすべてダブルクォート（"）で囲ってください。
    - null や undefined は使わないでください。データがない場合は空文字 "" または空配列 [] を使用してください。
    - 理由の中で他人のコメント等を引用する際は、"（ダブルクォート）ではなく、日本語の「」を使用してください（エスケープミスを避けるため）。
    - UTF-8で正確に文字を出力してください。
    - reason文は読みやすくするため、適切な箇所で改行（\\n\\n）を入れて段落分けしてください。
    
    以下のJSON形式で回答してください：
    {{
    "user_profile": {{
        "interests": ["この人特有の具体的な興味1", "投稿から読み取れる専門分野2", "個人的な趣味・嗜好3"],
        "personality_traits": ["投稿の文体から読み取れる性格1", "コメントから見える人柄2", "特徴的な思考パターン3"],
        "values": ["投稿から見える価値観1", "大切にしていること2"]
    }},
    "gift_recommendations": [
        {{
        "name": "その人の投稿内容から導き出された非常に具体的なプレゼント名1",
        "reason": "投稿の●●というコメントから、この人は○○に興味があることが分かります。\n\n特に△△について言及していることから、□□のようなプレゼントが最適な理由を具体的に説明します。",
        "category": "カテゴリー",
        "amazon_keywords": "実際に購入可能な具体的検索キーワード(Amazon用)",
        "rakuten_keywords": "実際に購入可能な具体的検索キーワード(楽天用。Amazonにしかない商品名の場合は楽天で検索しやすい代替キーワードを記載してください)"
        }},
        {{
        "name": "その人の特定の投稿や関心事から導き出されたプレゼント名2",
        "reason": "r/○○サブレディットでの投稿から、この人は△△の専門知識があることが分かります。\n\n□□に課題を感じている様子も伺えるため、××のようなプレゼントが最適です。",
        "category": "カテゴリー",
        "amazon_keywords": "実際に購入可能な具体的検索キーワード(Amazon用)",
        "rakuten_keywords": "実際に購入可能な具体的検索キーワード(楽天用。Amazonにしかない商品名の場合は楽天で検索しやすい代替キーワードを記載してください)"
        }},
        {{
        "name": "その人の価値観や悩みから導き出された意外性のあるプレゼント名3",
        "reason": "投稿全体のトーンから、この人は○○を重視していることが分かります。\n\n△△に対する独特な見解も持っており、□□という投稿から××への関心も伺えます。\n\n意外性がありながらも的確なプレゼントです。",
        "category": "カテゴリー",
        "amazon_keywords": "実際に購入可能な具体的検索キーワード(Amazon用)",
        "rakuten_keywords": "実際に購入可能な具体的検索キーワード(楽天用。Amazonにしかない商品名の場合は楽天で検索しやすい代替キーワードを記載してください)"
        }}
    ]
    }}


    **避けるべき分析 (重要！)**
    - 「オンラインが好き」「情報収集」「コミュニティ活動」等のReddit利用者なら誰でも当てはまる分析
    - 「高性能パソコン」「ヘッドフォン」「書籍」等のネットユーザーなら欲しそうな汎用商品
    - 表面的な分析や、誰にでも当てはまりそうなプレゼント提案
    
    **検索キーワード生成の重要ルール（最重要！）**
    
    amazon_keywords と rakuten_keywords は、以下の条件を満たす「実際にAmazon/楽天で商品が見つかる検索ワード」にしてください：
    
    1. **必須条件**: 
       - 2〜4語以内の単純なキーワード
       - 一般的な商品カテゴリ名を使用
       - 抽象的な表現は一切使用禁止
       - 必ずカタカナ・ひらがな・漢字の一般的な商品名にする
    
    2. **禁止ワード一覧**（これらを使うと商品が見つからない）:
       - システム、環境、ソリューション、プラットフォーム、サービス
       - 体験、カスタマイズ、プロフェッショナル、エクスペリエンス
       - パーソナライズド、最適化された、高性能な、革新的な
       - 支援、構築、統合型、向け、用の、ための
    
    3. **正しいキーワード変換例**:
       - 誤：「カスタマイズ可能なプログラミング環境構築ツール」 → 正：「プログラミング本」
       - 誤：「React開発者向けの高性能デバッグ環境」 → 正：「JavaScript 入門書」
       - 誤：「プロフェッショナル音楽制作環境ヘッドホン」 → 正：「モニターヘッドホン」
       - 誤：「MacBook Pro用の革新的キーボード」 → 正：「ワイヤレスキーボード」
       - 誤：「健康管理システム統合型スマートウォッチ」 → 正：「スマートウォッチ」
       - 誤：「アウトドア体験ギフトセット」 → 正：「キャンプ用品」
       - 誤：「創作活動支援デジタルツール」 → 正：「ペンタブレット」
    
    4. **カテゴリ別の推奨キーワード**:
       - プログラミング関係 → 「プログラミング本」「技術書」「入門書」
       - 音楽関係 → 「ヘッドホン」「イヤホン」「スピーカー」
       - ゲーム関係 → 「ゲーミングマウス」「ゲームコントローラー」
       - 健康関係 → 「フィットネス」「スマートウォッチ」「体重計」
       - インテリア関係 → 「LED照明」「クッション」「雑貨」
       - キッチン関係 → 「調理器具」「食器」「キッチン雑貨」
       - アウトドア関係 → 「キャンプ用品」「アウトドアグッズ」
    
    **重要**: プレゼント名がどんなに具体的でも、amazon_keywords/rakuten_keywordsは上記の「シンプルで一般的な商品名」にしてください。
    
    **最終確認**: 回答前に、amazon_keywords と rakuten_keywords が以下の条件を満たしているか必ず確認してください：
    ✓ 2〜4語以内か？
    ✓ 禁止ワードを含んでいないか？
    ✓ 実際にその単語でAmazon/楽天を検索したら商品が出てくるか？
    ✓ 一般的な商品カテゴリ名になっているか？
    """
    
    try:
        print(f"🤖 Sending request to Gemini API...")
        response = model.generate_content(prompt)
        print(f"✅ Received response from Gemini API")
        
        if not response or not hasattr(response, 'text'):
            print(f"❌ Invalid response from Gemini API: {response}")
            raise Exception("Invalid response from Gemini API")
        
        response_text = response.text.strip()
        print(f"📝 Raw response length: {len(response_text)} characters")
        print(f"📝 Raw response start: {response_text[:200]}...")
        
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        print(f"🔧 Cleaned response length: {len(response_text)} characters")
        
        result = json.loads(response_text)
        print(f"✅ Successfully parsed JSON response")
        print(f"📊 Response keys: {list(result.keys())}")
        
        # 各ギフト提案にAmazon, 楽天検索リンクを追加
        for gift in result.get("gift_recommendations", []):
            # AIが生成したamazon_keywordsを優先使用、なければフォールバック
            amazon_search_keywords = gift.get("amazon_keywords", gift["name"])
            rakuten_search_keywords = gift.get("rakuten_keywords", gift["name"])
            category = gift.get("category", "")
            gift["amazon_link"] = generate_amazon_search_url(amazon_search_keywords, category)
            gift["rakuten_link"] = generate_rakuten_search_url(rakuten_search_keywords, category)
        
        print(f"🎁 Generated {len(result.get('gift_recommendations', []))} recommendations")
        return result
        
    except Exception as e:
        # レート制限エラーの場合は再試行
        if "429" in str(e) or "quota" in str(e).lower():
            print(f"Rate limit hit, waiting 10 seconds before retry...")
            await asyncio.sleep(10)
            try:
                response = model.generate_content(prompt)
                response_text = response.text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                result = json.loads(response_text)
                
                # 再試行成功時もAmazon, 楽天リンクを追加
                for gift in result.get("gift_recommendations", []):
                    amazon_search_keywords = gift.get("amazon_keywords", gift["name"])
                    rakuten_search_keywords = gift.get("rakuten_keywords", gift["name"])
                    category = gift.get("category", "")
                    gift["amazon_link"] = generate_amazon_search_url(amazon_search_keywords, category)
                    gift["rakuten_link"] = generate_rakuten_search_url(rakuten_search_keywords, category)
                
                return result
            except:
                pass  # フォールバック処理へ
        
        # JSON解析エラーまたはその他のエラーの場合
        print(f"AI generation error, using fallback: {str(e)}")
        
        # フォールバック処理
        return create_fallback_result()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)