# 테일즈 오브 더 월드 나리키리 던전 2 한국어화

![테일즈 오브 더 월드 나리키리 던전 2](logo.png)

**[v1.2 정식판 다운로드](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.2)** · [패치 적용 방법](docs/V12_PACKAGE.md) · [검증 결과](verification/v1.2.json)

v1.1a~v1.1g의 변경 사항을 포함합니다. 의상을 바꾸면 TP가 지나치게 늘어나는 오류와 기존 저장의 영문 이름 표시 문제를 고치고, 의상실의 목록 표시를 최적화했습니다. 일본어 원본 AN9J에 한 번만 적용하세요. RC10과 결과가 동일하며 ROM 크기 8MiB, 원본 텍스트 포인터와 문자열 위치를 유지했습니다.

[v1.2 개발 기록 (한국어)](https://gimoxagros.tistory.com/94?lang=ko) · [v1.2 Development Notes (English)](https://gimoxagros.tistory.com/93)

[테스트 범위와 알려진 한계](docs/STABLE_PREFLIGHT.md) · [장시간·실기 검증 기록](https://github.com/GimoXagros/gba-narikiri2-kor/issues/4)

## 이전 v1.1g 기록

**[v1.1g 프리릴리즈 다운로드](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.1g)**

스테비아 의상실에서 옷 변화 재료를 한 페이지씩 넘길 때 멈추는 문제와 일반 아이템 목록에서 긴 이름이 잘리는 문제를 고쳤습니다. 일본어 원본 AN9J에 적용하는 8MiB 누적 패치입니다. [적용 방법과 검증 범위](docs/V11G_PACKAGE.md) · [검증 결과](verification/v1.1g.json)

[v1.1g 개발 기록 (한국어)](https://gimoxagros.tistory.com/87?lang=ko) · [v1.1g Development Notes (English)](https://gimoxagros.tistory.com/88)

## 이전 v1.1f 기록

**[v1.1f 프리릴리즈 다운로드](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.1f)**

만년빙동의 셀시우스, 환상의 섬의 다오스, 시련의 탑의 왈큐레와 대화할 때 이름이 깨지던 문제를 고쳤습니다. 일본어 원본 AN9J에 적용하는 8MiB 누적 패치입니다. [적용 방법과 검증 범위](docs/V11F_PACKAGE.md) · [검증 결과](verification/v1.1f.json)

## 이전 v1.1e 기록

**[v1.1e 프리릴리즈 다운로드](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.1e)**

가디언·파수꾼 도적·정보상·행상인·탑의 파수꾼의 대화창 이름과 지력 수치의 정렬을 고쳤습니다. 일본어 원본 AN9J에 누적 패치를 적용하면 8MiB ROM이 생성됩니다. [패치 적용과 검증 범위](docs/V11E_PACKAGE.md) · [검증 결과](verification/v1.1e.json)

## 이전 v1.1d 기록

**[v1.1d 프리릴리즈 다운로드](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.1d)**

퀘스트 대사의 목표물과 스펙터클즈 전투 정보창에서 깨지던 글자를 수정했습니다. 전투·결과 화면의 TARGET, HIT, BONUS, EXP, GALD, LEVEL UP!은 일본어판 그래픽으로 복원했습니다. 코스튬 여섯 종의 명칭과 VBA-M에서 첫 마을의 SELECT 메뉴를 열 때 발생하던 멈춤도 수정했습니다.

2026-11-28에 공개한 v1.1d 파일을 레벨 상승 표시 복원본으로 교체했습니다. 이전 v1.1d의 결과 해시가 `705d92a1…`이면 새 패키지를 받아 일본어 원본에 다시 적용하세요.

[v1.1d 교체본 적용과 개발 기록 (한국어)](https://gimoxagros.tistory.com/55?lang=ko) · [Identifying the v1.1d replacement (English)](https://gimoxagros.tistory.com/91#nd2-v11d)

[플레이 촬영 기록 (한국어)](https://gimoxagros.tistory.com/58?lang=ko) · [Gameplay Capture Notes (English)](https://gimoxagros.tistory.com/59)

### v1.1d 패치 적용

릴리스에서 `Xagros_Narikiri2_KOR_v1.1d_JP_PACKAGE.zip`을 받아 새 폴더에 풉니다. 수정하지 않은 일본어 원본(AN9J)과 Python 3.10 이상을 사용합니다.

```powershell
python apply_japanese_patch.py Japanese.gba --output Xagros_Narikiri2_KOR_v1.1d.gba
```

결과 ROM은 8,388,608바이트이며 SHA-256은 `c3d13c1418e5958c31cd11b835c3102de0a0fb7a072f696a2bb831e36e83b79d`입니다. 원래 포인터와 문자열 시작 위치 10,371개를 확인했습니다. [적용·빌드·My Boy 확인 순서](docs/V11D_PACKAGE.md) · [검증 결과](verification/v1.1d.json) · [코스튬 변경 목록](docs/issue25-names.csv)

가상 mGBA에서 첫 의뢰와 두 후속 의뢰의 수주·지역 입장, 전투 결과, 일반 저장과 중단 저장 복원을 확인했습니다. 가상 VBA-M에서도 SELECT 메뉴와 실제 전투 결과를 확인했습니다. My Boy Premium과 실기는 미검증입니다. 정식 배포는 [v1.1](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.1)입니다.

## 이전 v1.1c 기록

큰 글자 단어 간격은 6px, 지원되는 소형 문자열은 4px로 표시합니다. 숫자 열·들여쓰기·이름 입력판·사용자 이름과 숨겨진 개발용 목록의 예외는 보존합니다. `아니요`는 이전 느낌을 유지한 그래픽으로 교정했습니다. 10,371개 원래 포인터와 문자열 시작 위치, 8MiB 크기는 유지합니다.

분리된 소스 폴더에서 ROM/BPS 재현, 실제 CPU 디코더와 코드 경계, 고정 목록 7,330회 이동, 가상 화면·일반 저장 두 번 불러오기·중단 저장·펍 로즈 SGM 복원을 최종 해시로 검증했습니다. 상세 수치와 범위는 [v1.1c 릴리스 노트](docs/RELEASE_NOTES_V11C.md), [적용·빌드 안내](docs/V11C_PACKAGE.md), [검증 계약](verification/v1.1c.json), [관문별 증거](verification/v1.1c-evidence.json)를 참조하세요.

기술 설정 제목에 4px 상단 여백을 확보했습니다. 오디오의 한 스테레오 프레임 차이는 시험용 mGBA의 FIFO 타이밍 계산으로 원인을 확인했고 별도 수정 참조 코어와 VBA에서 버전 간 PCM 전체 일치를 확인했습니다. ROM 음원은 수정하지 않았으며 기존 mGBA에는 차이가 남습니다. [원인·소스 수정 기록](docs/AUDIO_TIMING_V11C.md)을 참조하세요. 최종 실기·청취·전체 분기·통신은 미검증이며 이슈 #4를 유지합니다.

## 이전 v1.1a 기록

597개 검토 바인딩 가운데 552개를 교정하고 45개는 유지했습니다. 교정은 원래 문자열 시작 544곳에 반영했고 공백 578개와 화면 지우기 제어 1개를 조정했습니다. 10,371개 바인딩의 포인터·문자열 시작 위치, 8MiB 크기와 보호 구간 52곳은 유지합니다.

[v1.1a 개발 기록 (한국어)](https://gimoxagros.tistory.com/41?lang=ko) · [v1.1a dialogue fixes (English)](https://gimoxagros.tistory.com/91#nd2-dialogue)

[웹 패처로 저장한 파일 검증 (한국어)](https://gimoxagros.tistory.com/46?lang=ko) · [Verifying the downloaded file (English)](https://gimoxagros.tistory.com/91#nd2-download)

2026-10-19 사용자는 수정 사항을 확인하고 v1.1a 업데이트·배포를 요청했습니다. 이를 전달한 최종 교정본에 연결한 `USER_ATTESTED` 수정 수락으로 기록합니다. 사용자가 직접 해시를 대조했다고 추정하지 않으며 기기·에뮬레이터·항목별 검사 내역은 `NOT_REPORTED`입니다.

실제 CPU 명령을 실행한 고정 시험은 `PASS_CPU_FIXTURE_NOT_NORMAL_PLAY`로 구분합니다. 이 결과는 일반 플레이·전체 자연 진행·분기·통신·저장 호환·실기 시험의 통과를 뜻하지 않습니다. v1.1의 실행·성능 기록과 이전 버전의 기기 기록을 v1.1a의 새 검증으로 승계하지 않습니다. 미확인 범위의 [이슈 #4](https://github.com/GimoXagros/gba-narikiri2-kor/issues/4)는 유지합니다.

기존 8KiB 게임 내 저장(SAV)은 먼저 백업하고 ROM/SAV의 파일명을 확장자를 제외하고 맞추세요. 다른 ROM 버전의 강제저장(SGM)은 재사용하지 마세요.

[적용 안내](docs/V11A_PACKAGE.md) · [빌드 안내](docs/V11A_BUILD.md) · [릴리스 노트](docs/RELEASE_NOTES_V11A.md) · [검증 기록](verification/v1.1a.json) · [이전 v1.1](docs/RELEASE_NOTES_V11.md) · [이전 v1.0](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.0)

## 이전 v1.1 기록

[v1.1 개발 기록 (한국어)](https://gimoxagros.tistory.com/31?lang=ko) · [v1.1 Development Notes (English)](https://gimoxagros.tistory.com/91)

[저장 검증과 메뉴 지연 (한국어)](https://gimoxagros.tistory.com/33?lang=ko) · [Save tests and menu timing (English)](https://gimoxagros.tistory.com/91#nd2-saves)

[최적화를 되돌린 이유 (한국어)](https://gimoxagros.tistory.com/38?lang=ko) · [Why an optimization was reverted (English)](https://gimoxagros.tistory.com/91#nd2-input)

[10월 11일 프로젝트 점검 (한국어)](https://gimoxagros.tistory.com/32?lang=ko) · [October 11 roundup (English)](https://gimoxagros.tistory.com/91#nd2-october)

## 이전 v1.0 기록

[v1.0 개발 기록 (한국어)](https://gimoxagros.tistory.com/7?lang=ko) · [v1.0 Development Notes (English)](https://gimoxagros.tistory.com/71)

## 출처와 권리

기존 한국어 번역은 FFR 팀의 작업을 출처로 합니다. 달무리 비트맵 글꼴은 별도 Apache-2.0 조건과 출처 고지를 따릅니다. MIT는 신규 코드와 문서에만 적용되며 게임, 기존 번역, 로고의 권리를 바꾸지 않습니다. 공식 제휴·승인이나 ROM 재배포 허가를 뜻하지 않습니다. 자세한 내용은 CREDITS.md, RIGHTS.md, THIRD_PARTY_NOTICES.md를 참조하세요.
