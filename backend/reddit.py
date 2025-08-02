import os
import requests
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

load_dotenv()  # .envファイルから環境変数を読み込む

app = FastAPI()

# 環境変数からReddit APIの認証情報を取得
CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
USER_AGENT = "web:emotigift.app:v1.0.0 (by /u/your_reddit_username)"  # 自分のRedditユーザー名に変更

def get_reddit_access_token():
    url = "https://www.reddit.com/api/v1/access_token"
    auth = (CLIENT_ID, CLIENT_SECRET)
    headers = {"User-Agent": USER_AGENT}
    data = {"grant_type": "client_credentials"}

    response = requests.post(url, auth=auth, headers=headers, data=data)
    
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Failed to obtain Reddit access token")
    
    return response.json().get("access_token")