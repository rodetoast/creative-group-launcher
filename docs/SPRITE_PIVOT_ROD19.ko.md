# (2) Sprite Pivot 0.4.0 RC3 — 런처 통합 및 배포 후보 검수

2026-12-10 KST. 운영 Rod Latest18(Release ID `468797389`), Toast Latest9, 시험 Latest11을 확인했다. Rod18의 기존 공개 재다운로드 자료를 최신 GitHub 자산 크기·SHA-256과 대조하고 기존 운영 Ed25519 서명, Rod 저장소 ID `1462539740`, 카탈로그 ID `creative-group-launcher-rodetoast-1462539740` 및 sequence 18을 확인했다. 운영 버전은 Sprite Pivot의 전신 v0.3.3, 런처 0.2.4 / Bootstrap v4다.

## 미서명 후보

제안 태그 `rodetoast-catalog-000019`, sequence 19. 원본 RC3 ZIP은 시험 저장소의 인증 제한 Draft에서 재다운로드했다. ZIP 크기·SHA-256·CRC, 실제 파일 241개 및 내부 EXE SHA-256 `dbb96bd934d5b2964b873f3c97b3e7e955e462890a092878a3fbbb73bd4c19b4`을 확인했다. 기존 승인 ZIP 가져오기에 일회성 시험키를 사용했고 아래 운영 제안에는 시험 서명/키를 포함하지 않았다. 원본 ZIP을 재빌드·재압축하지 않았다.

| 자산 | 바이트 | SHA-256 |
| --- | ---: | --- |
| `ase-viewer--0.5.8.4-team-3bf37dd.zip` | 22,085,231 | `2532c273c4cf9930cf882ef1f84cae55c9a97479a69123431560b1299edec2d2` |
| `catalog.json` | 31,925 | `0e3c6028a38e26b8e27861025d613fd7cbae24b22bc0717243260bcc9e0ab63e` |
| `creative-group-launcher--rodetoast-launcher-0.2.5.zip` | 71,082,773 | `ee413c574bec25aaa0073eab2b4ba05f90011a4b0b2c8131b26468bdab807377` |
| `pivot-fixer--0.4.0-rc3-04fb658.zip` | 58,946,317 | `319c275393d3715cd9d1cf9e932baea067df6e42c4b8627e59e06c4060d94ed5` |
| `ps2ase--0.3.7-rc3-ac0d5d9.zip` | 59,384,136 | `1fb75f6656c44b2f92106e97f3f30ce420248456a18e5168c865dab8122c851b` |
| `tag-master--0.5.0-rc4-e2a5608.zip` | 42,465,559 | `61c2737694f28cbde950d807c8440a063bb4a76f9bda64f4a5bb8a0e120f5908` |
| `tilenamer--0.1.6-rc3-8ba7a1e.zip` | 54,046,715 | `aac38dc3a47dffe1a1cb7c2de3048922c4e45240df84ba6a6347107d67b9c3b4` |

로컬 `candidate-plan.json` SHA-256 `f77fd68288c3e8c4d171bc1084c640880c1ee9580f7e9d001fc626e428be4a6d`. 운영 승인 이후 서명 파일이 추가되면 총 8개 자산이다. 다른 도구 4개 ZIP과 카탈로그 항목은 Rod18과 같다. 런처 0.2.4의 카드 아이콘은 로컬 번들에서 읽으므로 새 아이콘을 배포하기 위해 런처 0.2.5를 함께 제안한다. [빌드 소스](https://github.com/rodetoast/creative-group-launcher/commit/46a0ae4009ec070f367fd1c8d4e5769bf0a70eb7)는 아이콘·버전·릴리스 노트 변경이다. Bootstrap v4, 교체 명세, 운영 공개키·채널 설정, QML 바이트는 Rod18에서 그대로 검증했다.

## 설치 및 표시 계약

기존 `pivot-fixer` 한 항목의 표시명을 Sprite Pivot으로 적용하고, 빌드 커밋 `04fb65845f1249b785d28ad955144e432b36f26a`의 [표준 릴리스 노트](https://github.com/rodetoast/Pivot-Fixer/blob/04fb65845f1249b785d28ad955144e432b36f26a/docs/release-notes/v0.4.0.md)와 [제품 PNG](https://github.com/rodetoast/Pivot-Fixer/blob/04fb65845f1249b785d28ad955144e432b36f26a/assets/product/sprite-pivot.png)를 바이트 그대로 사용했다. PNG SHA-256 `7f2c63197ddf613aa4ecebd07a823c031152134fb35a858b816f993e16a9fe7b`, 노트 SHA-256 `ba7c6da876ac94cbeee5abc5708b67b7af4e02fbb8e5f3381f5ef73c9c5b0f7f`.

실행 파일 `Pivot_Fixer_v0.3.3/Pivot_Fixer_v0.3.3.exe`, 작업 디렉터리 `Pivot_Fixer_v0.3.3`, onedir 구조, 보존 경로 `pivot_fixer_settings.json`, `_internal/pivot_fixer_settings.json`은 승계했다. Bootstrap 바로가기 인수는 `--launch-tool pivot-fixer`다. 기존 링크는 이름이나 경로를 수정하지 않고 쓰는 계약이다. 새 표시명으로 링크를 다시 만들면 이전 링크와 함께 남을 수 있다.

Qt 필수 경로는 다음과 같다.

- `Pivot_Fixer_v0.3.3/_internal/python313.dll`
- `Pivot_Fixer_v0.3.3/_internal/PIL`
- `Pivot_Fixer_v0.3.3/_internal/PySide6/Qt6Widgets.dll`
- `Pivot_Fixer_v0.3.3/_internal/PySide6/Qt6Svg.dll`
- `Pivot_Fixer_v0.3.3/_internal/PySide6/plugins/platforms/qwindows.dll`
- `Pivot_Fixer_v0.3.3/_internal/PySide6/plugins/iconengines/qsvgicon.dll`
- `Pivot_Fixer_v0.3.3/_internal/PySide6/plugins/imageformats/qsvg.dll`
- `Pivot_Fixer_v0.3.3/_internal/assets/qt`
- `Pivot_Fixer_v0.3.3/_internal/assets/fonts/PretendardVariable.ttf`
- `Pivot_Fixer_v0.3.3/_internal/assets/fonts/Pretendard-OFL.txt`
- `Pivot_Fixer_v0.3.3/_internal/assets/product/sprite-pivot.png`
- `Pivot_Fixer_v0.3.3/_internal/assets/product/sprite-pivot.ico`

## 확인 결과와 남은 범위

- 격리 설치 루트에 Rod18의 실제 v0.3.3 ZIP을 설치했다. 시험 서명한 19를 조회한 런처 QML 버튼에서 새 이름·버전·표준 노트를 확인하고 0.4.0 RC3를 적용했다. 새 설치 영수증·서명 증명·EXE 해시, 구 EXE 및 두 종류의 합성 레거시 설정, 격리 LOCALAPPDATA 설정을 확인했다. 순번을 18로 되돌리는 요청은 거부됐다.
- 패키징된 런처 0.2.5는 격리 진단 모드에서 기동했다. [실제 카드 및 승인 아이콘](ui-reviews/sprite-pivot-rod19/README.md)을 확인했다. 별도 확인은 실제 운영 서명 또는 배포가 아니다.
- [독립 Windows RC3 보고서](https://github.com/rodetoast/Pivot-Fixer/blob/448760a999d48af9289405e78edded7e0e16eac5/docs/ui-reviews/release-candidate-v0.4.0-rc3-independent/README.md)와 [종료된 도움말 이슈 #7](https://github.com/rodetoast/southpaw-development-hub/issues/7)을 재사용했다. Aseprite 실제 저장본 테마 전환, 직원 Bootstrap 바로가기의 실제 운영 경로, 운영 서명의 Rod19 온라인 다운로드·적용 및 Toast9 Bridge의 실제 Rod19 도착은 미확인이다. 운영 서명·정식 게시와 직원 배포는 별도 사용자 승인 후 실행한다.

## Rod19 정식 배포

2026-12-10 KST · STL V3 최종 검수 및 사용자 승인으로 [Rod19 정식 Release](https://github.com/rodetoast/creative-group-releases/releases/tag/rodetoast-catalog-000019)를 공개했다. Release ID `476382825`, 카탈로그 sequence 19. Rod Latest19 / Toast Latest9 / 시험 Latest11을 확인했다. 승인 계획 SHA-256 `f77fd68288c3e8c4d171bc1084c640880c1ee9580f7e9d001fc626e428be4a6d`.

Draft를 인증 재다운로드해 아래 8개 자산의 크기·SHA-256 및 운영 Ed25519 서명을 대조했다. 공개 후 무인증 HTTPS에서 같은 8개를 다시 검증한 다음 Latest를 전환했다. 기존 Release·직원용 Setup, Bootstrap v4 및 다른 도구 4개의 ZIP과 카탈로그 항목을 보존했다. RC3와 런처 ZIP은 승인 당시 바이트를 그대로 사용했다.

| 공개 자산 | 바이트 | SHA-256 |
| --- | ---: | --- |
| `ase-viewer--0.5.8.4-team-3bf37dd.zip` | 22,085,231 | `2532c273c4cf9930cf882ef1f84cae55c9a97479a69123431560b1299edec2d2` |
| `catalog.json` | 31,925 | `0e3c6028a38e26b8e27861025d613fd7cbae24b22bc0717243260bcc9e0ab63e` |
| `catalog.sig.json` | 239 | `70886292493567707a77defa7d9d5ecb618f7ab99115c0aa36ce12cd5bdde4e5` |
| `creative-group-launcher--rodetoast-launcher-0.2.5.zip` | 71,082,773 | `ee413c574bec25aaa0073eab2b4ba05f90011a4b0b2c8131b26468bdab807377` |
| `pivot-fixer--0.4.0-rc3-04fb658.zip` | 58,946,317 | `319c275393d3715cd9d1cf9e932baea067df6e42c4b8627e59e06c4060d94ed5` |
| `ps2ase--0.3.7-rc3-ac0d5d9.zip` | 59,384,136 | `1fb75f6656c44b2f92106e97f3f30ce420248456a18e5168c865dab8122c851b` |
| `tag-master--0.5.0-rc4-e2a5608.zip` | 42,465,559 | `61c2737694f28cbde950d807c8440a063bb4a76f9bda64f4a5bb8a0e120f5908` |
| `tilenamer--0.1.6-rc3-8ba7a1e.zip` | 54,046,715 | `aac38dc3a47dffe1a1cb7c2de3048922c4e45240df84ba6a6347107d67b9c3b4` |

- Rod18을 수락한 신뢰 상태에서 공개 Rod19를 실제 온라인 조회했고, 이어지는 18의 재수락은 거부됐다. 실제 운영 서명으로 격리된 Windows 관리형 런처 0.2.4 → 0.2.5를 준비·적용했다. 기존 Bootstrap과 같은 Windows 시작 검사 계약에서 ready/confirmed·정상 종료 및 거래 committed를 확인했다. 다운로드 입력은 로컬 검증 자산이었다. 기존 Sprite Pivot 설치 업데이트, 두 레거시 설정 및 별도 사용자 데이터 보존은 위 격리 QML 검수 결과를 재사용했다.
- 실제 서명된 Toast9 Bridge에서 내장 Rod 설정과 Bootstrap 런타임 자산을 가져왔다. 같은 Bridge 검증 정책으로 공개 Rod19를 조회하고 GUI 0.2.5를 실제 HTTPS 다운로드했다. 동일한 초기화 코드에서 기존 Toast의 데이터 경로를 유지한 Rod 관리형 홈을 만들고 설치 영수증·서명 증명·manifest·current를 확인했다.
- 실제 직원 PC의 바로가기 실행, 기존 Toast 창에서 클릭부터 Rod 창 실행까지의 현장 적용, Aseprite 저장본 테마 전환은 미검증이다. 별도 운영 변경과 이슈 #5·#6은 이번 배포에 포함하지 않았다.
