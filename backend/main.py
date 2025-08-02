"""
EmotiGift API - メインエントリーポイント
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from datetime import datetime

# サービスのインポート
from reddit_unified import UnifiedRedditService
from gift_service import GiftService

load_dotenv()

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

# サービスのインスタンス化
reddit_service = UnifiedRedditService()
gift_service = GiftService()

@app.get("/")
async def root():
    """ルートエンドポイント"""
    return {"message": "EmotiGift API is running", "cors_origins": allowed_origins}

@app.get("/health")
async def health_check():
    """ヘルスチェックエンドポイント"""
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
    """
    Redditユーザーを分析してギフト推薦を生成
    
    Args:
        reddit_id: RedditユーザーID
        min_budget: 最小予算（円）
        max_budget: 最大予算（円）
        relationship: 関係性（恋人・パートナー、親友、友人、家族、同僚・仕事仲間）
        gender: 性別（男性、女性、その他）
        age: 年代（10代、20代、30代、40代、50代以上）
        occasion: シーン（誕生日、クリスマス、記念日、お祝い、感謝・お礼）
        additional_info: その他の追加情報（自由記述）
    
    Returns:
        ユーザープロフィール分析とギフト推薦
    """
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
        # 1. Reddit投稿を取得
        reddit_posts = await reddit_service.fetch_user_data(reddit_id)
        
        if not reddit_posts:
            raise HTTPException(
                status_code=404,
                detail=f"Reddit user '{reddit_id}' の投稿データを取得できませんでした。ユーザー名を確認するか、別のアカウントをお試しください。"
            )
        
        # 2. ギフト推薦を生成
        recommendations = await gift_service.generate_recommendations(
            reddit_posts, reddit_id, additional_info_dict
        )
        
        return recommendations
        
    except HTTPException:
        # HTTPExceptionはそのまま再発生
        raise
    except Exception as e:
        # 予期しないエラー
        print(f"Unexpected error for user {reddit_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="プレゼント分析中に問題が発生しました。しばらく時間をおいてから再度お試しください。"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)