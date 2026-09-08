AI 자막·가사 SRT 변환기

mp3, wav, mp4 파일을 재생하면서 가사 줄의 시작 시간을 찍고 SRT 파일로 저장하는 Windows용 프로그램입니다.

이 프로젝트는 하나의 코드베이스에서 Free 버전과 AI 버전을 나눠 빌드합니다.

## 버전 구조

- Free 버전: 수동 가사 싱크, SRT 불러오기/저장, 가사 편집, 타이밍 편집 기능 제공
- AI 버전: Free 기능에 AI 자동 자막 생성, 입력 가사 자동 싱크, 모델 다운로드, 언어 선택 기능 추가

## 실행 진입점

- `main_free.py`: Free 버전 실행 진입점
- `main_ai.py`: AI 버전 실행 진입점
- `main.py`: 공통 UI와 핵심 기능
- `ai_subtitle.py`: AI 자동 자막 전용 기능
- `lyric_alignment.py`: 입력 가사와 인식된 음성의 시간 대조
- `ui_theme.py`: 공통 화면 스타일과 긴 제목/파일명 표시
- `app_config.py`: Free/AI 기능 구분 설정

## 사용 방법

1. `파일 열기`로 mp3, wav, mp4 파일을 선택합니다.
2. 가사를 붙여넣거나 `TXT 불러오기`로 텍스트 파일을 불러옵니다.
3. 이미 싱크가 있는 파일은 `SRT 불러오기`로 가사와 시간을 함께 불러올 수 있습니다.
4. `가사 적용`을 누릅니다.
5. 재생하면서 가사가 시작되는 시점마다 `Space`를 눌러 시간을 찍습니다.
6. 모든 줄을 맞춘 뒤 `SRT 저장`을 누릅니다.

`SRT 저장`에서 확장자를 생략해도 `.srt`가 자동으로 붙습니다. 시작 시간이 없는 가사가 일부 있으면 제외되는 줄 수를 확인한 뒤, 시간이 입력된 줄만 저장할 수 있습니다. 저장된 자막 번호는 1번부터 연속으로 정리됩니다.

가사 입력창의 `TXT 저장하기`는 현재 입력된 가사를 공백과 줄바꿈을 유지한 UTF-8 TXT 파일로 저장합니다. 확장자를 생략하면 `.txt`가 자동으로 붙습니다.

## 편집 기능

- 가사 싱크 표에서 가사 셀을 오른쪽 클릭하면 `수정`, `추가`, `삭제`를 사용할 수 있습니다.
- 시작/종료 시간 셀은 더블 클릭 또는 오른쪽 클릭으로 수정할 수 있습니다.
- 가사 셀을 더블 클릭하면 해당 가사의 시작 시간으로 재생 위치가 이동합니다.
- `타이밍 자동 정렬`은 빈 시간 구간을 앞뒤 타이밍 사이에 배분하고, 각 줄의 종료 시간을 다음 줄의 시작 시간에 맞춥니다.

## 단축키

- `Space`: 현재 가사 줄 시작 시간 찍기
- `P`: 재생 / 일시정지
- `Ctrl+S`: SRT 저장

## 입력 가사로 AI 싱크 생성

1. AI 버전에서 음원 또는 영상을 열고, 왼쪽 입력창에 실제 노래 가사를 줄별로 입력합니다.
2. 언어와 모델을 선택합니다. `자동감지`가 기본이며, 선택한 모델은 두 AI 기능에 공통으로 사용됩니다.
3. `AI 가사 자동 생성`을 누릅니다. `가사 적용`을 먼저 누를 필요는 없습니다.
4. 교체 확인 후 작업이 끝나면 원래 가사 문장과 줄 구성을 유지한 채 가사 싱크 표에 시간이 채워집니다. 시간이 비어 있는 줄은 `타이밍 자동 정렬`에서 앞뒤 시간 사이에 자동 배분할 수 있습니다.
5. `*`와 연한 노란색으로 표시되는 줄은 검토합니다. 자동 정렬 후에도 시간이 비어 있는 줄은 수동으로 지정해야 SRT에 포함할 수 있습니다.
6. 재생으로 싱크를 확인한 후 `SRT 저장`을 누릅니다.

`AI 자막 생성`은 음성을 받아쓰고, `AI 가사 자동 생성`은 입력된 가사를 보존하여 인식된 음성의 타임스탬프에 맞춥니다. 새 가사 문장을 창작하는 기능은 아닙니다.

현재 방식은 whisper.cpp의 토큰 타임스탬프와 문자열 대조를 사용하는 보조 정렬이며, 전용 음향 강제 정렬 모델은 아닙니다. 반주가 크거나 발음이 늘어지는 노래, 반복 후렴, 음원과 다른 가사는 오차가 생길 수 있습니다. 충분히 일치하지 않는 줄에는 시간을 임의로 배정하지 않습니다. 표시가 없는 줄도 최종 재생 확인을 권장합니다. 모델 추가 설치 없이 동봉된 base로 실행할 수 있습니다.

진행 중에는 원본 파일/가사 변경이 잠기며, `취소` 또는 오류 발생 시 기존 편집 내용이 유지됩니다. 취소는 처리 단계가 종료되는 시점에 반영될 수 있습니다.

다운로드되어 사용할 수 있는 모델은 모델 선택 목록에서 녹색 체크 아이콘으로 표시됩니다. 모델을 선택하면 바로 아래에 저장 폴더가 표시되며, 앱을 종료한 뒤 다시 실행해도 마지막으로 선택한 모델이 자동 선택됩니다. 앱에 포함된 base 모델은 폴더 경로 대신 `앱에 포함됨`으로 표시됩니다. 가사 자동 싱크의 인식률을 높이려면 medium 이상의 모델을 권장합니다.

## 검증

```bat
.venv\Scripts\python.exe -m unittest discover -s tests -p test_*.py
.venv\Scripts\python.exe tests\check_ui.py
```

`tests/smoke_ai.py`는 `verification/jfk.wav`에 whisper.cpp 공식 예제 음성이 있을 때 실제 base 모델의 싱크 생성을 확인합니다. 노래 음원에 대한 인식률 보증 테스트는 아닙니다.

## 빌드

Free 버전만 빌드:

```bat
python -m pip install -r requirements_free.txt
build_free_exe.bat
```

AI 버전 빌드:

```bat
python -m pip install -r requirements.txt
build_ai_exe.bat
```

두 버전 모두 빌드:

```bat
build_all_exe.bat
```

빌드 결과:

- `dist\LyricSyncSRT_Free.exe`
- `dist\LyricSyncSRT_AI.exe`

## English

### AI Subtitle & Lyrics SRT Converter

A Windows desktop application for playing MP3, WAV, and MP4 files, syncing lyrics or subtitles, and exporting them as SRT files. The AI edition can generate speech captions and align supplied lyrics to the audio.

### Editions

- **Free:** Manual lyric synchronization, SRT import/export, lyric editing, and timing editing.
- **AI:** All Free features plus AI caption generation, AI lyric alignment, language selection, and downloadable Whisper models.

### How to Use

1. Select an MP3, WAV, or MP4 file with **Open File**.
2. Paste lyrics into the editor or choose **Open TXT**. Use **Save TXT** to save the current lyric text.
3. To continue editing an existing subtitle file, choose **Open SRT**. Lyrics and timing data will be loaded together.
4. Select **Apply Lyrics**.
5. Press **Space** whenever the current lyric line begins. Use **P** to play or pause.
6. Review the timing table and choose **Save SRT**.

SRT and TXT extensions are added automatically when omitted. Lines without a start time are reported before saving and are excluded only after confirmation. SRT cue numbers are rewritten consecutively.

### Editing and Automatic Timing

- Right-click a lyric cell to **Edit**, **Add**, or **Delete** a line.
- Right-click or double-click a start/end time to edit it.
- Double-click a lyric line to move playback to its start time.
- **Auto Align Timing** matches each lyric end to the next start. Untimed lines are distributed between nearby known timings; inferred lines remain marked for review.

### AI Features

1. Open a media file in the AI edition.
2. Select a language or keep **Auto detect**. Select a model; `base` is bundled with the application.
3. Use **Generate Captions** to create subtitles from recognized speech, or **Sync Lyrics with AI** to align lyrics already entered in the editor.
4. Review lines marked for review, then save the result as SRT.

Medium or larger models are recommended for lyric alignment. Recognition may be less accurate with loud instrumentals, extended singing, repeated choruses, or lyrics that differ from the recording. The AI lyric feature aligns supplied lyrics; it does not write new lyrics.

Downloaded models are shown with a green check mark. The selected model folder is displayed and the last selected model is restored on the next launch. Model downloads can be saved to a folder chosen by the user.

### Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `Space` | Mark the start time of the current lyric line |
| `P` | Play / pause |
| `Ctrl+S` | Save SRT |

### Build

```bat
python -m pip install -r requirements.txt
build_ai_exe.bat
```

The AI executable is created at `dist\LyricSyncSRT_AI.exe`.

## 日本語

### AI字幕・歌詞 SRT変換ツール

MP3、WAV、MP4を再生しながら歌詞や字幕のタイミングを合わせ、SRTファイルとして保存できるWindows用デスクトップアプリです。AI版では音声から字幕を生成し、入力した歌詞を音声のタイムスタンプに合わせることもできます。

### エディション

- **Free版:** 手動歌詞同期、SRTの読み込み・保存、歌詞編集、タイミング編集。
- **AI版:** Free版の機能に加えて、AI字幕生成、AI歌詞同期、言語選択、Whisperモデルのダウンロードに対応。

### 使い方

1. **ファイルを開く**からMP3、WAV、MP4を選択します。
2. 歌詞を入力欄に貼り付けるか、**TXTを開く**で読み込みます。入力中の歌詞は**TXT保存**で保存できます。
3. 既存の字幕を編集する場合は**SRTを開く**を選択します。歌詞とタイミングが同時に読み込まれます。
4. **歌詞適用**を押します。
5. 歌詞が始まるたびに**Space**を押して開始時間を記録します。**P**で再生・一時停止できます。
6. タイミング表を確認して**SRT保存**を押します。

拡張子を入力しなくても、SRTには`.srt`、TXTには`.txt`が自動で追加されます。開始時間のない行は保存前に確認が表示され、同意した場合だけSRTから除外されます。SRTの字幕番号は連番に整理されます。

### 編集と自動整列

- 歌詞セルを右クリックすると、**修正**、**追加**、**削除**ができます。
- 開始・終了時間は右クリックまたはダブルクリックで編集できます。
- 歌詞をダブルクリックすると、その歌詞の開始位置へ再生位置が移動します。
- **タイミング自動整列**は、各歌詞の終了時間を次の歌詞の開始時間に合わせます。時間のない連続行は前後の時間から均等に計算され、推定された行には確認用の印が残ります。

### AI機能

1. AI版でメディアファイルを開きます。
2. 言語を選択するか、**自動検出**を使用します。モデルを選択します。`base`モデルはアプリに内蔵されています。
3. **字幕を生成**は音声から字幕を作成し、**AIで歌詞を同期**は入力済みの歌詞を音声に合わせます。
4. 確認が必要な行を見直してからSRTを保存します。

歌詞の自動同期にはmedium以上のモデルを推奨します。伴奏が大きい場合、歌声を長く伸ばす場合、繰り返しの多いサビ、録音と異なる歌詞では誤差が出ることがあります。AI歌詞機能は入力された歌詞を同期する機能で、新しい歌詞を作成する機能ではありません。

ダウンロード済みのモデルには緑色のチェックマークが表示されます。選択中のモデルの保存場所が表示され、次回起動時には前回のモデルが自動選択されます。モデルの保存先はユーザーが選択できます。

### キーボードショートカット

| キー | 操作 |
| --- | --- |
| `Space` | 現在の歌詞行の開始時間を記録 |
| `P` | 再生 / 一時停止 |
| `Ctrl+S` | SRTを保存 |

### ビルド

```bat
python -m pip install -r requirements.txt
build_ai_exe.bat
```

AI実行ファイルは`dist\LyricSyncSRT_AI.exe`に作成されます。
