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
from reddit_official_api import RedditOfficialAPI

load_dotenv()

# API制限管理
last_request_time = None
daily_request_count = 0
daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)

keyword_optimizer = KeywordOptimizer()
app = FastAPI()

# CORS設定
allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# 環境変数からCORS設定を追加
env_origins = os.getenv("CORS_ORIGINS")
if env_origins:
    allowed_origins.extend(env_origins.split(","))

# 開発環境では全て許可
if os.getenv("ENVIRONMENT") == "development":
    allowed_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Gemini API設定
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY環境変数が設定されていません。.envファイルを確認してください。")

genai.configure(api_key=api_key)

def optimize_search_keywords(gift_name: str, category: str = "", platform: str = "amazon") -> str:
    """ギフト名を検索しやすいキーワードに最適化"""
    try:
        result = keyword_optimizer.optimize_keywords(gift_name, category)
        
        if platform == "rakuten":
            optimized = result["rakuten_keywords"]
        else:
            optimized = result["amazon_keywords"]
        
        if not optimized.strip():
            optimized = gift_name
        return optimized
    except Exception as e:
        return gift_name

def generate_amazon_search_url(gift_name: str, category: str = "") -> str:
    """Amazon検索URL生成"""
    optimized_keywords = optimize_search_keywords(gift_name, category, "amazon")
    encoded_keywords = urllib.parse.quote(optimized_keywords)
    return f"https://www.amazon.co.jp/s?k={encoded_keywords}&__mk_ja_JP=%E3%82%AB%E3%82%BF%E3%82%AB%E3%83%8A&ref=nb_sb_noss"

def generate_rakuten_search_url(gift_name: str, category: str = "") -> str:
    """楽天検索URL生成"""
    optimized_keywords = optimize_search_keywords(gift_name, category, "rakuten")
    encoded_keywords = urllib.parse.quote(optimized_keywords)
    return f"https://search.rakuten.co.jp/search/mall/{encoded_keywords}/"

def generate_yahoo_search_url(gift_name: str, category: str = "") -> str:
    """Yahoo!ショッピング検索URL生成"""
    optimized_keywords = optimize_search_keywords(gift_name, category, "yahoo")
    encoded_keywords = urllib.parse.quote(optimized_keywords)
    return f"https://shopping.yahoo.co.jp/search?p={encoded_keywords}"


@app.get("/")
async def root():
    return {"message": "EmotiGift API is running", "cors_origins": allowed_origins}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/analyze")
async def analyze_reddit_user(
    reddit_id: str,
    min_budget: int = None,
    max_budget: int = None,
    relationship: str = None,
    gender: str = None,
    age: str = None,
    occasion: str = None,
    additional_info: str = None
):
    if not reddit_id:
        raise HTTPException(status_code=400, detail="Reddit IDが必要です")
    
    # 追加情報を辞書にまとめる
    additional_info_dict = {
        "min_budget": min_budget,
        "max_budget": max_budget,
        "relationship": relationship,
        "gender": gender,
        "age": age,
        "occasion": occasion,
        "additional_info": additional_info
    }
    
    try:
        # 環境変数でOAuth使用を確認
        use_oauth = os.getenv("REDDIT_CLIENT_ID") and os.getenv("REDDIT_CLIENT_SECRET")
        
        if use_oauth:
            print(f"Attempting OAuth authentication for user {reddit_id}")
            reddit_posts = await fetch_reddit_posts_oauth(reddit_id)
        else:
            print(f"Using non-OAuth method for user {reddit_id}")
            reddit_posts = await fetch_reddit_posts(reddit_id)
        
        if not reddit_posts:
            # Reddit APIアクセス失敗時はエラーを返す
            raise HTTPException(
                status_code=404,
                detail=f"Reddit user '{reddit_id}' の投稿データを取得できませんでした。ユーザー名を確認するか、別のアカウントをお試しください。"
            )
        
        recommendations = await generate_gift_recommendations(reddit_posts, reddit_id, additional_info_dict)
        
        return recommendations
        
    except HTTPException as http_ex:
        # HTTPExceptionはそのまま再発生（適切なエラーメッセージと共に）
        raise
    except Exception as e:
        # その他のエラーの場合も適切なエラーメッセージを返す
        print(f"Unexpected error for user {reddit_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="プレゼント分析中に問題が発生しました。しばらく時間をおいてから再度お試しください。"
        )

# User-Agentのローテーション用リスト（より信頼性の高いUA）
USER_AGENTS = [
    'EmotiGift/1.0 (https://emotigift.vercel.app; contact@emotigift.com)',
    'Mozilla/5.0 (compatible; EmotiGift/1.0; +https://emotigift.vercel.app)',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
]

async def fetch_reddit_posts_oauth(username: str) -> str:
    """OAuth認証を使用してReddit投稿を取得"""
    try:
        reddit_api = RedditOfficialAPI()
        posts = reddit_api.fetch_user_posts(username)
        
        if not posts:
            raise HTTPException(
                status_code=404, 
                detail=f"Reddit user '{username}' の投稿が見つかりません。"
            )
        
        # 既存の形式に変換
        post_texts = []
        for post in posts:
            post_data = post.get('data', {})
            title = post_data.get('title', '')
            selftext = post_data.get('selftext', '')
            subreddit = post_data.get('subreddit', '')
            score = post_data.get('score', 0)
            num_comments = post_data.get('num_comments', 0)
            
            if title:
                post_text = f"Subreddit: r/{subreddit}\nTitle: {title}\nContent: {selftext}\nEngagement: {score}↑ {num_comments}💬\n---"
                post_texts.append(post_text)
        
        return "\n".join(post_texts)
        
    except Exception as e:
        print(f"OAuth API error: {str(e)}")
        # OAuth失敗時はNon-OAuth方式にフォールバック
        return await fetch_reddit_posts(username)

async def fetch_reddit_posts(username: str) -> str:
    import random
    
    # ランダムなUser-Agentを選択
    user_agent = random.choice(USER_AGENTS)
    
    headers = {
        'User-Agent': user_agent,
        'Accept': 'application/json, text/html, */*',
        'Accept-Language': 'en-US,en;q=0.9,ja;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Cache-Control': 'no-cache',
        'Pragma': 'no-cache',
        'Connection': 'keep-alive'
    }
    
    # より自然なリクエスト間隔（3-8秒のランダム待機）
    await asyncio.sleep(random.uniform(3, 8))
    fetch_limit = int(os.getenv("REDDIT_FETCH_LIMIT", "25"))
    
    # Reddit API代替手段の試行順序
    urls_to_try = [
        f"https://www.reddit.com/user/{username}/submitted.json?limit={fetch_limit}",
        f"https://old.reddit.com/user/{username}/submitted.json?limit={fetch_limit}",
        f"https://api.reddit.com/user/{username}/submitted?limit={fetch_limit}"
    ]
    
    try:
        # リトライ機能付きでリクエスト（指数バックオフ）
        import time
        response = None
        last_error = None
        
        # 複数のURLを順次試行
        for url in urls_to_try:
            print(f"Trying URL: {url}")
            for attempt in range(2):  # URLごとに2回まで試行
                try:
                    # セッションを使用してコネクション再利用
                    session = requests.Session()
                    session.headers.update(headers)
                    
                    response = session.get(url, timeout=15, allow_redirects=True)
                    
                    # レート制限チェック
                    if response.status_code == 429:
                        wait_time = int(response.headers.get('retry-after', 60))
                        print(f"Rate limited, waiting {wait_time} seconds")
                        await asyncio.sleep(wait_time)
                        continue
                    
                    # ステータスコードチェック
                    if response.status_code == 404:
                        print(f"404 for URL: {url}, trying next URL")
                        break  # 次のURLを試行
                    elif response.status_code == 403:
                        print(f"403 for URL: {url}, trying next URL")
                        break  # 次のURLを試行
                    elif response.status_code == 503:
                        # サービス利用不可の場合は待機してリトライ
                        await asyncio.sleep(10 * (attempt + 1))
                        continue
                    
                    response.raise_for_status()
                    # 成功した場合、ループを抜ける
                    break
                except HTTPException:
                    # HTTPExceptionは即座に再発生
                    raise
                except requests.exceptions.RequestException as e:
                    last_error = e
                    if attempt == 1:  # このURLでの最後の試行
                        print(f"Failed all attempts for URL: {url}, error: {e}")
                        break
                    # 指数バックオフで待機
                    wait_time = (2 ** attempt) + random.uniform(1, 3)
                    await asyncio.sleep(wait_time)
            else:
                # 内側のループが正常に完了した場合（break されなかった場合）
                continue
            # 内側のループが break で抜けた場合、外側のループも継続
            break
        
        # 全てのURLで失敗した場合
        if response is None or response.status_code != 200:
            raise HTTPException(
                status_code=404, 
                detail=f"Reddit user '{username}' が見つかりません。ユーザー名を確認してください。"
            )
        
        # Check if response is JSON
        try:
            data = response.json()
        except ValueError:
            raise HTTPException(status_code=503, detail="Reddit APIにアクセスできません。サービスが一時的に利用できないか、自動リクエストがブロックされている可能性があります。")
        
        posts = data.get('data', {}).get('children', [])
        
        # 投稿が0件の場合もエラーとする（ユーザーは存在するが投稿がないか、削除されたアカウント）
        if not posts:
            raise HTTPException(
                status_code=404, 
                detail=f"Reddit user '{username}' の投稿が見つかりません。投稿がないか、削除されたアカウントの可能性があります。"
            )
        
        quality_posts = []
        for post in posts:
            post_data = post.get('data', {})
            title = post_data.get('title', '')
            selftext = post_data.get('selftext', '')
            subreddit = post_data.get('subreddit', '')
            score = post_data.get('score', 0)
            num_comments = post_data.get('num_comments', 0)
            
            # 品質スコア計算
            text_quality = min(len(selftext) / 20, 50)
            engagement_score = min(score * 2, 100)
            discussion_score = min(num_comments * 3, 75)
            quality_score = engagement_score + discussion_score + text_quality
            
            if title and (selftext or score > 0) and quality_score > 0:
                quality_posts.append({
                    'text': f"Subreddit: r/{subreddit}\nTitle: {title}\nContent: {selftext}\nEngagement: {score}↑ {num_comments}💬\n---",
                    'quality': quality_score,
                    'length': len(title) + len(selftext),
                    'subreddit': subreddit
                })
        
        # 品質順でソート
        quality_posts.sort(key=lambda x: x['quality'], reverse=True)
        max_posts = int(os.getenv("MAX_REDDIT_POSTS", "50"))
        
        selected_posts = []
        used_subreddits = {}
        
        # サブレディット頻度を計算
        subreddit_counts = {}
        for post in quality_posts:
            sub = post.get('subreddit', 'unknown')
            subreddit_counts[sub] = subreddit_counts.get(sub, 0) + 1
        
        top_subreddits = sorted(subreddit_counts.items(), key=lambda x: x[1], reverse=True)
        main_subreddits = [sub[0] for sub in top_subreddits[:3]] if top_subreddits else []
        
        for post in quality_posts:
            if len(selected_posts) >= max_posts:
                break
                
            subreddit = post.get('subreddit', 'unknown')
            max_from_sub = 10 if subreddit in main_subreddits else 2
                
            if used_subreddits.get(subreddit, 0) < max_from_sub:
                selected_posts.append(post)
                used_subreddits[subreddit] = used_subreddits.get(subreddit, 0) + 1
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
        
        # データ処理完了
        # 投稿内容が非常に少なすぎる場合のエラー（閾値を下げて、より多くのケースで分析実行）
        if len(post_texts) < 1 or total_length < 100:
            print(f"Warning: Insufficient post data for user {username}. Posts: {len(post_texts)}, Total length: {total_length}")
            raise HTTPException(
                status_code=404,
                detail=f"Reddit user '{username}' の投稿データが不足しています。プレゼント提案にはある程度の投稿履歴が必要です。より活発に投稿しているアカウントをお試しください。"
            )
        
        # データが少ない場合の警告（エラーではなく分析は続行）
        if len(post_texts) < 3 or total_length < 500:
            print(f"Warning: Limited but analyzable post data for user {username}. Posts: {len(post_texts)}, Total length: {total_length}. Proceeding with analysis.")
        
        return result_text
        
    except requests.exceptions.RequestException as e:
        # Reddit APIアクセスエラーの詳細な判定
        error_msg = str(e).lower()
        
        if "404" in error_msg or "not found" in error_msg:
            raise HTTPException(
                status_code=404, 
                detail=f"Reddit user '{username}' が見つかりません。ユーザー名を確認してください。"
            )
        elif "403" in error_msg or "forbidden" in error_msg:
            raise HTTPException(
                status_code=403, 
                detail=f"Reddit user '{username}' の投稿にアクセスできません。プライベートアカウントまたは削除されたアカウントの可能性があります。"
            )
        elif "timeout" in error_msg:
            raise HTTPException(
                status_code=504, 
                detail="Reddit APIへの接続がタイムアウトしました。しばらく時間をおいてから再度お試しください。"
            )
        else:
            raise HTTPException(
                status_code=503, 
                detail="Reddit APIに一時的にアクセスできません。しばらく時間をおいてから再度お試しください。"
            )
    except HTTPException:
        # HTTPExceptionはそのまま再発生（404, 403, 504など）
        raise
    except Exception as e:
        # その他の予期しないエラー
        error_msg = str(e).lower()
        print(f"Unexpected error in fetch_reddit_posts: {e}")  # ログ出力
        
        # ユーザー名に関連するエラーかチェック
        if "user" in error_msg and ("not found" in error_msg or "404" in error_msg):
            raise HTTPException(
                status_code=404, 
                detail=f"Reddit user '{username}' が見つかりません。ユーザー名のスペルを確認してください。"
            )
        
        raise HTTPException(
            status_code=500, 
            detail="Reddit データの取得中に予期しないエラーが発生しました。しばらく時間をおいてから再度お試しください。"
        )

async def generate_gift_recommendations(posts: str, username: str, additional_info: Dict = None) -> Dict:
    global last_request_time, daily_request_count, daily_reset_time
    
    # 日次制限のリセットチェック
    now = datetime.now()
    if now >= daily_reset_time:
        daily_request_count = 0
        daily_reset_time = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    
    # 日次制限チェック（1日1500リクエスト制限、安全のため1200に設定）
    if daily_request_count >= 1200:
        raise HTTPException(status_code=429, detail="本日のAPI利用制限に達しました。明日再度お試しください。")
    
    # 分間制限チェック（1分間15リクエスト制限、安全のため13リクエストに設定）
    if last_request_time:
        time_since_last = (now - last_request_time).total_seconds()
        min_interval = 60 / 13  # 約4.6秒間隔で安全確保
        if time_since_last < min_interval:
            wait_time = min_interval - time_since_last
            await asyncio.sleep(wait_time)
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    # レート制限対策: リクエスト間隔を制御（バランス重視：速度と安全性の最適化）
    rate_limit_delay = float(os.getenv("GEMINI_RATE_LIMIT_DELAY", "3"))
    await asyncio.sleep(rate_limit_delay)
    
    # リクエスト時刻を記録
    last_request_time = datetime.now()
    daily_request_count += 1
    
    # 追加情報の文字列を構築
    additional_info_text = ""
    if additional_info:
        info_parts = []
        min_budget = additional_info.get("min_budget")
        max_budget = additional_info.get("max_budget")
        if min_budget is not None or max_budget is not None:
            if min_budget and max_budget:
                budget_text = f"予算範囲: {min_budget:,}円〜{max_budget:,}円"
            elif min_budget:
                budget_text = f"最小予算: {min_budget:,}円以上"
            elif max_budget:
                budget_text = f"最大予算: {max_budget:,}円以下"
            info_parts.append(f"予算: {budget_text}")
        
        if additional_info.get("relationship"):
            info_parts.append(f"関係性: {additional_info['relationship']}")
        
        if additional_info.get("gender"):
            info_parts.append(f"性別: {additional_info['gender']}")
            
        if additional_info.get("age"):
            info_parts.append(f"年齢層: {additional_info['age']}")
            
        if additional_info.get("occasion"):
            info_parts.append(f"機会・シーン: {additional_info['occasion']}")
        
        # フリーテキストの追加情報
        free_text_info = additional_info.get("additional_info")
        if free_text_info and free_text_info.strip():
            info_parts.append(f"その他の情報: {free_text_info.strip()}")
        
        if info_parts:
            additional_info_text = f"""
    
    **追加情報（プレゼント選びの参考）:**
    {', '.join(info_parts)}
    
    ※ 上記の追加情報を必ず考慮して、以下の観点でプレゼントを選択してください：
    
    【予算制約】: 指定された予算範囲内で最適な価値を提供できる商品を選ぶ。予算が低い場合は実用性重視、高い場合は特別感・品質重視。
    【関係性考慮】: 恋人・パートナーなら親密で個人的なもの、友人なら気軽で実用的なもの、家族なら思いやりのあるもの、同僚なら適度にフォーマルなものを選ぶ。
    【シーン配慮】: 誕生日なら記念性重視、クリスマスなら季節感、記念日なら特別感、お祝いなら祝福感、感謝なら実用性を重視。
    【性別・年代】: 指定された性別・年代に適した商品ジャンルと価格帯を考慮。
    
    ※ 予算が指定されていない場合は、一般的な価格帯（5,000円〜15,000円程度）で提案してください。
    """

    prompt = f"""
    あなたは優秀なプレゼント選びの専門家です。以下のRedditユーザー「{username}」の投稿内容を詳細に分析し、
    その人だけの個性と特徴を深く理解した上で、本当に喜んでもらえそうなプレゼントを3つ提案してください。
    
    Reddit投稿データ:
    {posts}{additional_info_text}
    
    **分析の重要なポイント:**
    1. 投稿している特定のサブレディット（コミュニティ）から、その人の実際の趣味・専門分野を特定する
    2. 投稿の文体・トーン・内容から、その人独特の性格や価値観を読み取る
    3. 投稿で言及している具体的な商品・ブランド・活動・場所などの固有名詞に注目する
    4. その人が抱えている課題や悩み、目標や憧れを投稿から推測する
    5. コメントの内容から、人との関わり方や社会性を分析する
    6. 【重要】予算・関係性・シーン・性別・年代の制約を厳密に守り、それに最適化されたプレゼントを選ぶ
    7. 【最重要】追加情報で提供された「その他の情報」を最優先で考慮し、Reddit投稿分析と組み合わせてより精度の高いプレゼント提案を行う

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
    - ギフトカード、体験カタログ、汎用ギフトセットなどの無難すぎる提案
    
    **データ品質要件（重要！）:**
    - 投稿データが十分にある場合のみ分析を実行してください：
      1. 具体的な投稿内容（タイトル、本文）が存在すること
      2. サブレディット名から明確な興味領域が特定できること
      3. 投稿の文体やトーンから性格特性が読み取れること
      4. 固有名詞（商品名、ブランド名、技術名、趣味の専門用語）が含まれていること
    - **重要**: データが不十分な場合は、推測や一般的な提案を行わず、分析不可能であることを明確に示してください
    
    **必須要件:**
    - 各ギフト提案は必ず投稿内容の具体的な部分（サブレディット名、投稿タイトル、コメント内容）を引用して根拠を示すこと
    - その人の投稿から読み取れる「具体的な活動」「使用しているツール」「関心事」に基づいた提案をすること
    - **重要制限**: 投稿データが不十分な場合、推測でプレゼントを提案することを絶対に禁止します
    - 分析根拠が明確でない場合は、分析を中止し、データ不足エラーを返してください
    
    **分析不可能な場合の対応:**
    - 投稿内容が少なすぎる、抽象的すぎる、または一般的すぎる場合
    - 具体的な趣味や興味が読み取れない場合
    - 上記の場合は、JSON形式ではなく「DATA_INSUFFICIENT_ERROR」という文字列のみを返してください
    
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
        response = model.generate_content(prompt)
        
        if not response or not hasattr(response, 'text'):
            raise Exception("Invalid response from Gemini API")
        
        response_text = response.text.strip()
        
        # AIがデータ不足エラーを返した場合の処理
        if response_text == "DATA_INSUFFICIENT_ERROR":
            raise HTTPException(
                status_code=404,
                detail=f"Reddit user '{username}' の投稿データが分析に不十分です。具体的な趣味や興味が読み取れる投稿が必要です。より詳細な投稿をしているアカウントをお試しください。"
            )
        
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        result = json.loads(response_text)
        
        # 各ギフト提案にAmazon, 楽天, Yahoo!検索リンクを追加
        for gift in result.get("gift_recommendations", []):
            # AIが生成したキーワードを優先使用、なければフォールバック
            amazon_search_keywords = gift.get("amazon_keywords", gift["name"])
            rakuten_search_keywords = gift.get("rakuten_keywords", gift["name"])
            yahoo_search_keywords = gift.get("yahoo_keywords", gift.get("amazon_keywords", gift["name"]))
            category = gift.get("category", "")
            gift["amazon_link"] = generate_amazon_search_url(amazon_search_keywords, category)
            gift["rakuten_link"] = generate_rakuten_search_url(rakuten_search_keywords, category)
            gift["yahoo_link"] = generate_yahoo_search_url(yahoo_search_keywords, category)
        
        return result
        
    except Exception as e:
        # レート制限エラーの場合は再試行
        if "429" in str(e) or "quota" in str(e).lower():
            await asyncio.sleep(10)
            try:
                response = model.generate_content(prompt)
                response_text = response.text.strip()
                
                # AIがデータ不足エラーを返した場合の処理（再試行時も同様）
                if response_text == "DATA_INSUFFICIENT_ERROR":
                    raise HTTPException(
                        status_code=404,
                        detail=f"Reddit user '{username}' の投稿データが分析に不十分です。具体的な趣味や興味が読み取れる投稿が必要です。より詳細な投稿をしているアカウントをお試しください。"
                    )
                
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                result = json.loads(response_text)
                
                # 再試行成功時もAmazon, 楽天, Yahoo!リンクを追加
                for gift in result.get("gift_recommendations", []):
                    amazon_search_keywords = gift.get("amazon_keywords", gift["name"])
                    rakuten_search_keywords = gift.get("rakuten_keywords", gift["name"])
                    yahoo_search_keywords = gift.get("yahoo_keywords", gift.get("amazon_keywords", gift["name"]))
                    category = gift.get("category", "")
                    gift["amazon_link"] = generate_amazon_search_url(amazon_search_keywords, category)
                    gift["rakuten_link"] = generate_rakuten_search_url(rakuten_search_keywords, category)
                    gift["yahoo_link"] = generate_yahoo_search_url(yahoo_search_keywords, category)
                
                return result
            except Exception as retry_error:
                print(f"Retry attempt failed for user '{username}': {str(retry_error)}")
                pass  # フォールバック処理へ
        
        # エラー処理（フォールバック処理は行わない）
        error_message = str(e)
        print(f"AI generation error for user '{username}': {error_message}")
        print(f"Error type: {type(e)}")
        
        # エラーが深刻な場合は例外を再発生
        if "API key" in error_message or "authentication" in error_message.lower():
            raise HTTPException(status_code=500, detail="AIサービスの設定エラーです。管理者にお問い合わせください。")
        
        # API制限エラーの詳細チェック
        if "429" in error_message or "quota" in error_message.lower() or "rate limit" in error_message.lower():
            raise HTTPException(status_code=429, detail="AI分析のAPI制限に達しました。しばらく時間をおいてから再度お試しください。")
        
        # データ不足エラーの可能性をチェック
        if "insufficient" in error_message.lower() or "not enough" in error_message.lower():
            raise HTTPException(
                status_code=404,
                detail=f"Reddit user '{username}' の投稿データが分析に不十分です。具体的な趣味や興味が読み取れる投稿が必要です。より詳細な投稿をしているアカウントをお試しください。"
            )
        
        # JSON解析エラー
        if "json" in error_message.lower() and ("decode" in error_message.lower() or "parse" in error_message.lower()):
            raise HTTPException(
                status_code=500,
                detail="AI分析結果の処理中にエラーが発生しました。システムの一時的な問題の可能性があります。しばらく時間をおいてから再度お試しください。"
            )
        
        # タイムアウトエラー
        if "timeout" in error_message.lower() or "time out" in error_message.lower():
            raise HTTPException(
                status_code=504,
                detail="AI分析がタイムアウトしました。サーバーが混雑している可能性があります。しばらく時間をおいてから再度お試しください。"
            )
        
        # それ以外の場合も適切なエラーを返す（より具体的なログ付き）
        raise HTTPException(
            status_code=500, 
            detail=f"プレゼント提案の生成中にエラーが発生しました。エラー詳細: {error_message[:100]}...しばらく時間をおいてから再度お試しください。"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)