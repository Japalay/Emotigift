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
          <h1 className="title">
            <span className="title-emoji">🎁</span> EmotiGift
          </h1>
          <p className="subtitle">
            AIが読み解く、心に響く誕生日プレゼント
          </p>
          <p className="description">
            Reddit投稿から興味・価値観を分析し、パーソナライズされたギフトを提案
          </p>
          
          <div className="stats-container">
            <div className="stat-item">
              <div className="stat-number">😊</div>
              <div className="stat-label">喜ばれる</div>
            </div>
            <div className="stat-item">
              <div className="stat-number">⚡</div>
              <div className="stat-label">簡単</div>
            </div>
            <div className="stat-item">
              <div className="stat-number">💝</div>
              <div className="stat-label">特別感</div>
            </div>
            <div className="stat-item">
              <div className="stat-number">🆓</div>
              <div className="stat-label">無料</div>
            </div>
          </div>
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
                        🛍 Rakutenで探す
                      </a>
                    )}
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

              <div className="demo-section">
                <h2 className="demo-title">🎉 こんなシーンで活躍</h2>
                <div className="demo-container">
                  <div className="demo-step">
                    <div className="step-number">🎂</div>
                    <div className="step-content">
                      <h3>誕生日プレゼント</h3>
                      <p>友達や恋人の誕生日。今年は何にしよう...？</p>
                    </div>
                  </div>
                  <div className="demo-arrow">→</div>
                  <div className="demo-step">
                    <div className="step-number">🎄</div>
                    <div className="step-content">
                      <h3>クリスマスギフト</h3>
                      <p>家族や大切な人への特別なプレゼント</p>
                    </div>
                  </div>
                  <div className="demo-arrow">→</div>
                  <div className="demo-step">
                    <div className="step-number">💐</div>
                    <div className="step-content">
                      <h3>お祝いや記念日</h3>
                      <p>昇進祝い、卒業祝い、記念日のサプライズに</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="faq-section">
                <h2 className="faq-title">🤔 気になること</h2>
                <div className="faq-grid">
                  <div className="faq-item">
                    <h3>本当に喜んでもらえる？</h3>
                    <p>相手の投稿から趣味や興味を分析するので、普通では思いつかないような「その人らしい」プレゼントが見つかります！</p>
                  </div>
                  <div className="faq-item">
                    <h3>個人情報は大丈夫？</h3>
                    <p>安心してください！公開されている投稿だけを見て、個人情報は一切保存しません。</p>
                  </div>
                  <div className="faq-item">
                    <h3>お金はかかる？</h3>
                    <p>完全無料です！何度でも気軽にお使いいただけます。</p>
                  </div>
                  <div className="faq-item">
                    <h3>難しい操作はある？</h3>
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
              <p>あなたの気持ちを伝える、特別なギフト提案</p>
            </div>
            <div className="footer-section">
              <h4>💝 こんな方におすすめ</h4>
              <ul>
                <li>プレゼント選びが苦手な方</li>
                <li>サプライズを成功させたい方</li>
                <li>相手を本当に喜ばせたい方</li>
              </ul>
            </div>
            <div className="footer-section">
              <h4>🌟 特徴</h4>
              <ul>
                <li>完全無料</li>
                <li>簡単操作</li>
                <li>個人情報保護</li>
              </ul>
            </div>
          </div>
          <div className="footer-bottom">
            <p>&copy; 2025 EmotiGift - 心に響くプレゼントを見つけよう ❤️</p>
          </div>
        </footer>
      </div>
    </div>
  );
}
