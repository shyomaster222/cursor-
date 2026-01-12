'use client';

import { motion } from 'framer-motion';
import { Sparkles, Gift, Tag, HelpCircle } from 'lucide-react';

interface QuickRepliesProps {
  onSelect: (message: string) => void;
  disabled?: boolean;
}

const quickReplies = [
  {
    text: "What's trending?",
    icon: Sparkles,
    color: 'from-amber-400 to-orange-500',
  },
  {
    text: 'Help me find a gift',
    icon: Gift,
    color: 'from-pink-400 to-rose-500',
  },
  {
    text: "Show me today's deals",
    icon: Tag,
    color: 'from-emerald-400 to-teal-500',
  },
  {
    text: 'I need help',
    icon: HelpCircle,
    color: 'from-blue-400 to-indigo-500',
  },
];

export function QuickReplies({ onSelect, disabled }: QuickRepliesProps) {
  return (
    <div className="flex flex-wrap gap-2">
      {quickReplies.map((reply, index) => {
        const Icon = reply.icon;
        return (
          <motion.button
            key={reply.text}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: index * 0.1 }}
            onClick={() => onSelect(reply.text)}
            disabled={disabled}
            className="flex items-center gap-2 px-3 py-2 rounded-full bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 hover:border-primary-300 dark:hover:border-primary-600 hover:shadow-md transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed group"
          >
            <span className={`p-1 rounded-full bg-gradient-to-br ${reply.color}`}>
              <Icon className="w-3 h-3 text-white" />
            </span>
            <span className="text-sm text-slate-600 dark:text-slate-300 group-hover:text-slate-800 dark:group-hover:text-white transition-colors">
              {reply.text}
            </span>
          </motion.button>
        );
      })}
    </div>
  );
}

interface SuggestedQuestionsProps {
  questions: string[];
  onSelect: (question: string) => void;
  disabled?: boolean;
}

export function SuggestedQuestions({ questions, onSelect, disabled }: SuggestedQuestionsProps) {
  if (questions.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-wrap gap-2 mt-2"
    >
      {questions.map((question, index) => (
        <motion.button
          key={question}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: index * 0.05 }}
          onClick={() => onSelect(question)}
          disabled={disabled}
          className="text-xs px-3 py-1.5 rounded-full bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-300 hover:bg-primary-50 dark:hover:bg-primary-900/30 hover:text-primary-600 dark:hover:text-primary-400 transition-colors disabled:opacity-50"
        >
          {question}
        </motion.button>
      ))}
    </motion.div>
  );
}
