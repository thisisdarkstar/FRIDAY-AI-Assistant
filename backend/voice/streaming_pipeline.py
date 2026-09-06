"""
FRIDAY AI - Pipecat-Style Real-time Streaming Voice Pipeline
Provides ultra-low-latency sentence-chunked streaming TTS from LLM token streams.
"""

import asyncio
import logging
import re
from typing import AsyncGenerator, Callable, Optional, List

logger = logging.getLogger("FRIDAY.StreamingPipeline")

PUNCTUATION_REGEX = re.compile(r'([.!?:\n]+|\b,\s*)')


class SentenceStreamAggregator:
    """
    Aggregates incoming LLM streaming tokens and emits full sentences/clauses
    as soon as punctuation boundaries are met.
    """

    def __init__(self, min_chunk_words: int = 3):
        self.min_chunk_words = min_chunk_words
        self.buffer = ""

    def process_token(self, token: str) -> List[str]:
        """
        Append token to buffer and yield complete sentence chunks if ready.
        """
        self.buffer += token
        chunks = []

        # Split on sentence/clause boundaries
        parts = PUNCTUATION_REGEX.split(self.buffer)
        if len(parts) > 1:
            # We have at least one delimiter
            full_clause = ""
            for i in range(0, len(parts) - 1, 2):
                segment = parts[i] + parts[i + 1]
                full_clause += segment
                words = full_clause.strip().split()
                if len(words) >= self.min_chunk_words:
                    chunks.append(full_clause.strip())
                    full_clause = ""

            # Retain remaining tail in buffer
            self.buffer = full_clause + parts[-1]

        return chunks

    def flush(self) -> Optional[str]:
        """Flush any remaining text in buffer."""
        tail = self.buffer.strip()
        self.buffer = ""
        return tail if tail else None


class StreamingVoicePipeline:
    """
    Low-latency voice streaming pipeline.
    Synthesizes and plays audio for sentence chunks concurrently as they arrive.
    """

    def __init__(self):
        self.audio_queue: asyncio.Queue = asyncio.Queue()
        self.is_playing: bool = False
        self.interrupted: bool = False
        self._worker_task: Optional[asyncio.Task] = None

    def interrupt(self):
        """Cancel active and queued speech instantly (Barge-In)."""
        self.interrupted = True
        self.is_playing = False
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
                self.audio_queue.task_done()
            except Exception:
                break

        from backend.voice.kokoro_tts import kokoro_tts
        kokoro_tts.interrupt()
        logger.info("Streaming pipeline: Interrupted active audio queue.")

    async def _audio_player_worker(self):
        """Background worker that sequentially plays synthesized audio chunks."""
        from backend.voice.kokoro_tts import kokoro_tts
        try:
            while True:
                chunk_text = await self.audio_queue.get()
                if chunk_text is None:
                    # Termination sentinel
                    self.audio_queue.task_done()
                    break

                if not self.interrupted and chunk_text.strip():
                    self.is_playing = True
                    await kokoro_tts.speak_async(chunk_text)
                    self.is_playing = False

                self.audio_queue.task_done()
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in audio player worker: {e}")
        finally:
            self.is_playing = False

    async def stream_and_speak(
        self,
        token_stream: AsyncGenerator[str, None],
        on_sentence_ready: Optional[Callable[[str], None]] = None
    ) -> str:
        """
        Consumes an LLM token stream, chunks into sentences, synthesizes audio in real time,
        and returns the complete response text.
        """
        self.interrupted = False
        aggregator = SentenceStreamAggregator(min_chunk_words=3)
        full_response = []

        # Start audio player worker
        self._worker_task = asyncio.create_task(self._audio_player_worker())

        try:
            async for token in token_stream:
                if self.interrupted:
                    break

                full_response.append(token)
                sentences = aggregator.process_token(token)
                for sentence in sentences:
                    if on_sentence_ready:
                        on_sentence_ready(sentence)
                    await self.audio_queue.put(sentence)

            # Flush final sentence
            remaining = aggregator.flush()
            if remaining and not self.interrupted:
                if on_sentence_ready:
                    on_sentence_ready(remaining)
                await self.audio_queue.put(remaining)

            # Signal worker to finish
            await self.audio_queue.put(None)
            if self._worker_task:
                await self._worker_task

        except Exception as e:
            logger.error(f"Streaming voice pipeline error: {e}")
        finally:
            if self._worker_task and not self._worker_task.done():
                self._worker_task.cancel()

        return "".join(full_response)


# Global instance
streaming_voice_pipeline = StreamingVoicePipeline()
