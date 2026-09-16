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

    def __init__(self, max_history: int = 40, echo_window_seconds: float = 35.0):
        self.echo_window_seconds = echo_window_seconds
        # Stores tuples of (normalized_text, token_list, token_set, bigrams, timestamp)
        self._spoken_history: Deque[Tuple[str, List[str], Set[str], Set[str], float]] = collections.deque(maxlen=max_history)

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
        self._spoken_history.append((norm, tokens, token_set, bigrams, now))

        # Also register individual sentences if the utterance is multi-sentence
        sentences = re.split(r'[.!?:\n]+', raw)
        if len(sentences) > 1:
            for s in sentences:
                s_norm = _normalize_text(s)
                if len(s_norm) > 5:
                    s_tokens = _get_meaningful_tokens(s_norm)
                    s_token_set = set(s_tokens)
                    s_bigrams = _extract_ngrams(s_tokens, 2)
                    self._spoken_history.append((s_norm, s_tokens, s_token_set, s_bigrams, now))

    def is_echo(
        self,
        transcript: str,
        overlap_threshold: float = 0.38,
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

        # Imperative command action verbs that denote explicit user command intent
        command_verbs = {
            "open", "play", "stop", "cancel", "pause", "resume", "mute", "unmute",
            "close", "launch", "search", "find", "start", "switch", "go",
            "navigate", "show", "run", "set"
        }
        has_command_verb = any(w in command_verbs for w in input_tokens)

        # Protect short commands from false echo suppression:
        is_short_command = len(input_tokens) <= 3
        if is_short_command and (has_command_verb or any(w in {"what", "who", "time"} for w in input_tokens)):
            # Only mark as echo if it is an exact verbatim substring match of at least 12 characters
            return self._check_exact_substring(norm_input, min_len=12)

        now = time.time()
        self._purge_expired(now)

        input_bigrams = _extract_ngrams(input_tokens, 2)
        input_token_set = set(input_tokens)

        # Check against active TTS session
        tts_active = False
        active_chunk = ""
        try:
            from backend.voice.tts_session import tts_session_manager
            tts_active = tts_session_manager.is_speaking()
            if tts_active:
                active_chunk = tts_session_manager.get_currently_playing_chunk()
        except Exception:
            pass

        if active_chunk:
            active_norm = _normalize_text(active_chunk)
            if active_norm and len(norm_input) >= 6:
                if norm_input in active_norm:
                    logger.info(f"[EchoClassifier] Instant echo match against currently playing chunk: '{norm_input}'")
                    return True

        for spoken_norm, spoken_tokens, spoken_token_set, spoken_bigrams, spoken_time in self._spoken_history:
            # Check for novel discriminative tokens that assistant never uttered
            novel_tokens = [
                t for t in input_tokens
                if t not in spoken_token_set and not any(_stems_match(t, st) for st in spoken_token_set)
            ]
            novel_ratio = len(novel_tokens) / float(len(input_tokens))

            # If the user utterance contains an action command verb AND introduces novel parameters
            # (e.g. 'play cocomelon on youtube brave browser' -> 'brave', 'browser'),
            # it is a genuine user command / barge-in correction, NOT speaker feedback.
            if has_command_verb and (len(novel_tokens) >= 1 or novel_ratio >= 0.20):
                continue

            # For non-command utterances, only skip if >= 40% of tokens are completely novel and >= 3 novel tokens
            if not has_command_verb and novel_ratio >= 0.40 and len(novel_tokens) >= 3:
                continue

            # 1. Direct Substring Check:
            # Is the transcribed text contained within the spoken sentence?
            if len(norm_input) >= 8 and norm_input in spoken_norm:
                logger.info(
                    f"[EchoClassifier] Echo detected via substring match "
                    f"('{norm_input}' in '{spoken_norm[:40]}...')"
                )
                return True

            # 2. Bigram Alignment:
            # If multiple bigrams match (e.g. 'doomsday trailer', 'info nati'), strong evidence of speaker bleed
            if input_bigrams and spoken_bigrams and not has_command_verb:
                bigram_overlap = input_bigrams & spoken_bigrams
                if len(bigram_overlap) >= 2 or (len(input_bigrams) == 1 and len(bigram_overlap) == 1 and not is_short_command):
                    logger.info(
                        f"[EchoClassifier] Echo detected via bigram overlap {bigram_overlap} "
                        f"in '{norm_input}' vs '{spoken_norm[:40]}...'"
                    )
                    return True

            # 3. Fuzzy Stem & Token Overlap Check:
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

            # When TTS is not actively playing, require near-exact overlap (>= 0.80) to avoid false positives
            # When TTS is actively playing, require at least 0.70 overlap
            if tts_active:
                req_overlap = max(0.70, overlap_threshold)
            else:
                req_overlap = 0.80

            req_matches = 3 if not is_short_command else 2
            max_allowed_novel = 0 if is_short_command else 1

            if matches >= req_matches and overlap_ratio >= req_overlap and len(novel_tokens) <= max_allowed_novel:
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
        for spoken_norm, _, _, _, _ in self._spoken_history:
            if norm_input in spoken_norm:
                return True
        return False

    def _purge_expired(self, now: float) -> None:
        """Remove entries older than echo_window_seconds."""
        while self._spoken_history and (now - self._spoken_history[0][4]) > self.echo_window_seconds:
            self._spoken_history.popleft()

    def clear(self) -> None:
        """Clear all registered speech history."""
        self._spoken_history.clear()


# Global Singleton
echo_filter = AcousticEchoFilter()
