'use client';

import { motion } from 'framer-motion';
import { Star, ExternalLink, ShoppingCart } from 'lucide-react';
import type { ProductRecommendation } from '@/types';

interface ProductCardProps {
  product: ProductRecommendation;
  index?: number;
}

export function ProductCard({ product, index = 0 }: ProductCardProps) {
  const discount = product.originalPrice
    ? Math.round(((product.originalPrice - product.price) / product.originalPrice) * 100)
    : 0;

  return (
    <motion.a
      href={product.url}
      target="_blank"
      rel="noopener noreferrer"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1, duration: 0.3 }}
      className="product-card group block"
    >
      <div className="relative aspect-square mb-3 rounded-xl overflow-hidden bg-slate-100">
        <img
          src={product.image}
          alt={product.name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        {discount > 0 && (
          <span className="absolute top-2 left-2 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded-full">
            -{discount}%
          </span>
        )}
        {!product.inStock && (
          <div className="absolute inset-0 bg-black/50 flex items-center justify-center">
            <span className="text-white font-medium">Out of Stock</span>
          </div>
        )}
        <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <span className="bg-white/90 backdrop-blur-sm p-2 rounded-full shadow-lg inline-flex">
            <ExternalLink className="w-4 h-4 text-slate-600" />
          </span>
        </div>
      </div>

      <div className="space-y-2">
        <div className="flex items-start justify-between gap-2">
          <h3 className="font-medium text-slate-800 dark:text-slate-100 text-sm leading-tight line-clamp-2 group-hover:text-primary-600 transition-colors">
            {product.name}
          </h3>
        </div>

        <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-2">
          {product.description}
        </p>

        <div className="flex items-center gap-1">
          <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" />
          <span className="text-xs font-medium text-slate-700 dark:text-slate-300">
            {product.rating}
          </span>
          <span className="text-xs text-slate-400">
            ({product.reviewCount.toLocaleString()})
          </span>
        </div>

        <div className="flex items-center justify-between pt-1">
          <div className="flex items-baseline gap-2">
            <span className="font-bold text-slate-900 dark:text-white">
              ${product.price.toFixed(2)}
            </span>
            {product.originalPrice && (
              <span className="text-xs text-slate-400 line-through">
                ${product.originalPrice.toFixed(2)}
              </span>
            )}
          </div>
          <button
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              // Add to cart logic here
              alert(`Added ${product.name} to cart!`);
            }}
            className="p-2 rounded-lg bg-primary-500 hover:bg-primary-600 text-white transition-colors"
          >
            <ShoppingCart className="w-4 h-4" />
          </button>
        </div>
      </div>
    </motion.a>
  );
}

interface ProductGridProps {
  products: ProductRecommendation[];
  title?: string;
}

export function ProductGrid({ products, title }: ProductGridProps) {
  if (products.length === 0) return null;

  return (
    <div className="space-y-3">
      {title && (
        <h4 className="text-sm font-medium text-slate-600 dark:text-slate-400">
          {title}
        </h4>
      )}
      <div className="grid grid-cols-2 gap-3">
        {products.map((product, index) => (
          <ProductCard key={product.id} product={product} index={index} />
        ))}
      </div>
    </div>
  );
}
