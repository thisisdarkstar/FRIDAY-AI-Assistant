"""
FRIDAY Acoustic Echo & Audio Feedback Suppressor
Multi-factor speech classifier that distinguishes genuine user speech from assistant speaker bleed.
Maintains an active TTS playback reference, sliding N-gram history, and structural phonetic checks.
Protects short user commands from false echo suppression.
"""

import collections
import logging
import re
import time
from typing import Deque, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)


def _normalize_text(text: str) -> str:
    """Normalize text by lowercasing and stripping non-alphanumeric characters."""
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', '', text)
    clean = clean.replace('*', ' ').replace('_', ' ').replace('`', ' ').replace('#', ' ')
    clean = re.sub(r'[^a-zA-Z0-9\s]', ' ', clean.lower())
    return re.sub(r'\s+', ' ', clean).strip()


def _get_meaningful_tokens(norm_text: str) -> List[str]:
    """Get words with length > 1, ignoring standard trivial noise."""
    stop_words = {"a", "an", "the", "and", "or", "in", "on", "at", "to", "for", "of", "is", "it", "my", "your", "i"}
    tokens = norm_text.split()
    return [t for t in tokens if len(t) > 1 and t not in stop_words]


def _extract_ngrams(tokens: List[str], n: int) -> Set[str]:
    """Extract word n-grams."""
    if len(tokens) < n:
        return set()
    return {" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def _stems_match(w1: str, w2: str) -> bool:
    """Check if two words share a common root/prefix of at least 4 characters."""
    if w1 == w2:
        return True
    min_len = min(len(w1), len(w2))
    if min_len >= 4 and w1[:4] == w2[:4]:
        # Avoid false positives like "these" vs "theater" by checking prefix length
        common = 0
        for c1, c2 in zip(w1, w2):
            if c1 == c2:
                common += 1
            else:
                break
        return common >= 4 and abs(len(w1) - len(w2)) <= 3
    return False


class AcousticEchoFilter:
    """
    Dual-layer speech classifier:
    1. Temporal/Audio reference: Cross-references text against active TTSSession playing right now.
    2. Multi-factor semantic gate: N-gram containment, token overlap, and phonetic matching.
    3. Short-command shield: Protects quick commands ("open youtube", "stop", "cancel", "what time is it")
       from false-positive echo rejection.
    """

    def __init__(self, max_history: int = 40, echo_window_seconds: float = 8.0):
        # Echo physically only occurs WHILE (or just after) the assistant is speaking. A long
        # window caused genuine follow-up commands to be wrongly suppressed as echo, so we keep
        # the window short (~8s covers speaker->mic bleed and trailing reverb).
        self.echo_window_seconds = echo_window_seconds
        # Stores tuples of (normalized_text, token_list, token_set, bigrams, trigrams, timestamp)
        self._spoken_history: Deque[Tuple[str, List[str], Set[str], Set[str], Set[str], float]] = collections.deque(maxlen=max_history)

    def reset(self) -> None:
        """Clear spoken history."""
        self._spoken_history.clear()

    def get_recent_history(self) -> List[str]:
        """Return list of recently recorded normalized texts."""
        return [entry[0] for entry in self._spoken_history]

    def record_speech(self, text: str) -> None:
        """Register text that the assistant has spoken or is scheduled to speak."""
        if not text or not str(text).strip():
            return

        raw = str(text).strip()
        norm = _normalize_text(raw)
        if not norm:
            return

        now = time.time()
        tokens = _get_meaningful_tokens(norm)
        token_set = set(tokens)
        bigrams = _extract_ngrams(tokens, 2)
        trigrams = _extract_ngrams(tokens, 3)
        self._spoken_history.append((norm, tokens, token_set, bigrams, trigrams, now))

        # Also register individual sentences if the utterance is multi-sentence
        sentences = re.split(r'[.!?:\n]+', raw)
        if len(sentences) > 1:
            for s in sentences:
                s_norm = _normalize_text(s)
                if len(s_norm) > 5:
                    s_tokens = _get_meaningful_tokens(s_norm)
                    s_token_set = set(s_tokens)
                    s_bigrams = _extract_ngrams(s_tokens, 2)
                    s_trigrams = _extract_ngrams(s_tokens, 3)
                    self._spoken_history.append((s_norm, s_tokens, s_token_set, s_bigrams, s_trigrams, now))

    def is_echo(
        self,
        transcript: str,
        overlap_threshold: float = 0.70,
        min_match_words: int = 3
    ) -> bool:
        """
        Check if an incoming user transcript is an acoustic echo of recently spoken assistant speech.
        Returns True if the transcript is detected as echo, False if it is a genuine user command.
        """
        if not transcript or not str(transcript).strip():
            return False

        norm_input = _normalize_text(transcript)
        if not norm_input:
            return False

        # If transcript explicitly starts with a wake word, the user is intentionally addressing the assistant
        wake_prefixes = ("friday", "hey friday", "hi friday", "ok friday", "okay friday")
        for wp in wake_prefixes:
            if norm_input.startswith(wp):
                remainder = norm_input[len(wp):].strip()
                if len(remainder) > 3:
                    norm_input = remainder
                else:
                    return False

        input_tokens = _get_meaningful_tokens(norm_input)
        if not input_tokens:
            return False

        # Phase 8 — Protect short commands from false echo suppression:
        # Commands with <= 3 meaningful words (e.g. "open youtube", "stop", "cancel", "status", "who are you")
        # should NEVER be rejected based merely on sharing 1-2 words with assistant speech.
        is_short_command = len(input_tokens) <= 3
        if is_short_command:
            # Common short command action words
            action_words = {"open", "play", "stop", "cancel", "pause", "resume", "mute", "unmute", "close", "what", "how", "who", "time"}
            if any(w in action_words for w in input_tokens):
                # Only mark as echo if exact substring match (>= 12 chars) OR all 3 tokens stem-match
                # a recent assistant phrase (e.g. "open the application for you" vs "opened the application for you").
                if self._check_exact_substring(norm_input, min_len=12):
                    return True
                if len(input_tokens) == 3:
                    now_sc = time.time()
                    for _, s_tokens, _, _, _, s_ts in self._spoken_history:
                        if (now_sc - s_ts) <= 4.0 and len(s_tokens) >= 3:
                            if all(any(_stems_match(it, st) for st in s_tokens) for it in input_tokens):
                                logger.info(f"[EchoClassifier] Short-phrase stemmed echo suppressed: '{norm_input}'")
                                return True
                return False

        now = time.time()
        self._purge_expired(now)

        input_bigrams = _extract_ngrams(input_tokens, 2)
        input_trigrams = _extract_ngrams(input_tokens, 3)
        input_token_set = set(input_tokens)

        # Check against active TTS session if currently speaking
        active_chunk = ""
        is_speaker_active = False
        try:
            from backend.voice.tts_session import tts_session_manager
            if tts_session_manager.is_speaking():
                is_speaker_active = True
                active_chunk = tts_session_manager.get_currently_playing_chunk()
            else:
                curr_session = tts_session_manager.get_current_session()
                if curr_session and curr_session.completed_at:
                    if (now - curr_session.completed_at) < 2.5:
                        is_speaker_active = True
        except Exception:
            pass

        # Standalone timing fallback when tts_session_manager is not used
        if not is_speaker_active and self._spoken_history:
            most_recent_spoken_time = max(s[5] for s in self._spoken_history)
            if (now - most_recent_spoken_time) < 2.5:
                is_speaker_active = True

        if active_chunk:
            active_norm = _normalize_text(active_chunk)
            if active_norm and len(norm_input) >= 6:
                if norm_input in active_norm:
                    logger.info(f"[EchoClassifier] Instant echo match against currently playing chunk: '{norm_input}'")
                    return True

        for spoken_norm, spoken_tokens, spoken_token_set, spoken_bigrams, spoken_trigrams, spoken_time in self._spoken_history:
            # 1. Direct Substring Check:
            # Is the transcribed text contained within the spoken sentence?
            if len(norm_input) >= 8 and norm_input in spoken_norm:
                logger.info(
                    f"[EchoClassifier] Echo detected via substring match "
                    f"('{norm_input}' in '{spoken_norm[:40]}...')"
                )
                return True

            # Speaker Silent Guard (Item 3.9):
            # If the speaker has been silent for > 1.2s, physical acoustic bleed is impossible.
            # Do NOT suppress user speech on loose bigram or stem overlap.
            if not is_speaker_active:
                # Only suppress if verbatim sentence equality or near-complete token match (>= 85%)
                if norm_input == spoken_norm:
                    return True
                matches = sum(1 for t in input_tokens if t in spoken_token_set)
                if matches / float(len(input_tokens)) >= 0.85:
                    return True
                continue

            # 2. Tri-gram Alignment (Raised N-gram requirement):
            if input_trigrams and spoken_trigrams:
                trigram_overlap = input_trigrams & spoken_trigrams
                if len(trigram_overlap) >= 2 or (len(input_trigrams) == 1 and len(trigram_overlap) == 1 and not is_short_command):
                    logger.info(
                        f"[EchoClassifier] Echo detected via trigram overlap {trigram_overlap} "
                        f"in '{norm_input}' vs '{spoken_norm[:40]}...'"
                    )
                    return True

            # 3. Bigram Alignment (Strict ratio & minimum count):
            if input_bigrams and spoken_bigrams:
                bigram_overlap = input_bigrams & spoken_bigrams
                bigram_ratio = len(bigram_overlap) / float(len(input_bigrams))
                if (len(bigram_overlap) >= 3 and bigram_ratio >= 0.60) or (len(input_bigrams) <= 2 and len(bigram_overlap) == len(input_bigrams) and not is_short_command):
                    logger.info(
                        f"[EchoClassifier] Echo detected via bigram overlap {bigram_overlap} "
                        f"({len(bigram_overlap)}/{len(input_bigrams)} = {bigram_ratio:.2f}) "
                        f"in '{norm_input}' vs '{spoken_norm[:40]}...'"
                    )
                    return True

            # 4. Fuzzy Stem & Token Overlap Check:
            if not spoken_token_set:
                continue

            matches = 0
            for t in input_tokens:
                if t in spoken_token_set:
                    matches += 1
                else:
                    if any(_stems_match(t, st) for st in spoken_token_set):
                        matches += 1

            overlap_ratio = matches / float(len(input_tokens))
            has_action_word = any(
                w in {"open", "play", "stop", "cancel", "pause", "resume", "mute", "unmute", "close", "what", "how", "who", "time"}
                for w in input_tokens
            )
            if is_short_command:
                req_overlap = 0.60
                req_matches = 2
            elif is_speaker_active and not has_action_word:
                # Active/trailing speaker-bleed window: catch partial Whisper mishearings (e.g. 2/4 content tokens)
                req_overlap = 0.50
                req_matches = 2
            else:
                req_overlap = overlap_threshold
                req_matches = 3

            if matches >= req_matches and overlap_ratio >= req_overlap:
                logger.info(
                    f"[EchoClassifier] Echo detected via token overlap "
                    f"({matches}/{len(input_tokens)} words = {overlap_ratio:.2f} >= {req_overlap}): "
                    f"'{norm_input}' matched recent speech '{spoken_norm[:40]}...'"
                )
                return True

        return False

    def _check_exact_substring(self, norm_input: str, min_len: int = 12) -> bool:
        """Check if short command is an exact verbatim substring of a recent utterance."""
        if len(norm_input) < min_len:
            return False
        for entry in self._spoken_history:
            spoken_norm = entry[0]
            if norm_input in spoken_norm:
                return True
        return False

    def _purge_expired(self, now: float) -> None:
        """Remove entries older than echo_window_seconds."""
        while self._spoken_history and (now - self._spoken_history[0][-1]) > self.echo_window_seconds:
            self._spoken_history.popleft()

    def clear(self) -> None:
        """Clear all registered speech history."""
        self._spoken_history.clear()


# Global Singleton
echo_filter = AcousticEchoFilter()
