'use client';

import { useSearchParams } from 'next/navigation';
import { ChatWidget } from '@/components/ChatWidget';
import { Suspense } from 'react';

function WidgetContent() {
  const searchParams = useSearchParams();
  const position = (searchParams.get('position') as 'bottom-right' | 'bottom-left') || 'bottom-right';
  const primaryColor = searchParams.get('color') || undefined;

  return (
    <div className="min-h-screen bg-transparent">
      <ChatWidget position={position} primaryColor={primaryColor} />
    </div>
  );
}

export default function WidgetPage() {
  return (
    <Suspense fallback={<div className="min-h-screen bg-transparent" />}>
      <WidgetContent />
    </Suspense>
  );
}
