from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import google.generativeai as genai
import os
from dotenv import load_dotenv
from typing import List, Dict
import json

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini API
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set. Please check your .env file.")

genai.configure(api_key=api_key)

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
    url = f"https://www.reddit.com/user/{username}/submitted.json?limit=50"
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        posts = data.get('data', {}).get('children', [])
        
        post_texts = []
        for post in posts[:20]:  
            post_data = post.get('data', {})
            title = post_data.get('title', '')
            selftext = post_data.get('selftext', '')
            subreddit = post_data.get('subreddit', '')
            
            post_text = f"Subreddit: {subreddit}\nTitle: {title}\nText: {selftext}\n---"
            post_texts.append(post_text)
        
        return "\n".join(post_texts)
        
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=404, detail=f"Could not fetch Reddit data: {str(e)}")

async def generate_gift_recommendations(posts: str, username: str) -> Dict:
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    Based on the following Reddit posts from user {username}, analyze their interests, personality, and values to recommend 3 thoughtful birthday gifts.
    
    Reddit Posts:
    {posts[:4000]}  
    
    Please provide your response in the following JSON format:
    {{
        "user_profile": {{
            "interests": ["interest1", "interest2", "interest3"],
            "personality_traits": ["trait1", "trait2", "trait3"],
            "values": ["value1", "value2"]
        }},
        "gift_recommendations": [
            {{
                "name": "Gift Name 1",
                "reason": "Why this gift is perfect for them based on their posts",
                "category": "Category (e.g., Tech, Books, Experiences, etc.)"
            }},
            {{
                "name": "Gift Name 2",
                "reason": "Why this gift is perfect for them based on their posts",
                "category": "Category"
            }},
            {{
                "name": "Gift Name 3",
                "reason": "Why this gift is perfect for them based on their posts",
                "category": "Category"
            }}
        ]
    }}
    """
    
    try:
        response = model.generate_content(prompt)
        
        response_text = response.text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        result = json.loads(response_text)
        return result
        
    except json.JSONDecodeError:
        return {
            "user_profile": {
                "interests": ["Reddit", "Online Communities"],
                "personality_traits": ["Social", "Curious"],
                "values": ["Connection", "Learning"]
            },
            "gift_recommendations": [
                {
                    "name": "Reddit Premium Subscription",
                    "reason": "As an active Reddit user, they would appreciate an ad-free experience with extra features",
                    "category": "Digital Services"
                },
                {
                    "name": "Personalized Photo Book",
                    "reason": "A thoughtful way to commemorate their online and offline memories",
                    "category": "Personalized Gifts"
                },
                {
                    "name": "Hobby Starter Kit",
                    "reason": "Based on their diverse interests, a new hobby kit could spark joy",
                    "category": "Experiences"
                }
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)