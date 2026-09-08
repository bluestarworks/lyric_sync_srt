"""Exercise SRT/TXT dialogs against real temporary files."""
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from main import SyncWindow, parse_srt


app = QApplication([])
messages = []
QMessageBox.information = lambda *args, **kwargs: messages.append(("info", args[2]))
QMessageBox.warning = lambda *args, **kwargs: messages.append(("warning", args[2]))
QMessageBox.question = lambda *args, **kwargs: QMessageBox.StandardButton.Yes

with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    window = SyncWindow()
    window.lyrics = ["첫 가사", "시간 없는 가사", "Last lyric"]
    window.starts = [1000, None, 5000]
    window.ends = [3000, None, 8000]
    window.sync_lyrics_edit_from_rows()
    window.refresh_table()

    srt_without_extension = root / "exported"
    QFileDialog.getSaveFileName = lambda *args, **kwargs: (str(srt_without_extension), "")
    window.save_srt()
    srt_path = root / "exported.srt"
    assert srt_path.is_file()
    saved_text = srt_path.read_text(encoding="utf-8-sig")
    assert "시간 없는 가사" not in saved_text
    assert "1\n" in saved_text and "2\n" in saved_text and "3\n" not in saved_text
    assert parse_srt(saved_text) == (["첫 가사", "Last lyric"], [1000, 5000], [3000, 8000])

    imported = SyncWindow()
    QFileDialog.getOpenFileName = lambda *args, **kwargs: (str(srt_path), "")
    imported.import_srt()
    assert imported.lyrics == ["첫 가사", "Last lyric"]
    assert imported.starts == [1000, 5000]
    assert imported.ends == [3000, 8000]
    assert imported.lyrics_edit.toPlainText() == "첫 가사\nLast lyric"

    raw_lyrics = "  첫 줄  \n\nSecond line\n"
    imported.lyrics_edit.setPlainText(raw_lyrics)
    txt_without_extension = root / "lyrics-copy"
    QFileDialog.getSaveFileName = lambda *args, **kwargs: (str(txt_without_extension), "")
    imported.save_lyrics_txt()
    txt_path = root / "lyrics-copy.txt"
    assert txt_path.is_file()
    assert txt_path.read_text(encoding="utf-8-sig") == raw_lyrics

    window.close()
    imported.close()

print("SRT save/import round trip, partial save and TXT save checks OK")
