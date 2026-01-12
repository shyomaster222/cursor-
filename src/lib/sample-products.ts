import type { ProductRecommendation } from '@/types';

export const sampleProducts: ProductRecommendation[] = [
  {
    id: 'prod-001',
    name: 'Premium Wireless Headphones',
    description: 'High-fidelity sound with active noise cancellation. 30-hour battery life with premium comfort padding.',
    price: 249.99,
    originalPrice: 299.99,
    image: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=400&fit=crop',
    category: 'Electronics',
    rating: 4.8,
    reviewCount: 1247,
    url: 'https://www.axent.store/products/premium-wireless-headphones',
    tags: ['wireless', 'noise-canceling', 'premium', 'audio'],
    inStock: true,
  },
  {
    id: 'prod-002',
    name: 'Smart Fitness Watch Pro',
    description: 'Advanced health tracking with GPS, heart rate monitor, and 7-day battery. Water resistant to 50m.',
    price: 399.99,
    originalPrice: 449.99,
    image: 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=400&fit=crop',
    category: 'Electronics',
    rating: 4.9,
    reviewCount: 2341,
    url: 'https://www.axent.store/products/smart-fitness-watch-pro',
    tags: ['fitness', 'smart-watch', 'health', 'GPS'],
    inStock: true,
  },
  {
    id: 'prod-003',
    name: 'Organic Cotton Hoodie',
    description: 'Sustainably sourced organic cotton with a relaxed fit. Perfect for everyday comfort.',
    price: 79.99,
    image: 'https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=400&h=400&fit=crop',
    category: 'Clothing',
    rating: 4.7,
    reviewCount: 892,
    url: 'https://www.axent.store/products/organic-cotton-hoodie',
    tags: ['sustainable', 'organic', 'comfortable', 'casual'],
    inStock: true,
  },
  {
    id: 'prod-004',
    name: 'Minimalist Leather Wallet',
    description: 'Handcrafted Italian leather with RFID blocking. Slim design holds up to 8 cards.',
    price: 89.99,
    originalPrice: 119.99,
    image: 'https://images.unsplash.com/photo-1627123424574-724758594e93?w=400&h=400&fit=crop',
    category: 'Accessories',
    rating: 4.6,
    reviewCount: 567,
    url: 'https://www.axent.store/products/minimalist-leather-wallet',
    tags: ['leather', 'minimalist', 'RFID', 'handcrafted'],
    inStock: true,
  },
  {
    id: 'prod-005',
    name: 'Portable Bluetooth Speaker',
    description: '360-degree immersive sound with 24-hour playtime. IPX7 waterproof rating.',
    price: 129.99,
    image: 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&h=400&fit=crop',
    category: 'Electronics',
    rating: 4.5,
    reviewCount: 1823,
    url: 'https://www.axent.store/products/portable-bluetooth-speaker',
    tags: ['bluetooth', 'portable', 'waterproof', 'speaker'],
    inStock: true,
  },
  {
    id: 'prod-006',
    name: 'Ergonomic Office Chair',
    description: 'Lumbar support with adjustable armrests and breathable mesh. Perfect for long work sessions.',
    price: 449.99,
    originalPrice: 549.99,
    image: 'https://images.unsplash.com/photo-1580480055273-228ff5388ef8?w=400&h=400&fit=crop',
    category: 'Furniture',
    rating: 4.8,
    reviewCount: 445,
    url: 'https://www.axent.store/products/ergonomic-office-chair',
    tags: ['ergonomic', 'office', 'comfortable', 'adjustable'],
    inStock: true,
  },
  {
    id: 'prod-007',
    name: 'Ceramic Pour-Over Coffee Set',
    description: 'Artisan ceramic dripper with double-wall glass carafe. Makes the perfect cup every time.',
    price: 64.99,
    image: 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=400&h=400&fit=crop',
    category: 'Home & Kitchen',
    rating: 4.9,
    reviewCount: 678,
    url: 'https://www.axent.store/products/ceramic-pour-over-coffee-set',
    tags: ['coffee', 'ceramic', 'artisan', 'pour-over'],
    inStock: true,
  },
  {
    id: 'prod-008',
    name: 'Ultra-Light Running Shoes',
    description: 'Responsive cushioning with breathable knit upper. Weighs only 7.5oz.',
    price: 159.99,
    originalPrice: 189.99,
    image: 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=400&fit=crop',
    category: 'Footwear',
    rating: 4.7,
    reviewCount: 2156,
    url: 'https://www.axent.store/products/ultra-light-running-shoes',
    tags: ['running', 'lightweight', 'athletic', 'breathable'],
    inStock: true,
  },
  {
    id: 'prod-009',
    name: 'Bamboo Desk Organizer',
    description: 'Sustainable bamboo construction with multiple compartments. Keeps your workspace tidy.',
    price: 39.99,
    image: 'https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=400&h=400&fit=crop',
    category: 'Office',
    rating: 4.4,
    reviewCount: 234,
    url: 'https://www.axent.store/products/bamboo-desk-organizer',
    tags: ['bamboo', 'sustainable', 'organization', 'desk'],
    inStock: true,
  },
  {
    id: 'prod-010',
    name: 'Stainless Steel Water Bottle',
    description: 'Triple-insulated keeps drinks cold 24hrs or hot 12hrs. BPA-free and leak-proof.',
    price: 34.99,
    image: 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=400&h=400&fit=crop',
    category: 'Lifestyle',
    rating: 4.8,
    reviewCount: 3421,
    url: 'https://www.axent.store/products/stainless-steel-water-bottle',
    tags: ['insulated', 'eco-friendly', 'stainless-steel', 'hydration'],
    inStock: true,
  },
  {
    id: 'prod-011',
    name: 'Wireless Charging Pad',
    description: 'Fast 15W charging with LED indicator. Compatible with all Qi-enabled devices.',
    price: 29.99,
    originalPrice: 39.99,
    image: 'https://images.unsplash.com/photo-1586816879360-004f5b0c51e5?w=400&h=400&fit=crop',
    category: 'Electronics',
    rating: 4.5,
    reviewCount: 1567,
    url: 'https://www.axent.store/products/wireless-charging-pad',
    tags: ['wireless', 'charging', 'fast-charge', 'universal'],
    inStock: true,
  },
  {
    id: 'prod-012',
    name: 'Premium Yoga Mat',
    description: 'Extra-thick 6mm cushioning with non-slip surface. Includes carrying strap.',
    price: 49.99,
    image: 'https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=400&h=400&fit=crop',
    category: 'Fitness',
    rating: 4.6,
    reviewCount: 892,
    url: 'https://www.axent.store/products/premium-yoga-mat',
    tags: ['yoga', 'fitness', 'non-slip', 'exercise'],
    inStock: true,
  },
];

export function searchProducts(query: string, limit = 4): ProductRecommendation[] {
  const searchTerms = query.toLowerCase().split(' ');

  const scored = sampleProducts.map((product) => {
    let score = 0;
    const searchableText = `${product.name} ${product.description} ${product.category} ${product.tags.join(' ')}`.toLowerCase();

    searchTerms.forEach((term) => {
      if (searchableText.includes(term)) {
        score += 1;
        if (product.name.toLowerCase().includes(term)) score += 2;
        if (product.category.toLowerCase().includes(term)) score += 1.5;
        if (product.tags.some((tag) => tag.toLowerCase().includes(term))) score += 1;
      }
    });

    return { product, score };
  });

  return scored
    .filter(({ score }) => score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)
    .map(({ product }) => product);
}

export function getProductsByCategory(category: string, limit = 4): ProductRecommendation[] {
  return sampleProducts
    .filter((p) => p.category.toLowerCase() === category.toLowerCase())
    .slice(0, limit);
}

export function getPopularProducts(limit = 4): ProductRecommendation[] {
  return [...sampleProducts]
    .sort((a, b) => b.reviewCount - a.reviewCount)
    .slice(0, limit);
}

export function getDealsProducts(limit = 4): ProductRecommendation[] {
  return sampleProducts
    .filter((p) => p.originalPrice && p.originalPrice > p.price)
    .sort((a, b) => {
      const discountA = ((a.originalPrice! - a.price) / a.originalPrice!) * 100;
      const discountB = ((b.originalPrice! - b.price) / b.originalPrice!) * 100;
      return discountB - discountA;
    })
    .slice(0, limit);
}
