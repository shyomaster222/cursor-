'use client';

import { motion } from 'framer-motion';
import {
  Sparkles,
  ShoppingBag,
  MessageSquare,
  TrendingUp,
  Gift,
  Shield,
  Zap,
  Heart,
  ArrowRight,
  Code,
  Globe,
} from 'lucide-react';
import { ChatWidget } from '@/components/ChatWidget';
import { FeatureCard } from '@/components/FeatureCard';

const features = [
  {
    icon: MessageSquare,
    title: 'Natural Conversations',
    description:
      'Chat naturally with our AI advisor. It understands context, remembers preferences, and provides human-like responses.',
    gradient: 'from-blue-400 to-blue-600',
  },
  {
    icon: TrendingUp,
    title: 'Smart Recommendations',
    description:
      'Get personalized product suggestions based on your preferences, browsing history, and current trends.',
    gradient: 'from-emerald-400 to-teal-600',
  },
  {
    icon: Gift,
    title: 'Gift Finder',
    description:
      'Let our AI help you find the perfect gift for any occasion. Just describe who it is for and your budget.',
    gradient: 'from-pink-400 to-rose-600',
  },
  {
    icon: Shield,
    title: 'Trusted Advice',
    description:
      'Honest product comparisons and recommendations. We help you make informed decisions, not push sales.',
    gradient: 'from-violet-400 to-purple-600',
  },
  {
    icon: Zap,
    title: 'Instant Answers',
    description:
      'Get immediate answers about products, shipping, returns, and store policies. No waiting required.',
    gradient: 'from-amber-400 to-orange-600',
  },
  {
    icon: Heart,
    title: 'Personalized Experience',
    description:
      'The more you chat, the better recommendations you get. Our AI learns your style and preferences.',
    gradient: 'from-red-400 to-rose-600',
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen">
      {/* Hero Section */}
      <section className="relative overflow-hidden pt-20 pb-32 px-4">
        {/* Background Effects */}
        <div className="absolute inset-0 -z-10">
          <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary-400/20 rounded-full blur-3xl animate-pulse-slow" />
          <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-accent-400/20 rounded-full blur-3xl animate-pulse-slow delay-1000" />
        </div>

        <div className="max-w-6xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <span className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary-100 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300 text-sm font-medium mb-6">
              <Sparkles className="w-4 h-4" />
              Powered by Claude AI
            </span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
            className="text-4xl sm:text-5xl md:text-6xl font-bold text-slate-900 dark:text-white mb-6"
          >
            Your AI{' '}
            <span className="gradient-text bg-300% animate-gradient">
              Shopping Advisor
            </span>
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="text-xl text-slate-600 dark:text-slate-400 max-w-2xl mx-auto mb-8"
          >
            Meet your intelligent shopping companion for{' '}
            <span className="font-semibold text-primary-600">Axent Store</span>.
            Get personalized recommendations, find deals, and discover products
            tailored just for you.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.3 }}
            className="flex flex-col sm:flex-row items-center justify-center gap-4"
          >
            <button
              onClick={() => {
                const store = require('@/store/chat-store').useChatStore;
                store.getState().openChat();
              }}
              className="btn-primary flex items-center gap-2 text-lg"
            >
              <MessageSquare className="w-5 h-5" />
              Start Chatting
              <ArrowRight className="w-5 h-5" />
            </button>
            <a
              href="https://www.axent.store"
              target="_blank"
              rel="noopener noreferrer"
              className="btn-secondary flex items-center gap-2"
            >
              <ShoppingBag className="w-5 h-5" />
              Visit Axent Store
            </a>
          </motion.div>
        </div>

        {/* Floating Elements */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="absolute top-32 left-10 hidden lg:block"
        >
          <div className="animate-float">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-amber-400 to-orange-500 flex items-center justify-center shadow-lg shadow-amber-500/30">
              <Gift className="w-8 h-8 text-white" />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.7 }}
          className="absolute top-48 right-16 hidden lg:block"
        >
          <div className="animate-float delay-500">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-emerald-400 to-teal-500 flex items-center justify-center shadow-lg shadow-emerald-500/30">
              <TrendingUp className="w-7 h-7 text-white" />
            </div>
          </div>
        </motion.div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 bg-slate-50/50 dark:bg-slate-900/50">
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="text-3xl sm:text-4xl font-bold text-slate-900 dark:text-white mb-4">
              Everything You Need
            </h2>
            <p className="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
              Our AI advisor is packed with features to make your shopping
              experience seamless and enjoyable.
            </p>
          </motion.div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <FeatureCard key={feature.title} {...feature} index={index} />
            ))}
          </div>
        </div>
      </section>

      {/* Integration Section */}
      <section className="py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-12"
          >
            <h2 className="text-3xl sm:text-4xl font-bold text-slate-900 dark:text-white mb-4">
              Easy Integration
            </h2>
            <p className="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
              Add the AI advisor to your website with just a few lines of code.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="card p-6 max-w-3xl mx-auto"
          >
            <div className="flex items-center gap-2 mb-4">
              <Code className="w-5 h-5 text-primary-500" />
              <span className="font-medium text-slate-700 dark:text-slate-300">
                Embed Code
              </span>
            </div>
            <pre className="bg-slate-900 text-slate-100 p-4 rounded-xl overflow-x-auto text-sm">
              <code>{`<!-- Add to your website -->
<script src="https://advisor.axent.store/widget.js"></script>
<script>
  AxentAdvisor.init({
    storeId: 'your-store-id',
    position: 'bottom-right',
    primaryColor: '#0ea5e9'
  });
</script>`}</code>
            </pre>
          </motion.div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          className="max-w-4xl mx-auto text-center card p-12 bg-gradient-to-br from-primary-500 to-accent-600"
        >
          <Globe className="w-16 h-16 text-white/80 mx-auto mb-6" />
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            Ready to Transform Your Shopping Experience?
          </h2>
          <p className="text-lg text-white/80 mb-8 max-w-2xl mx-auto">
            Try the AI Shopping Advisor now and discover a smarter way to shop
            at Axent Store.
          </p>
          <button
            onClick={() => {
              const store = require('@/store/chat-store').useChatStore;
              store.getState().openChat();
            }}
            className="bg-white text-primary-600 font-semibold px-8 py-3 rounded-xl shadow-lg hover:shadow-xl hover:-translate-y-0.5 transition-all duration-200 inline-flex items-center gap-2"
          >
            <Sparkles className="w-5 h-5" />
            Try It Now
          </button>
        </motion.div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 border-t border-slate-200 dark:border-slate-800">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-primary-500" />
            <span className="font-semibold text-slate-700 dark:text-slate-300">
              Axent AI Advisor
            </span>
          </div>
          <p className="text-sm text-slate-500">
            Powered by Claude AI | Built for{' '}
            <a
              href="https://www.axent.store"
              className="text-primary-500 hover:underline"
            >
              www.axent.store
            </a>
          </p>
        </div>
      </footer>

      {/* Chat Widget */}
      <ChatWidget />
    </main>
  );
}
