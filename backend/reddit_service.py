"""
Reddit API関連の処理を統合
"""
import os
import requests
import asyncio
import random
from typing import List, Dict, Optional
from dotenv import load_dotenv
from reddit_official_api import RedditOfficialAPI
from error_handlers import (
    RedditUserNotFoundError, RedditPostsNotFoundError, 
    RedditInsufficientDataError, get_reddit_error_from_response
)

load_dotenv()

# User-Agentのローテーション用リスト
USER_AGENTS = [
    'EmotiGift/1.0 (https://emotigift.vercel.app; contact@emotigift.com)',
    'Mozilla/5.0 (compatible; EmotiGift/1.0; +https://emotigift.vercel.app)',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
]

class RedditService:
    def __init__(self):
        self.use_oauth = bool(os.getenv("REDDIT_CLIENT_ID") and os.getenv("REDDIT_CLIENT_SECRET"))
        if self.use_oauth:
            self.reddit_api = RedditOfficialAPI()
        self.fetch_limit = int(os.getenv("REDDIT_FETCH_LIMIT", "25"))
        self.max_posts = int(os.getenv("MAX_REDDIT_POSTS", "50"))
        self.max_text_length = int(os.getenv("MAX_TEXT_LENGTH", "15000"))
    
    async def fetch_user_posts(self, username: str) -> str:
        """ユーザーの投稿を取得（OAuth優先、フォールバック付き）"""
        if self.use_oauth:
            try:
                print(f"Attempting OAuth authentication for user {username}")
                return await self._fetch_posts_oauth(username)
            except Exception as e:
                print(f"OAuth API error: {str(e)}, falling back to non-OAuth")
                return await self._fetch_posts_non_oauth(username)
        else:
            print(f"Using non-OAuth method for user {username}")
            return await self._fetch_posts_non_oauth(username)
    
    async def _fetch_posts_oauth(self, username: str) -> str:
        """OAuth認証を使用してReddit投稿を取得"""
        posts = self.reddit_api.fetch_user_posts(username)
        
        if not posts:
            raise RedditPostsNotFoundError(username)
        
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
    
    async def _fetch_posts_non_oauth(self, username: str) -> str:
        """非OAuth方式でReddit投稿を取得"""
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
        
        # 自然なリクエスト間隔
        await asyncio.sleep(random.uniform(3, 8))
        
        # Reddit API代替手段の試行順序
        urls_to_try = [
            f"https://www.reddit.com/user/{username}/submitted.json?limit={self.fetch_limit}",
            f"https://old.reddit.com/user/{username}/submitted.json?limit={self.fetch_limit}",
            f"https://api.reddit.com/user/{username}/submitted?limit={self.fetch_limit}"
        ]
        
        response = None
        for url in urls_to_try:
            print(f"Trying URL: {url}")
            response = await self._try_fetch_url(url, headers)
            if response and response.status_code == 200:
                break
        
        if not response or response.status_code != 200:
            raise RedditUserNotFoundError(username)
        
        # レスポンス処理
        try:
            data = response.json()
        except ValueError:
            raise get_reddit_error_from_response(response, username)
        
        posts = data.get('data', {}).get('children', [])
        
        if not posts:
            raise RedditPostsNotFoundError(username)
        
        # 投稿を品質順にフィルタリング・選択
        return self._process_posts(posts, username)
    
    async def _try_fetch_url(self, url: str, headers: dict, max_retries: int = 2) -> Optional[requests.Response]:
        """URLフェッチのリトライロジック"""
        session = requests.Session()
        session.headers.update(headers)
        
        for attempt in range(max_retries):
            try:
                response = session.get(url, timeout=15, allow_redirects=True)
                
                # レート制限チェック
                if response.status_code == 429:
                    wait_time = int(response.headers.get('retry-after', 60))
                    print(f"Rate limited, waiting {wait_time} seconds")
                    await asyncio.sleep(wait_time)
                    continue
                
                # 成功またはクライアントエラーの場合は返す
                if response.status_code in [200, 403, 404]:
                    return response
                
                # サーバーエラーの場合はリトライ
                if response.status_code >= 500:
                    await asyncio.sleep(10 * (attempt + 1))
                    continue
                
                return response
                
            except requests.exceptions.RequestException as e:
                if attempt == max_retries - 1:
                    print(f"Failed all attempts for URL: {url}, error: {e}")
                    return None
                wait_time = (2 ** attempt) + random.uniform(1, 3)
                await asyncio.sleep(wait_time)
        
        return None
    
    def _process_posts(self, posts: List[Dict], username: str) -> str:
        """投稿を品質順に処理して返す"""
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
        
        # サブレディット頻度を計算
        subreddit_counts = {}
        for post in quality_posts:
            sub = post.get('subreddit', 'unknown')
            subreddit_counts[sub] = subreddit_counts.get(sub, 0) + 1
        
        top_subreddits = sorted(subreddit_counts.items(), key=lambda x: x[1], reverse=True)
        main_subreddits = [sub[0] for sub in top_subreddits[:3]] if top_subreddits else []
        
        # バランスを考慮して投稿を選択
        selected_posts = []
        used_subreddits = {}
        
        for post in quality_posts:
            if len(selected_posts) >= self.max_posts:
                break
                
            subreddit = post.get('subreddit', 'unknown')
            max_from_sub = 10 if subreddit in main_subreddits else 2
                
            if used_subreddits.get(subreddit, 0) < max_from_sub:
                selected_posts.append(post)
                used_subreddits[subreddit] = used_subreddits.get(subreddit, 0) + 1
        
        # テキストを結合
        post_texts = []
        total_length = 0
        
        for post in selected_posts:
            if total_length + post['length'] <= self.max_text_length:
                post_texts.append(post['text'])
                total_length += post['length']
            else:
                break
        
        # データ量チェック
        if len(post_texts) < 1 or total_length < 100:
            raise RedditInsufficientDataError(username)
        
        if len(post_texts) < 3 or total_length < 500:
            print(f"Warning: Limited post data for user {username}. Posts: {len(post_texts)}, Total length: {total_length}")
        
        return "\n".join(post_texts)