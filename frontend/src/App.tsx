import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { HeartProgress } from './HeartProgress';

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
  yahoo_link?: string;
  amazon_keywords?: string;
  rakuten_keywords?: string;
  yahoo_keywords?: string;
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
  const [additionalInfo, setAdditionalInfo] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState('');
  const [budgetError, setBudgetError] = useState('');
  const [progress, setProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState('');

  // 予算ボタンのクラス名を生成
  const getBudgetButtonClass = (range: string) => {
    const baseClasses = 'px-6 py-3 rounded-xl font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed';
    const activeClasses = 'bg-gradient-to-r from-rose-400 to-orange-400 text-white shadow-lg transform scale-105';
    const inactiveClasses = 'bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200';
    
    return `${baseClasses} ${budgetRange === range ? activeClasses : inactiveClasses}`;
  };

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
    if (parseInt(minBudget) === 0 && parseInt(maxBudget) === 0) return '予算を入力してください';
    return null;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // バリデーション
    if (!redditId.trim()) {
      setError('Reddit ユーザー名を入力してください。');
      return;
    }

    if (!validateBudget(minBudget, maxBudget)) {
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);
    setProgress(0);
    setCurrentStep('');

    // プログレスバーのアニメーション
    let step1Timer: NodeJS.Timeout;
    let step2Timer: NodeJS.Timeout;
    let step3Timer: NodeJS.Timeout;
    let step4Timer: NodeJS.Timeout;
    let step5Timer: NodeJS.Timeout;

    const progressInterval = setInterval(() => {
      setProgress(prev => Math.min(prev + 2, 95));
    }, 500);

    setCurrentStep('🔍 Redditアカウント検索中...');
    
    step1Timer = setTimeout(() => {
      setCurrentStep('📊 投稿履歴を分析中...');
    }, 3000);

    step2Timer = setTimeout(() => {
      setCurrentStep('🧠 興味・関心を抽出中...');
    }, 6000);

    step3Timer = setTimeout(() => {
      setCurrentStep('🎯 価値観を理解中...');
    }, 9000);

    step4Timer = setTimeout(() => {
      setCurrentStep('🎁 最適なギフトを選定中...');
    }, 12000);

    step5Timer = setTimeout(() => {
      setCurrentStep('✨ レコメンデーション生成中...');
    }, 15000);

    try {
      const params = new URLSearchParams();
      params.append('reddit_id', redditId);
      
      // 予算設定
      const minBudgetNum = parseInt(minBudget) || 0;
      const maxBudgetNum = parseInt(maxBudget) || 0;
      
      if (minBudgetNum > 0) {
        params.append('min_budget', minBudgetNum.toString());
      }
      
      if (maxBudgetNum > 0) {
        params.append('max_budget', maxBudgetNum.toString());
      }
      
      if (relationship) params.append('relationship', relationship);
      if (gender) params.append('gender', gender);
      if (age) params.append('age', age);
      if (occasion) params.append('occasion', occasion);
      if (additionalInfo.trim()) params.append('additional_info', additionalInfo.trim());
      
      const apiUrl = process.env.NODE_ENV === 'production' 
        ? process.env.REACT_APP_API_URL || 'https://emotigift-backend.onrender.com'
        : 'http://localhost:8000';
      const response = await axios.get(`${apiUrl}/analyze?${params.toString()}`);
      
      // すべてのタイマーをクリア
      clearInterval(progressInterval);
      [step1Timer, step2Timer, step3Timer, step4Timer, step5Timer].forEach(timer => {
        if (timer) clearTimeout(timer);
      });
      
      setProgress(100);
      setCurrentStep('✅ 分析完了！');
      
      setTimeout(() => {
        setResult(response.data);
      }, 300);
      
    } catch (err: any) {
      console.error('Error details:', err?.message || err);
      
      // すべてのタイマーをクリア
      clearInterval(progressInterval);
      [step1Timer, step2Timer, step3Timer, step4Timer, step5Timer].forEach(timer => {
        if (timer) clearTimeout(timer);
      });
      
      // エラー種別に応じた詳細なメッセージ表示
      const status = err.response?.status;
      let detail = err.response?.data?.detail || '';
      
      // detailがオブジェクトの場合（バリデーションエラーなど）、文字列に変換
      if (typeof detail === 'object') {
        if (Array.isArray(detail)) {
          // 配列の場合、各エラーメッセージを結合
          detail = detail.map(item => 
            typeof item === 'object' ? item.msg || JSON.stringify(item) : String(item)
          ).join('\n');
        } else {
          // オブジェクトの場合、メッセージフィールドを探すか文字列化
          detail = detail.msg || detail.message || JSON.stringify(detail);
        }
      }
      
      if (status === 404) {
        setError(`🔍 ${detail}\n\n確認事項：\n• ユーザー名のスペルミスがないか\n• そのユーザーが実際に存在するか\n• 投稿履歴があるアクティブなアカウントか`);
      } else if (status === 403) {
        setError(`🔒 ${detail}\n\n対処法：\n• 別の公開アカウントを試してみてください\n• プライベート設定のアカウントは分析できません`);
      } else if (status === 429) {
        setError('⏰ API制限に達しました。\n\nしばらく時間をおいてから再度お試しください。');
      } else if (status === 504) {
        setError(`⏱️ ${detail}\n\n対処法：\n• ネットワーク接続を確認してください\n• 少し時間をおいてから再試行してください`);
      } else if (status === 503) {
        setError(`🔧 ${detail}\n\n対処法：\n• Reddit側の一時的な問題です\n• 数分後に再度お試しください`);
      } else {
        setError(detail || 'エラーが発生しました。しばらく時間をおいてから再度お試しください。');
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
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-rose-50 to-pink-100">
      <div className="container mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <header className="text-center mb-12">
          <div className="flex items-center justify-center mb-6">
            <img 
              src="/emotigift-logo.jpg" 
              alt="EmotiGift Logo" 
              className="w-20 h-20 md:w-24 md:h-24 rounded-2xl shadow-lg mr-4"
            />
            <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold bg-gradient-to-r from-rose-500 to-orange-500 bg-clip-text text-transparent">
              EmotiGift
            </h1>
          </div>
          <p className="text-xl md:text-2xl text-rose-800 font-medium mb-2">
            AIが読み解く、心に響く誕生日プレゼント
          </p>
          <p className="text-base md:text-lg text-rose-700">
            Reddit投稿から興味・価値観を分析し、パーソナライズされたギフトを提案
          </p>
        </header>

        <div className="max-w-4xl mx-auto">
          <form onSubmit={handleSubmit} className="bg-white/90 backdrop-blur-sm rounded-3xl shadow-xl border border-rose-100 p-6 md:p-8 lg:p-10">
            <div className="mb-8">
              <label htmlFor="reddit-id" className="block text-lg font-semibold text-gray-700 mb-2">
                Reddit ユーザー名を入力
              </label>
              <input
                type="text"
                id="reddit-id"
                value={redditId}
                onChange={(e) => setRedditId(e.target.value)}
                placeholder="例: spez"
                className="w-full px-4 py-3 text-lg border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50 disabled:text-rose-400"
                disabled={loading}
              />
            </div>

            <div className="mb-8">
              <div className="flex items-center mb-4">
                <span className="text-2xl mr-2">💰</span>
                <h3 className="text-xl font-semibold text-rose-800">予算範囲</h3>
              </div>
              <p className="text-sm text-rose-700 mb-4">
                プリセットボタンをクリックするか、下の入力欄で金額を直接指定してください。
                <br />
                <small>※ 直接入力するとプリセット選択は解除されます</small>
              </p>
              
              <div className="flex flex-wrap gap-4 mb-6">
                <button
                  type="button"
                  className={getBudgetButtonClass('プチギフト')}
                  onClick={() => handleBudgetRangeSelect('プチギフト')}
                  disabled={loading}
                >
                  プチギフト
                </button>
                <button
                  type="button"
                  className={getBudgetButtonClass('一般的')}
                  onClick={() => handleBudgetRangeSelect('一般的')}
                  disabled={loading}
                >
                  一般的
                </button>
                <button
                  type="button"
                  className={getBudgetButtonClass('特別な関係')}
                  onClick={() => handleBudgetRangeSelect('特別な関係')}
                  disabled={loading}
                >
                  特別な関係
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-rose-700 mb-1">
                    最小額（円）
                  </label>
                  <input
                    type="number"
                    value={minBudget}
                    onChange={(e) => handleMinBudgetChange(e.target.value)}
                    className="w-full px-4 py-3 border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50"
                    placeholder="1000"
                    min="0"
                    disabled={loading}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-rose-700 mb-1">
                    最大額（円）
                  </label>
                  <input
                    type="number"
                    value={maxBudget}
                    onChange={(e) => handleMaxBudgetChange(e.target.value)}
                    className="w-full px-4 py-3 border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50"
                    placeholder="30000"
                    min="0"
                    disabled={loading}
                  />
                </div>
              </div>
              {budgetError && (
                <p className="mt-2 text-sm text-red-600 flex items-center">
                  <span className="mr-1">⚠️</span> {budgetError}
                </p>
              )}
            </div>

            <div className="mb-8">
              <div className="flex items-center mb-4">
                <span className="text-2xl mr-2">🎯</span>
                <h3 className="text-xl font-semibold text-gray-700">その他の情報（任意）</h3>
              </div>
              <p className="text-sm text-gray-600 mb-4">
                より精度の高い提案のために、追加情報を入力できます。
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-rose-700 mb-1">
                    関係性
                  </label>
                  <select
                    value={relationship}
                    onChange={(e) => setRelationship(e.target.value)}
                    className="w-full px-4 py-3 border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="恋人・パートナー">恋人・パートナー</option>
                    <option value="親友">親友</option>
                    <option value="友人">友人</option>
                    <option value="家族">家族</option>
                    <option value="同僚・仕事仲間">同僚・仕事仲間</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-rose-700 mb-1">
                    性別
                  </label>
                  <select
                    value={gender}
                    onChange={(e) => setGender(e.target.value)}
                    className="w-full px-4 py-3 border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="男性">男性</option>
                    <option value="女性">女性</option>
                    <option value="その他">その他</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-rose-700 mb-1">
                    年代
                  </label>
                  <select
                    value={age}
                    onChange={(e) => setAge(e.target.value)}
                    className="w-full px-4 py-3 border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="10代">10代</option>
                    <option value="20代">20代</option>
                    <option value="30代">30代</option>
                    <option value="40代">40代</option>
                    <option value="50代以上">50代以上</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-rose-700 mb-1">
                    シーン
                  </label>
                  <select
                    value={occasion}
                    onChange={(e) => setOccasion(e.target.value)}
                    className="w-full px-4 py-3 border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50"
                    disabled={loading}
                  >
                    <option value="">選択してください</option>
                    <option value="誕生日">誕生日</option>
                    <option value="クリスマス">クリスマス</option>
                    <option value="記念日">記念日</option>
                    <option value="お祝い">お祝い</option>
                    <option value="感謝・お礼">感謝・お礼</option>
                  </select>
                </div>
              </div>
            </div>

            {/* 追加情報入力セクション */}
            <div className="mb-8">
              <div className="flex items-center mb-4">
                <span className="text-2xl mr-2">📝</span>
                <h3 className="text-xl font-semibold text-gray-700">その人に関する追加情報（任意）</h3>
              </div>
              <p className="text-sm text-rose-700 mb-4">
                💡 その人の趣味、最近の出来事、好きなもの、ライフスタイルなど、プレゼント選びに役立つ情報があれば自由に入力してください
                <br />
                <small className="text-rose-600">※ 最大500文字まで入力可能です</small>
              </p>
              
              <textarea
                value={additionalInfo}
                onChange={(e) => setAdditionalInfo(e.target.value)}
                className="w-full px-4 py-3 border-2 border-rose-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors disabled:bg-rose-50 resize-y min-h-[120px]"
                placeholder="例: 最近転職した、猫を飼っている、映画好き、コーヒーにこだわりがある、アウトドアが趣味、キャンプ用品を集めている、など..."
                disabled={loading}
                maxLength={500}
              />
              
              {/* 文字数カウンター */}
              <div className="flex justify-end mt-2">
                <span className="text-xs text-rose-500">
                  {additionalInfo.length}/500文字
                </span>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading || !!getButtonDisabledReason()}
              className="w-full py-4 rounded-xl font-semibold text-white bg-gradient-to-r from-rose-400 to-orange-400 hover:from-rose-500 hover:to-orange-500 disabled:from-gray-400 disabled:to-gray-500 disabled:cursor-not-allowed transition-all transform hover:scale-[1.02] active:scale-[0.98] shadow-lg"
            >
              {loading ? '分析中...' : 'AIプレゼント分析を開始'}
            </button>

            {getButtonDisabledReason() && !loading && (
              <p className="mt-2 text-sm text-rose-700 text-center">
                💡 {getButtonDisabledReason()}
              </p>
            )}
          </form>

          {loading && (
            <div className="mt-6 bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-rose-100 p-4 max-w-md mx-auto">
              <HeartProgress
                progress={progress}
                currentStep={currentStep}
                isLoading={loading}
              />
            </div>
          )}

          {error && (
            <div className="mt-8 bg-red-50 border-2 border-red-200 rounded-2xl p-6">
              <p className="text-red-700 whitespace-pre-line">{error}</p>
            </div>
          )}

          {result && (
            <div className="mt-8 space-y-8">
              <div className="bg-white/95 backdrop-blur-sm rounded-3xl shadow-xl border border-rose-100 p-6 md:p-8">
                <h2 className="text-2xl font-bold text-rose-900 mb-6 flex items-center">
                  <span className="mr-3">👤</span>
                  ユーザープロフィール分析
                </h2>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="bg-gradient-to-br from-rose-50 to-orange-50 rounded-2xl p-6 border border-rose-100">
                    <h3 className="text-lg font-semibold text-rose-800 mb-4 flex items-center">
                      <span className="mr-2">✨</span>
                      興味・関心
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {result.user_profile.interests.map((interest, index) => (
                        <span 
                          key={index} 
                          className="px-3 py-2 bg-white text-rose-700 rounded-xl text-sm font-medium shadow-sm border border-rose-200 break-words max-w-full"
                          style={{ wordBreak: 'break-word', hyphens: 'auto' }}
                        >
                          {interest}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-orange-50 to-amber-50 rounded-2xl p-6 border border-orange-100">
                    <h3 className="text-lg font-semibold text-orange-800 mb-4 flex items-center">
                      <span className="mr-2">🎯</span>
                      性格・特徴
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {result.user_profile.personality_traits.map((trait, index) => (
                        <span 
                          key={index} 
                          className="px-3 py-2 bg-white text-orange-700 rounded-xl text-sm font-medium shadow-sm border border-orange-200 break-words max-w-full"
                          style={{ wordBreak: 'break-word', hyphens: 'auto' }}
                        >
                          {trait}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-amber-50 to-yellow-50 rounded-2xl p-6 border border-amber-100">
                    <h3 className="text-lg font-semibold text-amber-800 mb-4 flex items-center">
                      <span className="mr-2">💎</span>
                      価値観
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      {result.user_profile.values.map((value, index) => (
                        <span 
                          key={index} 
                          className="px-3 py-2 bg-white text-amber-700 rounded-xl text-sm font-medium shadow-sm border border-amber-200 break-words max-w-full"
                          style={{ wordBreak: 'break-word', hyphens: 'auto' }}
                        >
                          {value}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-white/95 backdrop-blur-sm rounded-3xl shadow-xl border border-rose-100 p-6 md:p-8">
                <h2 className="text-2xl font-bold text-rose-900 mb-6 flex items-center">
                  <span className="mr-3">🎁</span>
                  AIおすすめプレゼント
                </h2>
                
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {result.gift_recommendations.map((gift, index) => (
                    <div 
                      key={index} 
                      className="relative bg-gradient-to-br from-rose-50 to-orange-50 rounded-3xl p-6 shadow-xl hover:shadow-2xl transition-all duration-300 border-2 border-rose-100 hover:border-rose-200 transform hover:scale-[1.02]"
                    >
                      {/* 最推奨バッジ */}
                      {index === 0 && (
                        <div className="absolute -top-3 -right-3 bg-gradient-to-r from-yellow-400 to-orange-400 text-white text-xs font-bold px-3 py-1 rounded-full shadow-lg">
                          最推奨
                        </div>
                      )}
                      
                      {/* ランキング番号 */}
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 bg-gradient-to-r from-rose-400 to-pink-400 text-white rounded-full flex items-center justify-center font-bold text-sm">
                            {index + 1}
                          </div>
                          <div>
                            <h3 className="text-xl font-bold text-rose-900 leading-tight">{gift.name}</h3>
                          </div>
                        </div>
                      </div>

                      {/* カテゴリと価格帯 */}
                      <div className="flex items-center gap-2 mb-4">
                        <span className="inline-block px-3 py-1 bg-gradient-to-r from-orange-100 to-rose-100 text-orange-700 rounded-full text-xs font-medium border border-orange-200">
                          📦 カテゴリ
                        </span>
                        <span className="text-rose-700 font-medium text-sm">
                          {gift.category}
                        </span>
                      </div>
                      
                      {/* 推薦理由セクション */}
                      <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-4 mb-6 border border-rose-100">
                        <div className="flex items-center gap-2 mb-3">
                          <span className="text-pink-500">💝</span>
                          <span className="text-sm font-semibold text-rose-700">推薦理由</span>
                        </div>
                        <div className="text-rose-800 text-sm leading-relaxed">
                          {gift.reason.split('。').filter(sentence => sentence.trim()).slice(0, 2).map((sentence, sentenceIndex) => (
                            <p key={sentenceIndex} className="mb-2 last:mb-0">
                              {sentence.trim()}。
                            </p>
                          ))}
                        </div>
                      </div>

                      {/* 特別なポイント */}
                      <div className="bg-gradient-to-r from-yellow-50 to-orange-50 rounded-xl p-3 mb-6 border border-yellow-200">
                        <div className="flex items-center gap-2 mb-2">
                          <span className="text-yellow-600">✨</span>
                          <span className="text-xs font-semibold text-yellow-700">特別なポイント</span>
                        </div>
                        <p className="text-yellow-800 text-xs">
                          {index === 0 ? "誕生日をより楽しく過ごせる" : 
                           index === 1 ? "実用性と特別感を両立" : 
                           "サプライズ効果抜群"}
                        </p>
                      </div>
                      
                      {/* ショッピングボタン */}
                      <div className="flex flex-col gap-2">
                        {gift.amazon_link && (
                          <a 
                            href={gift.amazon_link} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="w-full py-3 px-4 bg-gradient-to-r from-orange-400 to-red-400 hover:from-orange-500 hover:to-red-500 text-white rounded-xl font-medium text-center transition-all shadow-lg hover:shadow-xl flex items-center justify-center gap-2"
                          >
                            <span className="text-lg">🛒</span>
                            Amazonで探す
                          </a>
                        )}
                        {gift.rakuten_link && (
                          <a 
                            href={gift.rakuten_link} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="w-full py-3 px-4 bg-gradient-to-r from-red-500 to-pink-500 hover:from-red-600 hover:to-pink-600 text-white rounded-xl font-medium text-center transition-all shadow-lg hover:shadow-xl flex items-center justify-center gap-2"
                          >
                            <span className="text-lg">🛍️</span>
                            楽天で探す
                          </a>
                        )}
                        {gift.yahoo_link && (
                          <a 
                            href={gift.yahoo_link} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="w-full py-3 px-4 bg-gradient-to-r from-purple-500 to-indigo-500 hover:from-purple-600 hover:to-indigo-600 text-white rounded-xl font-medium text-center transition-all shadow-lg hover:shadow-xl flex items-center justify-center gap-2"
                          >
                            <span className="text-lg">🔍</span>
                            Yahoo!で探す
                          </a>
                        )}
                      </div>
                      
                      {/* 検索キーワード表示 */}
                      <div className="mt-4 pt-4 border-t border-rose-200">
                        <div className="flex items-center gap-2 text-xs text-rose-600">
                          <span>🔍</span>
                          <span>検索キーワード: 「{gift.amazon_keywords || gift.name}」</span>
                        </div>
                        <p className="text-xs text-rose-500 mt-1">※外部サイトに遷移します。価格や在庫状況は各サイトでご確認ください。</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        <footer className="mt-16 text-center text-rose-700">
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-rose-800">EmotiGiftの特徴</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <div className="text-3xl mb-3">🔍</div>
                <h4 className="font-semibold mb-2 text-rose-800">深い理解</h4>
                <p className="text-sm text-rose-700">Reddit投稿から本当の興味や価値観を読み取ります</p>
              </div>
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <div className="text-3xl mb-3">🎯</div>
                <h4 className="font-semibold mb-2 text-rose-800">的確な提案</h4>
                <p className="text-sm text-rose-700">予算と関係性に応じた最適なギフトを厳選</p>
              </div>
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <div className="text-3xl mb-3">💝</div>
                <h4 className="font-semibold mb-2 text-rose-800">感動体験</h4>
                <p className="text-sm text-rose-700">相手の心に響く、思い出に残るプレゼント選び</p>
              </div>
            </div>
          </div>

          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-rose-800">よくある質問</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-4xl mx-auto text-left">
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <h4 className="font-semibold mb-2 text-rose-800">Q: どんなRedditアカウントが分析できますか？</h4>
                <p className="text-sm text-rose-700">A: 公開設定で、ある程度の投稿履歴があるアカウントが対象です。プライベート設定のアカウントは分析できません。</p>
              </div>
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <h4 className="font-semibold mb-2 text-rose-800">Q: 分析にどのくらい時間がかかりますか？</h4>
                <p className="text-sm text-rose-700">A: 通常20〜30秒程度で完了します。投稿数が多い場合は、もう少し時間がかかることがあります。</p>
              </div>
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <h4 className="font-semibold mb-2 text-rose-800">Q: プライバシーは守られますか？</h4>
                <p className="text-sm text-rose-700">A: はい。分析は一時的に行われ、個人情報は保存されません。公開情報のみを使用します。</p>
              </div>
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <h4 className="font-semibold mb-2 text-rose-800">Q: 提案されたギフトが合わない場合は？</h4>
                <p className="text-sm text-rose-700">A: 追加情報（関係性、年齢など）を入力して再分析することで、より精度の高い提案が得られます。</p>
              </div>
            </div>
          </div>

          <div className="text-sm text-rose-600">
            <p className="mb-2">© 2024 EmotiGift - AIが導く、心に響くギフト選び</p>
            <p>Made with ❤️ for thoughtful gift giving</p>
          </div>
        </footer>
      </div>
    </div>
  );
}