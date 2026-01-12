'use client';

import { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  MessageCircle,
  X,
  Send,
  Minimize2,
  Maximize2,
  RotateCcw,
  Sparkles,
} from 'lucide-react';
import { useChatStore } from '@/store/chat-store';
import { ChatMessage } from './ChatMessage';
import { QuickReplies, SuggestedQuestions } from './QuickReplies';
import { GREETING_MESSAGE } from '@/lib/ai-prompts';
import type { ChatCompletionResponse, Message } from '@/types';
import clsx from 'clsx';

interface ChatWidgetProps {
  position?: 'bottom-right' | 'bottom-left';
  primaryColor?: string;
}

export function ChatWidget({
  position = 'bottom-right',
  primaryColor,
}: ChatWidgetProps) {
  const [input, setInput] = useState('');
  const [isExpanded, setIsExpanded] = useState(false);
  const [suggestedQuestions, setSuggestedQuestions] = useState<string[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const {
    messages,
    isLoading,
    isOpen,
    sessionId,
    context,
    addMessage,
    updateMessage,
    setLoading,
    toggleChat,
    openChat,
    resetSession,
  } = useChatStore();

  // Auto-scroll to bottom
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  // Focus input when chat opens
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [isOpen]);

  // Add greeting message on first open
  useEffect(() => {
    if (isOpen && messages.length === 0) {
      addMessage({
        role: 'assistant',
        content: GREETING_MESSAGE,
      });
    }
  }, [isOpen, messages.length, addMessage]);

  const sendMessage = async (content: string) => {
    if (!content.trim() || isLoading) return;

    setInput('');
    setSuggestedQuestions([]);

    // Add user message
    addMessage({
      role: 'user',
      content: content.trim(),
    });

    // Add typing indicator
    const typingId = `typing-${Date.now()}`;
    addMessage({
      role: 'assistant',
      content: '',
      isTyping: true,
    });

    setLoading(true);

    try {
      // Prepare messages for API
      const apiMessages = [...messages, { role: 'user' as const, content }].map(
        (msg) => ({
          role: msg.role,
          content: msg.content,
        })
      );

      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          messages: apiMessages,
          context,
          sessionId,
        }),
      });

      const data = await response.json();

      // Remove typing indicator and add actual response
      useChatStore.setState((state) => ({
        messages: state.messages.filter((m) => !m.isTyping),
      }));

      if (data.success && data.data) {
        const responseData = data.data as ChatCompletionResponse;

        addMessage({
          role: 'assistant',
          content: responseData.message,
          productRecommendations: responseData.recommendations,
        });

        if (responseData.suggestedQuestions) {
          setSuggestedQuestions(responseData.suggestedQuestions);
        }
      } else {
        addMessage({
          role: 'assistant',
          content:
            data.error ||
            "I'm sorry, I encountered an error. Please try again.",
        });
      }
    } catch (error) {
      console.error('Chat error:', error);

      // Remove typing indicator
      useChatStore.setState((state) => ({
        messages: state.messages.filter((m) => !m.isTyping),
      }));

      addMessage({
        role: 'assistant',
        content:
          "I'm having trouble connecting right now. Please try again in a moment.",
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  const handleQuickReply = (message: string) => {
    sendMessage(message);
  };

  const positionClasses =
    position === 'bottom-right' ? 'right-4 sm:right-6' : 'left-4 sm:left-6';

  return (
    <>
      {/* Chat Button */}
      <AnimatePresence>
        {!isOpen && (
          <motion.button
            initial={{ scale: 0, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0, opacity: 0 }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => openChat()}
            className={clsx(
              'fixed bottom-4 sm:bottom-6 z-50 p-4 rounded-full shadow-2xl',
              'bg-gradient-to-br from-primary-500 to-primary-600 hover:from-primary-600 hover:to-primary-700',
              'text-white transition-all duration-200',
              positionClasses
            )}
            style={primaryColor ? { background: primaryColor } : undefined}
          >
            <MessageCircle className="w-6 h-6" />
            <span className="absolute -top-1 -right-1 w-4 h-4 bg-accent-500 rounded-full flex items-center justify-center">
              <Sparkles className="w-2.5 h-2.5 text-white" />
            </span>
          </motion.button>
        )}
      </AnimatePresence>

      {/* Chat Window */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            transition={{ type: 'spring', damping: 25, stiffness: 300 }}
            className={clsx(
              'fixed bottom-4 sm:bottom-6 z-50',
              'w-[calc(100%-2rem)] sm:w-[420px]',
              isExpanded ? 'h-[80vh]' : 'h-[600px] max-h-[80vh]',
              'flex flex-col',
              'glass-effect rounded-2xl shadow-2xl border border-slate-200/50 dark:border-slate-700/50',
              'overflow-hidden',
              positionClasses
            )}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b border-slate-200 dark:border-slate-700 bg-gradient-to-r from-primary-500 to-primary-600">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-white/20 flex items-center justify-center">
                  <Sparkles className="w-5 h-5 text-white" />
                </div>
                <div>
                  <h3 className="font-semibold text-white">AI Shopping Advisor</h3>
                  <p className="text-xs text-white/80">Powered by Claude</p>
                </div>
              </div>
              <div className="flex items-center gap-1">
                <button
                  onClick={resetSession}
                  className="p-2 hover:bg-white/20 rounded-lg transition-colors"
                  title="Reset conversation"
                >
                  <RotateCcw className="w-4 h-4 text-white" />
                </button>
                <button
                  onClick={() => setIsExpanded(!isExpanded)}
                  className="p-2 hover:bg-white/20 rounded-lg transition-colors hidden sm:block"
                  title={isExpanded ? 'Minimize' : 'Maximize'}
                >
                  {isExpanded ? (
                    <Minimize2 className="w-4 h-4 text-white" />
                  ) : (
                    <Maximize2 className="w-4 h-4 text-white" />
                  )}
                </button>
                <button
                  onClick={toggleChat}
                  className="p-2 hover:bg-white/20 rounded-lg transition-colors"
                  title="Close"
                >
                  <X className="w-4 h-4 text-white" />
                </button>
              </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-thin">
              {messages.map((message) => (
                <ChatMessage key={message.id} message={message} />
              ))}
              <div ref={messagesEndRef} />
            </div>

            {/* Quick Replies */}
            {messages.length <= 1 && (
              <div className="px-4 pb-2">
                <QuickReplies onSelect={handleQuickReply} disabled={isLoading} />
              </div>
            )}

            {/* Suggested Questions */}
            {suggestedQuestions.length > 0 && !isLoading && (
              <div className="px-4 pb-2">
                <SuggestedQuestions
                  questions={suggestedQuestions}
                  onSelect={handleQuickReply}
                  disabled={isLoading}
                />
              </div>
            )}

            {/* Input */}
            <form
              onSubmit={handleSubmit}
              className="p-4 border-t border-slate-200 dark:border-slate-700 bg-white/50 dark:bg-slate-800/50"
            >
              <div className="flex items-center gap-2">
                <input
                  ref={inputRef}
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Ask me anything..."
                  disabled={isLoading}
                  className="flex-1 input-field text-sm"
                />
                <button
                  type="submit"
                  disabled={!input.trim() || isLoading}
                  className={clsx(
                    'p-3 rounded-xl transition-all duration-200',
                    input.trim() && !isLoading
                      ? 'bg-gradient-to-r from-primary-500 to-primary-600 text-white shadow-lg shadow-primary-500/25 hover:shadow-xl'
                      : 'bg-slate-100 dark:bg-slate-700 text-slate-400 cursor-not-allowed'
                  )}
                >
                  <Send className="w-4 h-4" />
                </button>
              </div>
            </form>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
