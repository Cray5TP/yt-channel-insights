<p align="center"><img src="assets/hero.ko.png" alt="채널 중앙값을 넘긴 영상 찾기. 과학 채널 최고 영상은 중앙값의 7.2배, 2초, API 키 없음." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-5_passing-00a888?style=flat-square" alt="5 tests passing">
  <img src="https://img.shields.io/badge/API_key-none-e76624?style=flat-square" alt="no API key">
</p>

<h1 align="center">🎯 한 영상이 채널 중앙값의 7.2배 조회수를 냈어요.<br>API 키 없이 2초 만에 찾았어요.</h1>

<h3 align="center">yt-dlp 위에 얹은 파일 하나짜리 CLI예요. 채널의 최근 영상을 그 채널 자신의 중앙값과 비교해 순위를 매기고, 인기 댓글과 자막도 가져와요.<br>공개 채널 2곳, 영상 59개, 명령 4번, 합계 17초로 측정했어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 2.1초</h2><b>채널 하나의 영상 30개 순위</b><br><sub><code>--flat-playlist</code> 요청 한 번, 영상별 호출 없음</sub></td>
<td align="center" width="33%"><h2>🎯 59개 중 1개</h2><b>5배 이상 돌파 영상</b><br><sub>강함(2-5배) 3개, 약함(1.5-2배) 3개 더</sub></td>
<td align="center" width="33%"><h2>💬 댓글 100개</h2><b>영상당 6.5초</b><br><sub>좋아요 순 인기 댓글, 로그인 없이</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="두 채널의 영상을 채널 중앙값 대비 배수로 표시" width="100%"></p>

<p align="center"><img src="assets/flow.ko.gif" alt="최근 영상 30개의 막대가 자라고 하나만 중앙값의 7.2배로 튀어나와요" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="적용 전과 후 비교" width="100%"></p>

왼쪽은 가상의 40개 영상 채널에서 yt-dlp가 주는 원본 목록, 오른쪽은 같은 목록에 `outliers` 명령을 돌린 실제 출력이에요(yt-dlp 호출만 목록으로 대체, 네트워크 없음). `python analysis/before_after.py`로 다시 만들 수 있어요.

## 🤔 왜 만들었나요

어떤 분야로 콘텐츠를 만들기 전에 궁금한 건 세 가지예요. 이 채널에서 자기 평균을 넘긴 영상이 뭔지, 그 영상 아래 시청자는 뭐라고 하는지, 영상에서 정확히 무슨 말을 하는지요. 유료 조사 API는 돈을 받고 답해 주지만, yt-dlp로는 공개 페이지에서 무료로 알 수 있어요. 이 도구는 세 단계를 묶어서 사람이 읽거나 LLM에 넘기기 좋은 Markdown으로 써 줘요.

| 명령 | 답해 주는 질문 | 출력 |
|---|---|---|
| `outliers` | 최근 영상 중 채널 중앙값을 넘긴 게 뭔가요? | 배수와 판정이 붙은 순위표 |
| `comments` | 영상 아래 시청자는 뭐라고 하나요? | 좋아요 순 인기 댓글 |
| `transcript` | 영상에서 무슨 말을 하나요? | `[mm:ss]` 줄, 자동 자막의 겹치는 줄은 제거 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="outliers와 comments를 실제로 실행한 화면(시간 측정 포함)" width="88%"></p>

```
pip install .                 # yt-dlp도 같이 설치돼요
# 또는: pip install yt-dlp 한 뒤 python yt_channel_insights.py 로 실행
```

Python 3.9 이상이에요. yt-dlp를 `python -m yt_dlp`로 부르니 PATH 설정이 필요 없어요.

## 📊 결과

2026-12-13에 실제로 돌린 결과예요(Windows 11, yt-dlp 2026.11.23, 가정용 인터넷). 구독자가 많은 공개 채널 2곳의 최근 영상 30개씩, 채널마다 영상 하나의 인기 댓글을 받았어요. 재현: `python analysis/measure.py` (`analysis/results.json`이 생겨요).

| | 과학 채널 | 프로그래밍 교육 채널 |
|---|--:|--:|
| 조회수가 있는 영상(30개 중) | 29 | 30 |
| 중앙값 조회수 | 990만 | 190만 |
| 돌파(5배 이상) | **1** | 0 |
| 강함(2-5배) | 2 | 1 |
| 약함(1.5-2배) | 2 | 1 |
| 중앙값 대비 최고 영상 | **7.2배** (7,100만 회) | 3.5배 (670만 회) |
| `outliers` 시간 | 2.1초 | 2.1초 |
| `comments --max 100` 시간 | 6.6초 | 6.5초 |

- **돌파는 드물어요.** 59개 중 5배를 넘은 건 하나뿐이었어요. 프로그래밍 채널 최고 영상은 3.5배라서, 고정 "바이럴 기준"을 쓰면 아무것도 못 찾았을 거예요. 중앙값은 채널마다 자기 기준선이 돼요.
- **댓글이 순위보다 오래 걸려요.** 댓글 100개는 영상 30개 목록보다 약 3배 걸렸어요(6.5초 대 2.1초).
- **조회수는 반올림돼서 와요.** flat playlist는 유효숫자 두 자리쯤(71,000,000 / 6,700,000)만 줘서, 기준선 근처 배수는 정확한 조회수에 따라 뒤바뀔 수 있어요.

<table><tr>
<td width="50%"><img src="assets/results.ko.png" alt="그림 1"><br><sub><b>그림 1</b> 영상 59개를 채널 중앙값 대비 배수로 표시. 5배를 넘은 막대는 하나예요.</sub></td>
<td width="50%"><img src="assets/terminal.gif" alt="그림 2"><br><sub><b>그림 2</b> <code>time</code>까지 붙여 실제로 돌린 명령: 영상 30개 2.1초, 댓글 100개는 104줄 파일로 저장.</sub></td>
</tr></table>

## 🛠️ 사용법

```
# 채널 중앙값을 넘은 영상(상위 30개, 배수와 판정 포함)
python yt_channel_insights.py outliers https://www.youtube.com/@SomeChannel/videos --n 120 --out outliers.md
python yt_channel_insights.py outliers https://www.youtube.com/@SomeChannel/shorts

# 좋아요 순 인기 댓글
python yt_channel_insights.py comments https://www.youtube.com/watch?v=VIDEO_ID --max 300 --out comments.md

# 시간 표시가 붙은 자막(수동 자막 우선, 없으면 자동 자막)
python yt_channel_insights.py transcript https://www.youtube.com/watch?v=VIDEO_ID --lang en --out t.txt

python yt_channel_insights.py demo      # 오프라인 자체 점검
```

`--out`을 안 주면 결과를 화면에 출력해요.

## ⚙️ 동작 방식

- `outliers`: `yt-dlp --flat-playlist`로 최근 N개 영상과 조회수를 가져와요(영상별 요청 없음). 각 영상 조회수를 중앙값으로 나눠서 5배 이상은 "breakout", 2-5배는 "strong", 1.5-2배는 "mild"로 표시해요. 신뢰도는 표본 수에 따라 달라요(10개 미만이면 낮음).
- `comments`: yt-dlp 댓글 추출기를 쓰고 좋아요 순으로 정렬해요. 출력에는 분류 줄(질문, 불만, 칭찬 등)이 비어 있어서 직접 또는 LLM이 채우면 돼요.
- `transcript`: 자막만 받고, 자동 자막의 겹치는 줄을 지운 뒤 각 줄 앞에 `[mm:ss]`를 붙여요.

## ⚠️ 한계

- flat playlist의 조회수는 없거나 반올림될 수 있어요. 조회수가 없는 영상은 건너뛰어요(이번 측정에서는 59개 중 1개).
- 최근 업로드의 중앙값은 대충 잡은 기준선이에요. 채널 성장, 업로드 시점, 쇼츠와 롱폼이 섞인 정도는 무시해요.
- 댓글과 자막은 YouTube가 로그인 없이 주는 만큼만 받아요. Instagram과 일부 TikTok 페이지는 로그인이 필요해서 자주 실패해요.
- 자막이 없으면 도구가 멈춰요. 오디오를 직접 받아쓰기 해야 해요(예: faster-whisper).
- 사이트가 바뀌면 스크래핑이 깨질 수 있어요. 먼저 yt-dlp를 업데이트하세요. 각 플랫폼의 약관과 요청 제한을 지켜 주세요.
- 테스트는 yt-dlp를 모의(mock)해서 네트워크에 접속하지 않아요.
- 위 측정은 하루, 한 번의 실행이에요(채널 2곳, 영상 30개씩, 영상 2개의 댓글). 도구가 무엇을 출력하는지 보여 줄 뿐, 일반적인 채널의 모습은 아니에요.

## 🧪 테스트

```
python -m unittest
```

## ⭐ 도움이 됐다면

스타를 눌러 주시면 다른 분들이 찾기 쉬워져요. 중앙값 기준선이 잘못 나오는 채널을 알려 주시는 이슈와 PR도 환영해요.

## 📄 라이선스

MIT
