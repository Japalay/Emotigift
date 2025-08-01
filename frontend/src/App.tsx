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
  amazon_link?: string;
  rakuten_link?: string;
}

interface AnalysisResult {
  user_profile: UserProfile;
  gift_recommendations: GiftRecommendation[];
}

export default function App() {
  const [redditId, setRedditId] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState('');
  const [progress, setProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!redditId.trim()) return;

    setLoading(true);
    setError('');
    setResult(null);
    setProgress(0);

    // タイマー変数をtryブロックの外で宣言・初期化
    let progressInterval: NodeJS.Timeout | undefined;
    let step1Timer: NodeJS.Timeout | undefined;
    let step2Timer: NodeJS.Timeout | undefined;
    let step3Timer: NodeJS.Timeout | undefined;
    let step4Timer: NodeJS.Timeout | undefined;
    let step5Timer: NodeJS.Timeout | undefined;

    try {
      // ステップ1: 開始
      setCurrentStep('Redditの投稿データを取得中...');
      setProgress(15);
      
      // 段階的な進捗更新を設定（最適化された処理時間に合わせて調整）
      progressInterval = setInterval(() => {
        setProgress(prev => {
          if (prev < 85) {
            return prev + 3; // 適度なペースで進捗
          }
          return prev;
        });
      }, 600); // 最適化されたタイミング
      
      // ステップ更新のタイマー（最適化されたAPI処理時間3秒に対応）
      step1Timer = setTimeout(() => {
        setCurrentStep('投稿内容を整理中...');
      }, 1500);
      
      step2Timer = setTimeout(() => {
        setCurrentStep('品質の高い投稿を選別中...');
      }, 3000);
      
      step3Timer = setTimeout(() => {
        setCurrentStep('AIが興味・関心を分析中...');
      }, 4500);
      
      step4Timer = setTimeout(() => {
        setCurrentStep('性格・価値観を解析中...');
      }, 6000);
      
      step5Timer = setTimeout(() => {
        setCurrentStep('最適なギフトを選定中...');
      }, 8000);
      
      // 実際のAPIリクエスト
      const response = await axios.get(`http://localhost:8000/analyze?id=${redditId}`);
      
      // すべてのタイマーをクリア
      clearInterval(progressInterval);
      [step1Timer, step2Timer, step3Timer, step4Timer, step5Timer].forEach(timer => {
        if (timer) clearTimeout(timer);
      });
      
      // 完了
      setCurrentStep('完了！');
      setProgress(100);
      
      // 結果を即座に設定し、プログレスバーも保持
      setResult(response.data);
    } catch (err: any) {
      // エラー時もタイマーをクリア
      if (progressInterval) clearInterval(progressInterval);
      [step1Timer, step2Timer, step3Timer, step4Timer, step5Timer].forEach(timer => {
        if (timer) clearTimeout(timer);
      });
      
      if (err.response?.status === 429) {
        setError('API制限に達しました。しばらく時間をおいてから再度お試しください。');
      } else {
        setError(err.response?.data?.detail || 'エラーが発生しました。しばらく時間をおいてから再度お試しください。');
      }
    } finally {
      setLoading(false);
      // 成功時はプログレスバーを保持し、エラー時のみリセット
      if (!result) {
        setProgress(0);
        setCurrentStep('');
      }
    }
  };

  return (
    <div className="app-container">
      <div className="container">
        <header className="header">
          <div className="logo-container">
            <img 
              src="/emotigift-logo.jpg" 
              alt="EmotiGift Logo" 
              className="logo"
            />
            <h1 className="title">
              EmotiGift
            </h1>
          </div>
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

          {(loading || (result && progress > 0)) && (
            <div className="progress-container">
              <div className="progress-bar">
                <div 
                  className="progress-fill" 
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
              <p className="progress-text">{currentStep}</p>
            </div>
          )}

          {error && (
            <div className="error">
              {error}
            </div>
          )}

          {result && (
            <div className="results">
              <div className="profile-card">
                <h2 className="profile-title">ユーザープロフィール分析</h2>
                {(() => {
                  console.log('Debug - result data:', result);
                  return null;
                })()}
                
                <div className="profile-grid">
                  <div className="profile-section">
                    <h3>興味関心</h3>
                    <div className="tag-container">
                      {(() => {
                        console.log('Debug - interests data:', result.user_profile?.interests);
                        console.log('Debug - interests type:', typeof result.user_profile?.interests);
                        console.log('Debug - interests length:', result.user_profile?.interests?.length);
                        return null;
                      })()}
                      {result.user_profile?.interests && Array.isArray(result.user_profile.interests) && result.user_profile.interests.length > 0 ? (
                        result.user_profile.interests.map((interest, idx) => {
                          console.log(`Debug - interest ${idx}:`, interest, typeof interest);
                          return (
                            <span key={idx} className="tag tag-purple">
                              {interest && interest.toString().trim() !== "" ? interest : "分析中..."}
                            </span>
                          );
                        })
                      ) : (
                        <span className="tag tag-purple">
                          分析中...（データが空または無効）
                        </span>
                      )}
                    </div>
                  </div>
                  
                  <div className="profile-section">
                    <h3>性格特性</h3>
                    <div className="tag-container">
                      {result.user_profile?.personality_traits?.length > 0 ? (
                        result.user_profile.personality_traits.map((trait, idx) => (
                          <span key={idx} className="tag tag-pink">
                            {trait || "分析中..."}
                          </span>
                        ))
                      ) : (
                        <span className="tag tag-pink">
                          分析中...
                        </span>
                      )}
                    </div>
                  </div>
                  
                  <div className="profile-section">
                    <h3>価値観</h3>
                    <div className="tag-container">
                      {result.user_profile?.values?.length > 0 ? (
                        result.user_profile.values.map((value, idx) => (
                          <span key={idx} className="tag tag-blue">
                            {value || "分析中..."}
                          </span>
                        ))
                      ) : (
                        <span className="tag tag-blue">
                          分析中...
                        </span>
                      )}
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
                    <div className="recommendation-reason">
                      {gift.reason.split('\n').map((paragraph, pIdx) => (
                        <p key={pIdx}>{paragraph}</p>
                      ))}
                    </div>
                    <div className="link-buttons">
                      {gift.amazon_link && (
                        <a 
                          href={gift.amazon_link} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="amazon-link-button"
                        >
                          🛒 Amazonで探す
                        </a>
                      )}
                      {gift.rakuten_link && (
                        <a 
                          href={gift.rakuten_link} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="rakuten-link-button"
                        >
                          🛍 楽天で探す
                        </a>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {!loading && !result && (
            <>
              <div className="features-section">
                <h2 className="features-title">✨ こんな時に便利！</h2>
                <div className="features-grid">
                  <div className="feature-card">
                    <div className="feature-icon">😅</div>
                    <h3>プレゼント選びが苦手</h3>
                    <p>「何をあげればいいかわからない...」そんな悩みを解決！相手の投稿から自動で最適なギフトを見つけます</p>
                  </div>
                  <div className="feature-card">
                    <div className="feature-icon">💝</div>
                    <h3>特別感のあるプレゼント</h3>
                    <p>相手の趣味や興味を深く理解した、心のこもったプレゼントで驚きと感動を演出</p>
                  </div>
                  <div className="feature-card">
                    <div className="feature-icon">⏰</div>
                    <h3>時間がない時も安心</h3>
                    <p>数分で分析完了！忙しい中でも相手にぴったりのギフトが見つかります</p>
                  </div>
                  <div className="feature-card">
                    <div className="feature-icon">🎯</div>
                    <h3>失敗しないギフト選び</h3>
                    <p>「なぜこの商品なのか」理由も一緒に教えてくれるので、自信を持ってプレゼントできます</p>
                  </div>
                </div>
              </div>

              <div className="faq-section">
                <h2 className="faq-title">🤔 よくある質問</h2>
                <div className="faq-grid">
                  <div className="faq-item">
                    <h3>😊 本当に喜んでもらえる？</h3>
                    <p>相手の投稿から趣味や興味を分析するので、普通では思いつかないような「その人らしい」プレゼントが見つかります！</p>
                  </div>
                  <div className="faq-item">
                    <h3>🔐 個人情報は大丈夫？</h3>
                    <p>安心してください！公開されている投稿だけを見て、個人情報は一切保存しません。</p>
                  </div>
                  <div className="faq-item">
                    <h3>💸 お金はかかる？</h3>
                    <p>完全無料です！何度でも気軽にお使いいただけます。</p>
                  </div>
                  <div className="faq-item">
                    <h3>🤷‍♀️ 難しい操作はある？</h3>
                    <p>ユーザー名を入力するだけ！誰でも簡単に使えます。</p>
                  </div>
                </div>
              </div>
            </>
          )}
        </div>

        <footer className="footer">
          <div className="footer-content">
            <div className="footer-section">
              <h3>🎁 EmotiGift</h3>
              <p>AIが読み解く、心に響く誕生日プレゼント</p>
            </div>
            <div className="footer-section">
              <h4>🚀 サービス内容</h4>
              <ul>
                <li>Reddit投稿から興味・価値観を分析</li>
                <li>パーソナライズされたギフト提案</li>
                <li>失敗しないプレゼント選び</li>
              </ul>
            </div>
            <div className="footer-section">
              <h4>✨ 特徴</h4>
              <ul>
                <li>AI分析による精度の高い提案</li>
                <li>完全無料でご利用可能</li>
                <li>ユーザー名入力だけの簡単操作</li>
                <li>個人情報は一切保存しません</li>
              </ul>
            </div>
          </div>
          <div className="footer-bottom">
            <p>&copy; 2025 EmotiGift - Reddit投稿から興味・価値観を分析し、パーソナライズされたギフトを提案 ❤️</p>
          </div>
        </footer>
      </div>
    </div>
  );
}
