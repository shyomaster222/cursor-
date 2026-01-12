import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'], variable: '--font-inter' });

export const metadata: Metadata = {
  title: 'AI Shopping Advisor | Axent Store',
  description: 'Your intelligent shopping companion powered by AI. Get personalized recommendations, find deals, and discover products tailored just for you.',
  keywords: ['AI', 'shopping', 'advisor', 'ecommerce', 'recommendations', 'Axent'],
  authors: [{ name: 'Axent Store' }],
  openGraph: {
    title: 'AI Shopping Advisor | Axent Store',
    description: 'Your intelligent shopping companion powered by AI',
    url: 'https://www.axent.store',
    siteName: 'Axent Store',
    type: 'website',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={inter.variable}>
      <body className={`${inter.className} antialiased`}>{children}</body>
    </html>
  );
}
