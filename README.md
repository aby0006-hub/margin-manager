# 본사 마진율 관리

품목별 공급가·수입원가·포장비로 마진율을 계산하고, 할인율·환율·수입 비중 같은 조건을 시나리오로 저장해 비교하는 웹앱입니다. 빌드 과정이 없는 정적 사이트입니다 (HTML 1개 + JS).

## 구성

| 파일 | 내용 |
|---|---|
| `index.html` | 화면과 계산 로직 전부 |
| `js/store.js` | 저장소 연결 (Firebase 또는 브라우저 저장) |
| `firebase-config.js` | Firebase 웹 앱 설정값 |
| `firestore.rules` | Firestore 접근 규칙 |
| `data/items.json` | 엑셀에서 뽑은 품목 기준 데이터 (2026-11-15 기준) |
| `seed/scenarios.json` | 기존 claude.ai 앱에 저장돼 있던 시나리오 4개 |

## 저장 방식

- **로컬 모드**: `firebase-config.js`의 `apiKey`가 비어 있으면 브라우저(localStorage)에 저장합니다. 그 브라우저에서만 보입니다. 처음 열 때 기존 시나리오 4개가 자동으로 들어갑니다.
- **Firebase 모드**: `apiKey`를 채우면 Firestore에 저장합니다. Google 로그인을 하고, 권한 목록에 있는 사람만 보고 저장할 수 있습니다.

Firestore에 저장되는 것:

| 경로 | 내용 |
|---|---|
| `base/items` | 품목 기준 데이터 (`data/items.json`을 JSON 문자열로 저장) |
| `scenarios/{id}` | 시나리오 |
| `added/{품번}` | 앱에서 추가한 품목 |
| `meta/pack` | 포장비 직접 입력값, 불확실 표시 |
| `meta/items` | 분석에서 제외한 품목 |
| `config/access` | 접근 권한 목록 (콘솔에서만 편집) |

## 로컬에서 실행

```bash
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000
```

`index.html`을 더블클릭해서 열면 `data/items.json`을 못 읽으니 꼭 서버로 여세요.

## Firebase 설정 (처음 한 번)

1. [Firebase 콘솔](https://console.firebase.google.com)에서 프로젝트를 만듭니다.
2. **Build > Firestore Database**에서 데이터베이스를 만듭니다. 위치는 `asia-northeast3 (서울)`을 고르고, 프로덕션 모드로 시작합니다.
3. **Build > Authentication > 시작하기 > Google**을 사용 설정합니다.
4. **Authentication > 설정 > 승인된 도메인**에 앱을 열 주소를 넣습니다 (`localhost`는 기본으로 들어 있습니다).
5. **프로젝트 설정 > 일반 > 내 앱**에서 웹 앱(`</>`)을 추가하고, 나오는 `firebaseConfig` 값을 `firebase-config.js`에 붙여넣습니다.
6. **Firestore > 규칙**에 `firestore.rules` 내용을 붙여넣고 게시합니다.
7. **Firestore > 데이터**에서 컬렉션 `config`, 문서 ID `access`를 만들고 필드 두 개를 넣습니다.
   - `editors` (array): 저장할 수 있는 사람의 Google 이메일
   - `viewers` (array): 보기만 할 사람의 이메일 (없으면 빈 배열)
8. 앱을 열고 editors에 넣은 계정으로 로그인하면 **기준 데이터와 기존 시나리오 올리기** 버튼이 나옵니다. 한 번 누르면 끝입니다.

`firebase-config.js`의 값은 비밀번호가 아니라 프로젝트 식별자라 저장소에 올려도 됩니다. 데이터 보호는 `firestore.rules`가 담당합니다.

## 품목 기준 데이터 갱신

1. `data/items.json`을 새 엑셀 기준으로 바꿉니다.
2. Firebase 모드에서는 Firestore 콘솔에서 `base/items` 문서를 지우고 앱을 다시 열어 **기준 데이터 올리기**를 누릅니다. 이미 시나리오가 있으면 시나리오는 그대로 두고 기준 데이터만 올립니다.

## 배포할 때 주의

`data/items.json`과 `seed/` 폴더는 정적 파일이라, 배포하면 주소를 아는 사람은 로그인 없이 받을 수 있습니다. Firebase 모드에서 기준 데이터를 한 번 올린 뒤에는 배포본에서 두 파일을 빼는 게 안전합니다. 저장소는 비공개로 유지하세요.
