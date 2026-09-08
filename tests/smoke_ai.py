"""Run against the public whisper.cpp samples/jfk.wav fixture."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import QCoreApplication
from ai_subtitle import AiTaskThread

app = QCoreApplication([])
lyrics = [
    "And so, my fellow Americans:",
    "ask not what your country can do for you.",
    "Ask what you can do for your country.",
]
task = AiTaskThread("align", "base", Path("verification/jfk.wav"), language_code="en", lyrics=lyrics)
results, failures = [], []
task.finished_align.connect(lambda rows, review: results.append((rows, review)))
task.failed.connect(failures.append)
task.run()
assert not failures, failures
assert results, "No alignment result"
rows, review = results[0]
assert [row[0] for row in rows] == lyrics
assert all(start is not None and end > start for _, start, end in rows), rows
print(repr(rows))
print("review:", review)
print("Real base model alignment OK")
