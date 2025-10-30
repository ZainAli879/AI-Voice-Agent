from __future__ import annotations
import logging
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    llm,
)
from livekit.agents.voice import Agent as VoiceAgent, AgentSession
from livekit.plugins import groq, silero, deepgram
from dotenv import load_dotenv
from prompts import SYSTEM_PROMPT

load_dotenv()
logger = logging.getLogger("voice-agent")
logger.setLevel(logging.INFO)

async def entrypoint(ctx: JobContext):
    """Main entry point for the voice agent."""
    logger.info("Starting voice agent...")
    # Basic env sanity (mask secrets)
    from os import getenv
    has_dg = bool(getenv("DEEPGRAM_API_KEY"))
    has_groq = bool(getenv("GROQ_API_KEY"))
    logger.info(f"Env check -> Deepgram: {'yes' if has_dg else 'no'}, Groq: {'yes' if has_groq else 'no'}")
    logger.info(f"Room name: {ctx.room.name if ctx.room else 'No room yet'}")
    
    # Connect to the room
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info(f"Connected to room: {ctx.room.name}")
    
    # Wait for a participant to join
    logger.info("Waiting for participant to join...")
    participant = await ctx.wait_for_participant()
    logger.info(f"Participant joined: {participant.identity}")
    
    # Initialize the voice agent session with explicit models/voices
    # Deepgram STT: recommended "nova-2" for real-time English
    # Deepgram TTS: pick a common Aura voice (e.g., "aura-asteria-en")
    
    # Create an Agent with instructions
    agent = VoiceAgent(
        instructions=SYSTEM_PROMPT,
        vad=silero.VAD.load(),
        stt=deepgram.STT(model="nova-2", language="en"),
        llm=groq.LLM(
            model="llama-3.3-70b-versatile",
            api_key=getenv("GROQ_API_KEY")
        ),
        tts=deepgram.TTS(
            model="aura-asteria-en",
            encoding="linear16",  # Better quality
            sample_rate=24000,    # Higher sample rate for smoother audio
        ),
        min_endpointing_delay=0.3,  # Faster response
    )
    
    # Create session with the agent
    session = AgentSession()
    
    # Start the agent session
    logger.info("Starting voice assistant...")
    await session.start(agent, room=ctx.room)
    
    logger.info("Voice agent started successfully and listening!")
    
    # Listen to agent events with more detailed logging
    @session.on("user_speech_committed")
    def on_user_speech(msg):
        logger.info(f"User said: {msg}")
    
    @session.on("agent_speech_committed")  
    def on_agent_speech(msg):
        logger.info(f"Agent said: {msg}")
    
    @session.on("user_started_speaking")
    def on_user_started_speaking():
        logger.info("🎤 User started speaking")
    
    @session.on("user_stopped_speaking")
    def on_user_stopped_speaking():
        logger.info("🎤 User stopped speaking")
    
    @session.on("agent_started_speaking")
    def on_agent_started_speaking():
        logger.info("🔊 Agent started speaking")
    
    @session.on("agent_stopped_speaking")
    def on_agent_stopped_speaking():
        logger.info("🔊 Agent stopped speaking")

    # Generic error hook (if exposed)
    try:
        @session.on("error")
        def on_error(err):
            logger.error(f"Agent error: {err}")
    except Exception:
        # Not all versions expose a generic error event; ignore silently
        pass


if __name__ == "__main__":
    # Register this worker with a stable agent_name so we can dispatch it into rooms
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, agent_name="voice-assistant")) 