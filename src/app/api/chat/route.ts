import { NextRequest, NextResponse } from 'next/server';
import Anthropic from '@anthropic-ai/sdk';
import { SYSTEM_PROMPT, buildContextPrompt } from '@/lib/ai-prompts';
import { searchProducts, getPopularProducts, getDealsProducts } from '@/lib/sample-products';
import type { ChatCompletionRequest, ChatCompletionResponse, ProductRecommendation } from '@/types';

const anthropic = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY || '',
});

const AI_MODEL = process.env.AI_MODEL || 'claude-sonnet-4-20250514';

function extractProductIntent(message: string): {
  shouldRecommend: boolean;
  searchQuery: string;
  isDeals: boolean;
  isTrending: boolean;
} {
  const lowerMessage = message.toLowerCase();

  const dealKeywords = ['deal', 'sale', 'discount', 'cheap', 'affordable', 'budget', 'save'];
  const trendingKeywords = ['trending', 'popular', 'best seller', 'hot', "what's new", 'recommend'];
  const productKeywords = [
    'looking for', 'need', 'want', 'buy', 'purchase', 'shop', 'find',
    'headphone', 'watch', 'shoe', 'shirt', 'jacket', 'phone', 'laptop',
    'gift', 'present', 'electronics', 'clothing', 'accessories', 'home',
    'fitness', 'office', 'kitchen', 'speaker', 'chair', 'desk',
  ];

  const isDeals = dealKeywords.some(kw => lowerMessage.includes(kw));
  const isTrending = trendingKeywords.some(kw => lowerMessage.includes(kw));
  const hasProductIntent = productKeywords.some(kw => lowerMessage.includes(kw));

  return {
    shouldRecommend: isDeals || isTrending || hasProductIntent,
    searchQuery: message,
    isDeals,
    isTrending,
  };
}

function getRecommendations(intent: ReturnType<typeof extractProductIntent>): ProductRecommendation[] {
  if (intent.isDeals) {
    return getDealsProducts(4);
  }
  if (intent.isTrending) {
    return getPopularProducts(4);
  }
  return searchProducts(intent.searchQuery, 4);
}

export async function POST(request: NextRequest) {
  try {
    const body: ChatCompletionRequest = await request.json();
    const { messages, context, sessionId } = body;

    if (!messages || messages.length === 0) {
      return NextResponse.json(
        { success: false, error: 'No messages provided' },
        { status: 400 }
      );
    }

    // Check for API key
    if (!process.env.ANTHROPIC_API_KEY) {
      // Return a demo response if no API key
      const lastMessage = messages[messages.length - 1].content;
      const intent = extractProductIntent(lastMessage);
      const recommendations = intent.shouldRecommend ? getRecommendations(intent) : undefined;

      const demoResponse: ChatCompletionResponse = {
        message: getDemoResponse(lastMessage, recommendations),
        recommendations,
        suggestedQuestions: [
          "What's trending right now?",
          "Show me today's deals",
          "Help me find a gift",
        ],
      };

      return NextResponse.json({ success: true, data: demoResponse });
    }

    // Build context for the AI
    const contextPrompt = context
      ? buildContextPrompt({
          browsingHistory: context.browsingHistory,
          cartItems: context.cartItems,
          currentPage: context.currentPage,
        })
      : '';

    // Format messages for Claude
    const claudeMessages = messages.map((msg) => ({
      role: msg.role as 'user' | 'assistant',
      content: msg.content,
    }));

    // Add context to the last user message
    if (contextPrompt && claudeMessages.length > 0) {
      const lastIndex = claudeMessages.length - 1;
      if (claudeMessages[lastIndex].role === 'user') {
        claudeMessages[lastIndex] = {
          ...claudeMessages[lastIndex],
          content: claudeMessages[lastIndex].content + contextPrompt,
        };
      }
    }

    // Call Claude API
    const response = await anthropic.messages.create({
      model: AI_MODEL,
      max_tokens: 1024,
      system: SYSTEM_PROMPT,
      messages: claudeMessages,
    });

    // Extract the text response
    const textContent = response.content.find((c) => c.type === 'text');
    const aiMessage = textContent?.type === 'text' ? textContent.text : "I'm sorry, I couldn't generate a response.";

    // Check if we should include product recommendations
    const lastUserMessage = messages[messages.length - 1].content;
    const intent = extractProductIntent(lastUserMessage);
    const recommendations = intent.shouldRecommend ? getRecommendations(intent) : undefined;

    const responseData: ChatCompletionResponse = {
      message: aiMessage,
      recommendations,
      suggestedQuestions: generateSuggestedQuestions(aiMessage),
    };

    return NextResponse.json({
      success: true,
      data: responseData,
    });
  } catch (error) {
    console.error('Chat API Error:', error);

    // Handle specific error types
    if (error instanceof Anthropic.APIError) {
      return NextResponse.json(
        {
          success: false,
          error: `AI Service Error: ${error.message}`,
        },
        { status: error.status || 500 }
      );
    }

    return NextResponse.json(
      {
        success: false,
        error: 'An unexpected error occurred. Please try again.',
      },
      { status: 500 }
    );
  }
}

function getDemoResponse(userMessage: string, recommendations?: ProductRecommendation[]): string {
  const lowerMessage = userMessage.toLowerCase();

  if (lowerMessage.includes('deal') || lowerMessage.includes('sale')) {
    return "Great timing! We have some amazing deals right now. Here are our top discounted items - you can save up to 20% on these popular products. Would you like me to help you find deals in a specific category?";
  }

  if (lowerMessage.includes('trending') || lowerMessage.includes('popular')) {
    return "Here's what's hot at Axent Store right now! These are our most popular items based on customer favorites and reviews. Anything catch your eye?";
  }

  if (lowerMessage.includes('gift')) {
    return "I'd love to help you find the perfect gift! To give you the best recommendations, could you tell me:\n- Who is the gift for?\n- What's your budget range?\n- Any interests or hobbies they have?";
  }

  if (lowerMessage.includes('help') && lowerMessage.includes('order')) {
    return "I'm here to help with your order! You can:\n- **Track your order** at axent.store/orders\n- **Request a return** within 30 days of delivery\n- **Contact support** for specific issues\n\nWhat do you need help with specifically?";
  }

  if (recommendations && recommendations.length > 0) {
    return `Based on what you're looking for, I found some great options for you! Take a look at these recommendations. Each one has been selected to match your needs. Would you like more details about any of them?`;
  }

  return "I'm your AI Shopping Advisor! I can help you find products, discover deals, compare options, or answer questions about Axent Store. What would you like to explore today?";
}

function generateSuggestedQuestions(aiResponse: string): string[] {
  const suggestions = [
    "Tell me more about this",
    "Do you have alternatives?",
    "What are the shipping options?",
    "Show me similar items",
  ];

  // Rotate suggestions based on response content
  if (aiResponse.includes('deal') || aiResponse.includes('discount')) {
    return ["Show me more deals", "What's the return policy?", "Any bundle offers?"];
  }

  if (aiResponse.includes('gift')) {
    return ["Under $50 gifts", "Premium gift options", "Gift wrapping available?"];
  }

  return suggestions.slice(0, 3);
}

// Handle OPTIONS for CORS
export async function OPTIONS() {
  return NextResponse.json({}, { status: 200 });
}
