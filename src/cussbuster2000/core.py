from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re


PROFANE_WORDS = [
    "ass",
    "bitch",
    "shit",
    "bullshit",
    "fuck",
    "whore",
    "cunt",
    "niger",
    "dick",
    "penis",
    "porn",
    "sex",
    "vagina",
    "damn",
    "hell",
    "bastard",
    "piss",
    "motherfucker",
    "cock",
    "slut",
    "hoe",
    "goddamn",
    "oh my God",
    "God Damn",
    "Universe",
    "Drugs",
    "Yoga",
    "Astrology",
    "Magic",
    "Goddess",
    "Crystals",
    "Dios mio",
    "pinche",
    "cabron",
    "chinga",
    "Joder",
    "Mierda",
    "Pendejo",
    "Gilipollas",
    "Cono",
    "Higo de puta",
    "Me cago en",
    "Chingar",
    "Verga",
    "Puto",
    "Joto",
    "Jota",
    "Mayate",
    "Chingada",
    "Culero",
    "puta",
    "Chingasos",
    "Bicho",
]

MASK_CHAR = "*"
TIMECODE_PATTERN = re.compile(r"(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2}[,\.]\d{3})")
PROFANE_PATTERN = re.compile(r"\b(?:" + "|".join(map(re.escape, PROFANE_WORDS)) + r")\b", flags=re.IGNORECASE)
SETTINGS_PATH = Path.home() / ".cussbuster2000-settings.json"


@dataclass
class SubtitleEntry:
    start: str
    end: str
    text: str


@dataclass
class Match:
    matched_text: str
    normalized_key: str
    timecode: str
    context: str
    full_text: str


def mask_word(word: str) -> str:
    if len(word) <= 1:
        return MASK_CHAR
    return word[0] + MASK_CHAR * (len(word) - 1)


def normalize_token(token: str) -> str:
    return re.sub(r"^\W+|\W+$", "", token).lower()


def mask_token(token: str) -> str:
    match = re.match(r"^(\W*)(.*?)(\W*)$", token)
    if not match:
        return token
    prefix, core, suffix = match.groups()
    if not core:
        return token
    return f"{prefix}{mask_word(core)}{suffix}"


def load_subtitle(content: str) -> list[SubtitleEntry]:
    entries: list[SubtitleEntry] = []
    blocks = re.split(r"\r?\n\r?\n", content.strip())
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        if lines[0].startswith("WEBVTT"):
            lines = lines[1:]
            if not lines:
                continue

        time_line = None
        text_lines: list[str] = []
        for line in lines:
            if time_line is None and TIMECODE_PATTERN.match(line):
                time_line = line
            elif time_line is not None:
                text_lines.append(line)
        if not time_line or not text_lines:
            continue

        start, end = TIMECODE_PATTERN.match(time_line).groups()
        entries.append(SubtitleEntry(start=start, end=end, text=" ".join(text_lines)))
    return entries


def parse_word_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    parts = re.split(r"[\n,]+", raw)
    cleaned = [part.strip() for part in parts if part.strip()]
    unique: list[str] = []
    seen: set[str] = set()
    for word in cleaned:
        key = word.lower()
        if key not in seen:
            seen.add(key)
            unique.append(word)
    return unique


def load_saved_word_settings() -> tuple[list[str], list[str]]:
    if not SETTINGS_PATH.exists():
        return [], []
    try:
        payload = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return [], []
    custom_words = parse_word_list(",".join(payload.get("custom_words", [])))
    allowed_words = parse_word_list(",".join(payload.get("allowed_words", [])))
    return custom_words, allowed_words


def save_word_settings(custom_words: list[str], allowed_words: list[str]) -> None:
    payload = {
        "custom_words": custom_words,
        "allowed_words": allowed_words,
    }
    SETTINGS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def build_profane_pattern(
    extra_words: list[str] | None = None,
    allowed_words: list[str] | None = None,
) -> re.Pattern[str]:
    merged: list[str] = []
    seen: set[str] = set()
    for word in [*PROFANE_WORDS, *(extra_words or [])]:
        key = word.lower()
        if key not in seen:
            seen.add(key)
            merged.append(word)

    blocked = {word.lower() for word in allowed_words or []}
    filtered = [word for word in merged if word.lower() not in blocked]
    if not filtered:
        return re.compile(r"$^")
    return re.compile(r"\b(?:" + "|".join(map(re.escape, filtered)) + r")\b", flags=re.IGNORECASE)


def build_context(text: str, word: str) -> str:
    words = text.split()
    lowered = [normalize_token(token) for token in words]
    try:
        index = lowered.index(word.lower())
    except ValueError:
        return text

    start_index = max(0, index - 3)
    end_index = min(len(words), index + 4)
    context_words = words[start_index:end_index]
    context_index = index - start_index
    if 0 <= context_index < len(context_words):
        context_words[context_index] = mask_token(words[index])
    return " ".join(context_words)


def scan_entries(
    entries: list[SubtitleEntry],
    extra_words: list[str] | None = None,
    allowed_words: list[str] | None = None,
) -> list[Match]:
    pattern = build_profane_pattern(extra_words, allowed_words)
    matches: list[Match] = []
    for entry in entries:
        for found in pattern.finditer(entry.text):
            word = found.group(0)
            matches.append(
                Match(
                    matched_text=word,
                    normalized_key=word.lower(),
                    timecode=entry.start,
                    context=build_context(entry.text, word),
                    full_text=entry.text,
                )
            )
    return matches


def build_text_report(source_name: str, matches: list[Match]) -> str:
    if not matches:
        return f"No flagged language detected in {source_name}."

    lines = [f"Flagged language report for: {source_name}", ""]
    for match in matches:
        lines.append(f"{mask_word(match.matched_text)} at {match.timecode} | context: ...{match.context}...")
    return "\n".join(lines)


def scan_content(
    content: str,
    source_name: str = "subtitle file",
    extra_words: list[str] | None = None,
    allowed_words: list[str] | None = None,
) -> tuple[list[SubtitleEntry], list[Match], str]:
    entries = load_subtitle(content)
    matches = scan_entries(entries, extra_words=extra_words, allowed_words=allowed_words)
    report = build_text_report(source_name, matches)
    return entries, matches, report


def scan_file(
    path: str | Path,
    extra_words: list[str] | None = None,
    allowed_words: list[str] | None = None,
) -> tuple[list[SubtitleEntry], list[Match], str]:
    source = Path(path)
    content = source.read_text(encoding="utf-8", errors="ignore")
    return scan_content(content, source.name, extra_words=extra_words, allowed_words=allowed_words)
