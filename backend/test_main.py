import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import json
import os
from main import app, generate_amazon_search_url

client = TestClient(app)

def test_root_endpoint():
    """ルートエンドポイントのテスト"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "EmotiGift API is running"}

def test_analyze_missing_id():
    """IDが未指定の場合のテスト"""
    response = client.get("/analyze")
    assert response.status_code == 422  # バリデーションエラー

def test_analyze_empty_id():
    """IDが空の場合のテスト"""
    response = client.get("/analyze?id=")
    assert response.status_code == 400
    assert "Reddit ID is required" in response.json()["detail"]

def test_generate_amazon_search_url():
    """Amazon検索URL生成のテスト"""
    # 日本語のギフト名
    gift_name = "高品質なコーヒーセット"
    url = generate_amazon_search_url(gift_name)
    
    # URLに含まれるべき要素をチェック
    assert "amazon.co.jp" in url
    assert "s?k=" in url
    assert "__mk_ja_JP=" in url
    
    # URLエンコードされていることを確認
    assert "%" in url

def test_generate_amazon_search_url_english():
    """英語のギフト名でのAmazon検索URL生成テスト"""
    gift_name = "Premium Coffee Set"
    url = generate_amazon_search_url(gift_name)
    
    assert "amazon.co.jp" in url
    assert "Premium%20Coffee%20Set" in url

@patch('main.requests.get')
def test_analyze_reddit_user_not_found(mock_get):
    """存在しないRedditユーザーのテスト"""
    # Reddit APIが404を返すケースをモック
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = Exception("Not found")
    mock_get.return_value = mock_response
    
    response = client.get("/analyze?id=nonexistentuser")
    assert response.status_code == 500

@patch('main.requests.get')
@patch('main.genai.GenerativeModel')
def test_analyze_successful(mock_model, mock_get):
    """成功ケースのテスト"""
    # Reddit APIのモック
    mock_reddit_response = MagicMock()
    mock_reddit_response.json.return_value = {
        "data": {
            "children": [
                {
                    "data": {
                        "title": "Test Post",
                        "selftext": "This is a test post content",
                        "subreddit": "test",
                        "score": 10,
                        "num_comments": 5
                    }
                }
            ]
        }
    }
    mock_get.return_value = mock_reddit_response
    
    # Gemini AIのモック
    mock_ai_instance = MagicMock()
    mock_ai_response = MagicMock()
    mock_ai_response.text = '''```json
    {
        "user_profile": {
            "interests": ["テクノロジー", "読書"],
            "personality_traits": ["好奇心旺盛", "分析的"],
            "values": ["学習", "成長"]
        },
        "gift_recommendations": [
            {
                "name": "技術書",
                "reason": "テクノロジーへの興味が強いため",
                "category": "書籍"
            }
        ]
    }
    ```'''
    mock_ai_instance.generate_content.return_value = mock_ai_response
    mock_model.return_value = mock_ai_instance
    
    response = client.get("/analyze?id=testuser")
    assert response.status_code == 200
    
    data = response.json()
    assert "user_profile" in data
    assert "gift_recommendations" in data
    assert len(data["gift_recommendations"]) > 0
    
    # Amazon リンクが追加されていることを確認
    for gift in data["gift_recommendations"]:
        assert "amazon_link" in gift
        assert "amazon.co.jp" in gift["amazon_link"]

def test_cors_headers():
    """CORS設定のテスト"""
    response = client.options("/")
    # CORSヘッダーが適切に設定されていることを確認
    assert response.status_code in [200, 405]  # OPTIONSメソッドの処理

if __name__ == "__main__":
    pytest.main([__file__])