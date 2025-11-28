'use client';

import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'motion/react';
import { useVoiceAssistant, useLocalParticipant, useTrackToggle, useChat } from '@livekit/components-react';
import { Track } from 'livekit-client';
import { MicrophoneIcon, MicrophoneSlashIcon } from '@phosphor-icons/react/dist/ssr';
import type { AppConfig } from '@/app-config';
import { ChatTranscript } from '@/components/app/chat-transcript';
import { SpeakingIndicator } from '@/components/app/speaking-indicator';
import { Button } from '@/components/livekit/button';
import { useChatMessages } from '@/hooks/useChatMessages';
import { useConnectionTimeout } from '@/hooks/useConnectionTimout';
import { useDebugMode } from '@/hooks/useDebug';
import { useSession } from '@/components/app/session-provider';
import { ScrollArea } from '../livekit/scroll-area/scroll-area';
import { cn } from '@/lib/utils';

const MotionBottom = motion.create('div');

const IN_DEVELOPMENT = process.env.NODE_ENV !== 'production';

interface SessionViewProps {
  appConfig: AppConfig;
}

export const SessionView = ({
  appConfig,
  ...props
}: React.ComponentProps<'section'> & SessionViewProps) => {
  useConnectionTimeout(200_000);
  useDebugMode({ enabled: IN_DEVELOPMENT });

  const messages = useChatMessages();
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const { endSession } = useSession();
  
  // Get speaking state
  const { state: agentState } = useVoiceAssistant();
  const { localParticipant } = useLocalParticipant();
  const { send: sendChatMessage } = useChat();
  
  // Microphone toggle
  const { enabled: isMicEnabled, toggle: toggleMic } = useTrackToggle({
    source: Track.Source.Microphone,
  });
  
  const [isPlayerSpeaking, setIsPlayerSpeaking] = useState(false);
  const isAgentSpeaking = agentState === 'speaking';

  // Monitor local microphone for speaking
  useEffect(() => {
    if (!localParticipant) return;

    const handleSpeakingChanged = (speaking: boolean) => {
      setIsPlayerSpeaking(speaking);
    };

    localParticipant.on('isSpeakingChanged', handleSpeakingChanged);

    return () => {
      localParticipant.off('isSpeakingChanged', handleSpeakingChanged);
    };
  }, [localParticipant]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }
  }, [messages]);

  const handleEndGame = () => {
    endSession();
  };

  const handleRestartGame = async () => {
    // Send restart command to the agent
    await sendChatMessage('restart');
  };

  return (
    <section className="bg-background relative z-10 h-full w-full overflow-hidden flex flex-col" {...props}>
      {/* Header */}
      <div className="border-b border-orange-200 dark:border-orange-800 px-6 py-4 flex items-center justify-between bg-gradient-to-r from-orange-50 to-yellow-50 dark:from-orange-950 dark:to-yellow-950 backdrop-blur-sm">
        <div className="flex items-center gap-3">
          <span className="text-2xl">🦸</span>
          <h1 className="text-xl font-semibold text-orange-700 dark:text-orange-300">Chota Bheem Adventure</h1>
        </div>
        
        {/* Mic Status Indicator */}
        {!isMicEnabled && (
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-red-100 dark:bg-red-950 border border-red-300 dark:border-red-800">
            <MicrophoneSlashIcon weight="bold" className="w-4 h-4 text-red-600 dark:text-red-400" />
            <span className="text-xs font-medium text-red-600 dark:text-red-400">Muted</span>
          </div>
        )}
      </div>

      {/* Speaking Indicator */}
      <AnimatePresence>
        {(isAgentSpeaking || isPlayerSpeaking) && (
          <div className="px-6 pt-4">
            <SpeakingIndicator 
              isSpeaking={isAgentSpeaking || isPlayerSpeaking}
              isPlayer={isPlayerSpeaking}
            />
          </div>
        )}
      </AnimatePresence>

      {/* Chat Transcript - Always visible */}
      <div className="flex-1 overflow-hidden">
        <ScrollArea ref={scrollAreaRef} className="h-full px-6 py-6">
          <ChatTranscript
            messages={messages}
            className="mx-auto max-w-3xl"
          />
        </ScrollArea>
      </div>

      {/* Footer with controls */}
      <MotionBottom
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="border-t border-border px-4 py-4 bg-background/95 backdrop-blur-sm"
      >
        <div className="flex flex-col gap-3 max-w-4xl mx-auto">
          {/* Status Text */}
          <div className="flex items-center gap-2 justify-center">
            <span className="text-xl">🎤</span>
            <p className="text-sm text-muted-foreground text-center">
              {isMicEnabled ? 'Speak to help Bheem on his adventure!' : 'Microphone is muted'}
            </p>
          </div>

          {/* Control Buttons - Responsive Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 w-full">
            {/* Mute/Unmute Button */}
            <Button
              variant="outline"
              size="lg"
              onClick={() => toggleMic()}
              className={cn(
                'flex items-center justify-center gap-2 w-full',
                !isMicEnabled && 'bg-red-100 dark:bg-red-950 border-red-300 dark:border-red-800'
              )}
            >
              {isMicEnabled ? (
                <>
                  <MicrophoneIcon weight="bold" className="w-5 h-5" />
                  <span>Mute</span>
                </>
              ) : (
                <>
                  <MicrophoneSlashIcon weight="bold" className="w-5 h-5 text-red-600 dark:text-red-400" />
                  <span className="text-red-600 dark:text-red-400">Unmute</span>
                </>
              )}
            </Button>

            {/* Restart Game Button */}
            <Button
              variant="outline"
              size="lg"
              onClick={handleRestartGame}
              className="flex items-center justify-center gap-2 w-full"
            >
              <span>🔄</span>
              <span>Restart</span>
            </Button>

            {/* End Game Button */}
            <Button
              variant="destructive"
              size="lg"
              onClick={handleEndGame}
              className="flex items-center justify-center gap-2 w-full"
            >
              <span>❌</span>
              <span>End Game</span>
            </Button>
          </div>
        </div>
      </MotionBottom>
    </section>
  );
};