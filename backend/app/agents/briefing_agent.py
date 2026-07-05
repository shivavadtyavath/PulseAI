"""
BriefingAgent — generates a 60-second spoken market briefing.
Uses Groq LLM for script + edge-tts for voice (both completely free).
"""
import asyncio
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

import edge_tts
from groq import Groq

from app.config import settings
from app.models.database import BriefingRecord, AsyncSessionLocal
from app.utils.logger import get_logger

logger = get_logger(__name__)

os.makedirs(settings.audio_output_dir, exist_ok=True)


def get_groq() -> Groq:
    return Groq(api_key=settings.groq_api_key)


class BriefingAgent:
    """Generates market briefing script + converts to speech using edge-tts."""

    async def run(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        logger.info("briefing_agent.start", count=len(analyses))

        # 1. Generate script
        script = await self._generate_script(analyses)

        # 2. Convert to speech
        audio_path = await self._text_to_speech(script)

        # 3. Persist
        symbols = ",".join(a.get("symbol", "") for a in analyses)
        briefing_id = await self._persist(script, symbols, audio_path)

        duration_est = max(30, len(script.split()) * 60 // 150)  # ~150 wpm

        result = {
            "id": briefing_id,
            "title": f"Market Briefing — {datetime.utcnow().strftime('%B %d, %Y %H:%M UTC')}",
            "symbols": symbols,
            "script": script,
            "audio_path": audio_path,
            "audio_available": audio_path is not None,
            "duration_seconds": duration_est,
        }

        logger.info("briefing_agent.done", id=briefing_id, audio=audio_path is not None)
        return result

    async def _generate_script(self, analyses: List[Dict[str, Any]]) -> str:
        """Generate a concise 60-second market briefing script."""
        # Build summary of each symbol
        symbol_summaries = []
        for a in analyses:
            symbol = a.get("symbol", "")
            signal = a.get("final_signal", "hold").upper()
            confidence = int(a.get("final_confidence", 0.5) * 100)
            summary = a.get("summary", "")[:200]
            symbol_summaries.append(
                f"- {symbol}: {signal} signal ({confidence}% confidence). {summary}"
            )

        summaries_text = "\n".join(symbol_summaries)

        prompt = f"""You are a professional financial broadcaster for a morning market briefing.
Write a concise, spoken 60-second market briefing based on the following analyses.

ANALYSES:
{summaries_text}

Requirements:
- Start with "Good morning, traders..."
- Cover the most important market movements
- Mention 2-3 key signals (buy/sell/hold) with brief reasoning
- End with a forward-looking statement
- Keep it natural, professional, conversational
- Target: exactly 120-150 words (60 seconds at normal speaking pace)
- Do NOT include any formatting, bullet points, or markdown — pure spoken text only

Write the briefing script now:"""

        try:
            client = get_groq()
            response = client.chat.completions.create(
                model=settings.groq_analysis_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.6,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error("briefing_agent.script_error", error=str(e))
            # Fallback script
            top = analyses[:3] if analyses else []
            signals = ", ".join(
                f"{a.get('symbol')}: {a.get('final_signal', 'hold').upper()}"
                for a in top
            )
            return (
                f"Good morning, traders. Here is your PulseAI market briefing. "
                f"Current signals: {signals}. "
                f"Markets are showing mixed signals today. "
                f"Please review individual analyses for detailed information. "
                f"Trade carefully and manage your risk."
            )

    async def _text_to_speech(self, script: str) -> Optional[str]:
        """Convert script to speech using edge-tts (free, uses Microsoft Edge TTS)."""
        try:
            ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"briefing_{ts}.mp3"
            filepath = os.path.join(settings.audio_output_dir, filename)

            # Use a professional male voice
            communicate = edge_tts.Communicate(
                text=script,
                voice="en-US-GuyNeural",
                rate="+0%",
                pitch="+0Hz",
            )
            await communicate.save(filepath)
            logger.info("briefing_agent.tts_done", path=filepath)
            return filepath
        except Exception as e:
            logger.error("briefing_agent.tts_error", error=str(e))
            return None

    async def _persist(
        self, script: str, symbols: str, audio_path: Optional[str]
    ) -> Optional[int]:
        try:
            async with AsyncSessionLocal() as session:
                duration = max(30, len(script.split()) * 60 // 150)
                record = BriefingRecord(
                    title=f"Market Briefing — {datetime.utcnow().strftime('%B %d, %Y %H:%M UTC')}",
                    symbols=symbols,
                    script=script,
                    audio_path=audio_path,
                    audio_available=audio_path is not None,
                    duration_seconds=duration,
                )
                session.add(record)
                await session.commit()
                await session.refresh(record)
                return record.id
        except Exception as e:
            logger.error("briefing_agent.persist_error", error=str(e))
            return None


briefing_agent = BriefingAgent()
