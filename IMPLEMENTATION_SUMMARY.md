# 🎲 D&D Voice Adventure - Implementation Summary

## ✅ All Requirements Met

### 1. Game Master Persona ✓
**System Prompt Configuration:**
- **Universe:** High fantasy world called Eldoria (dragons, ancient ruins, shadow magic, lost prophecies)
- **Tone:** Dramatic, immersive, slightly mysterious with occasional wonder/humor
- **Role:** "You are Emberforge, the Game Master" - clearly defined GM persona
- **Voice-optimized:** Natural language, 3-5 sentence responses perfect for TTS

### 2. Interactive Voice-Driven Story ✓
**GM Behavior:**
- Describes current scene with vivid sensory details (sights, sounds, smells)
- ALWAYS ends every message with "What do you do?" - hardcoded enforcement
- Waits for player's spoken response before continuing
- Never makes decisions for the player

**Implementation:**
- Uses Murf Falcon TTS for ultra-fast voice synthesis
- Deepgram Nova-3 STT for accurate speech transcription
- Google Gemini 2.5 Flash LLM for intelligent responses
- Multilingual turn detection for natural conversation flow

### 3. Continuity with Chat History ✓
**Memory System:**
- **Player Name:** Extracted and remembered if player introduces themselves
- **NPCs:** Tracked in `session.userdata["npcs"]` dictionary
- **Locations:** Stored in `session.userdata["locations"]` list
- **Key Decisions:** Action verbs tracked in `session.userdata["key_decisions"]`
- **Full History:** Complete conversation log in `session.userdata["history"]`

**Context Building:**
- Last 20 messages (10 exchanges) sent to LLM for continuity
- Context summary includes: turn count, arc stage, player name, NPCs, locations, key decisions
- References past events and consequences in responses

### 4. Short Session Structure ✓
**Mini-Arc System:**
- **Turn Tracking:** Counts each player-GM exchange
- **Arc Stages:**
  - Opening (Turns 1-3): Set scene with immediate hook
  - Development (Turns 4-7): Build on choices, introduce complications
  - Climax (Turns 8-12): Present meaningful challenge/decision
  - Resolution (Turns 13+): Conclude with consequences

**Story Pacing:**
- Designed for 8-15 exchanges per session
- Tension level increases from 1 to 4 during climax
- Each session reaches a mini-arc conclusion

### 5. UI Requirements ✓

**Message Display:**
- ✅ GM messages shown with purple bubbles (🎭 Game Master)
- ✅ Player's transcribed speech shown with blue bubbles (🎲 Player)
- ✅ Clear visual distinction with color-coded messages
- ✅ Smooth animations when messages appear
- ✅ Auto-scroll to latest message

**Restart Functionality:**
- ✅ "Restart Game" button in bottom footer (🔄 icon)
- ✅ Sends restart command to agent without disconnecting
- ✅ Resets all session memory (history, NPCs, locations, decisions)
- ✅ Starts fresh adventure with new opening scene
- ✅ Can also trigger via voice: "restart", "start over", "new game"
- ✅ "End Game" button to completely disconnect (❌ icon)

**Additional UI Features:**
- Speaking indicators with animated bars
- Mute/Unmute microphone button
- Restart Game button (stays connected, resets story)
- End Game button (disconnects session)
- Muted status indicator in header
- Responsive grid layout for all screen sizes
- Dark mode support

## Technical Stack

### Frontend
- **Framework:** Next.js 14 with React
- **UI Library:** Tailwind CSS + shadcn/ui components
- **Animations:** Framer Motion
- **Voice:** LiveKit Components React
- **Icons:** Phosphor Icons

### Backend
- **Framework:** LiveKit Agents Python
- **LLM:** Google Gemini 2.5 Flash
- **TTS:** Murf Falcon (ultra-fast voice synthesis)
- **STT:** Deepgram Nova-3
- **VAD:** Silero VAD
- **Turn Detection:** Multilingual Model

## Key Features

1. **Real-time Voice Interaction**
   - Sub-second response times with Murf Falcon
   - Natural conversation flow with turn detection
   - Background noise cancellation

2. **Intelligent Story Management**
   - Dynamic arc progression based on turn count
   - Automatic extraction of story elements (names, actions, locations)
   - Context-aware responses using conversation history

3. **Engaging Gameplay**
   - Immediate hooks in opening scenes
   - Consequences for player choices
   - Dramatic pacing with tension building
   - Mini-arcs that conclude within a session

4. **Polished UI/UX**
   - Clear visual feedback for speaking states
   - Color-coded messages for easy reading
   - Smooth animations and transitions
   - Accessible controls (mute, end game)

## How to Run

### Backend
```bash
cd backend
uv sync
uv run python src/agent.py download-files
uv run python src/agent.py dev
```

### Frontend
```bash
cd frontend
pnpm install
pnpm dev
```

Then open http://localhost:3000 and click "Begin Adventure"!

## Example Session Flow

1. **Opening:** Player enters the Whispering Wood, sees mysterious blue light
2. **Development:** Player investigates, encounters an ancient guardian
3. **Climax:** Must choose to help the guardian or take a magical artifact
4. **Resolution:** Consequences of choice revealed, mini-arc concludes

Each decision is remembered and referenced in future responses, creating a coherent narrative experience.
