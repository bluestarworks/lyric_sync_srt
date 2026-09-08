"""Verify available-model icons, location display, and selection persistence."""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ai_subtitle
from PySide6.QtWidgets import QApplication


app = QApplication([])
with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    settings = root / "settings.json"
    medium_dir = root / "downloaded-models"
    medium_dir.mkdir()
    (medium_dir / ai_subtitle.model_file_name("medium")).write_bytes(b"model")

    with patch.object(ai_subtitle, "settings_path", return_value=settings):
        ai_subtitle.set_saved_model_dir("medium", medium_dir)
        ai_subtitle.set_selected_model_name("medium")

        import main

        window = main.SyncWindow()
        window.ai_bootstrap_done = True
        assert window.current_ai_model() == "medium"
        medium_index = window.ai_model_combo.findData("medium")
        small_index = window.ai_model_combo.findData("small")
        assert not window.ai_model_combo.itemIcon(medium_index).isNull()
        assert window.ai_model_combo.itemIcon(small_index).isNull()
        assert str(medium_dir) in window.ai_model_location_label.text()

        window.ai_model_combo.setCurrentIndex(small_index)
        assert ai_subtitle.selected_model_name() == "small"
        assert window.t("ai_model_missing") in window.ai_model_location_label.text()
        window.close()

        reopened = main.SyncWindow()
        reopened.ai_bootstrap_done = True
        assert reopened.current_ai_model() == "small"
        reopened.close()

print("Model check icon, location and persisted selection checks OK")
