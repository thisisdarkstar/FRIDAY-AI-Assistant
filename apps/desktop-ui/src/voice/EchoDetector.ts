import { EchoEvaluation } from './types';

interface SpokenEntry {
  text: string;
  tokens: string[];
  tokenSet: Set<string>;
  bigrams: Set<string>;
  timestamp: number;
}

const STOP_WORDS = new Set([
  'a', 'an', 'the', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'of', 'is', 'it', 'my', 'your', 'i'
]);

const ACTION_WORDS = new Set([
  'open', 'play', 'stop', 'cancel', 'pause', 'resume', 'mute', 'unmute', 'close',
  'what', 'how', 'who', 'time', 'send', 'message', 'proceed', 'confirm', 'launch',
  'search', 'check', 'tell', 'read', 'decrease', 'increase', 'lower', 'raise',
  'scroll', 'move', 'minimize', 'maximize', 'snap', 'yes', 'no'
]);

const CONFIRMATION_RE =
  /^(?:(?:yes|yeah|yep|yup|no|nope)(?:\s+(?:yes|yeah|yep|yup|no|nope|please))?|confirm|proceed|do it|go ahead|cancel|abort|never\s*mind|ok|okay|ok yes|yes please)$/;

function isConfirmationPromptText(normText: string): boolean {
  return (
    normText.includes('say yes to confirm') ||
    normText.includes('are you sure you want me to proceed') ||
    normText.includes('to confirm or no to cancel')
  );
}

export class EchoDetector {
  private spokenHistory: SpokenEntry[] = [];
  private activeTtsChunk: string = '';
  private lastTtsEndTime: number = 0;

  public setActiveTtsChunk(chunk: string): void {
    this.activeTtsChunk = (chunk || '').toLowerCase().trim();
  }

  public notifyTtsFinished(): void {
    this.lastTtsEndTime = Date.now();
    this.activeTtsChunk = '';
  }

  public registerSpokenText(text: string): void {
    if (!text || !text.trim()) return;
    const raw = text.trim();
    const norm = this.normalize(raw);
    if (!norm) return;

    const now = Date.now();
    const tokens = this.getMeaningfulTokens(norm);
    const tokenSet = new Set(tokens);
    const bigrams = this.extractBigrams(tokens);

    this.spokenHistory.push({
      text: norm,
      tokens,
      tokenSet,
      bigrams,
      timestamp: now,
    });

    // Also register sentences individually
    const sentences = raw.split(/[.!?:\n]+/).map((s) => s.trim()).filter((s) => s.length > 5);
    for (const s of sentences) {
      const sNorm = this.normalize(s);
      if (sNorm.length > 5) {
        const sTokens = this.getMeaningfulTokens(sNorm);
        this.spokenHistory.push({
          text: sNorm,
          tokens: sTokens,
          tokenSet: new Set(sTokens),
          bigrams: this.extractBigrams(sTokens),
          timestamp: now,
        });
      }
    }

    this.purgeExpired(now);
  }

  public evaluate(transcript: string, isTtsPlaying: boolean = false): EchoEvaluation {
    if (!transcript || !transcript.trim()) {
      return { isEcho: false, reason: 'empty', confidence: 0 };
    }

    let norm = this.normalize(transcript);
    if (!norm) {
      return { isEcho: false, reason: 'normalized_empty', confidence: 0 };
    }

    // Wake word override: intentional addressing of assistant is never echo
    const wakePrefixes = ['friday', 'hey friday', 'hi friday', 'ok friday', 'okay friday'];
    for (const wp of wakePrefixes) {
      if (norm.startsWith(wp)) {
        const rem = norm.slice(wp.length).trim();
        if (rem.length > 3) {
          norm = rem;
        } else {
          return { isEcho: false, reason: 'wake_prefix', confidence: 0 };
        }
      }
    }

    // Confirmation/denial replies (e.g. "Yes", "Yes, yes", "Proceed", "No") must never be silenced
    // by prompt bleed like "Say yes to confirm or no to cancel".
    if (CONFIRMATION_RE.test(norm)) {
      return { isEcho: false, reason: 'explicit_confirmation_reply', confidence: 0 };
    }

    const now = Date.now();
    this.purgeExpired(now);

    // Physical Echo Gate: If speakers are silent and have been silent for > 2.5 seconds,
    // acoustic echo is physically impossible. Never drop user commands when Friday is silent!
    const isRecentlySpoken = now - this.lastTtsEndTime < 2500;
    if (!isTtsPlaying && !isRecentlySpoken) {
      return { isEcho: false, reason: 'speaker_silent', confidence: 0 };
    }

    const inputTokens = this.getMeaningfulTokens(norm);
    if (inputTokens.length === 0) {
      return { isEcho: false, reason: 'no_tokens', confidence: 0 };
    }
    const uniqueInputTokens = Array.from(new Set(inputTokens));
    const inputIsPromptEcho =
      isConfirmationPromptText(norm) || norm.includes('are you sure you want');

    // Short-command shield: Protect quick user commands (e.g. "open youtube", "send whatsapp message", "stop")
    const isShortCommand = uniqueInputTokens.length <= 3;
    if (isShortCommand && uniqueInputTokens.some((t) => ACTION_WORDS.has(t))) {
      // Only suppress short commands if matching active TTS chunk right now or verbatim non-prompt speech within 4s
      if (isTtsPlaying && this.activeTtsChunk) {
        const activeNorm = this.normalize(this.activeTtsChunk);
        if (
          activeNorm &&
          norm.length >= 12 &&
          !(isConfirmationPromptText(activeNorm) && !inputIsPromptEcho) &&
          activeNorm.includes(norm)
        ) {
          return { isEcho: true, reason: 'exact_short_substring', confidence: 0.95 };
        }
      }
      for (const entry of this.spokenHistory) {
        if (
          now - entry.timestamp < 4000 &&
          norm.length >= 12 &&
          !(isConfirmationPromptText(entry.text) && !inputIsPromptEcho) &&
          entry.text.includes(norm)
        ) {
          return { isEcho: true, reason: 'exact_short_substring', confidence: 0.95 };
        }
      }
      return { isEcho: false, reason: 'short_command_shield', confidence: 0 };
    }

    const inputTokenSet = new Set(uniqueInputTokens);
    const inputBigrams = this.extractBigrams(inputTokens);

    // 1. Check against active TTS chunk playing right now
    if (isTtsPlaying && this.activeTtsChunk) {
      const activeNorm = this.normalize(this.activeTtsChunk);
      if (
        activeNorm &&
        norm.length >= 6 &&
        !(isConfirmationPromptText(activeNorm) && !inputIsPromptEcho) &&
        activeNorm.includes(norm)
      ) {
        return { isEcho: true, reason: 'active_tts_chunk_match', confidence: 0.98 };
      }
    }

    // 2. Check spoken history entries
    for (const entry of this.spokenHistory) {
      if (isConfirmationPromptText(entry.text) && !inputIsPromptEcho) {
        continue;
      }

      // Substring check
      if (norm.length >= 8 && entry.text.includes(norm)) {
        return { isEcho: true, reason: 'history_substring', confidence: 0.9 };
      }

      // Bigram alignment
      if (inputBigrams.size > 0 && entry.bigrams.size > 0) {
        let bigramMatches = 0;
        for (const bg of inputBigrams) {
          if (entry.bigrams.has(bg)) bigramMatches++;
        }
        if (bigramMatches >= 2 || (inputBigrams.size === 1 && bigramMatches === 1 && !isShortCommand)) {
          return { isEcho: true, reason: 'bigram_overlap', confidence: 0.85 };
        }
      }

      // Token overlap + Stem/Phonetic alignment over deduplicated tokens
      let tokenMatches = 0;
      for (const t of uniqueInputTokens) {
        if (entry.tokenSet.has(t)) {
          tokenMatches++;
        } else {
          // Check phonetic/stem overlap
          for (const et of entry.tokenSet) {
            if (this.stemsMatch(t, et)) {
              tokenMatches++;
              break;
            }
          }
        }
      }

      const ratio = tokenMatches / uniqueInputTokens.length;
      const hasActionWord = uniqueInputTokens.some((t) => ACTION_WORDS.has(t));
      const minMatches = isShortCommand || !hasActionWord ? 2 : 3;
      const threshold = isShortCommand ? 0.50 : (!hasActionWord ? 0.48 : 0.38);

      if (tokenMatches >= minMatches && ratio >= threshold) {
        return { isEcho: true, reason: 'token_overlap', confidence: ratio };
      }
    }

    return { isEcho: false, reason: 'no_match', confidence: 0 };
  }

  private normalize(text: string): string {
    return (text || '')
      .toLowerCase()
      .replace(/[^a-z0-9\s]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  }

  private getMeaningfulTokens(normText: string): string[] {
    return normText.split(' ').filter((w) => w.length > 1 && !STOP_WORDS.has(w));
  }

  private extractBigrams(tokens: string[]): Set<string> {
    const bigrams = new Set<string>();
    if (tokens.length < 2) return bigrams;
    for (let i = 0; i < tokens.length - 1; i++) {
      bigrams.add(`${tokens[i]} ${tokens[i + 1]}`);
    }
    return bigrams;
  }

  private stemsMatch(w1: string, w2: string): boolean {
    if (w1 === w2) return true;
    const minLen = Math.min(w1.length, w2.length);
    if (minLen >= 4 && w1.slice(0, 4) === w2.slice(0, 4)) {
      let common = 0;
      for (let i = 0; i < minLen; i++) {
        if (w1[i] === w2[i]) common++;
        else break;
      }
      return common >= 4 && Math.abs(w1.length - w2.length) <= 3;
    }
    return false;
  }

  private purgeExpired(now: number): void {
    // Keep 45 seconds of speech history
    this.spokenHistory = this.spokenHistory.filter((entry) => now - entry.timestamp < 45000);
  }
}

export const echoDetector = new EchoDetector();
