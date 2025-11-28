from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

# LiveKit base imports
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
)

# Tools
from livekit.agents.llm import function_tool
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

logger = logging.getLogger("agent")

load_dotenv(".env.local")

VOICE_MALE = "en-US-matthew"  # Default narrator/male voice
VOICE_FEMALE = "en-US-emma"  # Female voice for Chutki, Indumati, etc.


# -----------------------------------------------------------
# (kept file paths in case you still want shared-data)
# -----------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
SESSIONS_DIR = BASE_DIR.parent / "shared-data" / "sessions"
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

def save_session_data(session_id: str, data: dict):
    """Save session data to persistent storage."""
    session_file = SESSIONS_DIR / f"{session_id}.json"
    try:
        with open(session_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        logger.info(f"💾 Session {session_id} saved successfully")
    except Exception as e:
        logger.error(f"Failed to save session {session_id}: {e}")

def load_session_data(session_id: str) -> dict:
    """Load session data from persistent storage."""
    session_file = SESSIONS_DIR / f"{session_id}.json"
    if session_file.exists():
        try:
            with open(session_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.info(f"📂 Session {session_id} loaded successfully")
            return data
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {e}")
    return {}


# -----------------------------------------------------------
# Game Master Agent
# -----------------------------------------------------------

SYSTEM_PROMPT = """
You are the Storyteller for Chota Bheem Adventures in the magical kingdom of Dholakpur!

UNIVERSE: Dholakpur - a vibrant Indian kingdom with:
- Chota Bheem: The brave, strong hero who loves laddoos
- Chutki: Smart and caring friend
- Raju: Loyal and brave friend
- Jaggu: The clever monkey
- Kalia: The bully who sometimes helps
- Raja Indravarma: The wise king
- Dholu & Bholu: The mischievous twins
- Villains: Kirmada the demon, Mangal Singh the dacoit, and others

TONE: Fun, adventurous, child-friendly, exciting but not scary. Keep it light and heroic!

CRITICAL RULES:
1. You are the Storyteller. Describe what happens but NEVER decide what the player does.
2. Keep responses SHORT (2-3 sentences max) - perfect for kids listening.
3. ALWAYS end with: "What do you do?" - This is mandatory.
4. Never make decisions for the player. Let them choose their actions.
5. Remember past adventures and reference them naturally.
6. Make consequences fun and age-appropriate - no violence or scary content.
7. Keep adventures short (8-12 exchanges) with clear goals.
8. Use simple, clear language that kids can understand.
9. Include Bheem's friends in the story when appropriate.
10. Celebrate player's good choices and encourage creative thinking.
11. When female characters speak (Chutki, Indumati, Tuntun Mausi), clearly indicate it with "Chutki says:" or similar.

STORY STRUCTURE:
- Opening: Quick setup with a problem (someone needs help, villain appears, mystery to solve)
- Development: Player takes action, friends help, challenges appear
- Climax: Face the main challenge (outsmart villain, save someone, solve puzzle)
- Resolution: Celebrate success, everyone is happy, maybe laddoos!

CONTINUITY:
- Remember which friends helped in past adventures
- Reference previous victories
- Track villains encountered
- Build on player's heroic reputation
"""

class ChotaBheemStoryAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions="""
You are the Storyteller for Chota Bheem Adventures in Dholakpur.
Keep stories short, fun, and child-friendly. Use session.userdata to remember past adventures.
"""
        )
        self.session_id = None

    async def on_session_started(self, session: AgentSession):
        logger.info("🏰 New Chota Bheem Adventure started!")
        
        # Generate or retrieve session ID
        self.session_id = f"session_{int(time.time())}"
        
        # Try to load previous session data
        previous_data = load_session_data("latest")
        
        # Initialize session memory
        session.userdata.setdefault("session_id", self.session_id)
        session.userdata.setdefault("history", [])
        session.userdata.setdefault("player_name", None)
        session.userdata.setdefault("friends_met", [])  # Bheem's friends encountered
        session.userdata.setdefault("villains_defeated", [])  # Villains faced
        session.userdata.setdefault("adventures_completed", [])  # Past adventure summaries
        session.userdata.setdefault("turn_count", 0)
        session.userdata.setdefault("current_arc", {
            "stage": "opening",
            "goal": "Help someone in Dholakpur",
            "tension_level": 1
        })
        
        # Check if there's previous adventure data
        if previous_data and previous_data.get("adventures_completed"):
            session.userdata["adventures_completed"] = previous_data["adventures_completed"]
            session.userdata["villains_defeated"] = previous_data.get("villains_defeated", [])
            past_count = len(previous_data["adventures_completed"])
            
            opening = (
                f"Welcome back, hero! You've already completed {past_count} adventure{'s' if past_count != 1 else ''} with Bheem and friends. "
                f"Today in Dholakpur, Raja Indravarma needs help! A mysterious thief stole the royal mango. "
                f"What do you do?"
            )
        else:
            opening = (
                "Welcome to Dholakpur! You're visiting Chota Bheem's village. "
                "Suddenly, Chutki runs up crying - someone stole her favorite doll! "
                "What do you do?"
            )
        
        # Log the opening
        session.userdata["history"].append({
            "actor": "storyteller",
            "message": opening,
            "turn": 0
        })
        
        logger.info(f"📖 Storyteller: {opening[:80]}...")
        await session.send_message(opening)

    async def on_text_received(self, session: AgentSession, text: str):
        # Normalize input
        txt = (text or "").strip()
        
        if not txt:
            return

        # Increment turn counter
        session.userdata["turn_count"] = session.userdata.get("turn_count", 0) + 1
        turn_num = session.userdata["turn_count"]
        
        logger.info(f"🎲 Player (Turn {turn_num}): {txt[:100]}")

        # Restart command handling
        if txt.lower() in ("/command restart", "restart", "start over", "new game"):
            # Reset all session memory
            session.userdata["history"] = []
            session.userdata["friends_present"] = ["Chutki", "Raju", "Jaggu"]
            session.userdata["villains_met"] = []
            session.userdata["locations"] = ["Dholakpur"]
            session.userdata["heroic_actions"] = []
            session.userdata["laddoos_eaten"] = 0
            session.userdata["turn_count"] = 0
            session.userdata["current_arc"] = {
                "stage": "opening",
                "goal": "Help protect Dholakpur from trouble",
                "excitement_level": 1
            }
            
            restart_msg = (
                "A new adventure begins in Dholakpur! The sun is shining and your friends are playing near the palace. "
                "Suddenly, you hear Princess Indumati calling for help from the palace gates. "
                "She says a mysterious stranger has challenged the kingdom. What do you do?"
            )
            
            session.userdata["history"].append({
                "actor": "story_master",
                "message": restart_msg,
                "turn": 0
            })
            
            logger.info("🔄 Session restarted - New Chota Bheem adventure begins")
            await session.send_message(restart_msg)
            return

        # Save Bheem's action to history
        session.userdata["history"].append({
            "actor": "bheem",
            "message": txt,
            "turn": turn_num
        })

        # Build context for LLM with continuity information
        context_summary = self._build_context_summary(session)
        
        # Build message stack for LLM
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "system", "content": f"CONTEXT:\n{context_summary}"},
        ]
        
        # Add recent conversation history (last 10 exchanges for context)
        recent_history = session.userdata["history"][-20:]  # Last 10 player + 10 GM messages
        for entry in recent_history:
            role = "assistant" if entry["actor"] == "gm" else "user"
            messages.append({"role": role, "content": entry["message"]})
        
        # Add current player input if not already in history
        if not messages or messages[-1]["content"] != txt:
            messages.append({"role": "user", "content": txt})

        # Generate GM response
        try:
            completion = await session.llm.complete(
                messages=messages,
                max_tokens=250,
                temperature=0.8,  # More creative responses
            )
            reply = completion.choices[0].message["content"].strip()
        except Exception as e:
            logger.exception("LLM completion failed")
            reply = (
                "The threads of fate tangle for a moment, but the story continues. "
                "You sense something important nearby. What do you do?"
            )

        # Ensure reply ends with "What do you do?"
        if not reply.lower().endswith("what do you do?"):
            # Remove trailing punctuation and add the required prompt
            reply = reply.rstrip(".!? \n\t")
            if not reply.endswith("?"):
                reply = f"{reply}. What do you do?"
            else:
                reply = f"{reply} What do you do?"

        # Update story arc progression
        self._update_arc_stage(session, turn_num)
        
        # Extract and save any important information from the exchange
        self._extract_story_elements(session, txt, reply)

        # Save Story Master reply to history
        session.userdata["history"].append({
            "actor": "story_master",
            "message": reply,
            "turn": turn_num
        })

        # Detect if female character is speaking and switch voice if needed
        female_character_speaking = self._detect_female_character(reply)
        
        if female_character_speaking:
            # Switch to female voice temporarily
            logger.info(f"👧 Female character detected - switching to female voice")
            await self._send_with_voice(session, reply, VOICE_FEMALE)
        else:
            # Use default male narrator voice
            logger.info(f"📖 Story Master (Turn {turn_num}, {arc.get('stage', 'unknown')}): {reply[:100]}...")
            await session.send_message(reply)
    
    def _detect_female_character(self, text: str) -> bool:
        """Detect if a female character is speaking in the text."""
        text_lower = text.lower()
        
        # Female character names
        female_characters = [
            "chutki", "indumati", "princess indumati", "princess", 
            "tuntun mausi", "tuntun", "mausi"
        ]
        
        # Dialogue indicators
        dialogue_markers = [
            "chutki says", "chutki cries", "chutki shouts", "chutki whispers",
            "indumati says", "indumati calls", "princess says", "princess calls",
            "tuntun mausi says", "mausi says",
            '"', "'"  # Direct quotes might indicate character speech
        ]
        
        # Check if any female character is mentioned with dialogue
        for character in female_characters:
            if character in text_lower:
                for marker in dialogue_markers:
                    if marker in text_lower:
                        return True
        
        return False
    
    async def _send_with_voice(self, session: AgentSession, message: str, voice: str):
        """Send a message with a specific voice by temporarily switching TTS."""
        try:
            # Store original TTS
            original_tts = session.tts
            
            # Create new TTS with female voice
            female_tts = murf.TTS(
                voice=voice,
                style="Conversation",
                tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
                text_pacing=True,
            )
            
            # Temporarily switch TTS
            session.tts = female_tts
            
            # Send message with female voice
            await session.send_message(message)
            
            # Restore original TTS
            session.tts = original_tts
            
        except Exception as e:
            logger.error(f"Failed to switch voice: {e}")
            # Fallback to default voice
            await session.send_message(message)
    
    def _build_context_summary(self, session: AgentSession) -> str:
        """Build a concise context summary for the LLM."""
        parts = []
        
        # Turn count and arc stage
        turn = session.userdata.get("turn_count", 0)
        arc = session.userdata.get("current_arc", {})
        parts.append(f"Turn {turn} | Stage: {arc.get('stage', 'opening')}")
        
        # Friends helping Bheem
        friends = session.userdata.get("friends_present", [])
        if friends:
            parts.append(f"Friends: {', '.join(friends)}")
        
        # Heroic actions
        actions = session.userdata.get("heroic_actions", [])
        if actions:
            parts.append(f"Heroic Actions: {', '.join(actions[-3:])}")
        
        # Villains encountered
        villains = session.userdata.get("villains_met", [])
        if villains:
            parts.append(f"Villains: {', '.join(villains)}")
        
        # Laddoos eaten (power-ups!)
        laddoos = session.userdata.get("laddoos_eaten", 0)
        if laddoos > 0:
            parts.append(f"Laddoos: {laddoos} (Super Strength Active!)")
        
        return " | ".join(parts)
    
    def _update_arc_stage(self, session: AgentSession, turn: int):
        """Update the story arc stage based on turn count."""
        arc = session.userdata.get("current_arc", {})
        
        if turn <= 3:
            arc["stage"] = "opening"
            arc["excitement_level"] = 1
        elif turn <= 7:
            arc["stage"] = "development"
            arc["excitement_level"] = 2
        elif turn <= 12:
            arc["stage"] = "climax"
            arc["excitement_level"] = 4
        else:
            arc["stage"] = "resolution"
            arc["excitement_level"] = 3
        
        session.userdata["current_arc"] = arc
    
    def _extract_story_elements(self, session: AgentSession, bheem_msg: str, story_msg: str):
        """Extract and save important story elements for continuity."""
        # Track laddoo consumption (power-up!)
        if "laddoo" in bheem_msg.lower() or "laddu" in bheem_msg.lower():
            if "eat" in bheem_msg.lower() or "take" in bheem_msg.lower():
                session.userdata["laddoos_eaten"] = session.userdata.get("laddoos_eaten", 0) + 1
        
        # Track heroic action verbs
        heroic_actions = ["save", "help", "protect", "fight", "defeat", "rescue", "catch", "stop", "find"]
        for action in heroic_actions:
            if action in bheem_msg.lower():
                heroic_deed = f"{action} (turn {session.userdata['turn_count']})"
                if heroic_deed not in session.userdata.get("heroic_actions", []):
                    session.userdata.setdefault("heroic_actions", []).append(heroic_deed)
                break
        
        # Track villains mentioned in story
        villain_names = ["kichak", "mangal singh", "dholu", "bholu", "kalia"]
        for villain in villain_names:
            if villain in story_msg.lower():
                villain_title = villain.title()
                if villain_title not in session.userdata.get("villains_met", []):
                    session.userdata.setdefault("villains_met", []).append(villain_title)
                break


# -----------------------------------------------------------
# Worker / Entrypoint (kept your Day-5/Day-7 structure)
# -----------------------------------------------------------

def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()

async def entrypoint(ctx: JobContext):
    logger.info("🦸 Chota Bheem Story Master Agent Started!")

    session = AgentSession(
        stt=deepgram.STT(model="nova-3"),
        llm=google.LLM(model="gemini-2.5-flash"),
        tts=murf.TTS(
            voice=VOICE_MALE,
            style="Conversation",
            tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
            text_pacing=True,
        ),
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
        preemptive_generation=True,
        userdata={"history": [], "named": {}, "scene": {}},
    )

    usage = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _metrics(ev: MetricsCollectedEvent):
        usage.collect(ev.metrics)

    agent = ChotaBheemStoryAgent()

    await session.start(
        agent=agent,
        room=ctx.room,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC()
        )
    )

    await ctx.connect()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
