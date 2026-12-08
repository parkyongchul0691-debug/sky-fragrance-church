# 목회일정 (구글 캘린더 연동)

순천하늘향기교회 홈페이지의 **목사 일정** 카드와 **목회일정** 패널, 그리고 미니앱의 일정 목록이
구글 캘린더 하나를 바라본다. 용철 님의 개인 일정은 공개되지 않는다.

## 캘린더

| 항목 | 값 |
|---|---|
| 이름 | `순천하늘향기교회 목회일정` |
| 캘린더 ID | `9ff416c82779492bf50700081da7dce7813c9351668c2d3529ed6fef96018df3@group.calendar.google.com` |
| 소유 계정 | parkyongchul0691@gmail.com |
| 공개 설정 | 공개 사용 설정 + 액세스 권한 **일정 세부정보 보기** |
| 공개 주소(ICS) | `https://calendar.google.com/calendar/ical/<calendarId>/public/basic.ics` |
| 전체 보기(임베드) | `https://calendar.google.com/calendar/embed?src=<calendarId>&ctz=Asia/Seoul&hl=ko&mode=MONTH` |

- 일정을 추가·수정할 때는 **구글 캘린더 앱/웹에서 이 캘린더를 골라** 등록하면 된다.
  기본 캘린더(개인 일정)에 넣은 것은 홈페이지에 나오지 않는다.
- 처음 등록해 둔 일정 8건: 12/8 총회교육훈련부 세미나, 12/10 목요열린예배(임우현 목사),
  12/15 순천노회 교육훈련부 전체모임, 12/22 교육훈련부 부서모임, 12/25 성탄절 축하예배,
  12/31 송구영신예배, 2027-01-08~09 신년교사 세미나, 2027-01-28~30 겨울 캠프.

## 화면에 나오는 경로

```
구글 캘린더(공개 ICS)
   │  scripts/calendar_to_json.py  (20분~수 시간 주기로 실행)
   ▼
data/ministry-calendar.json          ← 같은 출처라 브라우저가 바로 읽는다(CORS 문제 없음)
   │  index.html · m/index.html (SF_CAL / sfCalLoad)
   ▼
홈 '목사 일정' 카드(6건) · 온라인주보 '목회일정' 패널(전체) · '전체 보기' 모달(구글 캘린더 임베드)
```

- **전체 보기 모달은 구글 캘린더 임베드를 그대로 띄우므로, JSON 갱신과 무관하게 항상 실시간**이다.
- 미니앱(`mini-apps/sky-fragrance-church/index.html`)은 외부 네트워크가 막혀 있어 JSON 을 읽지 않고,
  같은 내용을 파일에 박아 둔 기본 일정만 보여 준다. 새 창으로 구글 캘린더를 여는 버튼만 외부로 나간다.
  일정이 많이 바뀌면 미니앱의 `SF_CAL.fallback` 배열을 다시 만들어 주면 된다
  (`scripts/patch_miniapp_calendar.py` 는 처음 한 번만 쓰는 패처라 이미 적용된 파일에는 다시 쓰지 않는다).
- JSON 이 없거나 오래되어도 화면은 `SF_CAL.fallback` 으로 채워지고, **지난 일정은 날짜로 걸러** 보이지 않는다.

## JSON 갱신 방법

`python3 scripts/calendar_to_json.py` — 공개 ICS 를 읽어 `data/ministry-calendar.json` 을 다시 쓴다.
일정이 그대로면 파일도 그대로다(불필요한 커밋 방지).

갱신을 자동으로 돌리는 길은 둘 중 하나:

1. **Pickle 예약 작업(현재 채택)** — `scheduled-actions/🗓️-목회일정-캘린더-갱신/`
   하루 3번(06:10·12:10·18:10) 스크립트를 돌려 바뀐 경우에만 커밋·푸시한다.
2. **GitHub Actions** — `.github/workflows/ministry-calendar.yml` 을 쓰는 방법.
   지금 연결된 GitHub 앱에 **Workflows 권한이 없어 push 가 거부**된다
   (`refusing to allow a GitHub App to create or update workflow ... without workflows permission`).
   권한을 주면(https://github.com/apps/pickle/installations/new 에서 Workflows 체크) 그대로 쓸 수 있고,
   이때는 Pickle 예약 작업을 지워도 된다. 워크플로 파일 초안은 `scratch/ministry-calendar.yml` 에 있다.

## 왜 API 키 방식이 아닌가

원래 계획은 `sky-fragrance-church` 프로젝트에서 **Google Calendar API 를 켜고 API 키로 JSON 을 읽는** 방식이었다.
2026-12-08 시도 결과 두 가지가 막혔다.

- 프로젝트에 Calendar API 가 꺼져 있어 `403 PERMISSION_DENIED (ACCESS_DENIED, service=calendar-json.googleapis.com)`.
- Google Cloud 콘솔에서 API 를 켜려면 프로젝트의 **Starter 등급 약관 동의** 창을 통과해야 하는데,
  원격 브라우저에서 그 동의 체크박스가 폼에 반영되지 않아 버튼이 계속 비활성(`계속하려면 서비스 약관에 동의해야 합니다`)이었고,
  「API 사용 설정」도 `API를 사용 설정하는 중에 오류가 발생했습니다` 로 실패했다.
- 서비스 계정(`firebase-adminsdk-fbsvc@…`)에는 `serviceusage.services.*` 권한이 없어 API 로도 켤 수 없었다.

공개 캘린더의 ICS 는 API 키 없이 읽히므로 그 길로 갔다. 나중에 콘솔에서 Calendar API 를 켤 수 있게 되면
`scripts/calendar_to_json.py` 대신 브라우저에서 `googleapis.com/calendar/v3` 를 직접 호출하는 방식으로 바꿀 수 있다.
