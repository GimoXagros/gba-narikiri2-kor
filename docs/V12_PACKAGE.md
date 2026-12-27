## 테일즈 오브 더 월드 나리키리 던전 2 한국어화 v1.2 정식판

나리키리 던전 2 한국어화 v1.2 정식판입니다. v1.1a부터 v1.1g까지의 수정 사항을 모두 담았어요. RC10으로 플레이하고 있다면 다시 패치할 필요가 없습니다.

일본어판에서는 의상을 바꿨다가 원래 의상으로 돌아오면 TP가 지나치게 늘어났습니다. 이번에 이 오류를 고쳤습니다. 이전 저장 파일에서 불러온 영문 이름이 한글과 뒤섞이거나 회복 아이템을 사용한 뒤 이름이 깨지던 문제도 고쳤습니다. 의상실에서는 재료 목록을 넘길 때 같은 글자를 찾고 복사하는 작업을 줄였습니다.

[v1.2 개발 기록 (한국어)](https://gimoxagros.tistory.com/94?lang=ko) · [v1.2 Development Notes (English)](https://gimoxagros.tistory.com/93)

일본어 원본 AN9J에 v1.2 패치를 한 번만 적용하세요. 이전 한국어판에 덧씌우면 안 됩니다. 일반 저장 파일은 먼저 백업한 다음 복사본을 새 ROM과 같은 이름으로 맞춰 주세요. 이전 버전의 강제 저장 상태는 호환을 확인하지 못했습니다.

ROM 크기는 8MiB 그대로입니다. 원본 텍스트 포인터 10,371개와 문자열 시작 위치 9,433개를 유지했습니다. mGBA와 VBA-M에서 의상 교체와 의상실 목록 전환을 확인했습니다. 실제 기기에서 장시간 진행하는 경우와 전체 분기, 통신 플레이는 아직 확인하지 못했습니다.

### 적용 방법

- **웹 패처**는 [프로젝트 포털](https://gimoxagros.github.io/project-portal/#/project/gba-narikiri2-kor)에서 v1.2를 선택해 사용하세요.
- **PC에서 적용**하려면 `Xagros_Narikiri2_KOR_v1.2_JP_PACKAGE.zip`을 새 폴더에 풀고 일본어 원본을 준비하세요. Python 3.10 이상에서 다음 명령을 실행하면 됩니다.

```powershell
python apply_japanese_patch.py Japanese.gba --output Xagros_Narikiri2_KOR_v1.2.gba
```

BPS 패처가 있다면 `Xagros_Narikiri2_KOR_v1.2.bps` 한 개만 받아도 됩니다. ZIP과 BPS 모두 게임 ROM과 저장 파일을 포함하지 않습니다.

### 파일 확인

- 일본어 원본 SHA-256 `a92c0f6dbb5c013b47b7178e23d81663e3952a10df7b1f68967ebf7bb3b98eb7`
- 누적 BPS SHA-256 `03c0f8001499de4798f44f2b8227c947fabea82c25a1add2ac16ccb7bb9d1a3d`
- 결과 ROM SHA-256 `73212b6a2c94f4f0ec28881f3bf1abe04b80bf52c68aaad7005635bfe939ce82`

### 검증 범위와 알려진 한계

일반 조작으로 확인한 범위에서 이름을 표시할 공간이 부족해진 경우는 없었습니다. 시험용으로 자판 영역까지 강제로 채우면 일부 글자가 빠질 수 있습니다. 의상실의 소리는 mGBA 기본 코어에서 v1.1g와 일부 차이가 있었으며 타이머를 보정한 참조 코어에서는 일치했습니다. 실기와 John GBA Lite, My Boy Premium, 전편 진행, 청취 검증은 남아 있습니다.

[검증 내역](https://github.com/GimoXagros/gba-narikiri2-kor/blob/v1.2/docs/STABLE_PREFLIGHT.md) · [남은 검증 항목](https://github.com/GimoXagros/gba-narikiri2-kor/issues/4)

기존 번역은 TEAM FFR, 후속 작업은 Xagros가 맡았습니다. 달무리 글꼴과 게임 원작의 권리 및 라이선스는 동봉한 고지를 확인해 주세요.
