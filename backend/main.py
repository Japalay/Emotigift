"""
EmotiGift API - メインエントリーポイント
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv
from datetime import datetime
import re

# サービスのインポート
from reddit_unified import UnifiedRedditService
from gift_service import GiftService

load_dotenv()

# Pydanticモデル
class LineChatAnalysisRequest(BaseModel):
    chat_content: str
    min_budget: Optional[int] = None
    max_budget: Optional[int] = None
    relationship: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[str] = None
    occasion: Optional[str] = None
    additional_info: Optional[str] = None

class WhatsAppChatAnalysisRequest(BaseModel):
    chat_content: str
    min_budget: Optional[int] = None
    max_budget: Optional[int] = None
    relationship: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[str] = None
    occasion: Optional[str] = None
    additional_info: Optional[str] = None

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

def parse_line_chat(chat_content: str) -> tuple[str, str]:
    """
    LINEチャット履歴を解析して、分析対象者と分析用テキストを特定
    
    Args:
        chat_content: LINEチャット履歴の生テキスト
    
    Returns:
        tuple: (分析対象者名, 分析用に整形されたテキスト)
    """
    lines = chat_content.strip().split('\n')
    parsed_messages = []
    speakers = set()
    target_person = None
    
    # まずファイルのヘッダーから相手の名前を特定
    for line in lines[:5]:  # 最初の数行をチェック
        if line.startswith('分析対象: '):
            # フロントエンドから送信された分析対象情報
            target_person = line.replace('分析対象: ', '').strip()
            break
        elif 'Chat history with' in line:
            # "Chat history with ○○（名前）" -> "○○（名前）"
            match = re.search(r'Chat history with (.+)', line)
            if match:
                target_person = match.group(1).strip()
                break
        elif line.startswith('[LINE]') and line.endswith('.txt'):
            # "[LINE]○○（名前）.txt" -> "○○（名前）"
            match = re.search(r'\[LINE\](.+)\.txt', line)
            if match:
                target_person = match.group(1).strip()
                break
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 時刻パターンを検出 (タブ区切りとスペース区切り両方対応)
        time_patterns = [
            r'^\d{1,2}:\d{2}\t(.+?)\t(.+)$',  # スマホ形式（タブ区切り）
            r'^\d{1,2}:\d{2}\s+(.+?)\s+(.+)$',  # PC形式（スペース区切り）
        ]
        
        message_found = False
        for pattern in time_patterns:
            match = re.match(pattern, line)
            if match:
                sender = match.group(1).strip()
                content = match.group(2).strip()
                
                # メタデータ行や写真等のタグは除外
                if content.startswith('[') and content.endswith(']'):
                    continue
                if content.lower().startswith('photo'):
                    continue
                    
                speakers.add(sender)
                parsed_messages.append(f"{sender}: {content}")
                message_found = True
                break
        
        # 時刻パターンにマッチしない場合でも、日付行や保存情報は除外
        if not message_found:
            # 除外すべき行のパターン
            if (re.match(r'^\d{4}\.\d{2}\.\d{2}', line) or
                'Saved on:' in line or 
                'Chat history with' in line or
                line.startswith('分析対象: ') or
                line.startswith('﻿')):  # BOM文字を含む行
                continue
                
            # それ以外は継続メッセージとして処理
            if parsed_messages:
                parsed_messages[-1] += " " + line
    
    # 分析対象者の決定
    if not target_person:
        # グループトークの検出（3人以上の参加者）
        if len(speakers) > 2:
            raise ValueError("グループトークは対応していません。一対一の個人トークのみアップロードしてください。")
        
        # 2人の個人トークの場合、ユーザーに選択してもらう
        if len(speakers) == 2:
            speakers_list = list(speakers)
            # フロントエンドで選択UIを提供するため、選択肢を返す
            raise ValueError(f"TARGET_SELECTION_REQUIRED:{speakers_list[0]}|{speakers_list[1]}")
        elif len(speakers) == 1:
            target_person = list(speakers)[0]
        else:
            raise ValueError("分析対象者を特定できませんでした。ファイル名が適切か確認してください。")
    
    # 分析対象者のメッセージのみを抽出
    target_messages = []
    for msg in parsed_messages:
        if target_person and msg.startswith(f"{target_person}:"):
            # 名前部分を削除してメッセージ内容のみ
            content = msg[len(f"{target_person}:"):].strip()
            target_messages.append(content)
    
    analysis_text = "\n".join(target_messages) if target_messages else "\n".join(parsed_messages)
    
    return target_person or "分析対象者", analysis_text

def parse_whatsapp_chat(chat_content: str) -> tuple[str, str]:
    """
    WhatsAppチャット履歴を解析して、分析対象者と分析用テキストを特定
    
    Args:
        chat_content: WhatsAppチャット履歴の生テキスト
    
    Returns:
        tuple: (分析対象者名, 分析用に整形されたテキスト)
    """
    lines = chat_content.strip().split('\n')
    parsed_messages = []
    speakers = set()
    target_person = None
    
    # まずファイルのヘッダーから相手の名前を特定
    for line in lines[:5]:  # 最初の数行をチェック
        if line.startswith('分析対象: '):
            # フロントエンドから送信された分析対象情報
            target_name = line.replace('分析対象: ', '').strip()
            if target_name != 'EXTRACT_FROM_CONTENT':
                target_person = target_name
                break
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # WhatsAppの形式を解析
        # PC形式: "[21/07/2025, 2:39:34 PM] ○○（名前）: ‎Messages and calls are..."
        # スマホ形式: "21/07/2025, 14:39 - ○○（名前）: メッセージ内容"
        # ※一対一のプライベートチャットのみ対応（グループチャットは除外）
        
        # 時刻パターンを検出（2人のプライベートチャットのみ対応）
        time_patterns = [
            r'^\[[\d/,:\s\u202f\u00a0APM]+\]\s*([^~]+?):\s*(.+)$',  # PC形式 [日時] 名前: メッセージ（~は除外）
            r'^[\d/,:\s\u202f\u00a0-]+\s*-\s*([^~]+?):\s*(.+)$',   # スマホ形式 日時 - 名前: メッセージ（~は除外）
        ]
        
        message_found = False
        for pattern in time_patterns:
            match = re.match(pattern, line)
            if match:
                sender = match.group(1).strip()
                content = match.group(2).strip()
                
                # システムメッセージや不要なメッセージは除外
                if ('end-to-end encrypted' in content.lower() or 
                    content.startswith('\u200e') or
                    content.lower().startswith('<media omitted>') or
                    content.lower().startswith('messages and calls are end-to-end encrypted') or
                    'this message was deleted' in content.lower() or
                    content.strip() == ''):
                    continue
                    
                speakers.add(sender)
                parsed_messages.append(f"{sender}: {content}")
                message_found = True
                break
        
        # 時刻パターンにマッチしない場合でも、除外すべき行をスキップ
        if not message_found:
            # 除外すべき行のパターン
            if (line.startswith('分析対象: ') or
                'Messages and calls are end-to-end encrypted' in line):
                continue
                
            # それ以外は継続メッセージとして処理
            if parsed_messages:
                parsed_messages[-1] += " " + line
    
    # 分析対象者の決定
    if not target_person:
        # グループチャットの検出（3人以上の参加者）
        if len(speakers) > 2:
            raise ValueError("グループチャットは対応していません。一対一のプライベートチャットのみアップロードしてください。")
        
        # 2人のプライベートチャットの場合、ユーザーに選択してもらう
        if len(speakers) == 2:
            speakers_list = list(speakers)
            # フロントエンドで選択UIを提供するため、選択肢を返す
            raise ValueError(f"TARGET_SELECTION_REQUIRED:{speakers_list[0]}|{speakers_list[1]}")
        elif len(speakers) == 1:
            target_person = list(speakers)[0]
        else:
            raise ValueError("分析対象者を特定できませんでした。ファイル名が適切か確認してください。")
    
    # 分析対象者のメッセージのみを抽出
    target_messages = []
    for msg in parsed_messages:
        if target_person and msg.startswith(f"{target_person}:"):
            # 名前部分を削除してメッセージ内容のみ
            content = msg[len(f"{target_person}:"):].strip()
            target_messages.append(content)
    
    analysis_text = "\n".join(target_messages) if target_messages else "\n".join(parsed_messages)
    
    return target_person or "分析対象者", analysis_text

@app.post("/analyze-line")
async def analyze_line_chat(request: LineChatAnalysisRequest):
    """
    LINEチャット履歴を分析してギフト推薦を生成
    
    Args:
        request: LINEチャット分析リクエスト
    
    Returns:
        ユーザープロフィール分析とギフト推薦
    """
    if not request.chat_content.strip():
        raise HTTPException(status_code=400, detail="チャット履歴が必要です")
    
    # 追加情報を辞書にまとめる
    additional_info_dict = {
        "min_budget": request.min_budget,
        "max_budget": request.max_budget,
        "relationship": request.relationship,
        "gender": request.gender,
        "age": request.age,
        "occasion": request.occasion,
        "additional_info": request.additional_info
    }
    
    try:
        # 1. LINEチャット履歴を解析
        target_person, parsed_chat = parse_line_chat(request.chat_content)
        
        if not parsed_chat.strip():
            raise HTTPException(
                status_code=400,
                detail="有効なチャット履歴を解析できませんでした。ファイル形式を確認してください。"
            )
        
        # チャット履歴をReddit投稿形式に変換（gift_serviceで処理するため）
        reddit_posts = [{"body": parsed_chat, "title": f"LINE Chat with {target_person}"}]
        
        # 2. ギフト推薦を生成（分析対象者名を使用）
        recommendations = await gift_service.generate_recommendations(
            reddit_posts, target_person, additional_info_dict
        )
        
        return recommendations
        
    except HTTPException:
        # HTTPExceptionはそのまま再発生
        raise
    except ValueError as e:
        # ファイル解析やターゲット選択に関するエラー
        error_message = str(e)
        if "TARGET_SELECTION_REQUIRED:" in error_message:
            # ターゲット選択が必要な場合
            raise HTTPException(status_code=400, detail=error_message)
        elif "グループトーク" in error_message:
            raise HTTPException(status_code=400, detail="📄 " + error_message + "\n\n💡 ヒント:\n• 必ず一対一の個人トークファイルをアップロードしてください\n• グループトークには対応していません")
        elif "ファイル名" in error_message or "特定できませんでした" in error_message:
            raise HTTPException(status_code=400, detail="📄 " + error_message + "\n\n💡 ファイル名の確認:\n• 正しい形式: 'Chat history with ○○.txt' または '[LINE]○○.txt'\n• ファイル名に相手の名前が含まれていることを確認してください")
        else:
            raise HTTPException(status_code=400, detail=error_message)
    except Exception as e:
        # 予期しないエラー
        print(f"Unexpected error during LINE chat analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail="チャット分析中に問題が発生しました。しばらく時間をおいてから再度お試しください。"
        )

@app.post("/analyze-whatsapp")
async def analyze_whatsapp_chat(request: WhatsAppChatAnalysisRequest):
    """
    WhatsAppチャット履歴を分析してギフト推薦を生成
    
    Args:
        request: WhatsAppチャット分析リクエスト
    
    Returns:
        ユーザープロフィール分析とギフト推薦
    """
    if not request.chat_content.strip():
        raise HTTPException(status_code=400, detail="チャット履歴が必要です")
    
    # 追加情報を辞書にまとめる
    additional_info_dict = {
        "min_budget": request.min_budget,
        "max_budget": request.max_budget,
        "relationship": request.relationship,
        "gender": request.gender,
        "age": request.age,
        "occasion": request.occasion,
        "additional_info": request.additional_info
    }
    
    try:
        # 1. WhatsAppチャット履歴を解析
        target_person, parsed_chat = parse_whatsapp_chat(request.chat_content)
        
        if not parsed_chat.strip():
            raise HTTPException(
                status_code=400,
                detail="有効なチャット履歴を解析できませんでした。ファイル形式を確認してください。"
            )
        
        # チャット履歴をReddit投稿形式に変換（gift_serviceで処理するため）
        reddit_posts = [{"body": parsed_chat, "title": f"WhatsApp Chat with {target_person}"}]
        
        # 2. ギフト推薦を生成（分析対象者名を使用）
        recommendations = await gift_service.generate_recommendations(
            reddit_posts, target_person, additional_info_dict
        )
        
        return recommendations
        
    except HTTPException:
        # HTTPExceptionはそのまま再発生
        raise
    except ValueError as e:
        # ファイル解析やターゲット選択に関するエラー
        error_message = str(e)
        if "TARGET_SELECTION_REQUIRED:" in error_message:
            # ターゲット選択が必要な場合
            raise HTTPException(status_code=400, detail=error_message)
        elif "グループチャット" in error_message:
            raise HTTPException(status_code=400, detail="📄 " + error_message + "\n\n💡 ヒント:\n• 必ず一対一のプライベートチャットファイルをアップロードしてください\n• グループチャットには対応していません")
        elif "ファイル名" in error_message or "特定できませんでした" in error_message:
            raise HTTPException(status_code=400, detail="📄 " + error_message + "\n\n💡 ファイル名の確認:\n• 正しい形式: '_chat.txt' または 'WhatsApp Chat with ○○.txt'\n• ファイル名の形式を確認してください")
        else:
            raise HTTPException(status_code=400, detail=error_message)
    except Exception as e:
        # 予期しないエラー
        print(f"Unexpected error during WhatsApp chat analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail="チャット分析中に問題が発生しました。しばらく時間をおいてから再度お試しください。"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)