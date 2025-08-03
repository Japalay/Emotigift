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

async def _process_chat_analysis(parsed_chat: str, target_person: str, additional_info_dict: dict, platform: str):
    """
    チャット解析結果からギフト推薦を生成する共通処理
    
    Args:
        parsed_chat: 解析済みチャットテキスト
        target_person: 分析対象者名
        additional_info_dict: 追加情報辞書
        platform: "LINE" または "WhatsApp"
    
    Returns:
        ギフト推薦結果
    """
    reddit_posts = [{"body": parsed_chat, "title": f"{platform} Chat with {target_person}"}]
    return await gift_service.generate_recommendations(
        reddit_posts, target_person, additional_info_dict
    )

def _build_additional_info_dict(request) -> dict:
    """
    リクエストから追加情報辞書を構築する共通関数
    
    Args:
        request: LINEまたはWhatsAppチャット解析リクエスト
    
    Returns:
        追加情報辞書
    """
    return {
        "min_budget": request.min_budget,
        "max_budget": request.max_budget,
        "relationship": request.relationship,
        "gender": request.gender,
        "age": request.age,
        "occasion": request.occasion,
        "additional_info": request.additional_info
    }

def _handle_chat_error(error: ValueError, chat_type: str) -> HTTPException:
    """
    チャット解析エラーを統一処理する関数
    
    Args:
        error: 発生したValueError
        chat_type: "LINE" または "WhatsApp"
    
    Returns:
        適切なメッセージを持つHTTPException
    """
    error_message = str(error)
    
    if "TARGET_SELECTION_REQUIRED:" in error_message:
        return HTTPException(status_code=400, detail=error_message)
    
    elif "グループ" in error_message:
        hint_message = (
            "• 必ず一対一の個人トークファイルをアップロードしてください\n"
            "• グループトークには対応していません"
        )
        return HTTPException(status_code=400, detail=f"📄 {error_message}\n\n💡 ヒント:\n{hint_message}")
    
    elif "特定できませんでした" in error_message:
        hint_message = (
            "• 十分な会話内容があることを確認してください\n"
            "• 一対一のチャットファイルかどうか確認してください\n"
            "• ファイルが正しくアップロードされているか確認してください"
        )
        return HTTPException(status_code=400, detail=f"📄 {error_message}\n\n💡 チャット内容の確認:\n{hint_message}")
    
    else:
        return HTTPException(status_code=400, detail=error_message)

def _extract_target_from_header(lines: list[str], chat_type: str) -> tuple[str | None, list[str]]:
    """
    チャットファイルのヘッダーから分析対象者を抽出する共通関数
    
    Args:
        lines: チャットファイルの行リスト
        chat_type: "line" または "whatsapp"
    
    Returns:
        tuple: (分析対象者名, 残りの行リスト)
    """
    target_person = None
    remaining_lines = lines.copy()
    
    for i, line in enumerate(lines[:10]):
        if line.startswith('分析対象: '):
            target_name = line.replace('分析対象: ', '').strip()
            if target_name and target_name != 'EXTRACT_FROM_CONTENT':
                target_person = target_name
                remaining_lines.pop(i)
                break
        elif chat_type == "line":
            if 'Chat history with' in line:
                match = re.search(r'Chat history with (.+)', line)
                if match:
                    target_person = match.group(1).strip()
                    break
            elif line.startswith('[LINE]') and line.endswith('.txt'):
                match = re.search(r'\[LINE\](.+)\.txt', line)
                if match:
                    target_person = match.group(1).strip()
                    break
    
    return target_person, remaining_lines

def _determine_target_person(target_person: str | None, speakers: set[str]) -> str:
    """
    分析対象者を決定する共通ロジック
    
    Args:
        target_person: ヘッダーから抽出された対象者名
        speakers: チャット参加者のセット
    
    Returns:
        確定した分析対象者名
    
    Raises:
        ValueError: グループチャット検出、選択が必要、または対象者が見つからない場合
    """
    if not target_person:
        if len(speakers) > 2:
            raise ValueError("グループトークは対応していません。一対一の個人トークのみアップロードしてください。")
        
        if len(speakers) == 2:
            speakers_list = list(speakers)
            raise ValueError(f"TARGET_SELECTION_REQUIRED:{speakers_list[0]}|{speakers_list[1]}")
        elif len(speakers) == 1:
            target_person = list(speakers)[0]
        else:
            raise ValueError("チャット内容から分析対象者を特定できませんでした。チャット内容に十分な会話があることを確認してください。")
    else:
        # 明示的に指定された対象者の場合、speakersに含まれているかチェック
        if target_person != 'EXTRACT_FROM_CONTENT':
            if target_person in speakers:
                # 対象者が見つかった場合はそのまま返す（再選択を求めない）
                return target_person
            else:
                raise ValueError(f"指定された分析対象者 '{target_person}' がチャット内に見つかりませんでした。")
        else:
            # EXTRACT_FROM_CONTENTの場合のみ選択を求める
            if len(speakers) == 2:
                speakers_list = list(speakers)
                raise ValueError(f"TARGET_SELECTION_REQUIRED:{speakers_list[0]}|{speakers_list[1]}")
    
    return target_person or "分析対象者"

def _extract_target_messages(parsed_messages: list[str], target_person: str) -> str:
    """
    分析対象者のメッセージのみを抽出する共通関数
    
    Args:
        parsed_messages: 解析済みメッセージリスト
        target_person: 分析対象者名
    
    Returns:
        分析用テキスト
    """
    target_messages = []
    for msg in parsed_messages:
        if target_person and msg.startswith(f"{target_person}:"):
            content = msg[len(f"{target_person}:"):].strip()
            target_messages.append(content)
    
    return "\n".join(target_messages) if target_messages else "\n".join(parsed_messages)

def parse_line_chat(chat_content: str) -> tuple[str, str]:
    """
    LINEチャット履歴を解析して、分析対象者と分析用テキストを特定
    
    Args:
        chat_content: LINEチャット履歴の生テキスト
    
    Returns:
        tuple: (分析対象者名, 分析用に整形されたテキスト)
    """
    lines = chat_content.strip().split('\n')
    target_person, lines = _extract_target_from_header(lines, "line")
    
    parsed_messages = []
    speakers = set()
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 時刻パターンを検出（より多様な形式に対応）
        time_patterns = [
            r'^\d{1,2}:\d{2}\t(.+?)\t(.+)$',  # スマホ形式（タブ区切り）
            r'^\d{1,2}:\d{2}\s+(.+?)\s+(.+)$',  # PC形式（スペース区切り）
            r'^\d{4}/\d{2}/\d/d\s+\d{1,2}:\d{2}\t(.+?)\t(.+)$',  # 日付付き形式
            r'^(.+?)\s+\d{1,2}:\d{2}\s+(.+)$',  # 名前-時刻-メッセージ形式
            # 汎用パターンを削除 - 誤認識を防ぐため
            # r'^(.+?)[\t\s]+(.+)$'  # 汎用的な名前-メッセージ形式（最後の手段）
        ]
        
        message_found = False
        for i, pattern in enumerate(time_patterns):
            match = re.match(pattern, line)
            if match:
                sender = match.group(1).strip()
                content = match.group(2).strip()
                
                # システムメッセージや無効な発話者を除外
                system_messages = [
                    'Photos', 'Videos', 'Audio', 'Message', 'Missed call', 'Canceled',
                    'Saved on', 'Chat history with', 'LINE', 'WhatsApp',
                    'Stickers', 'Location'
                ]
                
                # コンテンツベースのシステムメッセージ検出
                system_content_patterns = [
                    'unsent a message',
                    r'^\d{2}:\d{2}$',  # 時刻のみ
                    r'^Photos?$',
                    r'^Videos?$', 
                    r'^Audio$',
                    r'^Stickers?$'
                ]
                
                # 基本的な送信者名の検証
                if (re.search(r'\d{1,2}:\d{2}', sender) or 
                    len(sender) < 2 or len(sender) > 50 or
                    sender.isdigit() or
                    re.match(r'^\d{4}[-/.]\d{1,2}[-/.]\d{1,2}', sender) or
                    '参加しました' in sender or '退出しました' in sender or
                    'グループ名' in sender or 'アルバム' in sender):
                    continue
                
                # 全パターンでシステムメッセージをチェック
                if sender in system_messages:
                    continue
                
                # コンテンツベースのシステムメッセージをチェック
                is_system_content = False
                for pattern in system_content_patterns:
                    if re.search(pattern, content):
                        is_system_content = True
                        break
                if is_system_content:
                    continue
                
                # メタデータ行や写真等のタグは除外
                if (content.startswith('[') and content.endswith(']') or
                    content.lower().startswith('photo')):
                    continue
                    
                speakers.add(sender)
                parsed_messages.append(f"{sender}: {content}")
                message_found = True
                break
        
        # 除外すべき行のパターン
        if not message_found:
            if (re.match(r'^\d{4}\.\d{2}\.\d{2}', line) or
                'Saved on:' in line or 
                'Chat history with' in line or
                line.startswith('分析対象: ') or
                line.startswith('﻿')):
                continue
                
            # 継続メッセージとして処理
            if parsed_messages:
                parsed_messages[-1] += " " + line
    
    # デバッグ情報を一時的に出力
    print(f"DEBUG: LINE speakers detected: {speakers}")
    print(f"DEBUG: Number of speakers: {len(speakers)}")
    print(f"DEBUG: Parsed messages count: {len(parsed_messages)}")
    if len(speakers) > 2:
        print(f"WARNING: Detected {len(speakers)} speakers: {list(speakers)}")
        print("DEBUG: First few parsed messages:")
        for i, msg in enumerate(parsed_messages[:10]):
            print(f"  {i+1}: {msg}")
        print("DEBUG: Original lines that were processed:")
        for i, line in enumerate(lines[:20]):
            print(f"  Line {i+1}: '{line.strip()}'")
    
    # 話者数が異常に多い場合の追加チェック
    if len(speakers) > 5:
        print(f"ERROR: Too many speakers detected ({len(speakers)}). This suggests parsing errors.")
        print(f"Speakers: {list(speakers)}")
        # 明らかに解析エラーの場合はパーサーを厳格化
        speakers = {s for s in speakers if len(s) >= 2 and len(s) <= 20 and not s.isdigit()}
    
    target_person = _determine_target_person(target_person, speakers)
    analysis_text = _extract_target_messages(parsed_messages, target_person)
    
    return target_person, analysis_text

def parse_whatsapp_chat(chat_content: str) -> tuple[str, str]:
    """
    WhatsAppチャット履歴を解析して、分析対象者と分析用テキストを特定
    
    Args:
        chat_content: WhatsAppチャット履歴の生テキスト
    
    Returns:
        tuple: (分析対象者名, 分析用に整形されたテキスト)
    """
    lines = chat_content.strip().split('\n')
    target_person, lines = _extract_target_from_header(lines, "whatsapp")
    
    parsed_messages = []
    speakers = set()
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # WhatsApp時刻パターンを検出
        time_patterns = [
            r'^\[[\d/,:\s\u202f\u00a0APM]+\]\s*([^~]+?):\s*(.+)$',  # PC形式
            r'^[\d/,:\s\u202f\u00a0-]+\s*-\s*([^~]+?):\s*(.+)$',   # スマホ形式
        ]
        
        message_found = False
        for pattern in time_patterns:
            match = re.match(pattern, line)
            if match:
                sender = match.group(1).strip()
                content = match.group(2).strip()
                
                # システムメッセージや無効な発話者を除外
                system_messages = [
                    'Photos', 'Videos', 'Audio', 'Message', 'Missed call', 'Canceled',
                    'Saved on', 'Chat history with', 'LINE', 'WhatsApp',
                    'Stickers', 'Location'
                ]
                
                # コンテンツベースのシステムメッセージ検出
                system_content_patterns = [
                    'unsent a message',
                    r'^\d{2}:\d{2}$',  # 時刻のみ
                    r'^Photos?$',
                    r'^Videos?$', 
                    r'^Audio$',
                    r'^Stickers?$'
                ]
                
                # 発話者がシステムメッセージかチェック
                if sender in system_messages:
                    continue
                
                # コンテンツベースのシステムメッセージをチェック
                is_system_content = False
                for sys_pattern in system_content_patterns:
                    if re.search(sys_pattern, content):
                        is_system_content = True
                        break
                if is_system_content:
                    continue
                
                # WhatsApp固有のシステムメッセージや不要なメッセージは除外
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
        
        # 除外すべき行のパターン
        if not message_found:
            if (line.startswith('分析対象: ') or
                'Messages and calls are end-to-end encrypted' in line):
                continue
                
            # 継続メッセージとして処理
            if parsed_messages:
                parsed_messages[-1] += " " + line
    
    target_person = _determine_target_person(target_person, speakers)
    analysis_text = _extract_target_messages(parsed_messages, target_person)
    
    return target_person, analysis_text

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
    
    additional_info_dict = _build_additional_info_dict(request)
    
    try:
        # 1. LINEチャット履歴を解析
        target_person, parsed_chat = parse_line_chat(request.chat_content)
        
        if not parsed_chat.strip():
            raise HTTPException(
                status_code=400,
                detail="有効なチャット履歴を解析できませんでした。ファイル形式を確認してください。"
            )
        
        # チャット履歴をReddit投稿形式に変換してギフト推薦を生成
        recommendations = await _process_chat_analysis(
            parsed_chat, target_person, additional_info_dict, "LINE"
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
        elif "特定できませんでした" in error_message:
            raise HTTPException(status_code=400, detail="📄 " + error_message + "\n\n💡 チャット内容の確認:\n• 十分な会話内容があることを確認してください\n• 一対一のチャットファイルかどうか確認してください\n• ファイルが正しくアップロードされているか確認してください")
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
    
    additional_info_dict = _build_additional_info_dict(request)
    
    try:
        # 1. WhatsAppチャット履歴を解析
        target_person, parsed_chat = parse_whatsapp_chat(request.chat_content)
        
        if not parsed_chat.strip():
            raise HTTPException(
                status_code=400,
                detail="有効なチャット履歴を解析できませんでした。ファイル形式を確認してください。"
            )
        
        # チャット履歴をReddit投稿形式に変換してギフト推薦を生成
        recommendations = await _process_chat_analysis(
            parsed_chat, target_person, additional_info_dict, "WhatsApp"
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
        elif "特定できませんでした" in error_message:
            raise HTTPException(status_code=400, detail="📄 " + error_message + "\n\n💡 チャット内容の確認:\n• 十分な会話内容があることを確認してください\n• 一対一のチャットファイルかどうか確認してください\n• ファイルが正しくアップロードされているか確認してください")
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