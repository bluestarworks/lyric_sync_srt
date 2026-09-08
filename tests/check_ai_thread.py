"""Check queued worker delivery, responsive event loop, and cancellation."""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox
from main import SyncWindow

app = QApplication([])
w = SyncWindow()
w.ai_bootstrap_done = True
w.media_path = Path("verification/jfk.wav")
text = "And so, my fellow Americans:\nask not what your country can do for you.\nAsk what you can do for your country."
w.lyrics_edit.setPlainText(text)
w.ai_language_combo.setCurrentIndex(w.ai_language_combo.findData("en"))
QMessageBox.question = lambda *args, **kwargs: QMessageBox.Yes
errors = []
QMessageBox.warning = lambda *args, **kwargs: errors.append(args[2])
ticks = []
timer = QTimer()
timer.timeout.connect(lambda: ticks.append(1))
timer.start(100)
w.start_ai_task("align", "base")
worker = w.ai_task_thread
worker.finished.connect(app.quit)
app.exec()
assert not errors, errors
assert len(ticks) >= 3, "AI inference blocked the UI event loop"
assert w.lyrics_edit.toPlainText() == text
assert all(start is not None for start in w.starts)
assert not w.ai_active
original = (w.lyrics.copy(), w.starts.copy(), w.ends.copy())
w.start_ai_task("align", "base")
worker = w.ai_task_thread
QTimer.singleShot(10, w.cancel_ai_task)
worker.finished.connect(app.quit)
app.exec()
assert (w.lyrics, w.starts, w.ends) == original
assert not w.ai_active
assert w.ai_status_label.text() == w.t("ai_cancelled")
print("Queued AI result, responsive UI and cancellation preserve-data checks OK")
w.close()
