'use client';

import { motion } from 'motion/react';
import { cn } from '@/lib/utils';

interface SpeakingIndicatorProps {
  isSpeaking: boolean;
  isPlayer?: boolean;
  className?: string;
}

export function SpeakingIndicator({ isSpeaking, isPlayer = false, className }: SpeakingIndicatorProps) {
  if (!isSpeaking) return null;

  const label = isPlayer ? '🦸 Bheem is speaking...' : '📖 Story Master is speaking...';
  const colorClass = isPlayer 
    ? 'bg-orange-500 dark:bg-orange-600' 
    : 'bg-amber-600 dark:bg-amber-700';

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className={cn(
        'flex items-center gap-3 px-4 py-3 rounded-lg shadow-lg border',
        colorClass,
        'text-white border-white/20',
        className
      )}
    >
      <div className="flex gap-1">
        {[0, 1, 2].map((i) => (
          <motion.div
            key={i}
            className="w-1 bg-white rounded-full"
            animate={{
              height: ['8px', '20px', '8px'],
            }}
            transition={{
              duration: 0.8,
              repeat: Infinity,
              delay: i * 0.15,
              ease: 'easeInOut',
            }}
          />
        ))}
      </div>
      <span className="text-sm font-medium">{label}</span>
    </motion.div>
  );
}
