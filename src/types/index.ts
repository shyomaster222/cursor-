export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  isTyping?: boolean;
  productRecommendations?: ProductRecommendation[];
}

export interface ProductRecommendation {
  id: string;
  name: string;
  description: string;
  price: number;
  originalPrice?: number;
  image: string;
  category: string;
  rating: number;
  reviewCount: number;
  url: string;
  tags: string[];
  inStock: boolean;
}

export interface ConversationContext {
  userPreferences: UserPreferences;
  browsingHistory: string[];
  cartItems: CartItem[];
  currentPage: string;
}

export interface UserPreferences {
  budget?: {
    min: number;
    max: number;
  };
  preferredCategories: string[];
  style?: string;
  size?: string;
  color?: string[];
}

export interface CartItem {
  productId: string;
  name: string;
  quantity: number;
  price: number;
}

export interface ChatState {
  messages: Message[];
  isLoading: boolean;
  isOpen: boolean;
  context: ConversationContext;
  sessionId: string;
}

export interface AdvisorConfig {
  storeId: string;
  storeName: string;
  primaryColor?: string;
  accentColor?: string;
  position?: 'bottom-right' | 'bottom-left';
  greeting?: string;
  placeholder?: string;
  enableVoice?: boolean;
  enableProductCards?: boolean;
  maxMessages?: number;
}

export interface APIResponse<T = unknown> {
  success: boolean;
  data?: T;
  error?: string;
}

export interface ChatCompletionRequest {
  messages: Array<{
    role: 'user' | 'assistant';
    content: string;
  }>;
  context?: ConversationContext;
  sessionId: string;
}

export interface ChatCompletionResponse {
  message: string;
  recommendations?: ProductRecommendation[];
  suggestedQuestions?: string[];
  intent?: 'browse' | 'search' | 'purchase' | 'support' | 'general';
}
