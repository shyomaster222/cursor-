# Axent AI Shopping Advisor

A cutting-edge AI-powered shopping advisor for e-commerce websites. Built with Next.js, TypeScript, and Claude AI to provide personalized product recommendations, answer customer questions, and enhance the shopping experience.

![AI Shopping Advisor](https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=1200&h=400&fit=crop)

## Features

- **Natural Language Conversations** - Chat naturally with an AI that understands context and provides human-like responses
- **Smart Product Recommendations** - Get personalized suggestions based on preferences, browsing history, and trends
- **Gift Finder** - Find the perfect gift for any occasion with AI assistance
- **Real-time Deals** - Discover current promotions and best value options
- **Order Support** - Get instant answers about shipping, returns, and policies
- **Embeddable Widget** - Easy integration with any website via simple script tag

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **AI**: Claude API (Anthropic)
- **State Management**: Zustand
- **Animations**: Framer Motion
- **Icons**: Lucide React

## Quick Start

### Prerequisites

- Node.js 18.0.0 or higher
- npm or yarn
- Anthropic API key (for AI features)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/shyomaster222/cursor-.git
cd cursor-
```

2. Install dependencies:
```bash
npm install
```

3. Set up environment variables:
```bash
cp .env.example .env
```

4. Add your Anthropic API key to `.env`:
```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

5. Start the development server:
```bash
npm run dev
```

6. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key | Yes |
| `NEXT_PUBLIC_STORE_NAME` | Store name displayed in chat | No |
| `NEXT_PUBLIC_STORE_URL` | Store URL for links | No |
| `AI_MODEL` | Claude model to use (default: claude-sonnet-4-20250514) | No |

### Customization

Edit `src/lib/ai-prompts.ts` to customize:
- AI personality and tone
- Product recommendation behavior
- Quick reply options
- Greeting messages

Edit `tailwind.config.ts` to customize:
- Brand colors
- Animations
- Typography

## Integration

### Embed Widget

Add the AI advisor to any website with a simple script tag:

```html
<!-- Add before </body> -->
<script src="https://your-domain.com/widget.js"></script>
<script>
  AxentAdvisor.init({
    storeId: 'your-store-id',
    storeName: 'Your Store Name',
    position: 'bottom-right', // or 'bottom-left'
    primaryColor: '#0ea5e9',
    accentColor: '#d946ef',
    greeting: 'Hi! How can I help you today?',
    placeholder: 'Ask me anything...',
    apiEndpoint: 'https://your-domain.com/api/chat'
  });
</script>
```

### Widget API

```javascript
// Open the chat widget
AxentAdvisor.open();

// Close the chat widget
AxentAdvisor.close();
```

### React Component

Import and use the ChatWidget component directly:

```tsx
import { ChatWidget } from '@/components/ChatWidget';

export default function Page() {
  return (
    <div>
      {/* Your page content */}
      <ChatWidget position="bottom-right" primaryColor="#0ea5e9" />
    </div>
  );
}
```

## API Reference

### POST /api/chat

Send a message to the AI advisor.

**Request Body:**
```json
{
  "messages": [
    { "role": "user", "content": "What headphones do you recommend?" }
  ],
  "sessionId": "unique-session-id",
  "context": {
    "browsingHistory": ["electronics", "audio"],
    "cartItems": [],
    "currentPage": "/products"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "message": "I'd recommend our Premium Wireless Headphones...",
    "recommendations": [
      {
        "id": "prod-001",
        "name": "Premium Wireless Headphones",
        "price": 249.99,
        "image": "https://...",
        "url": "https://..."
      }
    ],
    "suggestedQuestions": [
      "Tell me more about this",
      "Do you have alternatives?"
    ]
  }
}
```

## Project Structure

```
├── public/
│   └── widget.js          # Embeddable widget script
├── src/
│   ├── app/
│   │   ├── api/
│   │   │   └── chat/
│   │   │       └── route.ts    # Chat API endpoint
│   │   ├── widget/
│   │   │   └── page.tsx        # Widget iframe page
│   │   ├── globals.css         # Global styles
│   │   ├── layout.tsx          # Root layout
│   │   └── page.tsx            # Home page
│   ├── components/
│   │   ├── ChatMessage.tsx     # Message component
│   │   ├── ChatWidget.tsx      # Main chat widget
│   │   ├── FeatureCard.tsx     # Feature display card
│   │   ├── ProductCard.tsx     # Product card component
│   │   ├── QuickReplies.tsx    # Quick reply buttons
│   │   └── index.ts            # Component exports
│   ├── lib/
│   │   ├── ai-prompts.ts       # AI system prompts
│   │   └── sample-products.ts  # Sample product data
│   ├── store/
│   │   └── chat-store.ts       # Zustand state management
│   └── types/
│       └── index.ts            # TypeScript types
├── .env.example                # Environment template
├── next.config.js              # Next.js configuration
├── tailwind.config.ts          # Tailwind configuration
├── tsconfig.json               # TypeScript configuration
└── package.json                # Dependencies
```

## Adding Your Products

Replace the sample products in `src/lib/sample-products.ts` with your actual product catalog:

```typescript
export const sampleProducts: ProductRecommendation[] = [
  {
    id: 'your-product-id',
    name: 'Product Name',
    description: 'Product description...',
    price: 99.99,
    originalPrice: 129.99, // optional, for showing discounts
    image: 'https://your-image-url.com/image.jpg',
    category: 'Category Name',
    rating: 4.5,
    reviewCount: 100,
    url: 'https://your-store.com/product-url',
    tags: ['tag1', 'tag2'],
    inStock: true,
  },
  // ... more products
];
```

For production, consider:
- Fetching products from your database/API
- Implementing real-time inventory checks
- Adding product search/filtering via your backend

## Deployment

### Vercel (Recommended)

1. Push your code to GitHub
2. Import the repository in Vercel
3. Add environment variables
4. Deploy

### Docker

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

### Other Platforms

Build the production bundle:
```bash
npm run build
npm start
```

## Development

### Scripts

```bash
npm run dev        # Start development server
npm run build      # Build for production
npm run start      # Start production server
npm run lint       # Run ESLint
npm run type-check # Run TypeScript checks
```

### Testing the API

Without an API key, the system runs in demo mode with pre-configured responses. This is useful for testing the UI and integration.

## Best Practices

1. **API Key Security**: Never expose your Anthropic API key in client-side code
2. **Rate Limiting**: Implement rate limiting for production deployments
3. **Error Handling**: The widget gracefully handles errors and connection issues
4. **Accessibility**: The chat interface supports keyboard navigation
5. **Mobile Responsive**: The widget adapts to all screen sizes

## License

MIT License - feel free to use this project for your own e-commerce site.

## Support

For questions and support, please open an issue on GitHub.

---

Built with Claude AI for [Axent Store](https://www.axent.store)
