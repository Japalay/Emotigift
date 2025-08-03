import { useState, useCallback, useMemo } from 'react';

export const useFormValidation = (minBudget: string, maxBudget: string) => {
  const [budgetError, setBudgetError] = useState('');

  const validateBudget = useCallback((min: string, max: string) => {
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
  }, []);

  const getButtonDisabledReason = useCallback((redditId: string, loading: boolean) => {
    if (loading) return null;
    if (!redditId.trim()) return 'Reddit ユーザー名を入力してください';
    if (budgetError) return '予算の設定を確認してください';
    if (parseInt(minBudget) === 0 && parseInt(maxBudget) === 0) return '予算を入力してください';
    return null;
  }, [budgetError, minBudget, maxBudget]);

  const isFormValid = useMemo(() => {
    return !budgetError && (parseInt(minBudget) > 0 || parseInt(maxBudget) > 0);
  }, [budgetError, minBudget, maxBudget]);

  return {
    budgetError,
    validateBudget,
    getButtonDisabledReason,
    isFormValid
  };
};