# v1.1e 프리릴리즈

> 이 문서는 이전 시험판의 기록입니다. 개별 배포가 종료되어 현재는 [v1.2 정식판](V12_PACKAGE.md)을 사용합니다.

## 패치 적용

보관한 `Xagros_Narikiri2_KOR_v1.1e_JP_PACKAGE.zip`을 새 폴더에 풉니다. Python 3.10 이상에서 다음 명령으로 일본어 원본 AN9J에 누적 패치를 적용합니다. 기존 파일과 출력 이름이 겹치면 적용기가 중단됩니다.

```powershell
python apply_japanese_patch.py Japanese.gba --output Xagros_Narikiri2_KOR_v1.1e.gba
```

| 파일 | 바이트 | SHA-256 |
| --- | ---: | --- |
| 일본어 원본 | 8,388,608 | `a92c0f6dbb5c013b47b7178e23d81663e3952a10df7b1f68967ebf7bb3b98eb7` |
| 누적 BPS | 381,498 | `052ac90f0beeb00f98945d91bff55eeae0e0650738bb007ec37a68537e82c6a7` |
| v1.1e 결과 | 8,388,608 | `1f94b00a10fb2e52a3c4d0e6e70fa5e29b9ba343b915cef8c61c40b7c0cc83c0` |

## NPC 이름과 지력 수치

칠흑의 갱도의 가디언, 물의 고성의 파수꾼 도적과 정보상은 대화창을 열 때 일본어 반각 가나를 직접 읽고 있었습니다. 같은 경로에서 찾은 행상인과 탑의 파수꾼도 고쳤습니다. 처음 세 장소는 가상 mGBA에서 실제 방과 대화 이벤트를 열어 확인했습니다. 검사에는 기존 일반 저장의 복사본을 사용했고 방 번호·진행 플래그·캐릭터 위치를 조정했습니다. v1.1a와 v1.1d에서 세 이름창의 픽셀이 같았고, v1.1e에서는 대화문과 배경을 그대로 두고 이름이 바뀌었습니다. 다섯 이름 모두 원래 이벤트 호출 지점에서 CPU가 그린 글자 타일을 검사했습니다.

지력 서식에는 고정폭 공백이 한 칸 더 들어 있었습니다. 공백 한 칸을 덜어 상태창·의상 도감·몬스터 도감과 통신 의상 교환의 수치 열을 맞췄습니다. 세 캐릭터의 상태창, 의상 성장치, 몬스터의 확인된 수치와 미확인 표시까지 여섯 화면에서 지력 값만 8픽셀 왼쪽으로 옮겨졌습니다. 도감 시험에서는 발견·스캔 플래그를 설정했습니다. 통신 의상 교환은 최종 ROM의 서식을 다시 읽어 검사했습니다.

My Boy Premium에서 확인하려면 가디언의 문 앞과 물의 고성의 두 NPC에게 말을 건 다음, 스테이터스 화면에서 지력과 위아래 수치의 일의 자리 위치를 비교하세요. 이 릴리스에서는 My Boy Premium, 실기, 실제 통신과 퍼즐을 처음부터 푸는 과정은 미검증입니다.

## 재현

해시가 `c3d13c1418e5958c31cd11b835c3102de0a0fb7a072f696a2bb831e36e83b79d`인 v1.1d와 기존 검토 자료를 사용합니다. 재빌드에는 프로젝트의 Keystone·Capstone 환경이 필요합니다.

```powershell
python tools/build_v11e.py --japanese Japanese.gba --v11d v11d.gba --corpus reviewed-dialogue-data.json --out new-build
```

가상 화면 재현에는 고정된 mGBA libretro 코어와 일반 저장이 필요합니다. 입력과 RAM 변경 전후 값은 [장면별 입력 기록](../verification/issue29-room-inputs.json)에 있습니다. `guardian`, `bandit`, `merchant` 중 하나를 지정합니다.

```powershell
python tools/replay_issue29_room.py guardian --rom v11e.gba --core mgba_libretro.dll --save before-advanced-quest.sav --out guardian-capture
```

포인터 10,371개, 여섯 목록의 이동 7,330회, 일반·중단 저장과 화면별 검증 수치는 [v1.1e 검증 기록](../verification/v1.1e.json)에 있습니다. [이슈 #29](https://github.com/GimoXagros/gba-narikiri2-kor/issues/29)
