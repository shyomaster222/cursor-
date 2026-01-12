import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { Message, ConversationContext, ProductRecommendation } from '@/types';

function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

interface ChatStore {
  messages: Message[];
  isLoading: boolean;
  isOpen: boolean;
  sessionId: string;
  context: ConversationContext;

  // Actions
  addMessage: (message: Omit<Message, 'id' | 'timestamp'>) => void;
  updateMessage: (id: string, updates: Partial<Message>) => void;
  setLoading: (loading: boolean) => void;
  toggleChat: () => void;
  openChat: () => void;
  closeChat: () => void;
  clearMessages: () => void;
  updateContext: (context: Partial<ConversationContext>) => void;
  setProductRecommendations: (messageId: string, recommendations: ProductRecommendation[]) => void;
  resetSession: () => void;
}

const initialContext: ConversationContext = {
  userPreferences: {
    preferredCategories: [],
    color: [],
  },
  browsingHistory: [],
  cartItems: [],
  currentPage: '/',
};

export const useChatStore = create<ChatStore>()(
  persist(
    (set, get) => ({
      messages: [],
      isLoading: false,
      isOpen: false,
      sessionId: generateId(),
      context: initialContext,

      addMessage: (message) => {
        const newMessage: Message = {
          ...message,
          id: generateId(),
          timestamp: new Date(),
        };
        set((state) => ({
          messages: [...state.messages, newMessage],
        }));
        return newMessage.id;
      },

      updateMessage: (id, updates) => {
        set((state) => ({
          messages: state.messages.map((msg) =>
            msg.id === id ? { ...msg, ...updates } : msg
          ),
        }));
      },

      setLoading: (loading) => set({ isLoading: loading }),

      toggleChat: () => set((state) => ({ isOpen: !state.isOpen })),

      openChat: () => set({ isOpen: true }),

      closeChat: () => set({ isOpen: false }),

      clearMessages: () => set({ messages: [] }),

      updateContext: (contextUpdate) => {
        set((state) => ({
          context: { ...state.context, ...contextUpdate },
        }));
      },

      setProductRecommendations: (messageId, recommendations) => {
        set((state) => ({
          messages: state.messages.map((msg) =>
            msg.id === messageId
              ? { ...msg, productRecommendations: recommendations }
              : msg
          ),
        }));
      },

      resetSession: () => {
        set({
          messages: [],
          sessionId: generateId(),
          context: initialContext,
          isLoading: false,
        });
      },
    }),
    {
      name: 'axent-advisor-chat',
      partialize: (state) => ({
        messages: state.messages.slice(-50), // Keep last 50 messages
        sessionId: state.sessionId,
        context: state.context,
      }),
    }
  )
);
