# 🎁 EmotiGift Demo

## Setup

### Backend
```bash
cd emotigift/backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd emotigift/frontend
npm install
npm start
```

## Usage
1. Open http://localhost:3000
2. Enter a Reddit username
3. Get personalized gift recommendations!

## API
- Backend: http://localhost:8000
- Endpoint: GET `/analyze?id={reddit_username}`