import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

interface UserProfile {
  interests: string[];
  personality_traits: string[];
  values: string[];
}

interface GiftRecommendation {
  name: string;
  reason: string;
  category: string;
}

interface AnalysisResult {
  user_profile: UserProfile;
  gift_recommendations: GiftRecommendation[];
}

function App() {
  const [redditId, setRedditId] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!redditId.trim()) return;

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await axios.get(`http://localhost:8000/analyze?id=${redditId}`);
      setResult(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'An error occurred. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <div className="container">
        <header className="header">
          <h1 className="title">
            🎁 EmotiGift
          </h1>
          <p className="subtitle">
            AIが読み解く、心に響く誕生日プレゼント
          </p>
          <p className="description">
            Reddit投稿から興味・価値観を分析し、パーソナライズされたギフトを提案
          </p>
        </header>

        <div className="form-container">
          <form onSubmit={handleSubmit} className="form">
            <div className="form-group">
              <label htmlFor="reddit-id" className="label">
                Reddit ユーザー名を入力
              </label>
              <input
                type="text"
                id="reddit-id"
                value={redditId}
                onChange={(e) => setRedditId(e.target.value)}
                placeholder="例: spez"
                className="input"
                disabled={loading}
              />
            </div>
            <button
              type="submit"
              disabled={loading || !redditId.trim()}
              className="button"
            >
              {loading ? '分析中...' : 'プレゼントを提案する'}
            </button>
          </form>

          {error && (
            <div className="error">
              {error}
            </div>
          )}

          {result && (
            <div className="results">
              <div className="profile-card">
                <h2 className="profile-title">ユーザープロフィール分析</h2>
                
                <div className="profile-grid">
                  <div className="profile-section">
                    <h3>興味関心</h3>
                    <div className="tag-container">
                      {result.user_profile.interests.map((interest, idx) => (
                        <span key={idx} className="tag tag-purple">
                          {interest}
                        </span>
                      ))}
                    </div>
                  </div>
                  
                  <div className="profile-section">
                    <h3>性格特性</h3>
                    <div className="tag-container">
                      {result.user_profile.personality_traits.map((trait, idx) => (
                        <span key={idx} className="tag tag-pink">
                          {trait}
                        </span>
                      ))}
                    </div>
                  </div>
                  
                  <div className="profile-section">
                    <h3>価値観</h3>
                    <div className="tag-container">
                      {result.user_profile.values.map((value, idx) => (
                        <span key={idx} className="tag tag-blue">
                          {value}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              <h2 className="recommendations-title">🎁 おすすめプレゼント</h2>
              
              <div className="recommendations-grid">
                {result.gift_recommendations.map((gift, idx) => (
                  <div key={idx} className="recommendation-card">
                    <div className="recommendation-medal">
                      <span>
                        {idx === 0 ? '🥇' : idx === 1 ? '🥈' : '🥉'}
                      </span>
                    </div>
                    <h3 className="recommendation-title">{gift.name}</h3>
                    <p className="recommendation-category">{gift.category}</p>
                    <p className="recommendation-reason">{gift.reason}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
