import React, { memo, useCallback } from 'react';

interface UserFormProps {
  redditId: string;
  setRedditId: (value: string) => void;
  budgetRange: string;
  setBudgetRange: (value: string) => void;
  minBudget: string;
  setMinBudget: (value: string) => void;
  maxBudget: string;
  setMaxBudget: (value: string) => void;
  relationship: string;
  setRelationship: (value: string) => void;
  gender: string;
  setGender: (value: string) => void;
  age: string;
  setAge: (value: string) => void;
  occasion: string;
  setOccasion: (value: string) => void;
  additionalInfo: string;
  setAdditionalInfo: (value: string) => void;
  budgetError: string;
  loading: boolean;
  onSubmit: (e: React.FormEvent) => void;
  getButtonDisabledReason: () => string | null;
}

const UserFormComponent: React.FC<UserFormProps> = ({
  redditId,
  setRedditId,
  budgetRange,
  setBudgetRange,
  minBudget,
  setMinBudget,
  maxBudget,
  setMaxBudget,
  relationship,
  setRelationship,
  gender,
  setGender,
  age,
  setAge,
  occasion,
  setOccasion,
  additionalInfo,
  setAdditionalInfo,
  budgetError,
  loading,
  onSubmit,
  getButtonDisabledReason,
}) => {
  // 予算ボタンのクラス名を生成（メモ化）
  const getBudgetButtonClass = useCallback((range: string) => {
    const baseClasses = 'px-6 py-3 rounded-xl font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed';
    const activeClasses = 'bg-gradient-to-r from-rose-400 to-orange-400 text-white shadow-lg transform scale-105';
    const inactiveClasses = 'bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200';
    
    return `${baseClasses} ${budgetRange === range ? activeClasses : inactiveClasses}`;
  }, [budgetRange]);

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

  // 予算入力フィールド変更時の処理
  const handleMinBudgetChange = (value: string) => {
    setMinBudget(value);
    setBudgetRange(''); // カスタム入力時はタブ選択を解除
  };

  const handleMaxBudgetChange = (value: string) => {
    setMaxBudget(value);
    setBudgetRange(''); // カスタム入力時はタブ選択を解除
  };

  return (
    <form onSubmit={onSubmit} className="bg-white/90 backdrop-blur-sm rounded-3xl shadow-xl border border-rose-100 p-6 md:p-8 lg:p-10">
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
  );
};

export const UserForm = memo(UserFormComponent);