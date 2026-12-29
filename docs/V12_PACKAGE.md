## 테일즈 오브 더 월드 나리키리 던전 2 한국어화 v1.2 정식판

v1.1a부터 v1.1g까지의 수정 사항을 v1.2 정식판에 통합했습니다. 일본어판에서 의상을 바꿨다가 돌아오면 TP가 과도하게 늘어나던 오류를 고쳤습니다. 대화창과 회복 아이템 사용 후 메뉴에서 이름이 깨지던 문제도 고쳤고, 의상실의 재료 목록을 넘길 때 같은 글자를 반복해서 복사하는 작업을 줄였습니다.

[프롤로그 보기 · 34초](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/prologue.mp4) · [3인 파티 보스전 모음](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/battle.mp4) · [화면과 웹 패처](https://gimoxagros.github.io/project-portal/?lang=ko#/project/gba-narikiri2-kor)

훌리오·캐로·민트의 3인 파티로 세 보스와 싸우는 장면을 모았습니다. 보스 방에 진입할 수 있도록 시험용 저장에서 위치를 조정했고, 전투는 v1.2 원래 속도로 진행했습니다. 두 영상에는 게임의 배경음과 효과음이 담겨 있으며, 보스전에서는 캐릭터 음성도 들을 수 있습니다.

[v1.2 개발 기록 (한국어)](https://gimoxagros.tistory.com/94?lang=ko) · [v1.2 Development Notes (English)](https://gimoxagros.tistory.com/93)

**2026년 12월 29일에 v1.2 배포 파일을 교체했습니다.** 이전 저장의 영문 소문자가 전투·장비 창과 일부 의뢰 대사에서 한글로 보이던 문제를 고쳤습니다. 일본어 가나 이름도 복원했으며, VBA-M에서 장비 해제 창의 커서가 한 프레임 늦게 나타나던 문제를 해결했습니다.

## 설치와 저장 파일

1. 본인이 보유한 **일본어 원본 AN9J**(8,388,608바이트)를 준비하세요. 이전 한국어판에 패치를 덧씌우지 마세요.
2. [웹 패처](https://gimoxagros.github.io/project-portal/?lang=ko#/project/gba-narikiri2-kor)에서 **v1.2**를 선택해 적용하거나, [정식 릴리스](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.2)에서 `Xagros_Narikiri2_KOR_v1.2_JP_PACKAGE.zip`을 받아 새 폴더에 압축을 푸세요. 별도 BPS 패처를 쓴다면 `.bps` 파일 하나만 받으면 됩니다.
3. 기존 게임 내 저장 파일(`.sav`)을 백업하고 복사본의 파일명을 새 ROM과 확장자만 다르게 맞추세요. 이전 버전에서 만든 강제 저장(`.sgm`)의 호환성은 확인하지 못했습니다.

PC용 ZIP을 풀었다면 해당 폴더에서 Python 3.10 이상으로 실행하세요.

```powershell
python apply_japanese_patch.py Japanese.gba --output Xagros_Narikiri2_KOR_v1.2.gba
```

v1.1a~v1.1g 프리릴리즈의 개별 배포는 종료했습니다. 중간 버전을 순서대로 설치할 필요가 없습니다. 12월 27일에 받은 v1.2 또는 RC10을 사용 중이라면 일본어 원본에 새 패치를 적용하세요. 파일명은 같습니다. 원래 저장 파일을 백업하고 새 ROM은 별도 폴더에 저장하세요.

## v1.1 이후의 변경 사항

### v1.1a

**대사와 설명문**

말줄임표 주변의 띄어쓰기를 다듬고, 이전 대사의 커서 위치 때문에 다음 문장이 밀려 올라가던 창을 고쳤습니다. 대사와 설명문 597개를 검토해 552개를 수정했습니다.

[당시 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.1a.json)

### v1.1b

**한글 간격과 선택 버튼**

대사에서 단어 사이의 공백을 12픽셀에서 6픽셀로, 소형 글꼴이 지원하는 곳에서는 8픽셀에서 4픽셀로 줄였습니다. 숫자 정렬과 사용자 이름의 간격은 유지하고 ‘아니요’ 버튼을 다시 그렸습니다.

[당시 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.1b.json)

### v1.1c

**기술 설정 화면**

기술 버튼 설정 제목을 4픽셀 아래로 옮겨 위쪽에 여백을 두었습니다. 오디오 차이도 참조 코어에서 따로 검증했습니다.

[당시 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.1c.json)

### v1.1d

**퀘스트와 전투**

의뢰 수주와 목적지 진입 때 깨지던 이름, 스펙터클즈의 적 정보, VBA-M의 첫 마을 SELECT 메뉴 멈춤을 고쳤습니다. 코스튬 여섯 종의 명칭을 다듬고 전투와 결과 화면의 TARGET, HIT, BONUS, EXP, GALD, LEVEL UP!을 원작 그래픽으로 복원했습니다.

[당시 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.1d.json)

### v1.1e

**NPC 이름과 지력 표시**

가디언, 파수꾼 도적, 정보상, 행상인, 탑의 파수꾼 이름을 대화창에 올바르게 표시하고 상태창과 도감의 지력 수치를 다른 능력치와 같은 열에 맞췄습니다.

[당시 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.1e.json)

### v1.1f

**보스 대화**

만년빙동의 셀시우스, 환상의 섬의 다오스, 시련의 탑의 왈큐레와 대화할 때 화자 이름이 깨지던 문제를 수정했습니다.

[당시 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.1f.json)

### v1.1g

**의상실과 목록 전환**

스테비아 의상실에서 ‘옷 변화’ 재료를 한 페이지씩 넘길 때와 전투용 몬스터를 선택할 때 생기던 멈춤을 고쳤습니다. 긴 아이템 이름이 잘리지 않도록 표시 방식을 바꾸고 직업 선택 목록의 글자 공간을 조정했습니다.

[당시 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.1g.json)

## 파일 확인

| 파일 | SHA-256 |
|---|---|
| 일본어 원본 AN9J | `a92c0f6dbb5c013b47b7178e23d81663e3952a10df7b1f68967ebf7bb3b98eb7` |
| `Xagros_Narikiri2_KOR_v1.2.bps` | `1058ee76a3c066a59869e89c5b9119f2b05e8911349e77644af3ed2fbf49113e` |
| 패치 결과 v1.2 | `00321594e0893ee9f9111e160b78970f27110259ac92fd4c1accd9543544c090` |

원본 ROM 크기 **8 MiB**, 텍스트 포인터 **10,371개**, 문자열 시작 위치 **9,433개**를 유지했습니다. mGBA와 VBA-M에서 의상 교체와 의상실 목록 전환을 확인했습니다.

VBA-M과 mGBA에서 각각 장비 화면 6경로의 7,554프레임을 비교했습니다. 가나 글자 모양을 바로잡은 부분을 반영하면 화면과 커서 정보가 같은 프레임에 일치합니다. [이름과 커서 검증 과정](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/docs/LEGACY_NAMES.md)에서 재현 방법과 시험 범위를 확인할 수 있습니다.

초판의 강제 타일 포화 시험과 의상실 오디오 비교는 [RC10 기록](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/docs/STABLE_PREFLIGHT.md)에 남겼습니다. 실기, John GBA Lite, My Boy Premium, 전편 진행, 전체 분기, 통신 플레이와 청취 검증은 남아 있습니다.

[검증 결과](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/verification/v1.2.json) · [초판 시험 범위](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/docs/STABLE_PREFLIGHT.md) · [실기·장시간 검증 이슈](https://github.com/GimoXagros/gba-narikiri2-kor/issues/4)

## 개발 기록

[v1.1g 개발 기록 (한국어)](https://gimoxagros.tistory.com/87?lang=ko) · [v1.1g Development Notes (English)](https://gimoxagros.tistory.com/88)

[v1.1d 교체본 적용과 개발 기록 (한국어)](https://gimoxagros.tistory.com/55?lang=ko) · [Identifying the v1.1d replacement (English)](https://gimoxagros.tistory.com/91#nd2-v11d)

[플레이 촬영 기록 (한국어)](https://gimoxagros.tistory.com/58?lang=ko) · [Gameplay Capture Notes (English)](https://gimoxagros.tistory.com/59)

[v1.1a 개발 기록 (한국어)](https://gimoxagros.tistory.com/41?lang=ko) · [v1.1a dialogue fixes (English)](https://gimoxagros.tistory.com/91#nd2-dialogue)

[웹 패처로 저장한 파일 검증 (한국어)](https://gimoxagros.tistory.com/46?lang=ko) · [Verifying the downloaded file (English)](https://gimoxagros.tistory.com/91#nd2-download)

[v1.1 개발 기록 (한국어)](https://gimoxagros.tistory.com/31?lang=ko) · [v1.1 Development Notes (English)](https://gimoxagros.tistory.com/91)

[저장 검증과 메뉴 지연 (한국어)](https://gimoxagros.tistory.com/33?lang=ko) · [Save tests and menu timing (English)](https://gimoxagros.tistory.com/91#nd2-saves)

[최적화를 되돌린 이유 (한국어)](https://gimoxagros.tistory.com/38?lang=ko) · [Why an optimization was reverted (English)](https://gimoxagros.tistory.com/91#nd2-input)

[10월 11일 프로젝트 점검 (한국어)](https://gimoxagros.tistory.com/32?lang=ko) · [October 11 roundup (English)](https://gimoxagros.tistory.com/91#nd2-october)

## 제작과 권리

기존 한국어 번역은 TEAM FFR, 후속 교정과 패치 제작은 Xagros가 맡았습니다. 달무리 글꼴은 RanolP와 기여자들의 작업입니다. 게임 ROM과 저장 파일은 배포하지 않습니다. [제작진](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/CREDITS.md) · [권리 안내](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/RIGHTS.md) · [글꼴 및 제3자 고지](https://github.com/GimoXagros/gba-narikiri2-kor/blob/main/THIRD_PARTY_NOTICES.md)
