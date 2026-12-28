# v1.1f 프리릴리즈

> 이 문서는 이전 시험판의 기록입니다. 개별 배포가 종료되어 현재는 [v1.2 정식판](V12_PACKAGE.md)을 사용합니다.

## 패치 적용

보관한 `Xagros_Narikiri2_KOR_v1.1f_JP_PACKAGE.zip`을 새 폴더에 풉니다. Python 3.10 이상에서 다음 명령으로 일본어 원본 AN9J에 누적 패치를 적용합니다. 기존 파일과 출력 이름이 겹치면 적용기가 중단됩니다.

```powershell
python apply_japanese_patch.py Japanese.gba --output Xagros_Narikiri2_KOR_v1.1f.gba
```

| 파일 | 바이트 | SHA-256 |
| --- | ---: | --- |
| 일본어 원본 | 8,388,608 | `a92c0f6dbb5c013b47b7178e23d81663e3952a10df7b1f68967ebf7bb3b98eb7` |
| 누적 BPS | 381,532 | `3472ea75fc25d877c2c9cda699056ff049f38a1ac534ae9f242dbc21fafe47d5` |
| v1.1f 결과 | 8,388,608 | `da6351b25b5ad8d9affad03f6dc8143d697b149a7446d7c0f7c42d8f2837c581` |


## 세 이벤트의 이름표

셀시우스·다오스·왈큐레의 이름은 일본어 반각 가나로 남아 있었습니다. 세 이름을 원래 8바이트 슬롯에 각각 5·4·5바이트로 넣고, 두 표시 지점에서 v1.1e의 한글 이름 처리기를 호출하도록 했습니다. v1.1e와 다른 바이트는 22개입니다. 세 이름의 주소와 기존 텍스트 포인터 10,371개, 문자열 시작 위치를 모두 확인했습니다.

mGBA에서 월드맵을 거쳐 만년빙동·환상의 섬·시련의 탑에 들어갔습니다. 각 던전 안에서 방과 진행 상태, 캐릭터 위치를 조정한 뒤 위로 걸어 대화를 열었습니다. v1.1e와 첫 대화 3장, 후속 화면 36쌍을 비교했고 이름표 밖에서 달라진 픽셀은 없었습니다.

다른 던전에서 방만 바꾼 초기 시험에서는 일본어 원본과 한국어판 모두 배경이 깨졌습니다. 던전 입구부터 다시 진입해 세 곳의 배경을 확인했습니다. 셀시우스 방은 반짝이는 효과가 있어 180프레임 동안 화면 위쪽 96줄의 각 픽셀에서 가장 자주 나타난 색을 비교했습니다. 모든 위치에서 원본과 같았습니다.

기본 이름과 혼합 이름으로 저장하고 두 번 다시 불러오기, 중단 저장 재개, 기존 NPC 대화 3곳과 지력 표시 6개 화면을 확인했습니다. 고정 조건으로 목록 6종을 7,330회 이동했을 때 표시 누락은 없었습니다.

## 확인 범위와 알려진 문제

기존 저장에 영문 소문자가 포함된 경우 전투 선택창에서 주인공 이름의 일부가 한글로 보일 수 있습니다. 저장된 이름이 Kyari인 예에서 v1.1e와 v1.1f 모두 이 현상이 나타났습니다. 기본 이름 캐로는 정상으로 표시됐습니다. 이번 버전의 My Boy Premium, 실기, 통신, 전편 진행은 미검증입니다.

## 재현 방법

검증된 v1.1e와 프로젝트의 비공개 대사 자료, Keystone·Capstone 환경을 사용합니다. 장면 재현에는 기록과 일치하는 mGBA 코어와 일반 저장 복사본이 필요합니다. 장면 이름은 celsius, dhaos, valkyrie 중에서 선택합니다.

```powershell
python tools/build_v11f.py --japanese Japanese.gba --v11e v11e.gba --corpus reviewed-dialogue-data.json --out new-build
python tools/replay_issue29_room.py celsius --rom new-build/Xagros_Narikiri2_KOR_v1.1f.gba --core mgba_libretro.dll --save before-advanced-quest.sav --out celsius-capture
```

[장면별 입력 기록](../verification/issue29-room-inputs.json) · [검증 결과](../verification/v1.1f.json) · [이슈 #29](https://github.com/GimoXagros/gba-narikiri2-kor/issues/29)
