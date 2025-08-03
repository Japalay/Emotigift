// 共通の型定義

export interface UserProfile {
  interests: string[];
  personality_traits: string[];
  values: string[];
}

export interface GiftRecommendation {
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

export interface AnalysisResult {
  user_profile: UserProfile;
  gift_recommendations: GiftRecommendation[];
}

// フォーム関連の型定義
export interface FormData {
  redditId: string;
  budgetRange: string;
  minBudget: string;
  maxBudget: string;
  relationship: string;
  gender: string;
  age: string;
  occasion: string;
  additionalInfo: string;
}

// プログレス関連の型定義
export interface ProgressState {
  progress: number;
  currentStep: string;
  isLoading: boolean;
}

// API関連の型定義
export interface APIError {
  status?: number;
  detail?: string | object;
}

// バリデーション関連の型定義
export interface ValidationState {
  budgetError: string;
  isValid: boolean;
}

// アイコンコンポーネントの型定義
export interface IconProps {
  className?: string;
}