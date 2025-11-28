import { Button } from '@/components/livekit/button';

function WelcomeImage() {
  return (
    <div className="flex items-center gap-3 mb-6">
      <span className="text-7xl">🦸</span>
      <span className="text-6xl">🍪</span>
      <span className="text-7xl">⚔️</span>
    </div>
  );
}

interface WelcomeViewProps {
  startButtonText: string;
  onStartCall: () => void;
}

export const WelcomeView = ({
  startButtonText,
  onStartCall,
  ref,
}: React.ComponentProps<'div'> & WelcomeViewProps) => {
  return (
    <div ref={ref}>
      <section className="bg-gradient-to-b from-orange-50 to-yellow-50 dark:from-orange-950 dark:to-yellow-950 flex flex-col items-center justify-center text-center px-4 min-h-screen">
        <WelcomeImage />

        <h1 className="text-4xl md:text-5xl font-bold mb-3 text-orange-600 dark:text-orange-400">
          Chota Bheem Voice Adventure
        </h1>
        
        <p className="text-orange-800 dark:text-orange-300 max-w-prose pt-1 leading-7 text-xl font-semibold">
          Join Bheem on an exciting adventure in Dholakpur!
        </p>
        
        <p className="text-orange-700 dark:text-orange-400 max-w-md pt-3 text-base leading-relaxed">
          Help Bheem protect Dholakpur from villains, solve mysteries, and save the day! 
          Speak your choices and the story master will guide your adventure.
        </p>

        <div className="mt-8 space-y-3">
          <Button 
            variant="primary" 
            size="lg" 
            onClick={onStartCall} 
            className="w-72 text-xl py-6 bg-orange-500 hover:bg-orange-600 dark:bg-orange-600 dark:hover:bg-orange-700 font-bold shadow-lg"
          >
            🦸 {startButtonText}
          </Button>
          
          <p className="text-sm text-orange-600 dark:text-orange-400 italic">
            Get ready for laddoos and adventures!
          </p>
        </div>

        {/* Decorative elements */}
        <div className="mt-12 flex gap-4 text-4xl opacity-70">
          <span>🏰</span>
          <span>👑</span>
          <span>🐵</span>
          <span>🍪</span>
          <span>⚡</span>
        </div>
      </section>
    </div>
  );
};
