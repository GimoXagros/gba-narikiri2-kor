# v1.2에서 확인할 사항

- **게임 내 저장** · 원본 저장을 백업한 뒤 복사본을 사용하세요. 이전 ROM의 강제 저장 상태까지 호환된다고 보장할 수 없습니다.
- **이전 저장의 영문·가나 이름** · 12월 27일 초판에서 확인된 문제를 12월 29일 교체본에서 수정했습니다. [결과 해시](docs/V12_PACKAGE.md)로 파일을 구별하세요. [검증 환경과 한계](docs/LEGACY_NAMES.md)를 참고하세요.
- **이름 표시** · 게임 화면과 자판 영역의 글자 칸을 동시에 강제로 예약한 시험 336건에서 일부 글자가 표시되지 않았습니다. 새 게임과 기존 저장으로 확인한 경로에서는 같은 현상이 나타나지 않았습니다.
- **의상실** · [목록 전환 멈춤 제보](https://github.com/GimoXagros/gba-narikiri2-kor/issues/32)는 mGBA와 VBA-M에서 수정 결과를 확인했습니다. 제보 기기인 Galaxy A52s의 John GBA Lite는 별도 확인이 필요합니다.
- **소리** · 기본 mGBA에서 의상실 오디오가 v1.1g와 일부 달랐습니다. 타이머를 보정한 참조 코어에서는 일치했습니다. 실기 청취 시험은 진행하지 않았습니다.

[전체 시험 범위](docs/STABLE_PREFLIGHT.md) · [실기 및 장시간 검증](https://github.com/GimoXagros/gba-narikiri2-kor/issues/4) · [v0.9c 당시 기록](docs/history/v0.9c/KNOWN_ISSUES.md)
