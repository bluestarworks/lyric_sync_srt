"""Exercise the actual Qt widgets offscreen at several sizes and languages."""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import QPoint
from PySide6.QtGui import QFontDatabase
from main import SyncWindow, FEATURE_AI

app = QApplication([])
app.setStyle("Fusion")
for name in ["malgun.ttf", "malgunbd.ttf", "meiryo.ttc", "msyh.ttc"]:
    path = Path("C:/Windows/Fonts") / name
    if path.exists():
        QFontDatabase.addApplicationFont(str(path))
w = SyncWindow()
w.ai_bootstrap_done = True
lines = ["어두운 밤이 지나면", "Hello, we will meet again", "새로운 아침이 밝아와"]
w.lyrics = lines.copy()
w.starts, w.ends = [1000, 4000, 8000], [3500, 7000, 11000]
w.sync_lyrics_edit_from_rows()
w.refresh_table()
w.show()
app.processEvents()
expected_ai_titles = {
    "ko": "AI 자막·가사 SRT 변환기",
    "en": "AI Subtitle & Lyrics SRT Converter",
    "ja": "AI字幕・歌詞 SRT変換ツール",
    "es": "Conversor SRT de subtítulos y letras con IA",
    "zh": "AI 字幕与歌词 SRT 转换器",
}
for lang in ["ko", "en", "ja", "es", "zh"]:
    w.current_language = lang
    w.apply_language()
    if FEATURE_AI:
        assert w.windowTitle() == expected_ai_titles[lang]
        assert w.title_label.text() == expected_ai_titles[lang]
    for width, height in [(1280, 900), (1200, 720)]:
        w.resize(width, height)
        app.processEvents()
        assert w.width() == width, (lang, width, w.width())
        assert w.height() == height, (lang, height, w.height())
        assert w.media_surface.geometry().bottom() < w.file_label.geometry().top(), (lang, "filename overlap")
        assert w.file_label.geometry().bottom() < w.live_lyric_label.geometry().top(), (lang, "subtitle overlap")
        buttons = [w.open_button, w.import_srt_button, w.save_button, w.import_lyrics_button,
                   w.save_lyrics_button, w.apply_lyrics_button, w.auto_align_button, w.language_button]
        if FEATURE_AI:
            buttons += [w.ai_download_button, w.ai_generate_button, w.ai_align_button, w.ai_cancel_button]
        for button in buttons:
            assert button.isVisible(), button.text()
            available = button.width() - 24 - (20 if not button.icon().isNull() else 0)
            assert button.fontMetrics().horizontalAdvance(button.text()) <= available + 4, (lang, button.text(), button.width())
            button_left = button.mapTo(w.centralWidget(), QPoint(0, 0)).x()
            button_right = button_left + button.width() - 1
            assert button_left >= 18 and button_right <= w.centralWidget().width() - 18, (lang, button.text(), button.geometry())
        if FEATURE_AI:
            top_controls = [w.save_button, w.ai_language_label, w.ai_language_combo, w.ai_model_label,
                            w.ai_model_combo, w.ai_download_button]
            top_y = w.save_button.geometry().center().y()
            assert all(abs(widget.geometry().center().y() - top_y) <= 2 for widget in top_controls), lang
        w.grab().save(f"verification/ai_{lang}_{width}.png")
w.current_language = "ko"
w.apply_language()
if FEATURE_AI:
    w.on_ai_align_complete([(lines[0], 1000, 3500), (lines[1], None, None), (lines[2], 8000, 11000)], [1])
    w.refresh_table()
    assert "*" in w.table.item(1, 0).text()
    assert w.lyrics_edit.toPlainText().splitlines() == lines
    lyrics_before = w.lyrics.copy()
    w.auto_align_timings()
    assert w.lyrics == lyrics_before
    assert w.lyrics_edit.toPlainText().splitlines() == lines
    assert [w.table.item(row, 1).text() for row in range(w.table.rowCount())] == lines
    assert "*" in w.table.item(1, 0).text()
    assert w.starts == [1000, 3500, 8000]
    assert w.ends == [3500, 8000, 11000]
    w.on_ai_align_complete([(lines[0], 1000, 3500), (lines[1], 4000, 7000), (lines[2], 8000, 11000)], [])
    QMessageBox.question = lambda *args, **kwargs: QMessageBox.StandardButton.Ok
    w.confirm_auto_align_timings()
    assert w.lyrics == lyrics_before
    assert w.starts == [1000, 3500, 7000]
    assert w.ends == [3500, 7000, 11000]
    assert w.lyrics_edit.toPlainText().splitlines() == lines
    srt = w.build_srt()
    assert all(line in srt for line in lines)
    before = w.starts.copy()
    w.set_ai_busy(True)
    w.mark_current_line()
    assert before == w.starts
    assert w.lyrics_edit.isReadOnly()
    assert not w.open_button.isEnabled()
    w.set_ai_busy(False)
    assert w.open_button.isEnabled() and not w.lyrics_edit.isReadOnly()
w.delete_lyric(1)
assert w.lyrics_edit.toPlainText().splitlines() == [lines[0], lines[2]]
assert len(w.starts) == len(w.ends) == 2
before = w.main_splitter.sizes()
w.main_splitter.setSizes([before[0] + 60, before[1] - 60])
app.processEvents()
assert w.main_splitter.sizes() != before
print("UI language, size, edit, busy state and splitter checks OK AI")
w.close()
