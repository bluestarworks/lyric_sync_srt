import json
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import requests
from PySide6.QtCore import QThread, Signal

from lyric_alignment import AlignmentError, align_lyrics


MODEL_FILE_NAMES = {
    "base": "ggml-base.bin",
    "small": "ggml-small.bin",
    "medium": "ggml-medium.bin",
    "large": "ggml-large-v3.bin",
}
MODEL_BASE_URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main"

AI_TEXTS = {
    "ko": {
        "app_title": "가사 싱크 SRT변환기 AI",
        "ai_panel_title": "AI 자동 자막",
        "ai_language_label": "언어",
        "ai_language_auto": "자동감지",
        "ai_model_label": "모델",
        "ai_download": "모델 받기",
        "ai_generate": "AI 자막 생성",
        "ai_bootstrap": "base 모델을 준비하는 중입니다.",
        "ai_download_done": "모델 다운로드가 완료되었습니다: {model} ({folder})",
        "ai_download_folder_title": "모델 다운로드 폴더 선택",
        "ai_download_start": "{model} 모델을 다운로드하는 중입니다...",
        "ai_generate_start": "{model} 모델로 자막을 생성하는 중입니다...",
        "ai_generate_done": "AI 자막 생성이 완료되었습니다.",
        "ai_no_media": "먼저 미디어 파일을 여세요.",
        "ai_busy": "AI 작업이 진행 중입니다.",
        "ai_error": "AI 오류: {error}",
    },
    "en": {
        "app_title": "Lyric Sync SRT Converter AI",
        "ai_panel_title": "AI Auto Captions",
        "ai_language_label": "Language",
        "ai_language_auto": "Auto detect",
        "ai_model_label": "Model",
        "ai_download": "Download Model",
        "ai_generate": "Generate Captions",
        "ai_bootstrap": "Preparing the base model.",
        "ai_download_done": "Model download complete: {model} ({folder})",
        "ai_download_folder_title": "Select Model Download Folder",
        "ai_download_start": "Downloading {model} model...",
        "ai_generate_start": "Generating captions with {model}...",
        "ai_generate_done": "AI caption generation is complete.",
        "ai_no_media": "Open a media file first.",
        "ai_busy": "An AI task is already running.",
        "ai_error": "AI error: {error}",
    },
    "ja": {
        "app_title": "歌詞同期 SRT変換機 AI",
        "ai_panel_title": "AI 自動字幕",
        "ai_language_label": "言語",
        "ai_language_auto": "自動検出",
        "ai_model_label": "モデル",
        "ai_download": "モデルを取得",
        "ai_generate": "字幕を生成",
        "ai_bootstrap": "base モデルを準備しています。",
        "ai_download_done": "モデルのダウンロードが完了しました: {model} ({folder})",
        "ai_download_folder_title": "モデルの保存フォルダを選択",
        "ai_download_start": "{model} モデルをダウンロード中です...",
        "ai_generate_start": "{model} モデルで字幕を生成中です...",
        "ai_generate_done": "AI字幕の生成が完了しました。",
        "ai_no_media": "先にメディアファイルを開いてください。",
        "ai_busy": "AI処理がすでに実行中です。",
        "ai_error": "AIエラー: {error}",
    },
    "es": {
        "app_title": "Conversor SRT de Letras Sincronizadas AI",
        "ai_panel_title": "Subtítulos IA",
        "ai_language_label": "Idioma",
        "ai_language_auto": "Automático",
        "ai_model_label": "Modelo",
        "ai_download": "Descargar modelo",
        "ai_generate": "Generar subtítulos",
        "ai_bootstrap": "Preparando el modelo base.",
        "ai_download_done": "Descarga completada: {model} ({folder})",
        "ai_download_folder_title": "Seleccionar carpeta del modelo",
        "ai_download_start": "Descargando el modelo {model}...",
        "ai_generate_start": "Generando subtítulos con {model}...",
        "ai_generate_done": "La generación de subtítulos con IA ha terminado.",
        "ai_no_media": "Abre primero un archivo multimedia.",
        "ai_busy": "Ya hay una tarea de IA en curso.",
        "ai_error": "Error de IA: {error}",
    },
    "zh": {
        "app_title": "歌词同步 SRT 转换器 AI",
        "ai_panel_title": "AI 自动字幕",
        "ai_language_label": "语言",
        "ai_language_auto": "自动检测",
        "ai_model_label": "模型",
        "ai_download": "下载模型",
        "ai_generate": "生成字幕",
        "ai_bootstrap": "正在准备 base 模型。",
        "ai_download_done": "模型下载完成: {model} ({folder})",
        "ai_download_folder_title": "选择模型下载文件夹",
        "ai_download_start": "正在下载 {model} 模型...",
        "ai_generate_start": "正在使用 {model} 生成字幕...",
        "ai_generate_done": "AI 字幕生成已完成。",
        "ai_no_media": "请先打开媒体文件。",
        "ai_busy": "AI 任务正在进行中。",
        "ai_error": "AI 错误: {error}",
    },
}

ALIGNMENT_TEXTS = {
    "ko": ["AI 가사 자동 생성", "입력 가사를 음원과 맞추는 중입니다...", "가사 싱크 완료: {total}줄 · 검토 필요 {review}줄", "왼쪽 가사 입력창에 가사를 입력하세요.", "가사와 음성 인식 결과가 충분히 일치하지 않습니다. 언어 또는 모델을 바꿔 다시 시도하세요.", "가사가 너무 깁니다. 30,000자 이하로 나누어 작업하세요.", "기존 가사와 타이밍을 AI 작업 결과로 교체합니다. 계속할까요?", "취소", "AI 작업이 취소되었습니다.", "가사 싱크", "검토 필요", "오디오 변환 중...", "음성 인식 중... {percent}%", "AI 작업이 진행 중입니다. 취소 후 작업이 끝나면 닫아주세요."],
    "en": ["Auto-sync Lyrics", "Aligning supplied lyrics to the audio...", "Lyrics aligned: {total} lines · {review} to review", "Enter lyrics in the lyrics editor first.", "The lyrics do not match enough recognized audio. Try a different language or model.", "Split lyrics into sections of 30,000 characters or fewer.", "Replace the existing lyrics and timing with the AI result?", "Cancel", "AI task cancelled.", "Lyric Sync", "Review needed", "Converting audio...", "Recognizing audio... {percent}%", "An AI task is running. Cancel it and wait before closing."],
    "ja": ["歌詞を自動同期", "入力された歌詞を音声に合わせています...", "同期完了: {total}行 · 要確認 {review}行", "先に歌詞を入力してください。", "歌詞と音声認識結果が十分に一致しません。言語またはモデルを変更してください。", "歌詞を30,000文字以下に分割してください。", "既存の歌詞と時間をAIの結果で置き換えますか？", "キャンセル", "AI処理をキャンセルしました。", "歌詞同期", "要確認", "音声を変換中...", "音声を認識中... {percent}%", "AI処理中です。キャンセルして処理終了後に閉じてください。"],
    "es": ["Sincronizar letras con IA", "Alineando la letra con el audio...", "Letra sincronizada: {total} líneas · {review} por revisar", "Introduce la letra primero.", "La letra no coincide con suficiente audio reconocido. Prueba otro idioma o modelo.", "Divide la letra en secciones de hasta 30.000 caracteres.", "¿Reemplazar la letra y los tiempos actuales por el resultado de IA?", "Cancelar", "Tarea de IA cancelada.", "Sincronización", "Revisar", "Convirtiendo audio...", "Reconociendo audio... {percent}%", "Hay una tarea de IA activa. Cancélala y espera antes de cerrar."],
    "zh": ["AI 歌词自动同步", "正在将输入的歌词与音频对齐...", "歌词同步完成：{total}行 · 待检查 {review}行", "请先在歌词输入框中输入歌词。", "歌词与识别结果匹配不足，请更换语言或模型重试。", "请将歌词分成不超过30,000字的段落。", "是否用AI结果替换现有歌词和时间？", "取消", "AI任务已取消。", "歌词同步", "待检查", "正在转换音频...", "正在识别音频... {percent}%", "AI任务正在运行，请取消并等待任务结束后再关闭。"],
}
ALIGNMENT_KEYS = ["ai_align", "ai_align_start", "ai_align_done", "ai_no_lyrics", "ai_alignment_failed", "ai_lyrics_too_long", "ai_replace_confirm", "ai_cancel", "ai_cancelled", "sync_title", "ai_review", "ai_converting", "ai_recognizing", "ai_close_busy"]
for _language, _values in ALIGNMENT_TEXTS.items():
    AI_TEXTS[_language].update(zip(ALIGNMENT_KEYS, _values))

MODEL_UI_TEXTS = {
    "ko": {
        "ai_model_recommend": "가사 자동 싱크는 medium 이상의 모델을 권장합니다.",
        "ai_model_location": "선택 모델 위치: {location}",
        "ai_model_bundled": "앱에 포함됨",
        "ai_model_missing": "다운로드되지 않음",
    },
    "en": {
        "ai_model_recommend": "For lyric auto-sync, medium or larger is recommended.",
        "ai_model_location": "Selected model: {location}",
        "ai_model_bundled": "Bundled with the app",
        "ai_model_missing": "Not downloaded",
    },
    "ja": {
        "ai_model_recommend": "歌詞の自動同期には medium 以上を推奨します。",
        "ai_model_location": "選択モデルの場所: {location}",
        "ai_model_bundled": "アプリに同梱",
        "ai_model_missing": "未ダウンロード",
    },
    "es": {
        "ai_model_recommend": "Para sincronizar letras se recomienda medium o superior.",
        "ai_model_location": "Modelo seleccionado: {location}",
        "ai_model_bundled": "Incluido en la aplicación",
        "ai_model_missing": "No descargado",
    },
    "zh": {
        "ai_model_recommend": "歌词自动同步建议使用 medium 或更大的模型。",
        "ai_model_location": "所选模型位置：{location}",
        "ai_model_bundled": "已内置于应用",
        "ai_model_missing": "尚未下载",
    },
}
for _language, _values in MODEL_UI_TEXTS.items():
    AI_TEXTS[_language].update(_values)


def bundled_models_dir() -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / "assets" / "models"


def user_models_dir() -> Path:
    root = os.environ.get("LOCALAPPDATA")
    if root:
        return Path(root) / "BlueStarWorks" / "LyricSyncSRT_AI" / "models"
    return Path.home() / ".lyric_sync_srt_ai" / "models"


def app_data_dir() -> Path:
    root = os.environ.get("LOCALAPPDATA")
    if root:
        return Path(root) / "BlueStarWorks" / "LyricSyncSRT_AI"
    return Path.home() / ".lyric_sync_srt_ai"


def settings_path() -> Path:
    return app_data_dir() / "settings.json"


def load_settings() -> dict:
    path = settings_path()
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_settings(settings: dict) -> None:
    path = settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")


def preferred_models_dir() -> Path | None:
    folder = load_settings().get("models_dir")
    if not folder:
        return None
    return Path(str(folder))


def set_preferred_models_dir(directory: Path) -> None:
    settings = load_settings()
    settings["models_dir"] = str(directory)
    save_settings(settings)


def selected_model_name() -> str:
    model_name = str(load_settings().get("selected_model", "base"))
    return model_name if model_name in MODEL_FILE_NAMES else "base"


def set_selected_model_name(model_name: str) -> None:
    if model_name not in MODEL_FILE_NAMES:
        return
    settings = load_settings()
    settings["selected_model"] = model_name
    save_settings(settings)


def saved_model_dir(model_name: str) -> Path | None:
    model_dirs = load_settings().get("model_dirs", {})
    if not isinstance(model_dirs, dict):
        return None
    folder = model_dirs.get(model_name)
    return Path(str(folder)) if folder else None


def set_saved_model_dir(model_name: str, directory: Path) -> None:
    settings = load_settings()
    model_dirs = settings.get("model_dirs")
    if not isinstance(model_dirs, dict):
        model_dirs = {}
        settings["model_dirs"] = model_dirs
    model_dirs[model_name] = str(directory)
    settings["models_dir"] = str(directory)
    save_settings(settings)


def model_file_name(model_name: str) -> str:
    return MODEL_FILE_NAMES.get(model_name, f"ggml-{model_name}.bin")


def model_url(model_name: str) -> str:
    return f"{MODEL_BASE_URL}/{model_file_name(model_name)}"


def find_model_path(model_name: str) -> Path | None:
    filename = model_file_name(model_name)
    directories = [bundled_models_dir()]
    saved = saved_model_dir(model_name)
    if saved is not None:
        directories.append(saved)
    preferred = preferred_models_dir()
    if preferred is not None:
        directories.append(preferred)
    directories.append(user_models_dir())

    for directory in directories:
        path = directory / filename
        if path.is_file():
            return path
    return None


def is_model_cached(model_name: str) -> bool:
    return find_model_path(model_name) is not None


def ensure_model(model_name: str, cancelled=None) -> Path:
    cached = find_model_path(model_name)
    if cached is not None:
        return cached

    return download_model_to_dir(model_name, user_models_dir(), cancelled)


def download_model_to_dir(model_name: str, download_dir: Path, cancelled=None) -> Path:
    download_dir.mkdir(parents=True, exist_ok=True)
    file_path = download_dir / model_file_name(model_name)
    if file_path.is_file():
        set_saved_model_dir(model_name, download_dir)
        return file_path

    temp_path = file_path.with_suffix(file_path.suffix + ".download")
    temp_path.unlink(missing_ok=True)
    try:
        with requests.get(model_url(model_name), stream=True, timeout=(15, 60)) as response:
            response.raise_for_status()
            with temp_path.open("wb") as handle:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if cancelled and cancelled():
                        raise InterruptedError("Download cancelled")
                    if chunk:
                        handle.write(chunk)
        temp_path.replace(file_path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    set_saved_model_dir(model_name, download_dir)
    return file_path


def convert_media_to_wav(media_path: Path) -> Path:
    from imageio_ffmpeg import get_ffmpeg_exe

    temp_file = tempfile.NamedTemporaryFile(prefix="lyric_sync_ai_", suffix=".wav", delete=False)
    temp_path = Path(temp_file.name)
    temp_file.close()

    command = [
        get_ffmpeg_exe(),
        "-y",
        "-i",
        str(media_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-sample_fmt",
        "s16",
        "-f",
        "wav",
        str(temp_path),
    ]
    try:
        subprocess.run(
            command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    return temp_path


class AiTaskThread(QThread):
    finished_download = Signal(str, str)
    finished_transcribe = Signal(list)
    finished_align = Signal(list, list)
    progress = Signal(str, int)
    cancelled = Signal()
    failed = Signal(str)

    def __init__(
        self,
        task: str,
        model_name: str,
        media_path: Path | None = None,
        download_dir: Path | None = None,
        language_code: str | None = None,
        lyrics: list[str] | None = None,
    ) -> None:
        super().__init__()
        self.task = task
        self.model_name = model_name
        self.media_path = media_path
        self.download_dir = download_dir
        self.language_code = language_code
        self.lyrics = list(lyrics or [])

    def run(self) -> None:
        try:
            if self.task == "download":
                target_dir = self.download_dir or user_models_dir()
                model_path = download_model_to_dir(self.model_name, target_dir, self.isInterruptionRequested)
                self.finished_download.emit(self.model_name, str(model_path.parent))
                return

            model_path = ensure_model(self.model_name, self.isInterruptionRequested)

            if self.media_path is None:
                raise RuntimeError("media_path is required for transcription")

            from pywhispercpp.model import Model

            self.progress.emit("ai_converting", 0)
            wav_path = convert_media_to_wav(self.media_path)
            try:
                if self.isInterruptionRequested():
                    self.cancelled.emit()
                    return
                with wave.open(str(wav_path), "rb") as audio:
                    duration_ms = int(audio.getnframes() * 1000 / audio.getframerate())
                model_params = {
                    "print_progress": False,
                    "print_realtime": False,
                    "print_timestamps": False,
                    "language": self.language_code or "auto",
                    "translate": False,
                }
                if self.task == "align":
                    model_params.update(token_timestamps=True, max_len=1, split_on_word=True)
                model = Model(str(model_path), **model_params)
                self.progress.emit("ai_recognizing", 0)
                segments = model.transcribe(
                    str(wav_path),
                    abort_callback=self.isInterruptionRequested,
                    new_segment_callback=lambda s: self.progress.emit(
                        "ai_recognizing", min(99, int(s.t1 * 1000 / max(1, duration_ms)))
                    ),
                )
                if self.isInterruptionRequested():
                    self.cancelled.emit()
                    return
                rows: list[tuple[str, int, int]] = []
                for segment in segments:
                    text = segment.text.strip()
                    if not text:
                        continue
                    start = max(0, int(segment.t0 * 10))
                    end = max(start + 1, int(segment.t1 * 10))
                    rows.append((text, start, end))
                if self.task == "align":
                    self.progress.emit("ai_align_start", 100)
                    aligned, review = align_lyrics(self.lyrics, rows, duration_ms)
                    self.finished_align.emit(aligned, review)
                else:
                    self.finished_transcribe.emit(rows)
            finally:
                if wav_path != self.media_path:
                    wav_path.unlink(missing_ok=True)
        except AlignmentError as exc:
            self.failed.emit(str(exc))
        except Exception as exc:
            if self.isInterruptionRequested():
                self.cancelled.emit()
                return
            self.failed.emit(str(exc))
