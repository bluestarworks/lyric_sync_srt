import unittest

from lyric_alignment import AlignmentError, align_lyrics


class AlignmentTests(unittest.TestCase):
    def test_mixed_scripts_preserve_input_and_line_boundaries(self):
        lines = ["안녕, Hello!", "世界で会おう", "  Te quiero.  "]
        segments = [("안녕 hello", 1000, 2500), ("世界で会おう", 4000, 5600), ("te quiero", 6000, 7000)]
        rows, review = align_lyrics(lines, segments, 8000)
        self.assertEqual(rows, [(lines[0], 1000, 2500), (lines[1], 4000, 5600), (lines[2], 6000, 7000)])
        self.assertEqual(review, [])

    def test_repeated_chorus_stays_in_order(self):
        lines = ["sing with me", "through the night", "sing with me"]
        segments = [(text, i * 3000, i * 3000 + 2000) for i, text in enumerate(lines)]
        rows, review = align_lyrics(lines, segments, 9000)
        self.assertEqual([row[1] for row in rows], [0, 3000, 6000])
        self.assertFalse(review)

    def test_missing_line_is_not_assigned_invented_timing(self):
        lines = ["hello beautiful world", "zzzzzzzzzzzz", "goodbye my friend"]
        rows, review = align_lyrics(lines, [(lines[0], 2000, 4000), (lines[2], 12000, 14000)], 15000)
        self.assertEqual(rows[1], (lines[1], None, None))
        self.assertIn(1, review)
        self.assertEqual(rows[2][1], 12000)

    def test_music_only_and_wrong_lyrics_fail(self):
        for segments in [[("[Music]", 0, 10000)], [("zzzzz", 1000, 2000)], []]:
            with self.assertRaises(AlignmentError):
                align_lyrics(["Hello my friend"], segments, 10000)

    def test_empty_and_oversized_input(self):
        for lines in [[], ["..."], ["a" * 30001]]:
            with self.assertRaises(AlignmentError):
                align_lyrics(lines, [], 10000)

    def test_segment_times_are_clamped(self):
        rows, _ = align_lyrics(["hello", "world"], [("hello", -500, 1000), ("world", 900, 9000)], 2000)
        self.assertEqual(rows, [("hello", 0, 1000), ("world", 1000, 2000)])


if __name__ == "__main__":
    unittest.main()
