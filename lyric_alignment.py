"""Match supplied lyric lines to whisper.cpp's timestamped recognition output."""

import re
import unicodedata
from difflib import SequenceMatcher


class AlignmentError(ValueError):
    pass


def normalized(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def align_lyrics(lines: list[str], segments: list[tuple[str, int, int]], duration_ms: int):
    """Return original lines and conservative, ordered times; unmatched lines stay untimed.

    Character matching supports mixed scripts and languages without word boundaries.
    This is transcript-assisted alignment, not an acoustic forced-alignment model.
    """
    reference_parts = [normalized(line) for line in lines]
    reference = "".join(reference_parts)
    if not reference:
        raise AlignmentError("ai_no_lyrics")
    if len(reference) > 30000:
        raise AlignmentError("ai_lyrics_too_long")

    recognized, times = [], []
    previous = 0
    for text, start, end in segments:
        # Non-speech captions must never become lyric anchors.
        text = re.sub(r"\[[^\]]*\]|\([^)]*\)|<\|.*?\|>", "", text)
        chars = normalized(text)
        start, end = max(previous, start, 0), min(duration_ms, end)
        if not chars or end <= start:
            continue
        recognized.append(chars)
        width = (end - start) / len(chars)
        times.extend((int(start + i * width), int(start + (i + 1) * width)) for i in range(len(chars)))
        previous = end

    transcript = "".join(recognized)
    if not transcript:
        raise AlignmentError("ai_alignment_failed")
    matches = {}
    for block in SequenceMatcher(None, reference, transcript, autojunk=False).get_matching_blocks():
        # Discard isolated coincidences in long texts.
        if block.size < 2 and len(reference) > 4:
            continue
        for offset in range(block.size):
            matches[block.a + offset] = block.b + offset
    if len(matches) / len(reference) < 0.30:
        raise AlignmentError("ai_alignment_failed")

    rows, review = [], []
    offset = 0
    last_end = 0
    for row, (line, chars) in enumerate(zip(lines, reference_parts)):
        anchors = [matches[i] for i in range(offset, offset + len(chars)) if i in matches]
        coverage = len(anchors) / max(1, len(chars))
        offset += len(chars)
        if not anchors or coverage < 0.50:
            rows.append((line, None, None))
            review.append(row)
            continue
        start = max(last_end, times[anchors[0]][0])
        end = min(duration_ms, times[anchors[-1]][1])
        if end <= start:
            rows.append((line, None, None))
            review.append(row)
            continue
        rows.append((line, start, end))
        last_end = end
        if coverage < 0.85:
            review.append(row)
    if not any(start is not None for _, start, _ in rows):
        raise AlignmentError("ai_alignment_failed")
    return rows, review
