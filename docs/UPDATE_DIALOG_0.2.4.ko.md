# 런처 0.2.4 업데이트 선택과 배포 후보

2026-12-04 · 구현 `01e8bbd0057f2d6a3b6e33f3f90916fb876c16f6` · [승인 설계](design-references/update-dialog-0.2.4/README.md) · [릴리스 노트 규칙](https://github.com/rodetoast/southpaw-development-hub/blob/e3ee3a833930f8fa58836d4cb476e3a60834c6ea/docs/RELEASE_NOTES_GUIDE.md) · [Windows 검토 화면](ui-reviews/0.2.4/README.md)

메인 카드 동작을 유지하고 기존 확인 팝업에 제품 아이콘, 설치·대상 버전, 릴리스 노트, 보존·제한 사항과 두 선택지를 배치했습니다. 내용만 스크롤됩니다. X·Esc는 작업을 시작하지 않습니다. 기존 버전 실행은 현재 설치를 다시 확인하고 실행하며 업데이트 가능 상태를 유지합니다. 이미 실행 중이면 기존 창 활성화·안내를 재사용합니다. 설치가 없으면 설치만 제공하며 실행할 수 없는 설치에는 기존 버전 실행이 나타나지 않습니다. 런처 자체 업데이트에는 기존 버전 계속 사용을 제공하고, Bridge 대상이 미확인이면 표시합니다.

상세 패널과 팝업은 같은 평문 파서를 사용합니다. 공통 아이콘 분류와 보존·제한 섹션을 표시합니다. 확인된 대상 버전 블록이 있으면 팝업에서 그 블록을 표시하고, 구형 노트는 카탈로그 변경 내역으로 표시합니다. 빈 노트는 안내로 대체하고 알 수 없는 분류는 원문 제목과 일반 아이콘을 사용합니다. 링크를 누르거나 원격 이미지·HTML을 불러오는 기능이 없습니다. `release_notes` 및 카탈로그 스키마는 유지합니다.

## 후보

| 대상 | release_id | ZIP 바이트 | ZIP SHA-256 | EXE SHA-256 |
| --- | --- | ---: | --- | --- |
| 런처 0.2.4 | `rodetoast-launcher-0.2.4` | 71012072 | `71cc3466d1a69a13c37e474976bfb7fdd3a5ba106075b2f17d7f26da1eb59667` | `8751b9458fe00a5679af0f5bc471193c3782c21850dddbc9d0c3e4b81aeb80e7` |
| (3) Aseprite Tag Tools 0.5.0 RC2 | `0.5.0-rc2-54ea6e2` | 42465831 | `ea6f44d3056ee49a5be44a222e4361493ae412585c4f730f25bf1f14d4fafd48` | `d656ed050197130db15252c60a48aede639c201c11246982b4f421eca0cac5e8` |

Rod17의 v4 교체 명세와 Bootstrap ZIP을 바이트 그대로 재사용했습니다. 진입 EXE SHA-256은 `66671ec5d219a7f1a781cba8c300551875f267ce525cf41cacc9e1bd9b17aba6`입니다. 런처 ZIP에는 실제 Rod 공개 정책 리소스를 포함했고 시험 키를 포함하지 않습니다. 소스 ZIP과 로컬 후보의 매니페스트를 대조했습니다.

Tag Tools는 [고정 RC2 인계](https://github.com/rodetoast/toasty/blob/7a0f57750e01a6c56258dab63d23bf9fe7696984/docs/releases/V0.5.0_RC2_HANDOFF.ko.md)의 원본 ZIP·EXE·확정 PNG를 재사용했습니다. PNG는 `1869fca1d4d199a419fc93d3fab2029fcb2e62dbd572f68baa3890c6b964d5be`입니다. `tag-master`, 기존 실행 파일·작업 디렉터리·사전과 설정 보존 계약을 유지했습니다. 인계 노트에서 가져온 내용을 공통 분류로 정리한 [카탈로그 문구 후보](ui-reviews/0.2.4/TAG_TOOLS_NOTES_CANDIDATE.ko.md)를 준비했습니다.

## 확인 결과

- 직접 관련 QML 12개 통과. 기존 버전 실행 후 업데이트 유지, Esc·기본 Enter, 확인 대기 중 실행 시작 시 업데이트 차단, 신규 설치, 업데이트 승인, 런처 인계, 구형·혼합·빈 노트를 확인했습니다.
- Windows 실제 Qt 다크·라이트 화면과 좁은 창의 내용 스크롤·고정 하단을 확인했습니다. Windows 격리에서 시험 공개키 리소스만 바꾼 GUI 사본으로 0.2.3 → 0.2.4 관리형 업데이트를 커밋했습니다. 같은 후보 EXE의 ready/confirmed와 정상 종료, 설정 보존을 확인했습니다. Bootstrap은 재빌드하지 않았습니다.
- 격리된 기존 Tag Tools 0.4.0을 원본 RC2로 갱신하고 EXE 해시와 사전·설정·오류 로그 보존을 확인했습니다. 시험 순번 18 수락 후 17은 차단됐습니다. Tag Tools RC2를 Aseprite와 함께 실행하는 독립 검증과 공개 운영 업데이트는 이번 범위에 포함되지 않았습니다.
- Rod Latest17 / 런처 0.2.3, Toast Latest9, 시험 Latest11이 운영 기준입니다. 운영 서명·Draft·정식 공개 없이 미서명 Rod18 계획을 준비했습니다. 공동 후보는 런처와 Tag Tools만 교체하며 나머지 네 도구를 유지합니다. GUI 단독 계획은 기존 Tag Tools 0.4.0을 포함한 다섯 도구를 유지합니다. 새 아이콘·문구를 포함한 동시 배포는 Tag Tools 독립 RC2 결과와 사용자 승인 후 진행합니다. 실제 게시 전에는 Latest를 다시 확인합니다.
