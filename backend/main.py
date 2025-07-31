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

load_dotenv()

# API制限管理用のグローバル変数
last_request_time = None
daily_request_count = 0
daily_reset_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)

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

def generate_amazon_search_url(gift_name: str) -> str:
    """
    ギフト名からAmazon検索URLを生成する
    """
    # URLエンコードしてAmazon検索URLを作成
    encoded_name = urllib.parse.quote(gift_name)
    amazon_url = f"https://www.amazon.co.jp/s?k={encoded_name}&__mk_ja_JP=%E3%82%AB%E3%82%BF%E3%82%AB%E3%83%8A&ref=nb_sb_noss"
    return amazon_url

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
        
        data = response.json()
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
        
        # サブレディットの多様性を確保
        selected_posts = []
        used_subreddits = {}
        
        for post in quality_posts:
            if len(selected_posts) >= max_posts:
                break
                
            # 同じサブレディットからは最大3件まで
            subreddit = post.get('subreddit', 'unknown')
            if used_subreddits.get(subreddit, 0) < 3:
                selected_posts.append(post)
                used_subreddits[subreddit] = used_subreddits.get(subreddit, 0) + 1
        
        # 多様性が確保できない場合は品質重視で補完
        if len(selected_posts) < max_posts:
            remaining_posts = [p for p in quality_posts if p not in selected_posts]
            selected_posts.extend(remaining_posts[:max_posts - len(selected_posts)])
        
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
        raise HTTPException(status_code=404, detail=f"Could not fetch Reddit data: {str(e)}")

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
    
    # 分間制限チェック（1分間15リクエスト制限、安全のため12リクエストに設定）
    if last_request_time:
        time_since_last = (now - last_request_time).total_seconds()
        min_interval = 60 / 12  # 5秒間隔で安全確保
        if time_since_last < min_interval:
            wait_time = min_interval - time_since_last
            print(f"⏱️ Rate limit protection: waiting {wait_time:.1f} seconds")
            await asyncio.sleep(wait_time)
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    # レート制限対策: リクエスト間隔を制御
    rate_limit_delay = float(os.getenv("GEMINI_RATE_LIMIT_DELAY", "5"))
    await asyncio.sleep(rate_limit_delay)
    
    # リクエスト時刻を記録
    last_request_time = datetime.now()
    daily_request_count += 1
    
    print(f"🔢 API Request #{daily_request_count} (Daily limit: 1200)")
    
    prompt = f"""
    以下のRedditユーザー「{username}」の投稿内容を分析し、その人の興味・関心、性格、価値観を把握して、
    心のこもった誕生日プレゼントを3つ提案してください。
    
    Reddit投稿データ:
    {posts}
    
    以下のJSON形式で回答してください。すべて日本語で記述し、具体的で親しみやすい表現を使ってください：
    {{
        "user_profile": {{
            "interests": ["興味・関心1", "興味・関心2", "興味・関心3"],
            "personality_traits": ["性格特性1", "性格特性2", "性格特性3"],
            "values": ["価値観1", "価値観2"]
        }},
        "gift_recommendations": [
            {{
                "name": "プレゼント名1",
                "reason": "この投稿内容から分析した理由で、なぜこのプレゼントがその人にぴったりなのかを日本語で説明",
                "category": "カテゴリー（例：テクノロジー、書籍、体験、ホビー、ライフスタイルなど）"
            }},
            {{
                "name": "プレゼント名2", 
                "reason": "この投稿内容から分析した理由で、なぜこのプレゼントがその人にぴったりなのかを日本語で説明",
                "category": "カテゴリー"
            }},
            {{
                "name": "プレゼント名3",
                "reason": "この投稿内容から分析した理由で、なぜこのプレゼントがその人にぴったりなのかを日本語で説明", 
                "category": "カテゴリー"
            }}
        ]
    }}
    
    注意：回答は必ず日本語で、親近感のある自然な表現を使用してください。
    """
    
    try:
        response = model.generate_content(prompt)
        
        response_text = response.text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        result = json.loads(response_text)
        
        # 各ギフト提案にAmazon検索リンクを追加
        for gift in result.get("gift_recommendations", []):
            gift["amazon_link"] = generate_amazon_search_url(gift["name"])
        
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
                
                # 再試行成功時もAmazonリンクを追加
                for gift in result.get("gift_recommendations", []):
                    gift["amazon_link"] = generate_amazon_search_url(gift["name"])
                
                return result
            except:
                pass  # フォールバック処理へ
        
        # JSON解析エラーまたはその他のエラーの場合
        print(f"AI generation error, using fallback: {str(e)}")
        
    except json.JSONDecodeError:
        fallback_result = {
            "user_profile": {
                "interests": ["オンラインコミュニティ", "情報収集", "趣味探索"],
                "personality_traits": ["社交的", "好奇心旺盛", "情報感度が高い"],
                "values": ["つながり", "学び", "共有"]
            },
            "gift_recommendations": [
                {
                    "name": "お気に入りジャンルの専門書",
                    "reason": "Reddit投稿から知的好奇心の高さが伺えるため、興味のある分野を深く学べる良質な書籍がおすすめです",
                    "category": "書籍・学習"
                },
                {
                    "name": "体験型ワークショップチケット",
                    "reason": "新しいことへの興味関心が強く、実際に体験することで学びを深めたいタイプだと分析されました",
                    "category": "体験・レジャー"
                },
                {
                    "name": "高品質なコーヒーセット",
                    "reason": "オンライン活動が多い方には、リラックスタイムを充実させる上質なコーヒータイムがぴったりです",
                    "category": "ライフスタイル"
                }
            ]
        }
        
        # フォールバック回答にもAmazonリンクを追加
        for gift in fallback_result["gift_recommendations"]:
            gift["amazon_link"] = generate_amazon_search_url(gift["name"])
        
        return fallback_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)