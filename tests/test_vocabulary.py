from __future__ import annotations

import csv
import unittest
from collections import Counter
from pathlib import Path

import japanese_word_card as card


ROOT = Path(__file__).resolve().parents[1]
WORDS_PATH = ROOT / "words.csv"


class VocabularyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with WORDS_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
            cls.words = list(csv.DictReader(handle))

    def test_vocabulary_is_complete_and_deduplicated(self) -> None:
        self.assertEqual(len(self.words), 6610)
        counts = Counter(row["level"] or "补充" for row in self.words)
        self.assertEqual(
            counts,
            {"N5": 807, "N4": 757, "N3": 1818, "N2": 3214, "补充": 14},
        )
        entries = {
            (
                row["japanese"],
                card.normalize_kana(row["reading"]),
                row["meaning"],
            )
            for row in self.words
        }
        self.assertEqual(len(entries), len(self.words))

    def test_every_card_has_required_content(self) -> None:
        fields = ("japanese", "reading", "meaning", "example", "example_cn")
        for line_number, row in enumerate(self.words, start=2):
            for field in fields:
                self.assertTrue(
                    row[field].strip(),
                    f"words.csv 第 {line_number} 行的 {field} 为空",
                )

    def test_all_vocabulary_can_be_converted_to_ascii_romaji(self) -> None:
        for row in self.words:
            romaji = card.kana_to_romaji(row["reading"])
            self.assertTrue(romaji)
            self.assertTrue(
                romaji.isascii(),
                f"{row['japanese']} 的罗马音包含非 ASCII 字符：{romaji}",
            )

    def test_common_sound_changes(self) -> None:
        cases = {
            "わたし": "watashi",
            "がっこう": "gakkou",
            "きょう": "kyou",
            "にほん": "nihon",
            "こんにちは": "konnichiha",
            "めーる": "meeru",
            "〜かげつ": "~kagetsu",
        }
        for kana, expected in cases.items():
            with self.subTest(kana=kana):
                self.assertEqual(card.kana_to_romaji(kana), expected)


if __name__ == "__main__":
    unittest.main()
