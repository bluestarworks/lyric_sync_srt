import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ai_subtitle


class ModelSettingsTests(unittest.TestCase):
    def test_selected_model_and_each_download_folder_persist(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            settings = root / "settings.json"
            medium_dir = root / "medium"
            small_dir = root / "small"
            medium_dir.mkdir()
            small_dir.mkdir()
            (medium_dir / ai_subtitle.model_file_name("medium")).write_bytes(b"model")
            (small_dir / ai_subtitle.model_file_name("small")).write_bytes(b"model")

            with patch.object(ai_subtitle, "settings_path", return_value=settings):
                self.assertEqual(ai_subtitle.selected_model_name(), "base")
                ai_subtitle.set_selected_model_name("medium")
                ai_subtitle.set_saved_model_dir("medium", medium_dir)
                ai_subtitle.set_saved_model_dir("small", small_dir)

                self.assertEqual(ai_subtitle.selected_model_name(), "medium")
                self.assertEqual(ai_subtitle.find_model_path("medium"), medium_dir / "ggml-medium.bin")
                self.assertEqual(ai_subtitle.find_model_path("small"), small_dir / "ggml-small.bin")

    def test_invalid_saved_values_fall_back_safely(self):
        with tempfile.TemporaryDirectory() as temporary:
            settings = Path(temporary) / "settings.json"
            settings.write_text('{"selected_model":"unknown","model_dirs":42}', encoding="utf-8")
            with patch.object(ai_subtitle, "settings_path", return_value=settings):
                self.assertEqual(ai_subtitle.selected_model_name(), "base")
                self.assertIsNone(ai_subtitle.saved_model_dir("small"))


if __name__ == "__main__":
    unittest.main()
