# 테일즈 오브 더 월드 나리키리 던전 2 한국어화

![테일즈 오브 더 월드 나리키리 던전 2](logo.png)

**[v1.2 정식판 다운로드](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.2)** · **[웹에서 패치하기](https://gimoxagros.github.io/project-portal/?lang=ko#/project/gba-narikiri2-kor)** · [설치 안내와 파일 해시](docs/V12_PACKAGE.md) · [오류 제보](https://github.com/GimoXagros/gba-narikiri2-kor/issues)

**2026년 12월 29일에 v1.2 배포 파일을 교체했습니다.** 이전 저장의 영문 소문자가 전투·장비 창과 일부 의뢰 대사에서 한글로 보이던 문제를 고쳤습니다. 일본어 가나 이름도 복원했으며, VBA-M에서 장비 해제 창의 커서가 한 프레임 늦게 나타나던 문제를 해결했습니다.

일본어판 GBA 게임의 대사와 메뉴, 도감, 화면 그래픽을 한국어로 즐길 수 있는 패치입니다. 원본과 같은 8 MiB이며 게임 ROM은 포함하지 않습니다.

| [프롤로그 · 34초](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/prologue.mp4) | [3인 파티 보스전 모음](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/battle.mp4) |
|:---:|:---:|
| [![세계수 앞에서 나누는 대화](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/prologue.png)](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/prologue.mp4) | [![훌리오·캐로·민트의 보스전](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/battle.png)](https://gimoxagros.github.io/project-portal/assets/projects/gba-narikiri2-kor/gallery/v1.2/battle.mp4) |

그림을 누르면 게임 소리가 담긴 영상이 열립니다. 보스전은 시험용 저장에서 위치를 조정해 진입한 뒤 실제 속도로 촬영했습니다.

## 처음 시작한다면

1. 본인이 보유한 **일본어 원본 AN9J**(8,388,608바이트)를 준비하세요. 이전 한국어판에 패치를 덧씌우지 마세요.
2. [웹 패처](https://gimoxagros.github.io/project-portal/?lang=ko#/project/gba-narikiri2-kor)에서 **v1.2**를 선택해 적용하거나, [정식 릴리스](https://github.com/GimoXagros/gba-narikiri2-kor/releases/tag/v1.2)에서 `Xagros_Narikiri2_KOR_v1.2_JP_PACKAGE.zip`을 받아 새 폴더에 압축을 푸세요. 별도 BPS 패처를 쓴다면 `.bps` 파일 하나만 받으면 됩니다.
3. 기존 게임 내 저장 파일(`.sav`)을 백업하고 복사본의 파일명을 새 ROM과 확장자만 다르게 맞추세요. 이전 버전에서 만든 강제 저장(`.sgm`)의 호환성은 확인하지 못했습니다.

PC용 ZIP을 풀었다면 해당 폴더에서 Python 3.10 이상으로 실행하세요.

```powershell
python apply_japanese_patch.py Japanese.gba --output Xagros_Narikiri2_KOR_v1.2.gba
```

v1.1a~v1.1g 프리릴리즈의 개별 배포는 종료했습니다. 중간 버전을 순서대로 설치할 필요가 없습니다. 12월 27일에 받은 v1.2 또는 RC10을 사용 중이라면 일본어 원본에 새 패치를 적용하세요. 파일명은 같습니다. 원래 저장 파일을 백업하고 새 ROM은 별도 폴더에 저장하세요.

## v1.2에서 달라진 점

- 의상을 바꿨다가 돌아올 때 TP가 과도하게 늘어나던 원작의 계산 오류를 고쳤습니다.
- 대화창에서 이전 저장 파일의 영문 이름이 깨지던 문제와 회복 아이템 사용 후 메뉴의 이름 표시를 고쳤습니다.
- 의상실 재료 목록에서 같은 글자를 찾고 복사하는 횟수를 줄였습니다.

| 버전 | v1.2에 포함된 변경 사항 |
|---|---|
| [v1.1a](docs/V12_PACKAGE.md#v11a) | 대사 552개 교정과 대화창 스크롤 오류 수정 |
| [v1.1b](docs/V12_PACKAGE.md#v11b) | 단어 간격 조정과 ‘아니요’ 버튼 개선 |
| [v1.1c](docs/V12_PACKAGE.md#v11c) | 기술 버튼 설정 제목의 위쪽 여백 확보 |
| [v1.1d](docs/V12_PACKAGE.md#v11d) | 퀘스트·전투 정보·첫 마을 메뉴 수정, 코스튬 명칭 교정과 전투 그래픽 복원 |
| [v1.1e](docs/V12_PACKAGE.md#v11e) | NPC 다섯 명의 이름 복구와 지력 수치 정렬 |
| [v1.1f](docs/V12_PACKAGE.md#v11f) | 셀시우스·다오스·왈큐레의 대화창 이름 수정 |
| [v1.1g](docs/V12_PACKAGE.md#v11g) | 의상실과 몬스터 목록 멈춤, 긴 아이템 이름 잘림 수정 |

[v1.2 개발 기록 (한국어)](https://gimoxagros.tistory.com/94?lang=ko) · [v1.2 Development Notes (English)](https://gimoxagros.tistory.com/93)

<details>
<summary>이전 버전의 개발 기록 · Earlier development notes</summary>

[v1.1g 개발 기록 (한국어)](https://gimoxagros.tistory.com/87?lang=ko) · [v1.1g Development Notes (English)](https://gimoxagros.tistory.com/88)

[v1.1d 교체본 적용과 개발 기록 (한국어)](https://gimoxagros.tistory.com/55?lang=ko) · [Identifying the v1.1d replacement (English)](https://gimoxagros.tistory.com/91#nd2-v11d)

[플레이 촬영 기록 (한국어)](https://gimoxagros.tistory.com/58?lang=ko) · [Gameplay Capture Notes (English)](https://gimoxagros.tistory.com/59)

[v1.1a 개발 기록 (한국어)](https://gimoxagros.tistory.com/41?lang=ko) · [v1.1a dialogue fixes (English)](https://gimoxagros.tistory.com/91#nd2-dialogue)

[웹 패처로 저장한 파일 검증 (한국어)](https://gimoxagros.tistory.com/46?lang=ko) · [Verifying the downloaded file (English)](https://gimoxagros.tistory.com/91#nd2-download)

[v1.1 개발 기록 (한국어)](https://gimoxagros.tistory.com/31?lang=ko) · [v1.1 Development Notes (English)](https://gimoxagros.tistory.com/91)

[저장 검증과 메뉴 지연 (한국어)](https://gimoxagros.tistory.com/33?lang=ko) · [Save tests and menu timing (English)](https://gimoxagros.tistory.com/91#nd2-saves)

[최적화를 되돌린 이유 (한국어)](https://gimoxagros.tistory.com/38?lang=ko) · [Why an optimization was reverted (English)](https://gimoxagros.tistory.com/91#nd2-input)

[10월 11일 프로젝트 점검 (한국어)](https://gimoxagros.tistory.com/32?lang=ko) · [October 11 roundup (English)](https://gimoxagros.tistory.com/91#nd2-october)

[v1.0 개발 기록 (한국어)](https://gimoxagros.tistory.com/7?lang=ko) · [v1.0 Development Notes (English)](https://gimoxagros.tistory.com/71)

</details>

## 검증과 지원

원본 ROM 크기 **8 MiB**, 텍스트 포인터 **10,371개**, 문자열 시작 위치 **9,433개**를 유지했습니다. mGBA와 VBA-M에서 각각 69경로를 점검했습니다. 실제 기기에서의 장시간 플레이와 전체 분기, 통신은 확인하지 못했습니다.

교체본의 결과 ROM SHA-256은 `00321594e0893ee9f9111e160b78970f27110259ac92fd4c1accd9543544c090`입니다.

[검증 결과](verification/v1.2.json) · [이름 표시와 커서 검증](docs/LEGACY_NAMES.md) · [초판 시험 기록](docs/STABLE_PREFLIGHT.md) · [알려진 사항](KNOWN_ISSUES.md) · [변경 이력](CHANGELOG.md) · [개발자 안내](BUILDING.md)

문제를 제보할 때는 버전, 기기나 에뮬레이터 이름, 발생 장소와 버튼 순서를 적어 주세요. 게임 ROM은 첨부하지 마세요.

## 제작과 권리

- **TEAM FFR** · 기존 한국어 번역
- **Xagros** · 후속 번역 교정, 표시·저장 처리 개선과 패치 제작
- **RanolP와 기여자** · 달무리 비트맵 글꼴 (Apache-2.0)

MIT 라이선스는 이 프로젝트의 신규 코드와 문서에만 적용됩니다. 게임, 로고, 기존 번역의 권리는 각각의 권리자에게 있습니다.

[제작진](CREDITS.md) · [권리 안내](RIGHTS.md) · [제3자 고지](THIRD_PARTY_NOTICES.md) · [라이선스](LICENSE)
