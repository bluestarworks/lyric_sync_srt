import importlib
import re
import sys
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QAction, QColor, QIcon, QKeyEvent, QKeySequence, QPixmap
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLayout,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QSizePolicy,
    QSlider,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from mutagen.id3 import APIC, ID3, ID3NoHeaderError

from app_config import FEATURE_AI, display_title
from ui_theme import ElidedLabel, STYLESHEET

if FEATURE_AI:
    ai_subtitle = importlib.import_module("ai_subtitle")
    AI_TEXTS = ai_subtitle.AI_TEXTS
    AiTaskThread = ai_subtitle.AiTaskThread
    ai_is_model_cached = ai_subtitle.is_model_cached
    ai_preferred_models_dir = ai_subtitle.preferred_models_dir
    ai_find_model_path = ai_subtitle.find_model_path
    ai_selected_model_name = ai_subtitle.selected_model_name
    ai_set_selected_model_name = ai_subtitle.set_selected_model_name
else:
    AI_TEXTS = {}
    AiTaskThread = None

    def ai_is_model_cached(_model_name: str) -> bool:
        return False

    def ai_preferred_models_dir() -> Path | None:
        return None

    def ai_find_model_path(_model_name: str) -> Path | None:
        return None

    def ai_selected_model_name() -> str:
        return "base"

    def ai_set_selected_model_name(_model_name: str) -> None:
        return None


SUPPORTED_MEDIA = "Media files (*.mp3 *.wav *.mp4);;All files (*.*)"
SUPPORTED_SRT = "SubRip subtitle (*.srt);;All files (*.*)"
APP_TITLE = "AI 자막·가사 SRT 변환기"
COL_NUMBER = 0
COL_LYRIC = 1
COL_START = 2
COL_END = 3
LANGUAGE_CHOICES = {
    "한국어": "ko",
    "English": "en",
    "日本語": "ja",
    "Español": "es",
    "中文": "zh",
}
AI_LANGUAGE_CHOICES = [
    ("ai_language_auto", None),
    ("한국어", "ko"),
    ("English", "en"),
    ("日本語", "ja"),
    ("Español", "es"),
    ("中文", "zh"),
]

TEXTS = {
    "ko": {
        "app_title": "가사 싱크 SRT변환기",
        "maker": "제작 Blue Star works",
        "contact": "앱 문의 : worksbluestar@gmail.com",
        "open_media": "파일 열기",
        "import_srt": "SRT 불러오기",
        "save_srt": "SRT 저장",
        "import_txt": "TXT 불러오기",
        "apply_lyrics": "가사 적용",
        "auto_align": "타이밍 자동 정렬",
        "language": "언어설정",
        "play": "재생",
        "pause": "일시정지",
        "mark": "현재 줄 찍기 (Space)",
        "undo": "이전 줄로",
        "volume": "음량",
        "lyrics_input": "가사 입력",
        "lyrics_placeholder": "여기에 가사를 줄 단위로 붙여넣으세요.",
        "table_no": "#",
        "table_lyric": "가사",
        "table_start": "시작",
        "table_end": "종료",
        "no_cover": "커버 이미지 없음",
        "load_file_prompt": "파일을 불러오세요",
        "live_default": "싱크 가사가 여기에 표시됩니다.",
        "live_none": "현재 재생 위치에 표시할 가사가 없습니다.",
        "ready": "미디어 파일과 가사를 불러온 뒤 Space로 싱크를 찍으세요. 재생/일시정지는 P입니다.",
        "select_language_title": "언어설정",
        "select_language_label": "인터페이스 언어를 선택하세요.",
        "media_dialog": "미디어 파일 선택",
        "srt_dialog": "SRT 파일 선택",
        "txt_dialog": "가사 TXT 선택",
        "save_dialog": "SRT 저장",
        "file_loaded": "불러온 파일: {name}",
        "srt_loaded": "SRT {count}줄을 불러왔습니다.",
        "lyrics_applied": "가사 {count}줄이 적용되었습니다. 재생하면서 Space를 누르세요.",
        "srt_read_failed_title": "SRT 읽기 실패",
        "srt_read_failed_body": "SRT에서 가사와 시간 정보를 찾지 못했습니다.",
        "no_lyrics_title": "가사 없음",
        "no_lyrics_body": "먼저 가사를 입력하거나 TXT 파일을 불러오세요.",
        "no_lyrics_apply_body": "먼저 가사를 적용하세요.",
        "no_file_title": "파일 없음",
        "no_file_body": "먼저 mp3, wav, mp4 파일을 여세요.",
        "all_stamped": "모든 줄의 시작 시간이 이미 입력되었습니다.",
        "line_stamped": "{line}번 줄 시작 시간: {time}",
        "undo_ready": "{line}번 줄을 다시 찍을 수 있습니다.",
        "sync_incomplete_title": "싱크 미완료",
        "sync_incomplete_body": "아직 시작 시간이 없는 가사 줄이 있습니다.",
        "time_error_title": "시간 오류",
        "end_before_start": "{line}번 줄의 종료 시간이 시작 시간보다 빠릅니다.",
        "srt_saved": "SRT 저장 완료: {path}",
        "saved_title": "저장 완료",
        "saved_body": "SRT 파일을 저장했습니다.",
        "edit_lyric": "수정",
        "add_lyric": "추가",
        "delete_lyric": "삭제",
        "table_hint": "가사를 선택한 뒤 마우스 오른쪽 버튼으로 수정/추가/삭제할 수 있습니다. 시작/종료 시간도 오른쪽 버튼으로 수정할 수 있습니다.",
        "edit_lyric_label": "수정할 가사:",
        "lyric_added": "{line}번 줄 아래에 빈 가사 줄을 추가했습니다.",
        "lyric_deleted": "{line}번 줄 가사를 삭제했습니다.",
        "empty_lyric_body": "빈 가사는 입력할 수 없습니다.",
        "lyric_edited": "{line}번 줄 가사를 수정했습니다.",
        "start_label": "시작",
        "end_label": "종료",
        "edit_time_title": "{label} 시간 수정",
        "edit_time_label": "시간을 입력하세요. 예: 01:23.456 또는 00:01:23.456",
        "time_format_title": "시간 형식 오류",
        "time_format_body": "시간 형식을 확인하세요. 예: 01:23.456",
        "end_after_start_body": "종료 시간은 시작 시간보다 뒤여야 합니다.",
        "time_edited": "{line}번 줄 {label} 시간을 {time}로 수정했습니다.",
        "auto_align_title": "타이밍 자동 정렬",
        "auto_align_confirm": "빈 가사 시간은 앞뒤 타이밍 사이에 균등 배분하고, 가사 종료 시간과 다음 시작 타이밍을 맞춥니다.",
        "auto_align_done": "타이밍 자동 정렬이 완료되었습니다.",
        "no_start_title": "시작 시간 없음",
        "no_start_body": "이 가사 줄에는 아직 시작 시간이 없습니다.",
        "jumped": "{line}번 줄 위치로 이동했습니다: {time}",
        "play_error": "재생 오류: {error}",
    },
    "en": {
        "app_title": "Lyric Sync SRT Converter",
        "maker": "Made by Blue Star works",
        "contact": "Contact: worksbluestar@gmail.com",
        "open_media": "Open File",
        "import_srt": "Open SRT",
        "save_srt": "Save SRT",
        "import_txt": "Open TXT",
        "apply_lyrics": "Apply Lyrics",
        "auto_align": "Auto Align Timing",
        "language": "Language",
        "play": "Play",
        "pause": "Pause",
        "mark": "Mark Line (Space)",
        "undo": "Previous Line",
        "volume": "Volume",
        "lyrics_input": "Lyrics Input",
        "lyrics_placeholder": "Paste lyrics here, one line at a time.",
        "table_no": "#",
        "table_lyric": "Lyric",
        "table_start": "Start",
        "table_end": "End",
        "no_cover": "No cover image",
        "load_file_prompt": "Open a file",
        "live_default": "Synced lyrics will appear here.",
        "live_none": "No lyric is active at the current playback position.",
        "ready": "Open a media file and lyrics, then press Space to mark sync. Press P to play/pause.",
        "select_language_title": "Language",
        "select_language_label": "Select the interface language.",
        "media_dialog": "Select Media File",
        "srt_dialog": "Select SRT File",
        "txt_dialog": "Select Lyrics TXT",
        "save_dialog": "Save SRT",
        "file_loaded": "Loaded file: {name}",
        "srt_loaded": "Loaded {count} SRT lines.",
        "lyrics_applied": "Applied {count} lyric lines. Play and press Space.",
        "srt_read_failed_title": "Failed to Read SRT",
        "srt_read_failed_body": "No lyrics and time data were found in the SRT.",
        "no_lyrics_title": "No Lyrics",
        "no_lyrics_body": "Enter lyrics or open a TXT file first.",
        "no_lyrics_apply_body": "Apply lyrics first.",
        "no_file_title": "No File",
        "no_file_body": "Open an mp3, wav, or mp4 file first.",
        "all_stamped": "All lyric start times are already entered.",
        "line_stamped": "Line {line} start time: {time}",
        "undo_ready": "Line {line} can be marked again.",
        "sync_incomplete_title": "Sync Incomplete",
        "sync_incomplete_body": "Some lyric lines do not have start times yet.",
        "time_error_title": "Time Error",
        "end_before_start": "Line {line} has an end time before its start time.",
        "srt_saved": "SRT saved: {path}",
        "saved_title": "Saved",
        "saved_body": "The SRT file has been saved.",
        "edit_lyric": "Edit",
        "add_lyric": "Add",
        "delete_lyric": "Delete",
        "table_hint": "Select a lyric, then right-click to edit, add, or delete. Start/end times can also be edited with right-click.",
        "edit_lyric_label": "Edited lyric:",
        "lyric_added": "Added a blank lyric line after line {line}.",
        "lyric_deleted": "Deleted lyric line {line}.",
        "empty_lyric_body": "A lyric cannot be empty.",
        "lyric_edited": "Edited lyric on line {line}.",
        "start_label": "Start",
        "end_label": "End",
        "edit_time_title": "Edit {label} Time",
        "edit_time_label": "Enter a time. Example: 01:23.456 or 00:01:23.456",
        "time_format_title": "Invalid Time Format",
        "time_format_body": "Check the time format. Example: 01:23.456",
        "end_after_start_body": "The end time must be after the start time.",
        "time_edited": "Changed line {line} {label} time to {time}.",
        "auto_align_title": "Auto Align Timing",
        "auto_align_confirm": "Untimed lyrics will be distributed between nearby timings, then each lyric end will be matched to the next start.",
        "auto_align_done": "Timing auto alignment is complete.",
        "no_start_title": "No Start Time",
        "no_start_body": "This lyric line does not have a start time yet.",
        "jumped": "Moved to line {line}: {time}",
        "play_error": "Playback error: {error}",
    },
    "ja": {
        "app_title": "歌詞同期 SRT変換機",
        "maker": "制作 Blue Star works",
        "contact": "お問い合わせ: worksbluestar@gmail.com",
        "open_media": "ファイルを開く",
        "import_srt": "SRTを開く",
        "save_srt": "SRT保存",
        "import_txt": "TXTを開く",
        "apply_lyrics": "歌詞適用",
        "language": "言語設定",
        "play": "再生",
        "pause": "一時停止",
        "mark": "現在行を記録 (Space)",
        "undo": "前の行へ",
        "volume": "音量",
        "lyrics_input": "歌詞入力",
        "lyrics_placeholder": "ここに歌詞を1行ずつ貼り付けてください。",
        "table_no": "#",
        "table_lyric": "歌詞",
        "table_start": "開始",
        "table_end": "終了",
        "no_cover": "カバー画像なし",
        "load_file_prompt": "ファイルを開いてください",
        "live_default": "同期歌詞がここに表示されます。",
        "live_none": "現在位置に表示する歌詞はありません。",
        "ready": "メディアと歌詞を開き、Spaceで同期を記録します。再生/一時停止はPです。",
        "select_language_title": "言語設定",
        "select_language_label": "インターフェース言語を選択してください。",
        "media_dialog": "メディアファイル選択",
        "srt_dialog": "SRTファイル選択",
        "txt_dialog": "歌詞TXT選択",
        "save_dialog": "SRT保存",
    },
    "es": {
        "app_title": "Conversor SRT de Letras Sincronizadas",
        "maker": "Creado por Blue Star works",
        "contact": "Contacto: worksbluestar@gmail.com",
        "open_media": "Abrir archivo",
        "import_srt": "Abrir SRT",
        "save_srt": "Guardar SRT",
        "import_txt": "Abrir TXT",
        "apply_lyrics": "Aplicar letra",
        "language": "Idioma",
        "play": "Reproducir",
        "pause": "Pausa",
        "mark": "Marcar línea (Space)",
        "undo": "Línea anterior",
        "volume": "Volumen",
        "lyrics_input": "Entrada de letra",
        "lyrics_placeholder": "Pega la letra aquí, línea por línea.",
        "table_no": "#",
        "table_lyric": "Letra",
        "table_start": "Inicio",
        "table_end": "Fin",
        "no_cover": "Sin imagen de portada",
        "load_file_prompt": "Abre un archivo",
        "live_default": "La letra sincronizada aparecerá aquí.",
        "live_none": "No hay letra para la posición actual.",
        "ready": "Abre un archivo y la letra; pulsa Space para marcar. Pulsa P para reproducir/pausar.",
        "select_language_title": "Idioma",
        "select_language_label": "Selecciona el idioma de la interfaz.",
        "media_dialog": "Seleccionar archivo multimedia",
        "srt_dialog": "Seleccionar archivo SRT",
        "txt_dialog": "Seleccionar TXT de letras",
        "save_dialog": "Guardar SRT",
    },
    "zh": {
        "app_title": "歌词同步 SRT 转换器",
        "maker": "制作 Blue Star works",
        "contact": "联系: worksbluestar@gmail.com",
        "open_media": "打开文件",
        "import_srt": "打开 SRT",
        "save_srt": "保存 SRT",
        "import_txt": "打开 TXT",
        "apply_lyrics": "应用歌词",
        "language": "语言设置",
        "play": "播放",
        "pause": "暂停",
        "mark": "标记当前行 (Space)",
        "undo": "上一行",
        "volume": "音量",
        "lyrics_input": "歌词输入",
        "lyrics_placeholder": "在这里逐行粘贴歌词。",
        "table_no": "#",
        "table_lyric": "歌词",
        "table_start": "开始",
        "table_end": "结束",
        "no_cover": "无封面图片",
        "load_file_prompt": "请打开文件",
        "live_default": "同步歌词将在这里显示。",
        "live_none": "当前播放位置没有可显示的歌词。",
        "ready": "打开媒体文件和歌词后，按 Space 标记同步。按 P 播放/暂停。",
        "select_language_title": "语言设置",
        "select_language_label": "选择界面语言。",
        "media_dialog": "选择媒体文件",
        "srt_dialog": "选择 SRT 文件",
        "txt_dialog": "选择歌词 TXT",
        "save_dialog": "保存 SRT",
    },
}

AI_APP_TITLES = {
    "ko": "AI 자막·가사 SRT 변환기",
    "en": "AI Subtitle & Lyrics SRT Converter",
    "ja": "AI字幕・歌詞 SRT変換ツール",
    "es": "Conversor SRT de subtítulos y letras con IA",
    "zh": "AI 字幕与歌词 SRT 转换器",
}

FILE_IO_TEXTS = {
    "ko": {
        "save_txt": "TXT 저장하기",
        "txt_save_dialog": "가사 TXT 저장",
        "txt_saved": "TXT 저장 완료: {path}",
        "txt_saved_body": "가사 TXT 파일을 저장했습니다.",
        "srt_incomplete_confirm": "시작 시간이 없는 가사 {count}줄은 SRT에서 제외됩니다. 계속 저장할까요?",
        "srt_nothing_timed": "저장할 수 있는 시간 정보가 없습니다. 가사 시작 시간을 먼저 입력하세요.",
        "file_save_failed_title": "파일 저장 실패",
        "file_save_failed_body": "파일을 저장하지 못했습니다.\n{error}",
        "srt_import_error": "SRT 파일을 읽지 못했습니다.\n{error}",
    },
    "en": {
        "save_txt": "Save TXT",
        "txt_save_dialog": "Save Lyrics TXT",
        "txt_saved": "TXT saved: {path}",
        "txt_saved_body": "The lyrics TXT file has been saved.",
        "srt_incomplete_confirm": "{count} lyric lines without start times will be omitted. Save the SRT anyway?",
        "srt_nothing_timed": "There are no timed lyrics to save. Enter lyric start times first.",
        "file_save_failed_title": "Save Failed",
        "file_save_failed_body": "The file could not be saved.\n{error}",
        "srt_import_error": "The SRT file could not be read.\n{error}",
    },
    "ja": {
        "save_txt": "TXT保存",
        "txt_save_dialog": "歌詞TXTを保存",
        "txt_saved": "TXT保存完了: {path}",
        "txt_saved_body": "歌詞TXTファイルを保存しました。",
        "srt_incomplete_confirm": "開始時間のない歌詞{count}行は除外されます。SRTを保存しますか？",
        "srt_nothing_timed": "保存できる時間情報がありません。開始時間を入力してください。",
        "file_save_failed_title": "保存失敗",
        "file_save_failed_body": "ファイルを保存できませんでした。\n{error}",
        "srt_import_error": "SRTファイルを読み込めませんでした。\n{error}",
    },
    "es": {
        "save_txt": "Guardar TXT",
        "txt_save_dialog": "Guardar TXT de letras",
        "txt_saved": "TXT guardado: {path}",
        "txt_saved_body": "Se guardó el archivo TXT de letras.",
        "srt_incomplete_confirm": "Se omitirán {count} líneas sin tiempo de inicio. ¿Guardar el SRT?",
        "srt_nothing_timed": "No hay letras con tiempos para guardar.",
        "file_save_failed_title": "Error al guardar",
        "file_save_failed_body": "No se pudo guardar el archivo.\n{error}",
        "srt_import_error": "No se pudo leer el archivo SRT.\n{error}",
    },
    "zh": {
        "save_txt": "保存 TXT",
        "txt_save_dialog": "保存歌词 TXT",
        "txt_saved": "TXT 保存完成：{path}",
        "txt_saved_body": "歌词 TXT 文件已保存。",
        "srt_incomplete_confirm": "{count}行歌词没有开始时间，将从SRT中排除。是否继续保存？",
        "srt_nothing_timed": "没有可保存的时间信息，请先输入歌词开始时间。",
        "file_save_failed_title": "保存失败",
        "file_save_failed_body": "无法保存文件。\n{error}",
        "srt_import_error": "无法读取 SRT 文件。\n{error}",
    },
}
for _language, _values in FILE_IO_TEXTS.items():
    TEXTS[_language].update(_values)


def ms_to_srt_time(ms: int) -> str:
    ms = max(0, int(ms))
    hours = ms // 3_600_000
    ms %= 3_600_000
    minutes = ms // 60_000
    ms %= 60_000
    seconds = ms // 1000
    millis = ms % 1000
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def ms_to_clock(ms: int) -> str:
    ms = max(0, int(ms))
    minutes = ms // 60_000
    seconds = (ms % 60_000) // 1000
    millis = ms % 1000
    return f"{minutes:02}:{seconds:02}.{millis:03}"


def parse_time_to_ms(value: str) -> int | None:
    text = value.strip().replace(",", ".")
    if not text:
        return None

    parts = text.split(":")
    if len(parts) > 3:
        return None

    try:
        if len(parts) == 1:
            seconds = float(parts[0])
            return int(round(seconds * 1000))

        seconds_match = re.fullmatch(r"(\d+)(?:\.(\d{1,3}))?", parts[-1])
        if not seconds_match:
            return None

        seconds = int(seconds_match.group(1))
        millis_text = (seconds_match.group(2) or "0").ljust(3, "0")
        millis = int(millis_text[:3])

        if len(parts) == 2:
            minutes = int(parts[0])
            hours = 0
        else:
            hours = int(parts[0])
            minutes = int(parts[1])

        return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis
    except ValueError:
        return None


def read_text_smart(path: Path) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp949"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            pass
    return path.read_text(encoding="utf-8", errors="replace")


def path_with_extension(filename: str, extension: str) -> Path:
    path = Path(filename)
    normalized_extension = extension if extension.startswith(".") else f".{extension}"
    if path.suffix.lower() == normalized_extension.lower():
        return path
    if path.suffix:
        return path.with_suffix(normalized_extension)
    return Path(f"{path}{normalized_extension}")


def fill_missing_timings(
    starts: list[int | None], ends: list[int | None], duration_ms: int
) -> tuple[list[int | None], list[int | None]]:
    """Fill runs of untimed lyrics between their nearest timing boundaries."""
    count = max(len(starts), len(ends))
    filled_starts = (list(starts) + [None] * count)[:count]
    filled_ends = (list(ends) + [None] * count)[:count]
    valid_durations = sorted(
        end - start
        for start, end in zip(filled_starts, filled_ends)
        if start is not None and end is not None and end > start
    )
    typical_duration = valid_durations[len(valid_durations) // 2] if valid_durations else 3000

    row = 0
    while row < count:
        if filled_starts[row] is not None:
            row += 1
            continue

        run_start = row
        while row < count and filled_starts[row] is None:
            row += 1
        run_end = row
        run_length = run_end - run_start

        if run_start == 0:
            left_boundary = 0
        else:
            previous_start = filled_starts[run_start - 1]
            previous_end = filled_ends[run_start - 1]
            left_boundary = (
                previous_end
                if previous_end is not None
                and previous_start is not None
                and previous_end > previous_start
                else previous_start
            )

        right_boundary = filled_starts[run_end] if run_end < count else None
        if right_boundary is None and duration_ms > 0:
            right_boundary = duration_ms
        if left_boundary is None:
            left_boundary = max(0, (right_boundary or 0) - typical_duration * run_length)
        if right_boundary is None:
            right_boundary = left_boundary + typical_duration * run_length

        available = right_boundary - left_boundary
        if available < run_length:
            continue

        for offset, target_row in enumerate(range(run_start, run_end)):
            start = left_boundary + available * offset // run_length
            end = left_boundary + available * (offset + 1) // run_length
            filled_starts[target_row] = start
            filled_ends[target_row] = end

    for row, start in enumerate(filled_starts):
        if start is None or filled_ends[row] is not None:
            continue
        next_start = filled_starts[row + 1] if row + 1 < count else None
        if next_start is not None and next_start > start:
            filled_ends[row] = next_start
        elif duration_ms > start:
            filled_ends[row] = duration_ms

    return filled_starts, filled_ends


def resource_path(relative_path: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative_path


def app_icon(name: str) -> QIcon:
    return QIcon(str(resource_path(f"assets/icons/{name}.svg")))


def parse_srt(text: str) -> tuple[list[str], list[int | None], list[int | None]]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    lines = normalized.split("\n")
    timing_pattern = re.compile(
        r"^\s*(\d{1,3}:\d{2}:\d{2}[,.]\d{1,3})\s*-->\s*"
        r"(\d{1,3}:\d{2}:\d{2}[,.]\d{1,3})(?:\s+.*)?$"
    )
    lyrics: list[str] = []
    starts: list[int | None] = []
    ends: list[int | None] = []

    index = 0
    while index < len(lines):
        timing_match = timing_pattern.match(lines[index])
        if timing_match is None:
            index += 1
            continue

        start = parse_time_to_ms(timing_match.group(1))
        end = parse_time_to_ms(timing_match.group(2))
        index += 1
        lyric_lines: list[str] = []
        while index < len(lines):
            line = lines[index]
            if timing_pattern.match(line):
                break
            if not line.strip():
                index += 1
                break
            if line.strip().isdigit() and index + 1 < len(lines) and timing_pattern.match(lines[index + 1]):
                index += 1
                break
            lyric_lines.append(line.strip())
            index += 1

        lyric = " ".join(line for line in lyric_lines if line)
        if start is not None and end is not None and end > start and lyric:
            lyrics.append(lyric)
            starts.append(start)
            ends.append(end)

    return lyrics, starts, ends


def extract_mp3_cover(path: Path) -> QPixmap | None:
    if path.suffix.lower() != ".mp3":
        return None
    try:
        tags = ID3(path)
    except (ID3NoHeaderError, OSError):
        return None

    for frame in tags.values():
        if isinstance(frame, APIC):
            pixmap = QPixmap()
            if pixmap.loadFromData(frame.data):
                return pixmap
    return None


def is_video_file(path: Path) -> bool:
    return path.suffix.lower() in {".mp4"}


class SyncWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.current_language = "ko"
        self.setWindowTitle(self.t("app_title"))
        self.resize(1280, 900)
        self.setMinimumSize(1200, 720)
        self.setStyleSheet(STYLESHEET)
        icon_path = resource_path("assets/app_icon.ico")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        self.media_path: Path | None = None
        self.lyrics: list[str] = []
        self.starts: list[int | None] = []
        self.ends: list[int | None] = []
        self.current_line = 0
        self.ai_review_rows: set[int] = set()
        self.user_is_dragging = False

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.audio.setVolume(0.8)
        self.player.setAudioOutput(self.audio)

        self.video = QVideoWidget()
        self.video.setMinimumHeight(80)
        self.video.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.player.setVideoOutput(self.video)

        self.cover_source: QPixmap | None = None
        self.cover_label = QLabel()
        self.cover_label.setAlignment(Qt.AlignCenter)
        self.cover_label.setMinimumHeight(80)
        self.cover_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.cover_label.setStyleSheet("background: #111; color: #ddd; font-size: 18px;")
        self.cover_label.setText(self.t("no_cover"))

        self.file_label = ElidedLabel(self.t("load_file_prompt"))
        self.file_label.setMinimumHeight(22)
        self.file_label.setAlignment(Qt.AlignCenter)
        self.file_label.setStyleSheet(
            "color: #53625c; font-size: 12px;"
        )

        self.live_lyric_label = QLabel("")
        self.live_lyric_label.setAlignment(Qt.AlignCenter)
        self.live_lyric_label.setWordWrap(True)
        self.live_lyric_label.setMinimumHeight(44)
        self.live_lyric_label.setStyleSheet(
            "color: white; background: #202725; padding: 6px 16px; font-size: 22px; font-weight: 700;"
        )
        self.live_lyric_label.setText(self.t("live_default"))

        self.media_surface = QStackedWidget()
        self.media_surface.setMinimumHeight(80)
        self.media_surface.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.media_surface.addWidget(self.video)
        self.media_surface.addWidget(self.cover_label)
        self.media_surface.setCurrentWidget(self.cover_label)

        self.lyrics_edit = QTextEdit()
        self.lyrics_edit.setPlaceholderText("여기에 가사를 줄 단위로 붙여넣으세요.")

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            self.t("table_no"),
            self.t("table_lyric"),
            self.t("table_start"),
            self.t("table_end"),
        ])
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.horizontalHeader().setSectionResizeMode(COL_NUMBER, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(COL_LYRIC, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(COL_START, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(COL_END, QHeaderView.ResizeToContents)
        self.table.itemSelectionChanged.connect(self.on_table_selection_changed)
        self.table.itemDoubleClicked.connect(self.on_table_item_double_clicked)
        self.table.customContextMenuRequested.connect(self.show_table_context_menu)

        self.time_label = QLabel("00:00.000 / 00:00.000")
        self.time_label.setMinimumWidth(170)

        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.setRange(0, 0)
        self.position_slider.sliderPressed.connect(self.on_slider_pressed)
        self.position_slider.sliderReleased.connect(self.on_slider_released)
        self.position_slider.sliderMoved.connect(self.player.setPosition)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(80)
        self.volume_slider.setMaximumWidth(130)
        self.volume_slider.valueChanged.connect(lambda value: self.audio.setVolume(value / 100))

        self.open_button = QPushButton(self.t("open_media"))
        self.open_button.clicked.connect(self.open_media)

        self.import_srt_button = QPushButton(self.t("import_srt"))
        self.import_srt_button.clicked.connect(self.import_srt)

        self.import_lyrics_button = QPushButton(self.t("import_txt"))
        self.import_lyrics_button.clicked.connect(self.import_lyrics)

        self.save_lyrics_button = QPushButton(self.t("save_txt"))
        self.save_lyrics_button.clicked.connect(self.save_lyrics_txt)

        self.apply_lyrics_button = QPushButton(self.t("apply_lyrics"))
        self.apply_lyrics_button.clicked.connect(self.apply_lyrics)

        self.auto_align_button = QPushButton(self.t("auto_align"))
        self.auto_align_button.clicked.connect(self.confirm_auto_align_timings)

        self.play_button = QPushButton(self.t("play"))
        self.play_button.clicked.connect(self.toggle_play)

        self.mark_button = QPushButton(self.t("mark"))
        self.mark_button.clicked.connect(self.mark_current_line)

        self.undo_button = QPushButton(self.t("undo"))
        self.undo_button.clicked.connect(self.undo_mark)

        self.save_button = QPushButton(self.t("save_srt"))
        self.save_button.clicked.connect(self.save_srt)

        self.language_button = QPushButton(self.t("language"))
        self.language_button.clicked.connect(self.choose_language)

        self.ai_language_label = QLabel(self.t("ai_language_label"))
        self.ai_language_combo = QComboBox()
        self.ai_language_combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.ai_language_combo.setMinimumContentsLength(8)
        self.ai_language_combo.setMinimumWidth(112)
        self.populate_ai_language_combo()

        self.ai_model_label = QLabel(self.t("ai_model_label"))
        self.ai_model_combo = QComboBox()
        self.ai_model_combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.ai_model_combo.setMinimumContentsLength(7)
        self.ai_model_combo.setMinimumWidth(116)
        self.ai_model_combo.setIconSize(QSize(14, 14))
        for model_name in ("base", "small", "medium", "large"):
            self.ai_model_combo.addItem(model_name, model_name)
        saved_model = ai_selected_model_name()
        saved_index = self.ai_model_combo.findData(saved_model)
        self.ai_model_combo.setCurrentIndex(max(0, saved_index))
        self.ai_model_combo.currentIndexChanged.connect(self.on_ai_model_changed)

        self.ai_download_button = QPushButton(self.t("ai_download"))
        self.ai_download_button.setMinimumWidth(108)
        self.ai_download_button.clicked.connect(self.download_selected_model)

        self.ai_generate_button = QPushButton(self.t("ai_generate"))
        self.ai_generate_button.clicked.connect(self.generate_ai_subtitles)

        self.ai_align_button = QPushButton(self.t("ai_align"))
        self.ai_align_button.setProperty("role", "primary")
        self.ai_align_button.clicked.connect(self.generate_ai_lyrics)
        self.ai_cancel_button = QPushButton(self.t("ai_cancel"))
        self.ai_cancel_button.clicked.connect(self.cancel_ai_task)
        self.ai_cancel_button.setEnabled(False)
        self.ai_progress = QProgressBar()
        self.ai_progress.setTextVisible(False)
        self.ai_progress.setFixedHeight(4)
        self.ai_progress.setRange(0, 100)
        self.ai_progress.setValue(0)

        self.ai_status_label = ElidedLabel("")
        self.ai_status_label.setMinimumHeight(20)
        self.ai_status_label.setProperty("role", "muted")

        self.ai_model_recommend_label = QLabel(self.t("ai_model_recommend"))
        self.ai_model_recommend_label.setProperty("role", "recommendation")
        self.ai_model_location_label = ElidedLabel("")
        self.ai_model_location_label.setProperty("role", "muted")
        self.ai_model_location_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self.ai_task_thread: object | None = None
        self.ai_bootstrap_done = False
        self.ai_active = False
        self.ai_task_kind = None

        self.status = ElidedLabel(self.t("ready"))
        self.status.setMinimumHeight(24)
        self.status.setProperty("role", "muted")

        self.build_ui()
        self.apply_button_icons()
        self.create_shortcuts()
        self.apply_language()
        QApplication.instance().installEventFilter(self)
        self.media_surface.installEventFilter(self)
        if FEATURE_AI:
            QTimer.singleShot(700, self.bootstrap_default_model)

        self.player.positionChanged.connect(self.on_position_changed)
        self.player.durationChanged.connect(self.on_duration_changed)
        self.player.playbackStateChanged.connect(self.on_playback_state_changed)
        self.player.errorOccurred.connect(self.on_player_error)

    def t(self, key: str, **kwargs) -> str:
        ai_texts = AI_TEXTS.get(self.current_language, AI_TEXTS.get("ko", {}))
        text = ai_texts.get(key)
        if text is None:
            text = TEXTS.get(self.current_language, TEXTS["ko"]).get(key)
        if text is None:
            text = TEXTS["ko"].get(key, key)
        if key == "app_title":
            text = AI_APP_TITLES.get(self.current_language, AI_APP_TITLES["ko"]) if FEATURE_AI else display_title(text)
        return text.format(**kwargs) if kwargs else text

    def choose_language(self) -> None:
        labels = list(LANGUAGE_CHOICES.keys())
        current_label = next(
            (label for label, code in LANGUAGE_CHOICES.items() if code == self.current_language),
            labels[0],
        )
        selected, ok = QInputDialog.getItem(
            self,
            self.t("select_language_title"),
            self.t("select_language_label"),
            labels,
            labels.index(current_label),
            False,
        )
        if not ok or not selected:
            return
        self.current_language = LANGUAGE_CHOICES[selected]
        self.apply_language()

    def populate_ai_language_combo(self) -> None:
        current_code = self.ai_language_combo.currentData() if self.ai_language_combo.count() else None
        self.ai_language_combo.blockSignals(True)
        self.ai_language_combo.clear()
        for label_key, code in AI_LANGUAGE_CHOICES:
            label = self.t(label_key) if label_key.startswith("ai_") else label_key
            self.ai_language_combo.addItem(label, code)

        index = next(
            (idx for idx in range(self.ai_language_combo.count()) if self.ai_language_combo.itemData(idx) == current_code),
            0,
        )
        self.ai_language_combo.setCurrentIndex(index)
        self.ai_language_combo.blockSignals(False)

    def apply_button_icons(self) -> None:
        self.open_button.setIcon(app_icon("open"))
        self.import_srt_button.setIcon(app_icon("import"))
        self.save_button.setIcon(app_icon("save"))
        self.import_lyrics_button.setIcon(app_icon("txt"))
        self.save_lyrics_button.setIcon(app_icon("save"))
        self.apply_lyrics_button.setIcon(app_icon("apply"))
        self.auto_align_button.setIcon(app_icon("align"))
        self.language_button.setIcon(app_icon("language"))
        self.ai_download_button.setIcon(app_icon("download"))
        self.ai_generate_button.setIcon(app_icon("ai"))
        self.ai_align_button.setIcon(app_icon("align"))
        self.ai_cancel_button.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_DialogCancelButton))
        self.play_button.setIcon(app_icon("play"))
        self.mark_button.setIcon(app_icon("mark"))
        self.undo_button.setIcon(app_icon("undo"))

    def apply_language(self) -> None:
        self.setWindowTitle(self.t("app_title"))
        self.title_label.setText(self.t("app_title"))
        self.maker_label.setText(self.t("maker"))
        self.contact_label.setText(self.t("contact"))
        self.open_button.setText(self.t("open_media"))
        self.import_srt_button.setText(self.t("import_srt"))
        self.save_button.setText(self.t("save_srt"))
        self.import_lyrics_button.setText(self.t("import_txt"))
        self.save_lyrics_button.setText(self.t("save_txt"))
        self.apply_lyrics_button.setText(self.t("apply_lyrics"))
        self.auto_align_button.setText(self.t("auto_align"))
        self.language_button.setText(self.t("language"))
        self.mark_button.setText(self.t("mark"))
        self.undo_button.setText(self.t("undo"))
        self.volume_label.setText(self.t("volume"))
        self.lyrics_input_label.setText(self.t("lyrics_input"))
        self.table_hint_label.setText(self.t("table_hint"))
        self.ai_language_label.setText(self.t("ai_language_label"))
        self.populate_ai_language_combo()
        self.ai_model_label.setText(self.t("ai_model_label"))
        self.ai_download_button.setText(self.t("ai_download"))
        self.ai_generate_button.setText(self.t("ai_generate"))
        self.ai_align_button.setText(self.t("ai_align"))
        self.ai_cancel_button.setText(self.t("ai_cancel"))
        self.ai_model_recommend_label.setText(self.t("ai_model_recommend"))
        self.refresh_ai_model_options()
        self.sync_title_label.setText(self.t("sync_title") if FEATURE_AI else self.t("table_lyric"))
        for button in self.findChildren(QPushButton):
            button.setToolTip(button.text())
            button.setAccessibleName(button.text())
        self.lyrics_edit.setPlaceholderText(self.t("lyrics_placeholder"))
        self.table.setHorizontalHeaderLabels([
            self.t("table_no"),
            self.t("table_lyric"),
            self.t("table_start"),
            self.t("table_end"),
        ])
        self.cover_label.setText(self.t("no_cover") if self.cover_source is None else "")
        if self.media_path is None:
            self.file_label.setText(self.t("load_file_prompt"))
        if self.ai_active:
            self.ai_status_label.setText(self.t("ai_busy"))
        elif not self.ai_status_label.text():
            self.ai_status_label.setText("")
        self.update_live_lyric(self.player.position())
        self.on_playback_state_changed(self.player.playbackState())
        if self.status.text() in {TEXTS[lang].get("ready", "") for lang in TEXTS}:
            self.status.setText(self.t("ready"))

    def build_ui(self) -> None:
        self.title_label = ElidedLabel(self.t("app_title"))
        self.title_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.title_label.setMinimumHeight(40)
        self.title_label.setStyleSheet("font-size: 24px; font-weight: 700;")

        self.maker_label = QLabel(self.t("maker"))
        self.maker_label.setAlignment(Qt.AlignCenter)
        self.maker_label.setStyleSheet("font-size: 13px;")

        self.contact_label = QLabel(self.t("contact"))
        self.contact_label.setAlignment(Qt.AlignCenter)
        self.contact_label.setStyleSheet("font-size: 13px;")

        header = QWidget()
        header.setObjectName("header")
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 8, 0, 8)
        header_layout.setSpacing(18)
        logo = QLabel()
        logo.setPixmap(QPixmap(str(resource_path("assets/app_icon.ico"))).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        header_layout.addWidget(logo)
        header_layout.addWidget(self.title_label, 1)
        header_layout.addWidget(self.maker_label)
        header_layout.addWidget(self.contact_label)
        header.setLayout(header_layout)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(6)
        top_bar.addWidget(self.open_button)
        top_bar.addWidget(self.import_srt_button)
        top_bar.addWidget(self.save_button)
        if FEATURE_AI:
            top_bar.addSpacing(8)
            top_bar.addWidget(self.ai_language_label)
            top_bar.addWidget(self.ai_language_combo)
            top_bar.addWidget(self.ai_model_label)
            top_bar.addWidget(self.ai_model_combo)
            top_bar.addWidget(self.ai_download_button)
        top_bar.addStretch()
        top_bar.addWidget(self.language_button)

        ai_info = QHBoxLayout()
        ai_info.addWidget(self.ai_model_recommend_label)
        ai_info.addSpacing(16)
        ai_info.addWidget(self.ai_model_location_label, 1)
        ai_actions = QHBoxLayout()
        ai_actions.addWidget(self.ai_generate_button)
        ai_actions.addWidget(self.ai_align_button)
        ai_actions.addStretch()
        ai_actions.addWidget(self.ai_status_label, 1)
        ai_actions.addWidget(self.ai_cancel_button)

        controls = QHBoxLayout()
        controls.addWidget(self.play_button)
        controls.addWidget(self.mark_button)
        controls.addWidget(self.undo_button)
        controls.addStretch()
        controls.addWidget(self.time_label)
        self.volume_label = QLabel(self.t("volume"))
        controls.addWidget(self.volume_label)
        controls.addWidget(self.volume_slider)

        player_layout = QVBoxLayout()
        player_layout.setContentsMargins(0, 0, 0, 8)
        player_layout.setSpacing(4)
        player_layout.addWidget(self.media_surface, 1)
        player_layout.addWidget(self.file_label)
        player_layout.addWidget(self.live_lyric_label)
        player_layout.addWidget(self.position_slider)
        player_layout.addLayout(controls)
        player_panel = QWidget()
        player_layout.setSizeConstraint(QLayout.SetMinimumSize)
        player_panel.setLayout(player_layout)

        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0, 8, 8, 0)
        self.lyrics_input_label = QLabel(self.t("lyrics_input"))
        self.lyrics_input_label.setProperty("role", "section")
        left_layout.addWidget(self.lyrics_input_label)
        left_toolbar = QHBoxLayout()
        left_toolbar.addWidget(self.import_lyrics_button)
        left_toolbar.addWidget(self.save_lyrics_button)
        left_toolbar.addStretch()
        left_toolbar.addWidget(self.apply_lyrics_button)
        left_layout.addLayout(left_toolbar)
        left_layout.addWidget(self.lyrics_edit)
        left_panel = QWidget()
        left_panel.setLayout(left_layout)

        self.table_hint_label = QLabel(self.t("table_hint"))
        self.table_hint_label.setWordWrap(True)
        self.table_hint_label.setStyleSheet("color: #5b6475; font-size: 12px; padding: 0 2px 4px 2px;")
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(8, 8, 0, 0)
        self.sync_title_label = QLabel()
        self.sync_title_label.setProperty("role", "section")
        right_toolbar = QHBoxLayout()
        right_toolbar.addWidget(self.sync_title_label, 1)
        right_toolbar.addWidget(self.auto_align_button)
        right_layout.addLayout(right_toolbar)
        right_layout.addWidget(self.table)
        right_layout.addWidget(self.table_hint_label)
        right_panel = QWidget()
        right_panel.setLayout(right_layout)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(6)
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([440, 800])

        self.main_splitter = QSplitter(Qt.Vertical)
        self.main_splitter.setHandleWidth(10)
        self.main_splitter.setChildrenCollapsible(False)
        self.main_splitter.addWidget(player_panel)
        self.main_splitter.addWidget(splitter)
        self.main_splitter.setSizes([290, 400])

        root = QVBoxLayout()
        root.setContentsMargins(20, 8, 20, 8)
        root.setSpacing(6)
        root.addWidget(header)
        root.addLayout(top_bar)
        if FEATURE_AI:
            root.addLayout(ai_info)
            root.addLayout(ai_actions)
            root.addWidget(self.ai_progress)
        root.addWidget(self.main_splitter, 1)
        root.addWidget(self.status)

        container = QWidget()
        container.setLayout(root)
        self.setCentralWidget(container)
        self.save_button.setProperty("role", "primary")
        self.mark_button.setProperty("role", "primary")
        # Keep AI controls visible while processing and prevent conflicting edits.
        if not FEATURE_AI:
            for widget in (self.ai_language_label, self.ai_language_combo, self.ai_model_label,
                           self.ai_model_combo, self.ai_download_button, self.ai_generate_button,
                           self.ai_align_button, self.ai_cancel_button, self.ai_status_label, self.ai_progress,
                           self.ai_model_recommend_label, self.ai_model_location_label):
                widget.hide()

    def create_shortcuts(self) -> None:
        save_action = QAction(self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self.save_srt)
        self.addAction(save_action)

    def current_ai_model(self) -> str:
        model = self.ai_model_combo.currentData()
        return str(model) if model else "base"

    def refresh_ai_model_options(self) -> None:
        if not FEATURE_AI:
            return
        selected = self.current_ai_model()
        ready_icon = app_icon("model-ready")
        self.ai_model_combo.blockSignals(True)
        for index in range(self.ai_model_combo.count()):
            model_name = str(self.ai_model_combo.itemData(index))
            self.ai_model_combo.setItemIcon(
                index, ready_icon if ai_is_model_cached(model_name) else QIcon()
            )
        index = self.ai_model_combo.findData(selected)
        self.ai_model_combo.setCurrentIndex(max(0, index))
        self.ai_model_combo.blockSignals(False)
        self.update_ai_model_location()

    def update_ai_model_location(self) -> None:
        if not FEATURE_AI:
            return
        model_path = ai_find_model_path(self.current_ai_model())
        if model_path is None:
            location = self.t("ai_model_missing")
        elif model_path.parent == resource_path("assets/models"):
            location = self.t("ai_model_bundled")
        else:
            location = str(model_path.parent)
        self.ai_model_location_label.setText(self.t("ai_model_location", location=location))

    def on_ai_model_changed(self, _index: int) -> None:
        if not FEATURE_AI:
            return
        ai_set_selected_model_name(self.current_ai_model())
        self.update_ai_model_location()

    def current_ai_language(self) -> str | None:
        language = self.ai_language_combo.currentData()
        return str(language) if language else None

    def is_model_cached(self, model_name: str) -> bool:
        return ai_is_model_cached(model_name)

    def bootstrap_default_model(self) -> None:
        if not FEATURE_AI:
            return
        if self.ai_bootstrap_done:
            return
        self.ai_bootstrap_done = True
        if self.is_model_cached("base"):
            self.ai_status_label.setText("")
            return
        self.start_ai_task("download", "base", auto_bootstrap=True)

    def set_ai_busy(self, busy: bool) -> None:
        if not FEATURE_AI:
            return
        self.ai_active = busy
        self.ai_download_button.setEnabled(not busy)
        self.ai_generate_button.setEnabled(not busy)
        self.ai_align_button.setEnabled(not busy)
        self.ai_cancel_button.setEnabled(busy)
        self.ai_language_combo.setEnabled(not busy)
        self.ai_model_combo.setEnabled(not busy)
        self.ai_progress.setRange(0, 0 if busy else 100)
        if not busy:
            self.ai_progress.setValue(0)
        for widget in (self.open_button, self.import_srt_button, self.import_lyrics_button,
                       self.save_lyrics_button,
                       self.apply_lyrics_button, self.auto_align_button, self.mark_button,
                       self.undo_button, self.table, self.save_button):
            widget.setEnabled(not busy)
        self.lyrics_edit.setReadOnly(busy)
        if busy:
            self.ai_status_label.setText(self.t("ai_busy"))

    def start_ai_task(
        self,
        task: str,
        model_name: str,
        auto_bootstrap: bool = False,
        download_dir: Path | None = None,
    ) -> None:
        if not FEATURE_AI or AiTaskThread is None:
            return
        if self.ai_active:
            QMessageBox.information(self, self.t("ai_panel_title"), self.t("ai_busy"))
            return
        if task in {"transcribe", "align"} and self.media_path is None:
            QMessageBox.information(self, self.t("ai_panel_title"), self.t("ai_no_media"))
            return

        lines = [line for line in self.lyrics_edit.toPlainText().splitlines() if line.strip()]
        if task == "align" and not lines:
            QMessageBox.information(self, self.t("ai_panel_title"), self.t("ai_no_lyrics"))
            return
        if task in {"transcribe", "align"} and (self.lyrics or lines):
            answer = QMessageBox.question(self, self.t("ai_panel_title"), self.t("ai_replace_confirm"),
                                          QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if answer != QMessageBox.Yes:
                return

        self.ai_task_kind = task
        self.set_ai_busy(True)
        self.ai_status_label.setText(
            self.t("ai_download_start", model=model_name)
            if task == "download"
            else self.t("ai_align_start") if task == "align" else self.t("ai_generate_start", model=model_name)
        )

        thread = AiTaskThread(
            task,
            model_name,
            self.media_path,
            download_dir=download_dir,
            language_code=self.current_ai_language(),
            lyrics=lines if task == "align" else None,
        )
        self.ai_task_thread = thread
        thread.finished_download.connect(self.on_ai_download_complete)
        thread.finished_transcribe.connect(self.on_ai_transcribe_complete)
        thread.finished_align.connect(self.on_ai_align_complete)
        thread.progress.connect(self.on_ai_progress)
        thread.cancelled.connect(self.on_ai_cancelled)
        thread.failed.connect(self.on_ai_task_failed)
        thread.finished.connect(self.on_ai_thread_finished)
        thread.finished.connect(thread.deleteLater)
        thread.start()

        if auto_bootstrap:
            self.status.setText(self.t("ai_bootstrap"))

    def download_selected_model(self) -> None:
        if not FEATURE_AI:
            return
        default_dir = ai_preferred_models_dir() or Path.home() / "Downloads"
        folder = QFileDialog.getExistingDirectory(
            self,
            self.t("ai_download_folder_title"),
            str(default_dir),
        )
        if not folder:
            return
        self.start_ai_task("download", self.current_ai_model(), download_dir=Path(folder))

    def generate_ai_subtitles(self) -> None:
        if not FEATURE_AI:
            return
        self.start_ai_task("transcribe", self.current_ai_model())

    def generate_ai_lyrics(self) -> None:
        self.start_ai_task("align", self.current_ai_model())

    def cancel_ai_task(self) -> None:
        if self.ai_task_thread is not None:
            self.ai_task_thread.requestInterruption()
            self.ai_cancel_button.setEnabled(False)

    def on_ai_cancelled(self) -> None:
        self.ai_status_label.setText(self.t("ai_cancelled"))
        self.status.setText(self.t("ai_cancelled"))

    def on_ai_progress(self, key: str, percent: int) -> None:
        self.ai_status_label.setText(self.t(key, percent=percent))
        if key == "ai_recognizing":
            self.ai_progress.setRange(0, 100)
            self.ai_progress.setValue(percent)

    def on_ai_align_complete(self, rows: list, review: list) -> None:
        self.lyrics = [text for text, _, _ in rows]
        self.starts = [start for _, start, _ in rows]
        self.ends = [end for _, _, end in rows]
        self.current_line = review[0] if review else 0
        self.ai_review_rows = {row for row in review if 0 <= row < len(rows)}
        self.sync_lyrics_edit_from_rows()
        self.refresh_table()
        self.select_current_line()
        self.update_live_lyric(self.player.position())
        message = self.t("ai_align_done", total=len(rows), review=len(review))
        self.ai_status_label.setText(message)
        self.status.setText(message)

    def on_ai_download_complete(self, model_name: str, folder: str) -> None:
        self.refresh_ai_model_options()
        message = self.t("ai_download_done", model=model_name, folder=folder)
        self.ai_status_label.setText(message)
        self.status.setText(message)

    def on_ai_transcribe_complete(self, rows: list) -> None:
        if not rows:
            QMessageBox.information(self, self.t("ai_panel_title"), self.t("no_lyrics_body"))
            return

        self.ai_review_rows.clear()
        self.lyrics = [str(text) for text, _start, _end in rows]
        self.starts = [int(start) for _text, start, _end in rows]
        self.ends = [int(end) for _text, _start, end in rows]
        self.current_line = 0
        self.lyrics_edit.setPlainText("\n".join(self.lyrics))
        self.refresh_table()
        self.select_current_line()
        self.update_live_lyric(self.player.position())
        self.ai_status_label.setText(self.t("ai_generate_done"))
        self.status.setText(self.t("ai_generate_done"))

    def on_ai_task_failed(self, error: str) -> None:
        if error in AI_TEXTS.get("ko", {}):
            error = self.t(error)
        message = self.t("ai_error", error=error)
        self.ai_status_label.setText(message)
        self.status.setText(message)
        QMessageBox.warning(self, self.t("ai_panel_title"), message)

    def on_ai_thread_finished(self) -> None:
        self.set_ai_busy(False)
        self.ai_task_thread = None
        self.ai_task_kind = None

    def open_media(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, self.t("media_dialog"), "", SUPPORTED_MEDIA)
        if not filename:
            return
        self.media_path = Path(filename)
        self.player.setSource(QUrl.fromLocalFile(filename))
        self.file_label.setText(self.media_path.name)
        if is_video_file(self.media_path):
            self.media_surface.setCurrentWidget(self.video)
            self.set_cover_image(None)
        else:
            self.media_surface.setCurrentWidget(self.cover_label)
            self.set_cover_image(extract_mp3_cover(self.media_path))
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("file_loaded", name=self.media_path.name))

    def import_srt(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, self.t("srt_dialog"), "", SUPPORTED_SRT)
        if not filename:
            return
        try:
            lyrics, starts, ends = parse_srt(read_text_smart(Path(filename)))
        except OSError as exc:
            QMessageBox.warning(
                self, self.t("srt_read_failed_title"), self.t("srt_import_error", error=str(exc))
            )
            return
        if not lyrics:
            QMessageBox.warning(self, self.t("srt_read_failed_title"), self.t("srt_read_failed_body"))
            return

        self.lyrics = lyrics
        self.starts = starts
        self.ends = ends
        self.ai_review_rows.clear()
        self.current_line = 0
        self.lyrics_edit.setPlainText("\n".join(self.lyrics))
        self.refresh_table()
        self.select_current_line()
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("srt_loaded", count=len(self.lyrics)))

    def import_lyrics(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(self, self.t("txt_dialog"), "", "Text files (*.txt);;All files (*.*)")
        if not filename:
            return
        text = read_text_smart(Path(filename))
        self.lyrics_edit.setPlainText(text)
        self.apply_lyrics()

    def save_lyrics_txt(self) -> None:
        text = self.lyrics_edit.toPlainText()
        if not text.strip():
            QMessageBox.information(self, self.t("no_lyrics_title"), self.t("no_lyrics_body"))
            return

        default_name = self.media_path.with_suffix(".txt").name if self.media_path else "lyrics.txt"
        filename, _ = QFileDialog.getSaveFileName(
            self, self.t("txt_save_dialog"), default_name, "Text files (*.txt)"
        )
        if not filename:
            return

        target = path_with_extension(filename, ".txt")
        try:
            target.write_text(text, encoding="utf-8-sig")
        except OSError as exc:
            QMessageBox.warning(
                self, self.t("file_save_failed_title"), self.t("file_save_failed_body", error=str(exc))
            )
            return

        self.status.setText(self.t("txt_saved", path=target))
        QMessageBox.information(self, self.t("saved_title"), self.t("txt_saved_body"))

    def apply_lyrics(self) -> None:
        lines = [line.strip() for line in self.lyrics_edit.toPlainText().splitlines() if line.strip()]
        if not lines:
            QMessageBox.information(self, self.t("no_lyrics_title"), self.t("no_lyrics_body"))
            return
        self.lyrics = lines
        self.starts = [None] * len(lines)
        self.ends = [None] * len(lines)
        self.ai_review_rows.clear()
        self.current_line = 0
        self.refresh_table()
        self.select_current_line()
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("lyrics_applied", count=len(lines)))

    def toggle_play(self) -> None:
        if self.player.source().isEmpty():
            QMessageBox.information(self, self.t("no_file_title"), self.t("no_file_body"))
            return
        if self.player.playbackState() == QMediaPlayer.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    def mark_current_line(self) -> None:
        if self.ai_active:
            return
        if self.player.source().isEmpty():
            QMessageBox.information(self, self.t("no_file_title"), self.t("no_file_body"))
            return
        if not self.lyrics:
            self.apply_lyrics()
            if not self.lyrics:
                return
        if self.current_line >= len(self.lyrics):
            self.status.setText(self.t("all_stamped"))
            return

        position = self.player.position()
        if self.current_line > 0 and self.ends[self.current_line - 1] is None:
            previous_start = self.starts[self.current_line - 1]
            if previous_start is not None:
                self.ends[self.current_line - 1] = max(previous_start + 500, position - 50)

        self.starts[self.current_line] = position
        self.ends[self.current_line] = None
        stamped_line = self.current_line + 1
        self.current_line += 1
        self.refresh_table()
        self.select_current_line()
        self.update_live_lyric(position)
        self.status.setText(self.t("line_stamped", line=stamped_line, time=ms_to_clock(position)))

    def undo_mark(self) -> None:
        if not self.lyrics:
            return
        self.current_line = max(0, self.current_line - 1)
        self.starts[self.current_line] = None
        self.ends[self.current_line] = None
        self.refresh_table()
        self.select_current_line()
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("undo_ready", line=self.current_line + 1))

    def confirm_auto_align_timings(self) -> None:
        if not self.lyrics:
            QMessageBox.information(self, self.t("no_lyrics_title"), self.t("no_lyrics_apply_body"))
            return

        result = QMessageBox.question(
            self,
            self.t("auto_align_title"),
            self.t("auto_align_confirm"),
            QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if result != QMessageBox.StandardButton.Ok:
            return
        self.auto_align_timings()

    def auto_align_timings(self) -> None:
        if len(self.lyrics) < 2:
            return

        lyric_count = len(self.lyrics)
        lyrics_before = list(self.lyrics)
        starts = (list(self.starts) + [None] * lyric_count)[:lyric_count]
        ends = (list(self.ends) + [None] * lyric_count)[:lyric_count]
        starts, ends = fill_missing_timings(starts, ends, self.player.duration())

        for row in range(lyric_count - 1):
            end = ends[row]
            next_end = ends[row + 1]
            if end is None or end <= 0:
                continue
            # Never create a zero/negative interval from overlapping AI output.
            if next_end is not None and end >= next_end:
                continue
            starts[row + 1] = end

        self.starts = starts
        self.ends = ends
        self.lyrics = lyrics_before
        self.sync_lyrics_edit_from_rows()
        self.refresh_table()
        self.select_current_line()
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("auto_align_done"))

    def save_srt(self) -> None:
        if self.ai_active:
            return
        if not self.lyrics:
            QMessageBox.information(self, self.t("no_lyrics_title"), self.t("no_lyrics_apply_body"))
            return
        timed_count = sum(start is not None for start in self.starts)
        if timed_count == 0:
            QMessageBox.warning(self, self.t("sync_incomplete_title"), self.t("srt_nothing_timed"))
            return
        missing_count = len(self.lyrics) - timed_count
        if missing_count:
            result = QMessageBox.question(
                self,
                self.t("sync_incomplete_title"),
                self.t("srt_incomplete_confirm", count=missing_count),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if result != QMessageBox.StandardButton.Yes:
                return

        for row, start in enumerate(self.starts):
            end = self.resolved_end(row)
            if start is not None and end <= start:
                QMessageBox.warning(self, self.t("time_error_title"), self.t("end_before_start", line=row + 1))
                return

        default_name = "lyrics.srt"
        if self.media_path:
            default_name = self.media_path.with_suffix(".srt").name
        filename, _ = QFileDialog.getSaveFileName(self, self.t("save_dialog"), default_name, "SubRip subtitle (*.srt)")
        if not filename:
            return

        target = path_with_extension(filename, ".srt")
        try:
            target.write_text(self.build_srt(), encoding="utf-8-sig")
        except OSError as exc:
            QMessageBox.warning(
                self, self.t("file_save_failed_title"), self.t("file_save_failed_body", error=str(exc))
            )
            return
        self.status.setText(self.t("srt_saved", path=target))
        QMessageBox.information(self, self.t("saved_title"), self.t("saved_body"))

    def build_srt(self) -> str:
        blocks: list[str] = []
        cue_number = 1
        for index, lyric in enumerate(self.lyrics):
            start = self.starts[index]
            if start is None:
                continue
            end = self.resolved_end(index)
            if end <= start:
                continue
            blocks.append(
                f"{cue_number}\n"
                f"{ms_to_srt_time(start)} --> {ms_to_srt_time(end)}\n"
                f"{lyric}\n"
            )
            cue_number += 1
        return "\n".join(blocks)

    def refresh_table(self) -> None:
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.lyrics))
        for row, lyric in enumerate(self.lyrics):
            start = self.starts[row]
            needs_review = row in self.ai_review_rows
            end = self.resolved_end(row) if start is not None else None
            values = [
                f"{row + 1} *" if needs_review else str(row + 1),
                lyric,
                "" if start is None else ms_to_clock(start),
                "" if end is None else ms_to_clock(end),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if needs_review:
                    item.setBackground(QColor("#fff0d3"))
                    item.setToolTip(self.t("ai_review"))
                if column in (COL_NUMBER, COL_START, COL_END):
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, column, item)
        self.table.blockSignals(False)

    def sync_lyrics_edit_from_rows(self) -> None:
        self.lyrics_edit.setPlainText("\n".join(self.lyrics))

    def resolved_end(self, row: int) -> int:
        explicit_end = self.ends[row] if row < len(self.ends) else None
        if explicit_end is not None:
            return explicit_end

        start = self.starts[row] if row < len(self.starts) else None
        if start is None:
            return 0

        if row + 1 < len(self.starts) and self.starts[row + 1] is not None:
            return max(start + 500, self.starts[row + 1] - 50)

        duration = self.player.duration()
        if duration > start:
            return duration
        return start + 3000

    def select_current_line(self) -> None:
        if not self.lyrics:
            return
        row = min(self.current_line, len(self.lyrics) - 1)
        self.table.selectRow(row)
        self.table.scrollToItem(self.table.item(row, COL_NUMBER))

    def show_table_context_menu(self, position) -> None:
        item = self.table.itemAt(position)
        if item is None or item.column() != COL_LYRIC:
            return

        row = item.row()
        self.table.selectRow(row)
        menu = QMenu(self)
        edit_action = menu.addAction("가사 수정")
        selected_action = menu.exec(self.table.viewport().mapToGlobal(position))
        if selected_action == edit_action:
            self.edit_lyric(row)

    def edit_lyric(self, row: int) -> None:
        if row < 0 or row >= len(self.lyrics):
            return
        text, ok = QInputDialog.getText(self, "가사 수정", "수정할 가사:", text=self.lyrics[row])
        if not ok:
            return
        lyric = text.strip()
        if not lyric:
            QMessageBox.information(self, "가사 없음", "빈 가사는 입력할 수 없습니다.")
            return
        self.lyrics[row] = lyric
        self.lyrics_edit.setPlainText("\n".join(self.lyrics))
        self.refresh_table()
        self.table.selectRow(row)
        self.update_live_lyric(self.player.position())
        self.status.setText(f"{row + 1}번 줄 가사를 수정했습니다.")

    def edit_time(self, row: int, column: int) -> None:
        if row < 0 or row >= len(self.lyrics):
            return

        label = "시작" if column == COL_START else "종료"
        current = self.starts[row] if column == COL_START else self.resolved_end(row)
        current_text = "" if current is None else ms_to_clock(current)
        text, ok = QInputDialog.getText(
            self,
            f"{label} 시간 수정",
            "시간을 입력하세요. 예: 01:23.456 또는 00:01:23.456",
            text=current_text,
        )
        if not ok:
            return

        value = parse_time_to_ms(text)
        if value is None:
            QMessageBox.warning(self, "시간 형식 오류", "시간 형식을 확인하세요. 예: 01:23.456")
            return

        if column == COL_START:
            self.starts[row] = value
            self.current_line = row
        else:
            start = self.starts[row]
            if start is not None and value <= start:
                QMessageBox.warning(self, "시간 오류", "종료 시간은 시작 시간보다 뒤여야 합니다.")
                return
            self.ends[row] = value

        self.refresh_table()
        self.table.selectRow(row)
        self.update_live_lyric(self.player.position())
        self.status.setText(f"{row + 1}번 줄 {label} 시간을 {ms_to_clock(value)}로 수정했습니다.")

    def sync_to_lyric(self, row: int) -> None:
        if row < 0 or row >= len(self.starts):
            return
        start = self.starts[row]
        if start is None:
            QMessageBox.information(self, "시작 시간 없음", "이 가사 줄에는 아직 시작 시간이 없습니다.")
            return
        self.current_line = row
        self.player.setPosition(start)
        self.table.selectRow(row)
        self.status.setText(f"{row + 1}번 줄 위치로 이동했습니다: {ms_to_clock(start)}")

    def set_cover_image(self, pixmap: QPixmap | None) -> None:
        self.cover_source = pixmap
        if pixmap is None:
            self.cover_label.clear()
            self.cover_label.setText("커버 이미지 없음")
            return
        self.update_cover_pixmap()

    def update_cover_pixmap(self) -> None:
        if self.cover_source is None:
            return
        target_size = self.cover_label.size()
        if target_size.width() <= 0 or target_size.height() <= 0:
            return
        scaled = self.cover_source.scaled(target_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.cover_label.setPixmap(scaled)

    def update_live_lyric(self, position: int) -> None:
        active_lyric = ""
        for lyric, start, end in zip(self.lyrics, self.starts, self.ends):
            if start is None:
                continue
            resolved_end = end if end is not None else start + 3000
            if start <= position <= resolved_end:
                active_lyric = lyric
                break
        if active_lyric:
            self.live_lyric_label.setText(active_lyric)
        elif self.lyrics:
            self.live_lyric_label.setText("현재 재생 위치에 표시할 가사가 없습니다.")
        else:
            self.live_lyric_label.setText("싱크 가사가 여기에 표시됩니다.")

    def on_table_item_double_clicked(self, item: QTableWidgetItem) -> None:
        row = item.row()
        column = item.column()
        if column == COL_LYRIC:
            self.sync_to_lyric(row)
        elif column in (COL_START, COL_END):
            self.edit_time(row, column)

    def on_table_selection_changed(self) -> None:
        selected = self.table.selectedItems()
        if selected:
            self.current_line = selected[0].row()

    def on_slider_pressed(self) -> None:
        self.user_is_dragging = True

    def on_slider_released(self) -> None:
        self.user_is_dragging = False
        self.player.setPosition(self.position_slider.value())

    def on_position_changed(self, position: int) -> None:
        if not self.user_is_dragging:
            self.position_slider.setValue(position)
        self.time_label.setText(f"{ms_to_clock(position)} / {ms_to_clock(self.player.duration())}")
        self.update_live_lyric(position)

    def on_duration_changed(self, duration: int) -> None:
        self.position_slider.setRange(0, duration)
        self.time_label.setText(f"{ms_to_clock(self.player.position())} / {ms_to_clock(duration)}")
        self.refresh_table()

    def on_playback_state_changed(self, state: QMediaPlayer.PlaybackState) -> None:
        self.play_button.setText("일시정지" if state == QMediaPlayer.PlayingState else "재생")

    def on_player_error(self) -> None:
        error = self.player.errorString()
        if error:
            self.status.setText(f"재생 오류: {error}")

    def show_table_context_menu(self, position) -> None:
        item = self.table.itemAt(position)
        if item is None:
            return

        row = item.row()
        column = item.column()
        if column not in (COL_LYRIC, COL_START, COL_END):
            return
        self.table.selectRow(row)
        menu = QMenu(self)
        edit_action = menu.addAction(self.t("edit_lyric"))
        add_action = None
        delete_action = None
        if column == COL_LYRIC:
            add_action = menu.addAction(self.t("add_lyric"))
            delete_action = menu.addAction(self.t("delete_lyric"))
        selected_action = menu.exec(self.table.viewport().mapToGlobal(position))
        if selected_action == edit_action and column == COL_LYRIC:
            self.edit_lyric(row)
        elif selected_action == edit_action and column in (COL_START, COL_END):
            self.edit_time(row, column)
        elif add_action is not None and selected_action == add_action:
            self.add_blank_lyric_after(row)
        elif delete_action is not None and selected_action == delete_action:
            self.delete_lyric(row)

    def edit_lyric(self, row: int) -> None:
        if row < 0 or row >= len(self.lyrics):
            return
        text, ok = QInputDialog.getText(
            self,
            self.t("edit_lyric"),
            self.t("edit_lyric_label"),
            text=self.lyrics[row],
        )
        if not ok:
            return
        lyric = text.strip()
        if not lyric:
            QMessageBox.information(self, self.t("no_lyrics_title"), self.t("empty_lyric_body"))
            return
        self.lyrics[row] = lyric
        self.sync_lyrics_edit_from_rows()
        self.refresh_table()
        self.table.selectRow(row)
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("lyric_edited", line=row + 1))

    def add_blank_lyric_after(self, row: int) -> None:
        if row < 0 or row >= len(self.lyrics):
            return
        insert_at = row + 1
        self.lyrics.insert(insert_at, "")
        self.starts.insert(insert_at, None)
        self.ends.insert(insert_at, None)
        self.ai_review_rows = {
            review_row if review_row < insert_at else review_row + 1
            for review_row in self.ai_review_rows
        }
        self.ai_review_rows.add(insert_at)
        self.current_line = insert_at
        self.sync_lyrics_edit_from_rows()
        self.refresh_table()
        self.table.selectRow(insert_at)
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("lyric_added", line=row + 1))

    def delete_lyric(self, row: int) -> None:
        if row < 0 or row >= len(self.lyrics):
            return
        deleted_line = row + 1
        del self.lyrics[row]
        del self.starts[row]
        del self.ends[row]
        self.ai_review_rows = {
            review_row if review_row < row else review_row - 1
            for review_row in self.ai_review_rows
            if review_row != row
        }
        self.current_line = min(row, max(0, len(self.lyrics) - 1))
        self.sync_lyrics_edit_from_rows()
        self.refresh_table()
        if self.lyrics:
            self.table.selectRow(self.current_line)
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("lyric_deleted", line=deleted_line))

    def edit_time(self, row: int, column: int) -> None:
        if row < 0 or row >= len(self.lyrics):
            return

        label = self.t("start_label") if column == COL_START else self.t("end_label")
        current = self.starts[row] if column == COL_START else self.resolved_end(row)
        current_text = "" if current is None else ms_to_clock(current)
        text, ok = QInputDialog.getText(
            self,
            self.t("edit_time_title", label=label),
            self.t("edit_time_label"),
            text=current_text,
        )
        if not ok:
            return

        value = parse_time_to_ms(text)
        if value is None:
            QMessageBox.warning(self, self.t("time_format_title"), self.t("time_format_body"))
            return

        if column == COL_START:
            self.starts[row] = value
            self.current_line = row
        else:
            start = self.starts[row]
            if start is not None and value <= start:
                QMessageBox.warning(self, self.t("time_error_title"), self.t("end_after_start_body"))
                return
            self.ends[row] = value

        self.refresh_table()
        self.table.selectRow(row)
        self.update_live_lyric(self.player.position())
        self.status.setText(self.t("time_edited", line=row + 1, label=label, time=ms_to_clock(value)))

    def sync_to_lyric(self, row: int) -> None:
        if row < 0 or row >= len(self.starts):
            return
        start = self.starts[row]
        if start is None:
            QMessageBox.information(self, self.t("no_start_title"), self.t("no_start_body"))
            return
        self.current_line = row
        self.player.setPosition(start)
        self.table.selectRow(row)
        self.status.setText(self.t("jumped", line=row + 1, time=ms_to_clock(start)))

    def set_cover_image(self, pixmap: QPixmap | None) -> None:
        self.cover_source = pixmap
        if pixmap is None:
            self.cover_label.clear()
            self.cover_label.setText(self.t("no_cover"))
            return
        self.update_cover_pixmap()

    def update_live_lyric(self, position: int) -> None:
        active_lyric = ""
        for lyric, start, end in zip(self.lyrics, self.starts, self.ends):
            if start is None:
                continue
            resolved_end = end if end is not None else start + 3000
            if start <= position <= resolved_end:
                active_lyric = lyric
                break
        if active_lyric:
            self.live_lyric_label.setText(active_lyric)
        elif self.lyrics:
            self.live_lyric_label.setText(self.t("live_none"))
        else:
            self.live_lyric_label.setText(self.t("live_default"))

    def on_playback_state_changed(self, state: QMediaPlayer.PlaybackState) -> None:
        self.play_button.setText(self.t("pause") if state == QMediaPlayer.PlayingState else self.t("play"))

    def on_player_error(self) -> None:
        error = self.player.errorString()
        if error:
            self.status.setText(self.t("play_error", error=error))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.update_cover_pixmap()

    def is_typing_lyrics(self) -> bool:
        focus = self.focusWidget()
        return focus is self.lyrics_edit or (
            focus is not None and self.lyrics_edit.isAncestorOf(focus)
        )

    def handle_global_key(self, event: QKeyEvent) -> bool:
        if QApplication.activeModalWidget() is not None or self.is_typing_lyrics():
            return False

        if event.modifiers() == Qt.NoModifier:
            if event.key() == Qt.Key_Space:
                self.mark_current_line()
                return True
            if event.key() == Qt.Key_P:
                self.toggle_play()
                return True

        return False

    def closeEvent(self, event) -> None:
        if self.ai_active:
            QMessageBox.information(self, self.t("ai_panel_title"), self.t("ai_close_busy"))
            event.ignore()
            return
        super().closeEvent(event)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.media_surface and event.type() == QEvent.Resize:
            self.update_cover_pixmap()
        if event.type() == QEvent.KeyPress and isinstance(event, QKeyEvent):
            if self.handle_global_key(event):
                return True
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if self.handle_global_key(event):
            event.accept()
            return

        super().keyPressEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = SyncWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
