import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { HeartProgress } from './HeartProgress';
import { UserForm } from './components/UserForm';
import { ResultDisplay } from './components/ResultDisplay';
import { AnalysisResult } from './types';

export default function App() {
  // State management
  const [analysisType, setAnalysisType] = useState<'reddit' | 'line' | 'whatsapp'>('reddit');
  const [redditId, setRedditId] = useState('');
  const [lineChatContent, setLineChatContent] = useState('');
  const [lineChatFileName, setLineChatFileName] = useState('');
  const [whatsappChatContent, setWhatsappChatContent] = useState('');
  const [whatsappChatFileName, setWhatsappChatFileName] = useState('');
  const [targetPersonOptions, setTargetPersonOptions] = useState<{platform: 'line' | 'whatsapp', options: string[]} | null>(null);
  const [isAutoSubmitting, setIsAutoSubmitting] = useState(false);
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
  
  // 分析中止用のAbortController
  const abortControllerRef = useRef<AbortController | null>(null);
  
  // チャットコンテンツの最新値を同期的に追跡するためのRef
  const lineChatContentRef = useRef('');
  const whatsappChatContentRef = useRef('');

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

  // 予算範囲選択時の処理
  const handleBudgetRangeSelect = (range: string) => {
    setBudgetRange(range);
    switch (range) {
      case 'プチギフト':
        setMinBudget('1000');
        setMaxBudget('5000');
        break;
      case '一般的なギフト':
        setMinBudget('5000');
        setMaxBudget('15000');
        break;
      case '特別なギフト':
        setMinBudget('15000');
        setMaxBudget('50000');
        break;
    }
    // 予算範囲選択時は予算バリデーションを即座に実行
    setTimeout(() => {
      const newMin = range === 'プチギフト' ? '1000' : range === '一般的なギフト' ? '5000' : '15000';
      const newMax = range === 'プチギフト' ? '5000' : range === '一般的なギフト' ? '15000' : '50000';
      validateBudget(newMin, newMax);
    }, 50);
  };

  // 初期化時に予算バリデーションを実行
  useEffect(() => {
    validateBudget(minBudget, maxBudget);
  }, [minBudget, maxBudget]);

  // チャットコンテンツのrefを状態と同期
  useEffect(() => {
    lineChatContentRef.current = lineChatContent;
  }, [lineChatContent]);

  useEffect(() => {
    whatsappChatContentRef.current = whatsappChatContent;
  }, [whatsappChatContent]);


  // 分析中止ハンドラー
  const handleCancelAnalysis = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    
    // 状態をリセット
    setLoading(false);
    setProgress(0);
    setCurrentStep('');
    setError('分析を中止しました');
    // targetPersonOptions は中止時にリセットしない（再分析時に必要）
    setIsAutoSubmitting(false); // 自動実行フラグもリセット
  };

  // ボタンが無効な理由を取得する関数
  const getButtonDisabledReason = () => {
    if (loading) return null; // 分析中は理由を表示しない
    if (analysisType === 'reddit' && !redditId.trim()) return 'Reddit ユーザー名を入力してください';
    if (analysisType === 'line' && !lineChatContent.trim()) return 'LINEチャットファイルをアップロードしてください';
    if (analysisType === 'whatsapp' && !whatsappChatContent.trim()) return 'WhatsAppチャットファイルをアップロードしてください';
    if (budgetError) return '予算の設定を確認してください';
    if (parseInt(minBudget) === 0 && parseInt(maxBudget) === 0) return '予算を入力してください';
    return null;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // 重複送信防止
    if (loading) {
      console.log('Analysis already in progress, ignoring duplicate request');
      return;
    }
    
    // 自動実行中の無限ループ防止
    if (isAutoSubmitting) {
      console.log('Auto-submit already in progress, ignoring duplicate request');
      return;
    }
    
    // バリデーション
    if (analysisType === 'reddit' && !redditId.trim()) {
      setError('Reddit ユーザー名を入力してください。');
      return;
    }

    if (analysisType === 'line' && !lineChatContent.trim()) {
      setError('LINEチャットファイルをアップロードしてください。');
      return;
    }

    if (analysisType === 'whatsapp' && !whatsappChatContent.trim()) {
      setError('WhatsAppチャットファイルをアップロードしてください。');
      return;
    }

    if (!validateBudget(minBudget, maxBudget)) {
      return;
    }

    // AbortControllerを作成
    abortControllerRef.current = new AbortController();
    
    setLoading(true);
    setError('');
    setResult(null);
    setProgress(0);
    setCurrentStep('');

    // プログレスバーのアニメーション（高速化）
    let step1Timer: NodeJS.Timeout;
    let step2Timer: NodeJS.Timeout;
    let step3Timer: NodeJS.Timeout;
    let step4Timer: NodeJS.Timeout;

    const progressInterval = setInterval(() => {
      setProgress(prev => Math.min(prev + 5, 90)); // 90%まで高速化
    }, 300); // 間隔短縮

    if (analysisType === 'reddit') {
      setCurrentStep('🔍 Redditアカウント検索中...');
      step1Timer = setTimeout(() => {
        setCurrentStep('📊 投稿・コメント分析中...');
      }, 1500);
    } else if (analysisType === 'line') {
      setCurrentStep('💬 LINEチャット分析中...');
      step1Timer = setTimeout(() => {
        setCurrentStep('📊 会話内容分析中...');
      }, 1500);
    } else {
      setCurrentStep('💬 WhatsAppチャット分析中...');
      step1Timer = setTimeout(() => {
        setCurrentStep('📊 会話内容分析中...');
      }, 1500);
    }

    step2Timer = setTimeout(() => {
      setCurrentStep('🧠 AI分析実行中...');
    }, 3000); // 短縮

    step3Timer = setTimeout(() => {
      setCurrentStep('🎁 プレゼント選定中...');
    }, 4500); // 短縮

    step4Timer = setTimeout(() => {
      setCurrentStep('✨ 最終調整中...');
    }, 6000); // 短縮

    try {
      const apiUrl = process.env.NODE_ENV === 'production' 
        ? process.env.REACT_APP_API_URL || 'https://emotigift-backend.onrender.com'
        : 'http://localhost:8000';

      let response: any;
      
      if (analysisType === 'reddit') {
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
        
        response = await axios.get(`${apiUrl}/analyze?${params.toString()}`, {
          signal: abortControllerRef.current?.signal
        });
      } else if (analysisType === 'line') {
        // LINE分析の場合はPOSTリクエスト
        const requestData = {
          chat_content: lineChatContent,
          min_budget: parseInt(minBudget) || 0,
          max_budget: parseInt(maxBudget) || 0,
          relationship: relationship || null,
          gender: gender || null,
          age: age || null,
          occasion: occasion || null,
          additional_info: additionalInfo.trim() || null
        };
        
        console.log('LINE Request Data:', JSON.stringify(requestData, null, 2));
        
        response = await axios.post(`${apiUrl}/analyze-line`, requestData, {
          signal: abortControllerRef.current?.signal
        });
      } else {
        // WhatsApp分析の場合はPOSTリクエスト
        const requestData = {
          chat_content: whatsappChatContent,
          min_budget: parseInt(minBudget) || 0,
          max_budget: parseInt(maxBudget) || 0,
          relationship: relationship || null,
          gender: gender || null,
          age: age || null,
          occasion: occasion || null,
          additional_info: additionalInfo.trim() || null
        };
        
        console.log('WhatsApp Request Data:', JSON.stringify(requestData, null, 2));
        
        response = await axios.post(`${apiUrl}/analyze-whatsapp`, requestData, {
          signal: abortControllerRef.current?.signal
        });
      }
      
      // すべてのタイマーをクリア
      clearInterval(progressInterval);
      [step1Timer, step2Timer, step3Timer, step4Timer].forEach(timer => {
        if (timer) clearTimeout(timer);
      });
      
      setProgress(100);
      setCurrentStep('✅ 分析完了！');
      
      setTimeout(() => {
        setResult(response.data);
        // 分析対象行は削除しない（再分析時に必要）
      }, 300);
      
    } catch (err: any) {
      console.error('Error details:', err?.message || err);
      console.error('Error response:', JSON.stringify(err?.response?.data, null, 2));
      console.error('Error status:', err?.response?.status);
      console.error('Full error object:', err);
      
      // すべてのタイマーをクリア
      clearInterval(progressInterval);
      [step1Timer, step2Timer, step3Timer, step4Timer].forEach(timer => {
        if (timer) clearTimeout(timer);
      });
      
      // 中止された場合の処理
      if (err.name === 'AbortError' || err.code === 'ERR_CANCELED') {
        // 中止の場合は何もしない（handleCancelAnalysisで処理済み）
        return;
      }
      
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
        setError(`🔧 ${detail}\n\n対処法：\n• サービス側の一時的な問題です\n• 数分後に再度お試しください`);
      } else if (detail && detail.startsWith('TARGET_SELECTION_REQUIRED:')) {
        // ターゲット選択が必要な場合（重複表示を防ぐためのチェック）
        if (!targetPersonOptions && !isAutoSubmitting) {
          const options = detail.replace('TARGET_SELECTION_REQUIRED:', '').split('|');
          const platform = analysisType === 'line' ? 'line' : 'whatsapp';
          setTargetPersonOptions({ platform, options });
          setError('');
        }
      } else {
        setError(detail || 'エラーが発生しました。しばらく時間をおいてから再度お試しください。');
      }
    } finally {
      setLoading(false);
      setIsAutoSubmitting(false); // 自動実行フラグもリセット
      // AbortControllerをクリーンアップ
      abortControllerRef.current = null;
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
              className="w-24 h-24 md:w-28 md:h-28 lg:w-32 lg:h-32 rounded-2xl shadow-lg mr-6"
            />
            <h1 className="text-5xl md:text-6xl lg:text-7xl xl:text-8xl font-bold bg-gradient-to-r from-rose-500 to-orange-500 bg-clip-text text-transparent">
              EmotiGift
            </h1>
          </div>
          <p className="text-xl md:text-2xl lg:text-3xl text-rose-800 font-medium mb-4">
            AIが読み解く、心に響くプレゼント
          </p>
          <p className="text-lg md:text-xl lg:text-2xl text-rose-700">
            SNS・チャットから興味・価値観を分析し、あらゆるギフトシーンに対応したプレゼントを提案
          </p>
        </header>

        <div className="max-w-4xl mx-auto">
          <UserForm
            analysisType={analysisType}
            setAnalysisType={setAnalysisType}
            redditId={redditId}
            setRedditId={setRedditId}
            lineChatContent={lineChatContent}
            setLineChatContent={setLineChatContent}
            lineChatFileName={lineChatFileName}
            setLineChatFileName={setLineChatFileName}
            whatsappChatContent={whatsappChatContent}
            setWhatsappChatContent={setWhatsappChatContent}
            whatsappChatFileName={whatsappChatFileName}
            setWhatsappChatFileName={setWhatsappChatFileName}
            budgetRange={budgetRange}
            setBudgetRange={setBudgetRange}
            minBudget={minBudget}
            setMinBudget={handleMinBudgetChange}
            maxBudget={maxBudget}
            setMaxBudget={handleMaxBudgetChange}
            handleBudgetRangeSelect={handleBudgetRangeSelect}
            relationship={relationship}
            setRelationship={setRelationship}
            gender={gender}
            setGender={setGender}
            age={age}
            setAge={setAge}
            occasion={occasion}
            setOccasion={setOccasion}
            additionalInfo={additionalInfo}
            setAdditionalInfo={setAdditionalInfo}
            budgetError={budgetError}
            loading={loading}
            onSubmit={handleSubmit}
            getButtonDisabledReason={getButtonDisabledReason}
            targetPersonOptions={targetPersonOptions}
          />

          {loading && (
            <div className="mt-6 bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-rose-100 p-4 max-w-md mx-auto">
              <HeartProgress
                progress={progress}
                currentStep={currentStep}
                isLoading={loading}
              />
              <div className="mt-4 text-center">
                <button
                  onClick={handleCancelAnalysis}
                  className="px-4 py-2 text-sm text-rose-600 hover:text-rose-800 hover:bg-rose-50 rounded-lg transition-colors border border-rose-200 hover:border-rose-300"
                >
                  ⏹️ 分析を中止
                </button>
              </div>
            </div>
          )}

          {targetPersonOptions && (
            <div className="mt-8 bg-rose-50 border-2 border-rose-200 rounded-2xl p-6">
              <h3 className="text-lg font-semibold text-rose-800 mb-4">
                🎯 分析対象者を選択してください
              </h3>
              <p className="text-rose-700 mb-4">
                チャット内容から2人の参加者が検出されました。プレゼントを贈りたい相手を選択してください：
              </p>
              <div className="flex flex-col gap-3">
                {targetPersonOptions.options.map((person, index) => (
                  <button
                    key={index}
                    className="px-6 py-3 bg-white text-rose-700 border-2 border-rose-300 rounded-xl hover:bg-rose-100 hover:border-rose-400 transition-colors font-medium text-left"
                    onClick={() => {
                      console.log('User selected:', person);
                      console.log('Platform:', targetPersonOptions.platform);
                      
                      // プラットフォームを変数に保存（クロージャ問題を回避）
                      const platform = targetPersonOptions.platform;
                      
                      // refから最新のコンテンツを取得（同期的）
                      const currentContent = platform === 'line' ? lineChatContentRef.current : whatsappChatContentRef.current;
                      console.log('Current content length from ref:', currentContent.length);
                      
                      // 既存の分析対象行を置き換え、無い場合は先頭に追加
                      let updatedContent: string;
                      if (currentContent.includes('分析対象: ')) {
                        updatedContent = currentContent.replace(/^分析対象: .+$/m, `分析対象: ${person}`);
                        console.log('Replaced existing target');
                      } else {
                        updatedContent = `分析対象: ${person}\n${currentContent}`;
                        console.log('Added new target');
                      }
                      
                      console.log('Updated content length:', updatedContent.length);
                      console.log('Updated content preview:', updatedContent.substring(0, 100));
                      
                      // 状態とrefを両方更新
                      if (platform === 'line') {
                        setLineChatContent(updatedContent);
                        lineChatContentRef.current = updatedContent;
                        console.log('Updated LINE content and ref');
                      } else {
                        setWhatsappChatContent(updatedContent);
                        whatsappChatContentRef.current = updatedContent;
                        console.log('Updated WhatsApp content and ref');
                      }
                      
                      setTargetPersonOptions(null);
                      setIsAutoSubmitting(true);
                      console.log('Set auto-submitting to true');
                      
                      // 更新されたコンテンツで直接API呼び出しを実行
                      setTimeout(async () => {
                        if (!loading) {
                          console.log('Auto-submitting with updated content...');
                          console.log('Final content length for submission:', updatedContent.length);
                          
                          try {
                            setLoading(true);
                            setError('');
                            setResult(null);
                            setProgress(0);
                            setCurrentStep('');

                            // AbortControllerを作成
                            abortControllerRef.current = new AbortController();

                            // プログレスバーのアニメーション
                            let step1Timer: NodeJS.Timeout;
                            let step2Timer: NodeJS.Timeout;
                            let step3Timer: NodeJS.Timeout;
                            let step4Timer: NodeJS.Timeout;

                            const progressInterval = setInterval(() => {
                              setProgress(prev => Math.min(prev + 5, 90));
                            }, 300);

                            if (platform === 'line') {
                              setCurrentStep('💬 LINEチャット分析中...');
                              step1Timer = setTimeout(() => {
                                setCurrentStep('📊 会話内容分析中...');
                              }, 1500);
                            } else {
                              setCurrentStep('💬 WhatsAppチャット分析中...');
                              step1Timer = setTimeout(() => {
                                setCurrentStep('📊 会話内容分析中...');
                              }, 1500);
                            }

                            step2Timer = setTimeout(() => {
                              setCurrentStep('🧠 AI分析実行中...');
                            }, 3000);

                            step3Timer = setTimeout(() => {
                              setCurrentStep('🎁 プレゼント選定中...');
                            }, 4500);

                            step4Timer = setTimeout(() => {
                              setCurrentStep('✨ 最終調整中...');
                            }, 6000);

                            const apiUrl = process.env.NODE_ENV === 'production' 
                              ? process.env.REACT_APP_API_URL || 'https://emotigift-backend.onrender.com'
                              : 'http://localhost:8000';

                            const requestData = {
                              chat_content: updatedContent, // 確実に更新されたコンテンツを使用
                              min_budget: parseInt(minBudget) || 0,
                              max_budget: parseInt(maxBudget) || 0,
                              relationship: relationship || null,
                              gender: gender || null,
                              age: age || null,
                              occasion: occasion || null,
                              additional_info: additionalInfo.trim() || null
                            };

                            console.log(`${platform.toUpperCase()} Request Data with target:`, JSON.stringify({
                              chat_content_preview: updatedContent.substring(0, 100),
                              chat_content_length: updatedContent.length,
                              ...requestData
                            }, null, 2));

                            const endpoint = platform === 'line' ? '/analyze-line' : '/analyze-whatsapp';
                            const response = await axios.post(`${apiUrl}${endpoint}`, requestData, {
                              signal: abortControllerRef.current?.signal
                            });

                            // すべてのタイマーをクリア
                            clearInterval(progressInterval);
                            [step1Timer, step2Timer, step3Timer, step4Timer].forEach(timer => {
                              if (timer) clearTimeout(timer);
                            });

                            setProgress(100);
                            setCurrentStep('✅ 分析完了！');

                            setTimeout(() => {
                              setResult(response.data);
                            }, 300);

                          } catch (error: any) {
                            console.error('Auto-analysis error:', error);
                            setError(error?.response?.data?.detail || '分析中にエラーが発生しました。');
                          } finally {
                            setLoading(false);
                            setIsAutoSubmitting(false);
                            abortControllerRef.current = null;
                          }
                        }
                      }, 50); // 50msに短縮
                    }}
                  >
                    <span className="text-xl mr-2">👤</span>
                    {person}
                  </button>
                ))}
              </div>
              <button
                className="mt-4 px-4 py-2 text-sm text-rose-600 hover:text-rose-800 underline"
                onClick={() => setTargetPersonOptions(null)}
              >
                キャンセル
              </button>
            </div>
          )}

          {error && (
            <div className="mt-8 bg-red-50 border-2 border-red-200 rounded-2xl p-6">
              <p className="text-red-700 whitespace-pre-line">{error}</p>
            </div>
          )}

          {result && <ResultDisplay result={result} />}
        </div>

        <footer className="mt-16 text-center text-rose-700">
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-rose-800">EmotiGiftの特徴</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg border border-rose-100">
                <div className="text-3xl mb-3">🔍</div>
                <h4 className="font-semibold mb-2 text-rose-800">深い理解</h4>
                <p className="text-sm text-rose-700">SNS・チャットから本当の興味や価値観を読み取ります</p>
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
                <h4 className="font-semibold mb-2 text-rose-800">Q: どんなアカウント・チャット履歴が分析できますか？</h4>
                <p className="text-sm text-rose-700">A: Reddit（公開設定で投稿履歴があるアカウント）、LINE・WhatsApp（エクスポートしたチャット履歴ファイル）に対応しています。誕生日、クリスマス、記念日などあらゆるギフトシーンに対応できます。</p>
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
                <p className="text-sm text-rose-700">A: 追加情報（関係性、年齢、シーンなど）を詳しく入力して再分析することで、より精度の高い提案が得られます。</p>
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