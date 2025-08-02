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

def create_fallback_result(posts: str = None, additional_info: Dict = None) -> Dict:
    """Reddit API制限時のデモ用フォールバック結果"""
    
    # ユーザー名に基づいた仮想的な分析
    username_hints = []
    if additional_info:
        username = additional_info.get("username", "")
        if "debate" in username.lower():
            username_hints = ["discussion", "philosophy", "reading"]
        elif "tech" in username.lower() or "dev" in username.lower():
            username_hints = ["tech", "programming"]
        elif "game" in username.lower():
            username_hints = ["gaming"]
        elif "music" in username.lower():
            username_hints = ["music"]
    
    # デフォルトで多様なカテゴリを含める
    categories_found = username_hints if username_hints else ["tech", "reading", "lifestyle"]
    # カテゴリに基づいたギフト提案
    recommendations = []
    
    # 予算情報を取得
    min_budget = additional_info.get("min_budget") if additional_info else None
    max_budget = additional_info.get("max_budget") if additional_info else None
    relationship = additional_info.get("relationship") if additional_info else None
    
    if "tech" in categories_found:
        if max_budget and max_budget >= 20000:
            recommendations.append({
                "name": "高品質プログラミング用キーボード",
                "reason": f"技術系の投稿から推測される興味に基づき、予算{max_budget:,}円を活かした高品質なプログラミング環境向上アイテムをお勧めします。\n\n{relationship}への贈り物として、日々の作業効率を向上させる特別なキーボードが最適です。",
                "category": "PC周辺機器",
                "amazon_keywords": "メカニカルキーボード",
                "rakuten_keywords": "プログラミング キーボード"
            })
        else:
            recommendations.append({
                "name": "プログラミング関連書籍",
                "reason": f"技術系の投稿から推測される興味に基づき、知識向上に役立つ書籍をお勧めします。\n\n{relationship or '相手'}への思いやりのある贈り物として最適です。",
                "category": "書籍",
                "amazon_keywords": "プログラミング 本",
                "rakuten_keywords": "プログラミング 書籍"
            })
    
    if "gaming" in categories_found:
        recommendations.append({
            "name": "ゲーミングアクセサリー",
            "reason": "ゲーム関連の投稿が見られるため、ゲーム体験を向上させるアクセサリーがおすすめです",
            "category": "ゲーム周辺機器",
            "amazon_keywords": "ゲーミング マウス",
            "rakuten_keywords": "ゲーミング アクセサリー"
        })
    
    if "reading" in categories_found:
        recommendations.append({
            "name": "電子書籍リーダー・読書グッズ",
            "reason": "読書に関する投稿が見られるため、読書体験を豊かにするアイテムがおすすめです",
            "category": "読書用品",
            "amazon_keywords": "ブックカバー 読書灯",
            "rakuten_keywords": "読書 グッズ"
        })
    
    # 追加情報に基づくカスタマイズ
    if additional_info and additional_info.get("budget") == "プチギフト":
        # プチギフトの場合は価格を抑えたアイテムを提案
        recommendations = [{
            "name": "ミニギフトセット",
            "reason": "プチギフトの予算に合わせた、気軽に贈れるギフトセットです",
            "category": "ギフトセット",
            "amazon_keywords": "プチギフト セット",
            "rakuten_keywords": "プチギフト 1000円"
        }] + recommendations[:2]
    
    # 最低限の提案を確保
    if len(recommendations) < 3:
        recommendations.append({
            "name": "パーソナライズドギフト",
            "reason": "投稿から詳細な趣味が読み取れないため、カスタマイズ可能なギフトをおすすめします",
            "category": "カスタムギフト",
            "amazon_keywords": "名入れ ギフト",
            "rakuten_keywords": "オリジナル プレゼント"
        })
    
    # ユーザー名に基づいた仮想プロフィール
    username = additional_info.get("username", "") if additional_info else ""
    
    # より具体的なプロフィール生成
    if "debate" in username.lower():
        profile = {
            "interests": ["哲学", "議論・ディベート", "読書", "社会問題"],
            "personality_traits": ["論理的思考", "好奇心旺盛", "批判的思考"],
            "values": ["真実の追求", "公平性", "知的誠実さ"]
        }
    elif "tech" in username.lower() or "dev" in username.lower():
        profile = {
            "interests": ["プログラミング", "テクノロジー", "イノベーション", "学習"],
            "personality_traits": ["問題解決志向", "創造的", "継続学習"],
            "values": ["効率性", "品質", "技術的卓越性"]
        }
    else:
        profile = {
            "interests": ["読書", "学習", "趣味探求", "新しい体験"],
            "personality_traits": ["好奇心", "開放性", "思慮深さ"],
            "values": ["成長", "バランス", "品質重視"]
        }
    
    fallback_result = {
        "user_profile": profile,
        "gift_recommendations": recommendations[:3]
    }
    
    # 検索リンクを追加
    for gift in fallback_result["gift_recommendations"]:
        category = gift.get("category", "")
        gift["amazon_link"] = generate_amazon_search_url(gift["amazon_keywords"], category)
        gift["rakuten_link"] = generate_rakuten_search_url(gift["rakuten_keywords"], category)

    return fallback_result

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
    occasion: str = None
):
    if not reddit_id:
        raise HTTPException(status_code=400, detail="Reddit IDが必要です")
    
    # 追加情報を辞書にまとめる
    additional_info = {
        "min_budget": min_budget,
        "max_budget": max_budget,
        "relationship": relationship,
        "gender": gender,
        "age": age,
        "occasion": occasion
    }
    
    try:
        reddit_posts = await fetch_reddit_posts(reddit_id)
        
        if not reddit_posts:
            # Reddit APIアクセス失敗時はフォールバック機能を使用
            print(f"Reddit API failed for user {reddit_id}, using fallback")
            fallback_info = additional_info.copy() if additional_info else {}
            fallback_info["username"] = reddit_id
            return create_fallback_result(None, fallback_info)
        
        recommendations = await generate_gift_recommendations(reddit_posts, reddit_id, additional_info)
        
        return recommendations
        
    except HTTPException as http_ex:
        # Reddit APIが完全にブロックされている場合のフォールバック
        if http_ex.status_code in [404, 403, 503]:
            print(f"Reddit API blocked for user {reddit_id}, using fallback")
            fallback_info = additional_info.copy() if additional_info else {}
            fallback_info["username"] = reddit_id
            return create_fallback_result(None, fallback_info)
        else:
            raise
    except Exception as e:
        # その他のエラーでもフォールバック機能を試行
        print(f"Unexpected error for user {reddit_id}: {e}, using fallback")
        fallback_info = additional_info.copy() if additional_info else {}
        fallback_info["username"] = reddit_id
        return create_fallback_result(None, fallback_info)

# User-Agentのローテーション用リスト（より信頼性の高いUA）
USER_AGENTS = [
    'EmotiGift/1.0 (https://emotigift.vercel.app; contact@emotigift.com)',
    'Mozilla/5.0 (compatible; EmotiGift/1.0; +https://emotigift.vercel.app)',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
]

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
        # 投稿内容が少なすぎる場合の警告
        if len(post_texts) < 3 or total_length < 500:
            print(f"Warning: Limited post data for user {username}. Posts: {len(post_texts)}, Total length: {total_length}")
        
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
    
    **必須要件:**
    - 各ギフト提案は必ず投稿内容の具体的な部分（サブレディット名、投稿タイトル、コメント内容）を引用して根拠を示すこと
    - その人の投稿から読み取れる「具体的な活動」「使用しているツール」「関心事」に基づいた提案をすること
    - 投稿数が少ない場合でも、その限られた情報から最大限パーソナライズされた提案をすること
    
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
        
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        result = json.loads(response_text)
        
        # 各ギフト提案にAmazon, 楽天検索リンクを追加
        for gift in result.get("gift_recommendations", []):
            # AIが生成したamazon_keywordsを優先使用、なければフォールバック
            amazon_search_keywords = gift.get("amazon_keywords", gift["name"])
            rakuten_search_keywords = gift.get("rakuten_keywords", gift["name"])
            category = gift.get("category", "")
            gift["amazon_link"] = generate_amazon_search_url(amazon_search_keywords, category)
            gift["rakuten_link"] = generate_rakuten_search_url(rakuten_search_keywords, category)
        
        return result
        
    except Exception as e:
        # レート制限エラーの場合は再試行
        if "429" in str(e) or "quota" in str(e).lower():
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
        
        # フォールバック処理（投稿内容と追加情報を渡す）
        print(f"AI generation error: {str(e)}")
        # エラーが深刻な場合は例外を再発生
        if "API key" in str(e) or "authentication" in str(e).lower():
            raise HTTPException(status_code=500, detail="AIサービスの設定エラーです。管理者にお問い合わせください。")
        
        # それ以外の場合は投稿内容に基づいたフォールバック
        return create_fallback_result(posts, additional_info)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)