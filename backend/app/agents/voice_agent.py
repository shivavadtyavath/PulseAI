"""
VoiceAgent — generates spoken market briefings using edge-tts (FREE, offline-capable).
Delegates script generation to briefing_agent, then wraps with edge-tts TTS.
"""
from app.agents.briefing_agent import briefing_agent
from app.utils.logger import get_logger

logger = get_logger(__name__)

# This module re-exports briefing_agent as voice_agent for backwards compat
# Full implementation is in briefing_agent.py using edge-tts (free)
voice_agent = briefing_agent
