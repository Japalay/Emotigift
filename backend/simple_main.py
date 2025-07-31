from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import requests
import google.generativeai as genai
from urllib.parse import urlparse, parse_qs
import os

# Configure Gemini API
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set")

genai.configure(api_key=api_key)

class CORSRequestHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"message": "EmotiGift API is running"}).encode())
            
        elif parsed_path.path == '/analyze':
            query_params = parse_qs(parsed_path.query)
            reddit_id = query_params.get('id', [''])[0]
            
            if not reddit_id:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"detail": "Reddit ID is required"}).encode())
                return
            
            try:
                # Fetch Reddit posts
                headers = {'User-Agent': 'EmotiGift/1.0'}
                url = f"https://www.reddit.com/user/{reddit_id}/submitted.json?limit=50"
                
                response = requests.get(url, headers=headers)
                response.raise_for_status()
                
                data = response.json()
                posts = data.get('data', {}).get('children', [])
                
                if not posts:
                    self.send_response(404)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"detail": "No posts found for this user"}).encode())
                    return
                
                # Process posts
                post_texts = []
                for post in posts[:20]:
                    post_data = post.get('data', {})
                    title = post_data.get('title', '')
                    selftext = post_data.get('selftext', '')
                    subreddit = post_data.get('subreddit', '')
                    
                    post_text = f"Subreddit: {subreddit}\\nTitle: {title}\\nText: {selftext}\\n---"
                    post_texts.append(post_text)
                
                posts_content = "\\n".join(post_texts)
                
                # Generate recommendations
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                prompt = f"""
                Based on the following Reddit posts from user {reddit_id}, analyze their interests, personality, and values to recommend 3 thoughtful birthday gifts.
                
                Reddit Posts:
                {posts_content[:4000]}
                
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
                
                ai_response = model.generate_content(prompt)
                
                response_text = ai_response.text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                
                result = json.loads(response_text)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())
                
            except requests.exceptions.RequestException as e:
                self.send_response(404)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"detail": f"Could not fetch Reddit data: {str(e)}"}).encode())
            except json.JSONDecodeError:
                # Fallback response
                fallback = {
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
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(fallback).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"detail": f"Error: {str(e)}"}).encode())
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == "__main__":
    server = HTTPServer(('localhost', 8000), CORSRequestHandler)
    print("Server running on http://localhost:8000")
    server.serve_forever()