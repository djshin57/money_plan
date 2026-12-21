# money_plan

월급·성과급이 들어올 때 어디에 얼마를 넣을지 알려주는 자산분배 플래너입니다. `index.html` 한 장으로 동작합니다.

- **이번 달**: 월급날 자동이체 설정표, 성과급·목돈 분배, 배분 원칙과 근거
- **자산**: 마지막 확인 잔액 + 자동이체 + 기록한 성과급으로 추정한 현재 자산, 보유 종목 현재가 평가, 분기 점검
- **미래**: 순자산·금융자산 예측과 성과급 시나리오

## 개인정보와 설정 동기화

개인 설정·잔액은 **`data.enc.json`에 비밀번호로 암호화**되어 있습니다(PBKDF2-SHA256 31만 회 + AES-256-GCM). 비밀번호 없이는 내용을 볼 수 없습니다.

- 앱을 열 때, 다시 화면에 돌아올 때, 30분마다, **새로고침** 버튼을 누를 때 이 파일을 불러옵니다.
- 파일이 바뀐 경우에만 적용되므로 기기에서 기록한 성과급·보유 종목은 유지됩니다.
- 기기마다 처음 한 번 비밀번호를 입력합니다.
- 설정을 바꿔 다른 기기에도 반영하려면: 설정 → **암호화 파일 만들기** → 받은 `data.enc.json`을 저장소에 업로드(덮어쓰기). 새 비밀번호로 만들면 비밀번호가 바뀝니다.

## 주가 자동 갱신

`.github/workflows/prices.yml`이 평일 장 마감 후(16:40 KST, 미국 장은 06:30 KST) `tickers.json`의 종목 가격을 받아 `prices.json`에 커밋합니다.
국내 종목은 네이버 증권(실패 시 야후), 해외 종목과 달러 환율은 야후 파이낸스를 씁니다.

- 종목 추가: `tickers.json`의 `krx`(6자리 코드) 또는 `us`(티커)에 넣고 커밋하면 바로 한 번 실행됩니다.
- 수동 실행: Actions → Update prices → Run workflow.

## 처음 설정 (한 번만)

1. 이 브랜치를 `main`에 병합합니다 (예약 실행은 기본 브랜치에서만 동작).
2. Settings → General → Danger Zone → Change visibility → **Public** (무료 계정은 공개 저장소만 Pages 가능).
3. Settings → Pages → Build and deployment → Source: **Deploy from a branch**, Branch: `main` / `/ (root)` → Save.
4. Actions 탭에서 워크플로를 허용하고 **Update prices**를 한 번 수동 실행합니다.
5. `https://<사용자명>.github.io/money_plan/` 을 열고 비밀번호를 한 번 입력합니다.
