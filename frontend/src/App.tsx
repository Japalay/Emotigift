import React, { useState, useEffect } from 'react';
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
  const [budgetRange, setBudgetRange] = useState('');
  const [minBudget, setMinBudget] = useState('1000');
  const [maxBudget, setMaxBudget] = useState('30000');
  const [relationship, setRelationship] = useState('');
  const [gender, setGender] = useState('');
  const [age, setAge] = useState('');
  const [occasion, setOccasion] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState('');
  const [budgetError, setBudgetError] = useState('');
  const [progress, setProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState('');

  // 予算タブ選択時の処理
  const handleBudgetRangeSelect = (range: string) => {
    setBudgetRange(range);
    switch (range) {
      case 'プチギフト':
        setMinBudget('1000');
        setMaxBudget('5000');
        break;
      case '一般的':
        setMinBudget('5000');
        setMaxBudget('15000');
        break;
      case '特別な関係':
        setMinBudget('15000');
        setMaxBudget('50000');
        break;
      default:
        break;
    }
  };

  // 予算のバリデーション
  const validateBudget = (min: string, max: string) => {
    const minNum = parseInt(min) || 0;
    const maxNum = parseInt(max) || 0;
    
    if (minNum > maxNum && maxNum > 0) {
      setBudgetError('最大額は最小額より大きい値を入力してください');
      return false;
    } else if (minNum < 0 || maxNum < 0) {
      setBudgetError('予算は0円以上で入力してください');
      return false;
    } else {
      setBudgetError('');
      return true;
    }
  };

  // 予算入力フィールド変更時の処理
  const handleMinBudgetChange = (value: string) => {
    setMinBudget(value);
    setBudgetRange(''); // カスタム入力時はタブ選択を解除
    setTimeout(() => validateBudget(value, maxBudget), 100);
  };

  const handleMaxBudgetChange = (value: string) => {
    setMaxBudget(value);
    setBudgetRange(''); // カスタム入力時はタブ選択を解除
    setTimeout(() => validateBudget(minBudget, value), 100);
  };

  // 初期化時に予算バリデーションを実行
  useEffect(() => {
    validateBudget(minBudget, maxBudget);
  }, [minBudget, maxBudget]);

  // ボタンが無効な理由を取得する関数
  const getButtonDisabledReason = () => {
    if (loading) return null; // 分析中は理由を表示しない
    if (!redditId.trim()) return 'Reddit ユーザー名を入力してください';
    if (budgetError) return '予算の設定を確認してください';
    return null;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!redditId.trim()) return;
    
    // 予算バリデーションチェック
    if (!validateBudget(minBudget, maxBudget)) {
      return;
    }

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
      
      // 実際のAPIリクエスト - 追加情報をクエリパラメータとして送信
      const params = new URLSearchParams({ id: redditId });
      
      // 予算情報を送信（プリセット or カスタム）
      if (budgetRange) {
        params.append('budget', budgetRange);
      } else if (minBudget && maxBudget) {
        params.append('budget', `¥${minBudget}〜¥${maxBudget}`);
      }
      
      if (relationship) params.append('relationship', relationship);
      if (gender) params.append('gender', gender);
      if (age) params.append('age', age);
      if (occasion) params.append('occasion', occasion);
      
      const apiUrl = process.env.NODE_ENV === 'production' 
        ? process.env.REACT_APP_API_URL || 'https://your-api-domain.com'
        : 'http://localhost:8000';
      const response = await axios.get(`${apiUrl}/analyze?${params.toString()}`);
      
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

            <div className="form-section">
              <div className="section-header">
                <span className="section-icon">💰</span>
                <h3 className="section-title">予算範囲</h3>
              </div>
              <p className="section-description">
                プリセットボタンをクリックするか、下の入力欄で金額を直接指定してください。
                <br />
                <small>※ 直接入力するとプリセット選択は解除されます</small>
              </p>
              
              <div className="budget-buttons">
                <button
                  type="button"
                  className={`budget-btn ${budgetRange === 'プチギフト' ? 'active' : ''}`}
                  onClick={() => handleBudgetRangeSelect('プチギフト')}
                  disabled={loading}
                >
                  プチギフト
                </button>
                <button
                  type="button"
                  className={`budget-btn ${budgetRange === '一般的' ? 'active' : ''}`}
                  onClick={() => handleBudgetRangeSelect('一般的')}
                  disabled={loading}
                >
                  一般的
                </button>
                <button
                  type="button"
                  className={`budget-btn ${budgetRange === '特別な関係' ? 'active' : ''}`}
                  onClick={() => handleBudgetRangeSelect('特別な関係')}
                  disabled={loading}
                >
                  特別な関係
                </button>
              </div>
              
              <div className="budget-range-container">
                <div className="budget-section">
                  <label className="budget-label">最小額</label>
                  <input
                    type="number"
                    className="budget-input"
                    value={minBudget}
                    onChange={(e) => handleMinBudgetChange(e.target.value)}
                    placeholder="1000"
                    disabled={loading}
                  />
                </div>
                <div className="budget-section">
                  <label className="budget-label">最大額</label>
                  <input
                    type="number"
                    className="budget-input"
                    value={maxBudget}
                    onChange={(e) => handleMaxBudgetChange(e.target.value)}
                    placeholder="30000"
                    disabled={loading}
                  />
                </div>
              </div>
              
              <div className="budget-display">
                ¥{parseInt(minBudget || '0').toLocaleString()} 〜 ¥{parseInt(maxBudget || '0').toLocaleString()}
              </div>
              
              {budgetError && (
                <div className="budget-error">
                  <span className="error-icon">⚠️</span>
                  {budgetError}
                </div>
              )}
            </div>

            <div className="form-section">
              <div className="section-header">
                <span className="section-icon">👤</span>
                <h3 className="section-title">追加情報（任意）</h3>
              </div>
              <p className="section-description">より具体的で適切なプレゼントを提案するための情報です</p>
              
              <div className="additional-info-grid">
                <div className="info-group">
                  <label className="info-label">関係性</label>
                  <select
                    value={relationship}
                    onChange={(e) => setRelationship(e.target.value)}
                    className="info-select"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="家族（親）">家族（親）</option>
                    <option value="家族（子供）">家族（子供）</option>
                    <option value="家族（兄弟姉妹）">家族（兄弟姉妹）</option>
                    <option value="恋人・パートナー">恋人・パートナー</option>
                    <option value="配偶者">配偶者</option>
                    <option value="親友">親友</option>
                    <option value="友人">友人</option>
                    <option value="同僚">同僚</option>
                    <option value="上司・先輩">上司・先輩</option>
                    <option value="部下・後輩">部下・後輩</option>
                    <option value="知人・顔見知り">知人・顔見知り</option>
                  </select>
                </div>
                
                <div className="info-group">
                  <label className="info-label">機会・シーン</label>
                  <select
                    value={occasion}
                    onChange={(e) => setOccasion(e.target.value)}
                    className="info-select"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="誕生日">誕生日</option>
                    <option value="クリスマス">クリスマス</option>
                    <option value="バレンタイン・ホワイトデー">バレンタイン・ホワイトデー</option>
                    <option value="記念日">記念日</option>
                    <option value="お礼・感謝">お礼・感謝</option>
                    <option value="卒業・入学">卒業・入学</option>
                    <option value="その他">その他</option>
                  </select>
                </div>
              </div>
              
              <div className="additional-info-grid">
                <div className="info-group">
                  <label className="info-label">性別</label>
                  <select
                    value={gender}
                    onChange={(e) => setGender(e.target.value)}
                    className="info-select"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="男性">男性</option>
                    <option value="女性">女性</option>
                    <option value="その他">その他</option>
                  </select>
                </div>
                
                <div className="info-group">
                  <label className="info-label">年齢層</label>
                  <select
                    value={age}
                    onChange={(e) => setAge(e.target.value)}
                    className="info-select"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="10代">10代</option>
                    <option value="20代">20代</option>
                    <option value="30代">30代</option>
                    <option value="40代">40代</option>
                    <option value="50代">50代</option>
                    <option value="60代以上">60代以上</option>
                  </select>
                </div>
              </div>
            </div>
            <button
              type="submit"
              disabled={loading || !redditId.trim() || !!budgetError}
              className="button submit-button"
            >
              <span className="button-icon">🎁</span>
              {loading ? '分析中...' : 'プレゼントを提案してもらう'}
            </button>
            
            {getButtonDisabledReason() && (
              <div className="button-disabled-message">
                <span className="message-icon">💡</span>
                {getButtonDisabledReason()}
              </div>
            )}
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
                      {result.user_profile?.interests && Array.isArray(result.user_profile.interests) && result.user_profile.interests.length > 0 ? (
                        result.user_profile.interests.map((interest, idx) => (
                          <span key={idx} className="tag tag-purple">
                            {interest && interest.toString().trim() !== "" ? interest : "分析中..."}
                          </span>
                        ))
                      ) : (
                        <span className="tag tag-purple">
                          分析中...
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
