from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QLabel, QSizePolicy


class ElidedLabel(QLabel):
    """Keep long filenames and translated titles from expanding the window."""

    def __init__(self, text=""):
        super().__init__(text)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setMinimumWidth(0)

    def setText(self, text):
        super().setText(text)
        self.setToolTip(text)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setFont(self.font())
        painter.setPen(self.palette().color(self.foregroundRole()))
        rect = self.contentsRect()
        painter.setClipRect(rect)
        text = self.fontMetrics().elidedText(self.text(), Qt.ElideRight, rect.width())
        painter.drawText(rect, self.alignment(), text)


STYLESHEET = """
QMainWindow, QDialog { background: #f3f5f5; }
QWidget { font-family: 'Malgun Gothic', 'Segoe UI'; font-size: 13px; color: #242c30; }
QLabel { background: transparent; }
QLabel[role='section'] { font-size: 15px; font-weight: 700; color: #253a35; }
QLabel[role='muted'] { color: #65716f; font-size: 12px; }
QLabel[role='recommendation'] { color: #8a5a10; font-size: 12px; font-weight: 600; }
QWidget#header { border-bottom: 1px solid #dce2e0; }
QPushButton { background: #ffffff; border: 1px solid #ccd5d2; border-radius: 5px;
    padding: 7px 12px; min-height: 20px; }
QPushButton:hover { background: #eaf1ee; border-color: #85a298; }
QPushButton:pressed { background: #d7e7df; }
QPushButton:focus, QComboBox:focus, QTextEdit:focus { border: 1px solid #17785a; }
QPushButton[role='primary'] { background: #d9f0e5; border-color: #7eb59e; color: #154f3c; font-weight: 700; }
QPushButton[role='primary']:hover { background: #c4e8d7; }
QPushButton:disabled { background: #edf0ef; color: #959e9a; border-color: #e0e5e2; }
QComboBox { background: white; border: 1px solid #ccd5d2; border-radius: 4px;
    padding: 7px 28px 7px 9px; min-height: 20px; }
QComboBox::drop-down { width: 24px; border: none; }
QComboBox QAbstractItemView { background: white; selection-background-color: #d9f0e5; selection-color: #154f3c; }
QTextEdit, QTableWidget { background: white; border: 1px solid #d9e0dd; border-radius: 4px;
    selection-background-color: #dcefe6; selection-color: #154f3c; }
QTextEdit { padding: 12px; font-size: 14px; }
QTableWidget { alternate-background-color: #f7f9f8; gridline-color: #edf0ee; }
QTableWidget::item { padding: 6px; border-bottom: 1px solid #eef1ef; }
QTableWidget::item:selected { background: #dcefe6; color: #154f3c; }
QHeaderView::section { background: #edf2ef; border: none; border-bottom: 1px solid #d9e0dd;
    padding: 9px 8px; font-weight: 600; color: #58665f; }
QSplitter::handle { background: #d7dfdb; }
QSplitter::handle:hover { background: #7eb59e; }
QSlider::groove:horizontal { height: 4px; background: #d8e0dc; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #288566; border-radius: 2px; }
QSlider::handle:horizontal { background: #ffffff; border: 2px solid #288566;
    width: 10px; height: 10px; margin: -5px 0; border-radius: 6px; }
QProgressBar { background: #e4eae6; border: none; border-radius: 2px; max-height: 4px; }
QProgressBar::chunk { background: #288566; }
QMenu { background: white; border: 1px solid #ccd5d2; padding: 4px; }
QMenu::item { padding: 7px 24px; }
QMenu::item:selected { background: #dcefe6; color: #154f3c; }
QToolTip { background: #253a35; color: white; border: none; padding: 6px; }
"""
