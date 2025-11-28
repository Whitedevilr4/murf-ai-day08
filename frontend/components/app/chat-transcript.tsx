'use client';

import { type HTMLMotionProps, motion } from 'motion/react';
import { type ReceivedChatMessage } from '@livekit/components-react';
import { ChatEntry } from '@/components/livekit/chat-entry';

const MotionContainer = motion.create('div');
const MotionChatEntry = motion.create(ChatEntry);

const MESSAGE_MOTION_PROPS = {
  initial: { opacity: 0, y: 20, scale: 0.95 },
  animate: { opacity: 1, y: 0, scale: 1 },
  transition: { duration: 0.3 },
};

interface ChatTranscriptProps {
  hidden?: boolean;
  messages?: ReceivedChatMessage[];
}

export function ChatTranscript({
  hidden = false,
  messages = [],
  ...props
}: ChatTranscriptProps & Omit<HTMLMotionProps<'div'>, 'ref'>) {
  if (hidden) return null;

  return (
    <MotionContainer
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      {...props}
    >
      {messages.length === 0 ? (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-center py-12"
        >
          <div className="flex items-center justify-center gap-2 text-6xl mb-4">
            <span>🦸</span>
            <span>🍪</span>
          </div>
          <p className="text-xl font-semibold mb-2 text-orange-700 dark:text-orange-400">Your adventure in Dholakpur begins...</p>
          <p className="text-sm text-muted-foreground">Start speaking to help Bheem on his quest!</p>
        </motion.div>
      ) : (
        messages.map(({ id, timestamp, from, message, editTimestamp }: ReceivedChatMessage) => {
          const locale = navigator?.language ?? 'en-US';
          const messageOrigin = from?.isLocal ? 'local' : 'remote';
          const hasBeenEdited = !!editTimestamp;

          return (
            <MotionChatEntry
              key={id}
              locale={locale}
              timestamp={timestamp}
              message={message}
              messageOrigin={messageOrigin}
              hasBeenEdited={hasBeenEdited}
              {...MESSAGE_MOTION_PROPS}
            />
          );
        })
      )}
    </MotionContainer>
  );
}