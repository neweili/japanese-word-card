from __future__ import annotations

import argparse
import csv
import html
import re
import urllib.request
from collections import Counter
from pathlib import Path


DEFAULT_SOURCE = (
    "https://raw.githubusercontent.com/5mdld/anki-jlpt-decks/"
    "main/deck-source/notes.csv"
)
LEVELS = ("N5", "N4", "N3", "N2")
KANA_ONLY = re.compile(r"^[ぁ-ゖァ-ヶー・〜～、。！？!? ]+$")
LEVEL_PATTERN = re.compile(r"::\d-(N[2345])(?:::|\s)")
FIELDS = ("japanese", "reading", "meaning", "example", "example_cn", "level")


def clean_html(value: str) -> str:
    value = re.sub(r"<br\s*/?>", " ", value, flags=re.IGNORECASE)
    value = re.sub(r"<[^>]+>", "", value)
    return html.unescape(value).replace("\ufeff", "").strip()


def normalize_kana(value: str) -> str:
    characters = []
    for character in value:
        code = ord(character)
        if 0x30A1 <= code <= 0x30F6:
            characters.append(chr(code - 0x60))
        else:
            characters.append(character)
    return "".join(characters)


def word_key(word: dict[str, str]) -> tuple[str, str]:
    return (
        word["japanese"].strip(),
        normalize_kana(word["reading"].strip()),
    )


def read_source(source: str | Path) -> str:
    source_text = str(source)
    if source_text.startswith(("http://", "https://")):
        request = urllib.request.Request(
            source_text,
            headers={"User-Agent": "JapaneseWordCard/1.0"},
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read().decode("utf-8-sig")
    return Path(source_text).read_text(encoding="utf-8-sig")


def read_jlpt_words(source: str | Path) -> list[dict[str, str]]:
    words: list[dict[str, str]] = []
    for line in read_source(source).splitlines():
        if line.startswith("#"):
            continue
        columns = line.split("\t")
        if len(columns) < 15:
            continue
        match = LEVEL_PATTERN.search(columns[1] + " ")
        if not match:
            continue

        japanese = clean_html(columns[3])
        reading = clean_html(columns[6])
        meaning = clean_html(columns[7])
        example = clean_html(columns[12])
        example_cn = clean_html(columns[14])
        if not all((japanese, reading, meaning, example, example_cn)):
            continue

        if not KANA_ONLY.fullmatch(reading):
            reading = japanese

        words.append(
            {
                "japanese": japanese,
                "reading": reading,
                "meaning": meaning,
                "example": example,
                "example_cn": example_cn,
                "level": match.group(1),
            }
        )
    return words


def read_existing(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            if not row.get("japanese") or not row.get("meaning"):
                continue
            rows.append(
                {
                    field: (row.get(field) or "").strip()
                    for field in FIELDS
                }
            )
        return rows


def merge_words(
    jlpt_words: list[dict[str, str]],
    existing_words: list[dict[str, str]],
) -> list[dict[str, str]]:
    merged: list[dict[str, str]] = []
    seen_entries: set[tuple[str, str, str]] = set()
    source_keys = {word_key(word) for word in jlpt_words}

    for level in LEVELS:
        for word in jlpt_words:
            if word["level"] != level:
                continue
            entry_key = (
                word["japanese"],
                normalize_kana(word["reading"]),
                word["meaning"],
            )
            if entry_key not in seen_entries:
                seen_entries.add(entry_key)
                merged.append(word)

    for word in existing_words:
        key = word_key(word)
        if key not in source_keys:
            merged.append(word)
    return merged


def write_words(path: Path, words: list[dict[str, str]]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(words)
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="把 JLPT N5–N2 词条合并到 words.csv。"
    )
    parser.add_argument("--source", default=DEFAULT_SOURCE)
    parser.add_argument("--existing", default="words.csv")
    parser.add_argument("--output", default="words.csv")
    args = parser.parse_args()

    source_words = read_jlpt_words(args.source)
    existing_path = Path(args.existing)
    existing_words = read_existing(existing_path)
    merged = merge_words(source_words, existing_words)
    write_words(Path(args.output), merged)

    source_counts = Counter(word["level"] for word in source_words)
    merged_counts = Counter(word["level"] for word in merged)
    print("JLPT 源词条：", ", ".join(f"{level}={source_counts[level]}" for level in LEVELS))
    print("合并后词条：", len(merged))
    print(
        "分级统计：",
        ", ".join(f"{level}={merged_counts[level]}" for level in LEVELS),
        f"补充={merged_counts['']}",
    )


if __name__ == "__main__":
    main()
