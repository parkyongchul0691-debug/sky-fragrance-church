# 🔒 3기관 재정 현황 (`/finance/`) — 승인 회원 전용

순천하늘향기교회 · 순천어깨동무학교 · 믿음의 세대의 재정 현황을 **관리자가 승인한 로그인 회원만** 볼 수 있는 페이지다.
재정 숫자는 GitHub Pages(정적 파일)나 공개 구글 시트에 두지 않는다. Firebase Authentication으로 로그인한 뒤
Cloud Firestore 보안 규칙이 승인된 계정에만 문서를 내려 준다.

| 항목 | 값 |
|---|---|
| 페이지 | `https://schfch.kr/finance/` |
| 소스 | `documents/sky-fragrance-site/finance/index.html` |
| 보안 규칙 | `documents/sky-fragrance-site/firestore.rules` (`firebase.json`에 연결) |
| Firebase 프로젝트 | `sky-fragrance-church` (Spark 무료, Auth는 기존 구성 그대로) |
| Firestore | `(default)` · `asia-northeast3`(서울) · Standard · 프로덕션 모드 |
| 규칙 배포(2026-12-23) | release `cloud.firestore` → ruleset `692378ee-d1e5-4030-be8f-c42b4d4cbdf1` (`scripts/deploy_finance_rules.py`) |
| 재정 정리용 구글 시트(비공개) | `순천하늘향기교회_3기관_재정현황` — https://docs.google.com/spreadsheets/d/1Pdu9bbVvKkKehUiDlFNrxoFLevIf15acaC-1HJFlhq4/edit |

## 1. Firestore 데이터 구조

| 컬렉션 | 문서 ID | 필드 | 읽기 | 쓰기 |
|---|---|---|---|---|
| `admins` | `{uid}` | `email`, `name` | 본인만(`get`) | **불가(규칙 `write:false`)** — 콘솔/Admin SDK 전용 |
| `finance_approved` | `{uid}` | `uid`, `email`, `name`, `source`, `approvedAt`, `approvedBy` | 본인 · 관리자 | 관리자 |
| `finance_requests` | `{uid}` | `uid`, `email`, `name`, `message`, `status`(`pending`/`approved`/`rejected`), `createdAt`, `updatedAt` | 본인 · 관리자 | 본인 `create`(대기 상태만) · 반려→재요청 / 관리자 `update`·`delete` |
| `finance_entries` | 자동 ID | `inst`(`church`/`school`/`faith`), `period`(예: `2026-12 4주`), `date`(YYYY-MM-DD), `kind`(`이월`/`수입`/`지출`), `item`, `amount`(숫자, 원), `memo`, `order`, `createdAt`, `updatedAt`, `createdBy` | **승인 계정만** | 관리자 |
| `finance_meta` | `{inst}__{period}` | `inst`, `period`, `note`, `updatedAt` | 승인 계정만 | 관리자 |

- "승인된 계정" = `admins/{uid}` 문서가 있거나 `finance_approved/{uid}` 문서가 있는 로그인 사용자(`request.auth != null`).
- 그 밖의 모든 경로는 기본 거부(`match /{document=**} { allow read, write: if false; }`).
- `inst` 코드: `church`=순천하늘향기교회, `school`=순천어깨동무학교, `faith`=믿음의 세대.
  요약(지난 이월·수입·지출·잔액)은 페이지가 `finance_entries`에서 계산한다(별도 합계 문서를 두지 않아 어긋날 일이 없다).

## 2. 관리자 지정 (admins) — 2026-12-23 등록 완료

규칙상 `admins/{uid}`는 클라이언트에서 쓸 수 없다. Firebase 콘솔 또는 Admin SDK(서버)에서만 만든다.

**등록된 관리자 3계정** (2026-12-23 사용자 확인 후 `scripts/finance_admin.py`로 생성. Auth 계정 목록과 대조):

| 구분 | UID | 이메일 / 표시명 |
|---|---|---|
| Google(본인) | `0jL1YbGcDCSZF26rF98j6bPAceJ2` | parkyongchul0691@gmail.com · 박용철 |
| Kakao(본인) | `kakao:5227000864` | 이메일 없음 · 😀박용철 |
| Naver(본인) | `naver:cXIJKgk4hOxcqWoT_aom8eAIVQ8qGsONi4YgaudKq00` | 이메일 없음 · 박용철 |

※ 같은 이름의 Kakao 계정 `kakao:5230164818`(표시명 `한길`)은 목사님 본인 계정이 아니므로 **관리자에서 제외**했다.
※ 규칙·페이지 코드에는 관리자 이메일을 하드코딩하지 않았다. 실제 관리자 여부는 `admins/{uid}` 문서 유무로만 판단한다.

```bash
python3 documents/sky-fragrance-site/scripts/finance_admin.py list          # admins 목록
python3 documents/sky-fragrance-site/scripts/finance_admin.py auth-users     # Firebase Auth 계정 목록
python3 documents/sky-fragrance-site/scripts/finance_admin.py set <uid> [email] [name]
python3 documents/sky-fragrance-site/scripts/finance_admin.py unset <uid>
```
(서비스 계정 키 `downloads/sky-fragrance-church-firebase-adminsdk-fbsvc-30102e2a51.json` 사용.
규칙은 우회되지만 `admins` 문서는 원래 서버에서만 쓰도록 설계된 컬렉션이다.)

> 관리자를 바꿀 때: `admins/{uid}` 문서를 지우고 새 계정의 UID로 다시 만든다.
> 또는 Firebase 콘솔 → Firestore → 데이터 → `admins` 컬렉션에서 문서를 직접 추가/삭제해도 된다(컬렉션 ID `admins`, 문서 ID `<uid>`).

## 3. 사용 흐름

1. 회원이 사이트에서 로그인(이메일/Google/카카오/네이버 — 기존 로그인 그대로. 같은 도메인이라 `/finance/`에서도 로그인 유지).
2. 승인 전이면 **“재정 현황은 관리자 승인 회원만 열람할 수 있습니다.”** 화면 + **`열람 승인 요청`** 버튼.
   - 버튼은 `finance_requests/{uid}` 문서를 하나만 만든다(이미 있으면 중복 생성하지 않음, 반려된 경우에만 다시 요청).
3. 관리자가 페이지 아래 **관리자 도구 → 열람 승인 요청**에서 [승인] → `finance_approved/{uid}` 생성 + 요청 상태 `approved`.
   - 회원 화면은 `finance_approved/{uid}`를 실시간으로 지켜보다가 승인되면 바로 열린다.
   - [반려] → 상태 `rejected`(회원은 다시 요청 가능).
4. 승인된 회원은 3개 기관 탭 · 기간 드롭다운 · 4칸 요약 카드(지난 이월/수입/지출/잔액) · 지출 항목 표 · 수입/이월 내역 접기·펼치기를 본다.
5. 관리자 도구
   - **열람 승인 요청** — 대기/반려/승인 목록, 승인·반려·삭제, 승인 해제.
   - **승인된 회원** — 목록·승인 해제, 이메일(승인 요청 기록이 있는 회원) 또는 UID로 직접 추가.
   - **재정 데이터 입력** — 기관·기간 선택 후 항목 추가/수정/삭제, 기간 메모, **CSV·표 붙여넣기 일괄 반영**.

## 4. 재정 데이터 넣는 법

### A. 구글 시트에서 정리 → 표 붙여넣기 (권장)
비공개 시트 `순천하늘향기교회_3기관_재정현황`의 탭 3개(`순천하늘향기교회`, `순천어깨동무학교`, `믿음의 세대`)은
`기간(예: 2026-12 4주) · 날짜 · 구분(이월/수입/지출) · 항목 · 금액 · 비고` 6열이고, 위쪽에 요약 수식이 있다.
9행 아래 데이터 줄을 복사해 `/finance/` 관리자 도구의 CSV 칸에 붙여넣고 [표 붙여넣기 반영]을 누른다.

- 쉼표(,), 탭 모두 인식. 첫 줄 제목 행은 건너뛴다.
- **기간 칸이 비어 있으면** 관리자 도구의 ‘기간’ 입력값을 쓴다.
- 구분은 `이월`/`수입`/`지출`만. 금액은 `1,200,000`·`120000원` 같은 표기도 숫자로 바꾼다. 잘못된 줄이 하나라도 있으면 아무것도 저장하지 않고 줄 번호와 이유를 보여 준다.
- 반영은 현재 관리자 도구에서 고른 **기관**에 들어간다(구글 시트 탭 이름과 기관이 같게 고를 것).

### B. 한 줄씩 입력
관리자 도구 → 재정 데이터 입력 → 기관·기간·날짜·구분·항목·금액·비고 → [추가]. 목록에서 [수정]/[삭제].

## 5. 규칙 배포 · 변경

```bash
# 방법 1: 서버 스크립트(2026-12-23 배포에 사용)
python3 documents/sky-fragrance-site/scripts/deploy_finance_rules.py
# 방법 2: Firebase CLI
firebase deploy --only firestore:rules --project sky-fragrance-church
```
배포 후 확인:
```bash
curl -s "https://firestore.googleapis.com/v1/projects/sky-fragrance-church/databases/(default)/documents/finance_entries"
# → 403 "Missing or insufficient permissions." 이어야 정상(비로그인)
```

## 6. 보안 체크리스트

- [x] 재정 숫자는 Firestore에만 있고 GitHub Pages/공개 시트/정적 JSON에 없다.
- [x] 비로그인·미승인 계정의 `finance_entries` 읽기는 규칙이 403으로 거부(화면 숨김 방식 아님).
- [x] `admins`는 콘솔/서버 전용(규칙 `write:false`), `finance_approved`는 관리자만 쓰기.
- [x] `finance_requests`는 본인 문서 1개만 생성(UID·pending·createdAt=request.time 검증).
- [x] 구글 시트는 소유자(박용철) 1인 외 공유 없음 — 링크 공개 아님.
- [x] 관리자 3계정 확정(`admins/{uid}` 등록) 및 승인 흐름 서버 규칙 검증(미승인 403 → 요청 → 승인 → 200 → 해제 후 403).
- [ ] 관리자 화면에서 실제 승인 흐름 1회 점검(사람 손으로).

## 7. 바꾸지 말 것 / 주의

- `jubo/christmas/` · `documents/christmas-family-worship-2026/`는 다른 작업이 사용 중이라 건드리지 않는다.
- 커밋 전 `git pull --rebase origin main`, 작업한 파일만 `git add`.
- `finance/index.html`의 Firebase 설정은 루트 `index.html`과 같은 웹 앱을 쓴다(별도 앱 아님).
  2026-12-23 작업 당시 추가한 Firestore에는 **재정 항목을 아직 넣지 않았다**(빈 상태 그대로 두었음).
