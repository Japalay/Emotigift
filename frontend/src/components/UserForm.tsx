import React, { memo, useCallback } from 'react';

interface UserFormProps {
  analysisType: 'reddit' | 'line' | 'whatsapp';
  setAnalysisType: (value: 'reddit' | 'line' | 'whatsapp') => void;
  redditId: string;
  setRedditId: (value: string) => void;
  lineChatContent: string;
  setLineChatContent: (value: string) => void;
  lineChatFileName: string;
  setLineChatFileName: (value: string) => void;
  whatsappChatContent: string;
  setWhatsappChatContent: (value: string) => void;
  whatsappChatFileName: string;
  setWhatsappChatFileName: (value: string) => void;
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
  targetPersonOptions: {platform: 'line' | 'whatsapp', options: string[]} | null;
}

const UserFormComponent: React.FC<UserFormProps> = ({
  analysisType,
  setAnalysisType,
  redditId,
  setRedditId,
  lineChatContent,
  setLineChatContent,
  lineChatFileName,
  setLineChatFileName,
  whatsappChatContent,
  setWhatsappChatContent,
  whatsappChatFileName,
  setWhatsappChatFileName,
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
  targetPersonOptions,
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

  // 統合されたファイル名から相手の名前を抽出（厳密な形式のみサポート）
  const extractTargetName = (fileName: string, platform: 'line' | 'whatsapp'): string => {
    if (platform === 'line') {
      // "Chat history with Saya.txt" -> "Saya"（厳密一致）
      const chatHistoryMatch = fileName.match(/^Chat history with (.+)\.txt$/i);
      if (chatHistoryMatch) {
        return chatHistoryMatch[1];
      }
      
      // "[LINE]Saya.txt" -> "Saya"（厳密一致）
      const lineMatch = fileName.match(/^\[LINE\](.+)\.txt$/i);
      if (lineMatch) {
        return lineMatch[1];
      }
    } else if (platform === 'whatsapp') {
      // "_chat.txt"（厳密一致）
      if (fileName === '_chat.txt') {
        return 'EXTRACT_FROM_CONTENT';
      }
      
      // "WhatsApp Chat with [名前].txt" -> "[名前]"（厳密一致）
      const match = fileName.match(/^WhatsApp Chat with (.+)\.txt$/i);
      if (match) {
        return match[1];
      }
    }
    
    // その他の標準形式以外は、チャット内容から特定
    return 'EXTRACT_FROM_CONTENT';
  };

  // 統合されたファイルアップロード処理
  const handleChatFileUpload = (file: File, platform: 'line' | 'whatsapp') => {
    const MAX_FILE_SIZE = 50 * 1024 * 1024; // 50MB
    
    if (file.size > MAX_FILE_SIZE) {
      alert(`ファイルサイズが大きすぎます (${(file.size / 1024 / 1024).toFixed(1)}MB)。50MB以下のファイルをアップロードしてください。`);
      return;
    }

    if (!file.name.endsWith('.txt')) {
      alert('テキストファイル（.txt）のみ対応しています。');
      return;
    }

    const reader = new FileReader();
    reader.onload = (e) => {
      const content = e.target?.result as string;
      const targetName = extractTargetName(file.name, platform);
      const contentWithTarget = `分析対象: ${targetName}\n${content}`;
      
      if (platform === 'line') {
        setLineChatContent(contentWithTarget);
        setLineChatFileName(file.name);
      } else {
        setWhatsappChatContent(contentWithTarget);
        setWhatsappChatFileName(file.name);
      }
    };
    reader.readAsText(file, 'UTF-8');
  };

  // ドラッグ&ドロップ処理
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  // 統合されたドラッグ&ドロップ処理
  const handleDrop = (e: React.DragEvent, platform: 'line' | 'whatsapp') => {
    e.preventDefault();
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      if (file.type === 'text/plain' || file.name.endsWith('.txt')) {
        handleChatFileUpload(file, platform);
      } else {
        alert('テキストファイル（.txt）のみ対応しています。');
      }
    }
  };

  // 分析タイプボタンのクラス名を生成
  const getAnalysisTypeButtonClass = useCallback((type: 'reddit' | 'line' | 'whatsapp') => {
    const baseClasses = 'px-6 py-3 rounded-xl font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed text-base';
    const activeClasses = 'bg-gradient-to-r from-rose-500 to-orange-500 text-white shadow-lg transform scale-105';
    const inactiveClasses = 'bg-white text-rose-700 hover:bg-rose-50 border-2 border-rose-200 hover:border-rose-300';
    
    return `${baseClasses} ${analysisType === type ? activeClasses : inactiveClasses}`;
  }, [analysisType]);

  return (
    <form onSubmit={onSubmit} className="bg-white/90 backdrop-blur-sm rounded-3xl shadow-xl border border-rose-100 p-6 md:p-8 lg:p-10">
      {/* 分析タイプ選択 */}
      <div className="mb-8">
        <div className="flex items-center mb-4">
          <span className="text-2xl mr-2">🔍</span>
          <h3 className="text-xl font-semibold text-gray-700">分析タイプを選択</h3>
        </div>
        <p className="text-sm text-gray-600 mb-6">
          分析したいプラットフォームを選択してください
        </p>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button
            type="button"
            className={getAnalysisTypeButtonClass('reddit')}
            onClick={() => setAnalysisType('reddit')}
            disabled={loading}
          >
            <div className="flex items-center justify-center">
              <span className="text-2xl mr-2">📱</span>
              <div>
                <div>SNS分析</div>
                <div className="text-sm opacity-80">ユーザー名で投稿を分析</div>
              </div>
            </div>
          </button>
          <button
            type="button"
            className={getAnalysisTypeButtonClass('line')}
            onClick={() => setAnalysisType('line')}
            disabled={loading}
          >
            <div className="flex items-center justify-center">
              <span className="text-2xl mr-2">💬</span>
              <div>
                <div>LINE分析</div>
                <div className="text-sm opacity-80">チャット履歴を分析</div>
              </div>
            </div>
          </button>
          <button
            type="button"
            className={getAnalysisTypeButtonClass('whatsapp')}
            onClick={() => setAnalysisType('whatsapp')}
            disabled={loading}
          >
            <div className="flex items-center justify-center">
              <span className="text-2xl mr-2">💬</span>
              <div>
                <div>WhatsApp分析</div>
                <div className="text-sm opacity-80">チャット履歴を分析</div>
              </div>
            </div>
          </button>
        </div>
      </div>

      {/* Reddit入力フィールド */}
      {analysisType === 'reddit' && (
        <div className="mb-8">
          <label htmlFor="reddit-id" className="block text-lg font-semibold text-gray-700 mb-2">
            SNS ユーザー名を入力（現在はRedditのみ対応）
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
      )}

      {/* LINEファイルアップロード */}
      {analysisType === 'line' && (
        <div className="mb-8">
          <label className="block text-lg font-semibold text-gray-700 mb-2">
            LINEチャット履歴をアップロード
          </label>
          <div className="text-sm text-gray-600 mb-4 bg-rose-50 p-4 rounded-lg">
            <h4 className="font-semibold text-rose-800 mb-3">📝 LINEファイルの準備方法</h4>
            
            <div className="mb-3">
              <strong className="text-rose-700">1. LINEからエクスポート</strong>
              <ul className="ml-4 mt-1 text-xs list-disc">
                <li><strong>スマホ</strong>: トーク画面 → 右上の「≡」→「その他」→「トーク履歴を送信」</li>
                <li><strong>PC</strong>: チャットルーム → 右上の「⋯」→「トークを保存」</li>
                <li>メール等で自分に送信</li>
              </ul>
            </div>
            
            <div className="mb-3">
              <strong className="text-rose-700">2. テキストファイルをアップロード</strong>
              <ul className="ml-4 mt-1 text-xs list-disc">
                <li>ファイル形式が<code className="bg-gray-100 px-1 rounded">.txt</code>になっていることを確認</li>
                <li>ファイル名は厳密に: <code className="bg-gray-100 px-1 rounded">Chat history with ○○.txt</code> または <code className="bg-gray-100 px-1 rounded">[LINE]○○.txt</code></li>
                <li>ファイル名に相手の名前が含まれない場合、チャット内容から自動判定します</li>
              </ul>
            </div>
            
            <div className="bg-rose-50 border-l-4 border-rose-400 p-3 mt-3">
              <div className="flex">
                <div className="flex-shrink-0">
                  <span className="text-rose-500">🚫</span>
                </div>
                <div className="ml-3">
                  <p className="text-xs text-rose-700">
                    <strong>グループトークは対応していません:</strong> 必ず一対一の個人トークのみアップロードしてください。グループトーク（3人以上）をアップロードするとエラーが発生します。
                  </p>
                </div>
              </div>
            </div>
            
            <div className="bg-rose-50 border-l-4 border-rose-400 p-3 mt-3">
              <div className="flex">
                <div className="flex-shrink-0">
                  <span className="text-rose-500">⚠️</span>
                </div>
                <div className="ml-3">
                  <p className="text-xs text-rose-700">
                    <strong>重要:</strong> ファイル名に重複番号（例: Chat history with ○○ (1).txt）が付いている場合は、必ず削除して正確な形式にリネームしてください。
                  </p>
                </div>
              </div>
            </div>
            
            <div className="text-xs text-rose-600 bg-rose-50 p-2 rounded mt-3">
              <strong>プライバシー保護:</strong> ファイルは保存されず、一時的な分析のみに使用されます
            </div>
          </div>
          
          <div
            className="w-full border-2 border-dashed border-rose-300 rounded-xl p-8 text-center transition-colors hover:border-rose-400 hover:bg-rose-50/50"
            onDragOver={handleDragOver}
            onDrop={(e) => handleDrop(e, 'line')}
          >
            {lineChatContent ? (
              <div className="text-rose-600">
                <span className="text-2xl mb-2 block">✅</span>
                <p className="font-medium">ファイルがアップロードされました</p>
                <p className="text-sm text-gray-600 mt-1">
                  <span className="font-medium">ファイル名:</span> {lineChatFileName}
                </p>
                <p className="text-sm text-gray-600 mt-1">
                  {lineChatContent.length}文字のチャット履歴
                </p>
                <button
                  type="button"
                  onClick={() => {
                    setLineChatContent('');
                    setLineChatFileName('');
                  }}
                  className="mt-2 text-sm text-rose-600 hover:text-rose-800 underline"
                  disabled={loading}
                >
                  ファイルを削除
                </button>
              </div>
            ) : (
              <div>
                <span className="text-4xl mb-4 block">📎</span>
                <p className="text-lg font-medium text-gray-700 mb-2">
                  ファイルをドラッグ&ドロップ
                </p>
                <p className="text-sm text-gray-500 mb-4">
                  または
                </p>
                <label className="inline-block bg-rose-500 text-white px-6 py-2 rounded-lg cursor-pointer hover:bg-rose-600 transition-colors">
                  ファイルを選択
                  <input
                    type="file"
                    accept=".txt"
                    className="hidden"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) handleChatFileUpload(file, 'line');
                    }}
                    disabled={loading}
                  />
                </label>
              </div>
            )}
          </div>
        </div>
      )}

      {/* WhatsAppファイルアップロード */}
      {analysisType === 'whatsapp' && (
        <div className="mb-8">
          <label className="block text-lg font-semibold text-gray-700 mb-2">
            WhatsAppチャット履歴をアップロード
          </label>
          <div className="text-sm text-gray-600 mb-4 bg-rose-50 p-4 rounded-lg">
            <h4 className="font-semibold text-rose-800 mb-3">📝 WhatsAppファイルの準備方法</h4>
            
            <div className="mb-3">
              <strong className="text-rose-700">1. WhatsAppからエクスポート</strong>
              <ul className="ml-4 mt-1 text-xs list-disc">
                <li>チャット画面 → 設定メニュー → 「チャットをエクスポート」</li>
                <li><strong className="text-rose-700">「メディアを含めない」を必ず選択</strong></li>
                <li>メール等で自分に送信</li>
              </ul>
            </div>
            
            <div className="mb-3">
              <strong className="text-rose-700">2. ZIPファイルを解凍</strong>
              <ul className="ml-4 mt-1 text-xs list-disc">
                <li>AndroidやiOSでも標準で解凍可能</li>
                <li>解凍後、ファイル形式が<code className="bg-gray-100 px-1 rounded">.txt</code>のファイルがあることを確認</li>
                <li>ファイル名は厳密に: <code className="bg-gray-100 px-1 rounded">_chat.txt</code> または <code className="bg-gray-100 px-1 rounded">WhatsApp Chat with ○○.txt</code></li>
              </ul>
            </div>
            
            <div className="mb-3">
              <strong className="text-rose-700">3. テキストファイルをアップロード</strong>
              <ul className="ml-4 mt-1 text-xs list-disc">
                <li>ファイル形式が<code className="bg-gray-100 px-1 rounded">.txt</code>になっていることを確認</li>
                <li>ファイル名に相手の名前が含まれない場合、チャット内容から自動判定します</li>
              </ul>
            </div>
            
            <div className="bg-rose-50 border-l-4 border-rose-400 p-3 mt-3">
              <div className="flex">
                <div className="flex-shrink-0">
                  <span className="text-rose-500">🚫</span>
                </div>
                <div className="ml-3">
                  <p className="text-xs text-rose-700">
                    <strong>グループチャットは対応していません:</strong> 必ず一対一のプライベートチャットのみアップロードしてください。グループチャット（3人以上）をアップロードするとエラーが発生します。
                  </p>
                </div>
              </div>
            </div>
            
            <div className="bg-rose-50 border-l-4 border-rose-400 p-3 mt-3">
              <div className="flex">
                <div className="flex-shrink-0">
                  <span className="text-rose-500">⚠️</span>
                </div>
                <div className="ml-3">
                  <p className="text-xs text-rose-700">
                    <strong>重要:</strong> ファイル名に重複番号（例: _chat (1).txt, WhatsApp Chat with ○○ (2).txt）が付いている場合は、必ず削除して正確な形式にリネームしてください。
                  </p>
                </div>
              </div>
            </div>
            
            <div className="text-xs text-rose-600 bg-rose-50 p-2 rounded mt-3">
              <strong>プライバシー保護:</strong> ファイルは保存されず、一時的な分析のみに使用されます
            </div>
          </div>
          
          <div
            className="w-full border-2 border-dashed border-rose-300 rounded-xl p-8 text-center transition-colors hover:border-rose-400 hover:bg-rose-50/50"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => handleDrop(e, 'whatsapp')}
          >
            {whatsappChatContent ? (
              <div className="text-rose-600">
                <span className="text-2xl mb-2 block">✅</span>
                <p className="font-medium">ファイルがアップロードされました</p>
                <p className="text-sm text-gray-600 mt-1">
                  <span className="font-medium">ファイル名:</span> {whatsappChatFileName}
                </p>
                <p className="text-sm text-gray-600 mt-1">
                  {whatsappChatContent.length}文字のチャット履歴
                </p>
                <button
                  type="button"
                  onClick={() => {
                    setWhatsappChatContent('');
                    setWhatsappChatFileName('');
                  }}
                  className="mt-2 text-sm text-rose-600 hover:text-rose-800 underline"
                  disabled={loading}
                >
                  ファイルを削除
                </button>
              </div>
            ) : (
              <div>
                <span className="text-4xl mb-4 block">📎</span>
                <p className="text-lg font-medium text-gray-700 mb-2">
                  ファイルをドラッグ&ドロップ
                </p>
                <p className="text-sm text-gray-500 mb-4">
                  または
                </p>
                <label className="inline-block bg-rose-500 text-white px-6 py-2 rounded-lg cursor-pointer hover:bg-rose-600 transition-colors">
                  ファイルを選択
                  <input
                    type="file"
                    accept=".txt"
                    className="hidden"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) handleChatFileUpload(file, 'whatsapp');
                    }}
                    disabled={loading}
                  />
                </label>
                <p className="text-xs text-gray-500 mt-2">
                  <span className="text-green-600 font-medium">対応形式: .txt のみ</span>
                </p>
              </div>
            )}
          </div>
        </div>
      )}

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