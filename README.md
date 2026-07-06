
# 가사 싱크 SRT변환기 AI
mp3, wav, mp4 파일을 재생하면서 가사 줄마다 시작 시간을 찍고 SRT 파일로 저장하는 Windows용 1차 버전 프로그램입니다.
AI 버전에서는 `base` 모델을 기본값으로 자동 준비하고, `small`, `medium`, `large` 모델을 직접 내려받아 사용할 수 있습니다.

## 사용 방법

1. `파일 열기`로 mp3, wav, mp4 파일을 선택합니다.
2. 가사를 붙여넣거나 `TXT 불러오기`로 텍스트 파일을 불러옵니다.
   이미 싱크가 있는 파일은 `SRT 불러오기`로 가사와 시간을 함께 불러올 수 있습니다.
3. `가사 적용`을 누릅니다.
4. 재생하면서 가사가 시작되는 순간마다 `Space`를 누릅니다.
5. 모든 줄을 찍은 뒤 `SRT 저장`을 누릅니다.

## 표 편집

- 가사 칸을 마우스 오른쪽 버튼으로 누르면 `가사 수정` 메뉴가 표시됩니다.
- 가사 칸을 더블 클릭하면 해당 가사의 시작 시간으로 재생 위치가 이동합니다.
- 시작 또는 종료 칸을 더블 클릭하면 시간을 직접 입력해 수정할 수 있습니다.
- 재생 중에는 현재 시간 구간에 맞는 가사가 플레이어 화면에 표시됩니다.
- 오른쪽 위 `언어설정`에서 한국어, 영어, 일본어, 스페인어, 중국어 UI를 선택할 수 있습니다.

## 단축키

- `Space`: 현재 가사 줄 시작 시간 찍기
- `P`: 재생 / 일시정지
- `Ctrl+S`: SRT 저장

#한국어, 영어, 스페인, 일본어, 중국어 지원

# AI-Powered Lyrics-to-SRT Converter
This is an initial Windows application that allows you to mark the start time for each line of lyrics while playing MP3, WAV, or MP4 files and save the result as an SRT file.
In the AI ​​version, the `base` model is automatically prepared by default, and users can manually download and use the `small`, `medium`, and `large` models.

## How to use it

1. Select the mp3, wav, mp4 file as 'Open File'.
2. Paste lyrics or import a text file with 'Bring TXT'
   Files that already have syncs can be called 'bring SRT' together with lyrics and time.
3. Click Apply Lyrics.
4. Press 'Space' whenever the lyrics start while playing.
5. Take all the lines and press 'Save SRT'.

## Edit Table

- Right-click the lyric compartment to display the 'Modify Lyrics' menu.
- Double-click a lyric column to move the playback position to the start time of that lyric.
- Double-click the Start or End column to modify it by entering the time directly.
- During playback, the player screen displays lyrics that fit the current time interval.
- You can select Korean, English, Japanese, Spanish, and Chinese UI in the upper-right 'Language Settings'.

## Shortcut key

- 'Space': Taking the start time of the current lyric line
- 'P': Play/Pause
- 'Ctrl+S': Save SRT

#Korean, English, Spanish, Japanese, and Chinese support
