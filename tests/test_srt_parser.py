import unittest

from main import fill_missing_timings, parse_srt, path_with_extension


class SrtParserTests(unittest.TestCase):
    def test_standard_srt_with_bom_and_multiline_text(self):
        text = "\ufeff1\r\n00:00:01,250 --> 00:00:03,500\r\n첫 번째 줄\r\nsecond line\r\n\r\n"
        lyrics, starts, ends = parse_srt(text)
        self.assertEqual(lyrics, ["첫 번째 줄 second line"])
        self.assertEqual(starts, [1250])
        self.assertEqual(ends, [3500])

    def test_srt_without_blank_lines_and_with_cue_settings(self):
        text = (
            "1\n00:00:01.000 --> 00:00:02.000 position:50%\nHello\n"
            "2\n00:00:02,500 --> 00:00:04,000\nWorld\n"
        )
        lyrics, starts, ends = parse_srt(text)
        self.assertEqual(lyrics, ["Hello", "World"])
        self.assertEqual(starts, [1000, 2500])
        self.assertEqual(ends, [2000, 4000])

    def test_invalid_cues_are_skipped(self):
        text = "1\n00:00:03,000 --> 00:00:02,000\nWrong\n\n2\nnot a time\nText"
        self.assertEqual(parse_srt(text), ([], [], []))

    def test_required_extension_is_replaced_or_added(self):
        self.assertEqual(path_with_extension("lyrics", ".srt").name, "lyrics.srt")
        self.assertEqual(path_with_extension("lyrics.txt", ".srt").name, "lyrics.srt")
        self.assertEqual(path_with_extension("lyrics.SRT", ".srt").name, "lyrics.SRT")

    def test_missing_timing_is_distributed_between_neighbors(self):
        starts, ends = fill_missing_timings(
            [1000, None, None, 10000], [3000, None, None, 13000], 15000
        )
        self.assertEqual(starts, [1000, 3000, 6500, 10000])
        self.assertEqual(ends, [3000, 6500, 10000, 13000])

    def test_leading_and_trailing_missing_timings_use_media_bounds(self):
        starts, ends = fill_missing_timings(
            [None, 4000, None, None], [None, 7000, None, None], 13000
        )
        self.assertEqual(starts, [0, 4000, 7000, 10000])
        self.assertEqual(ends, [4000, 7000, 10000, 13000])


if __name__ == "__main__":
    unittest.main()
