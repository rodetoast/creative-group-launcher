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

## Rod18 통합 후보 확정

기준 Rod Latest17(Release ID `464392452`), 저장소 `rodetoast/creative-group-releases` ID `1462539740`, 제안 태그 `rodetoast-catalog-000018`, sequence `18`입니다. 위 RC2 기록과 Windows 캡처는 당시 증거입니다. 최종 공동 후보에는 [Tag Tools RC4 인계](https://github.com/rodetoast/toasty/blob/f75f12ec10c7e686954d1559b75dedb0d0027faa/docs/releases/V0.5.0_RC4_HANDOFF.ko.md)의 원본 ZIP과 [표준 릴리스 노트](https://github.com/rodetoast/toasty/blob/e2a5608b9aa315d1899d8292294381e21acbf92a/docs/release-notes/0.5.0.md) 원문을 사용합니다. 독립 Windows에서 RC4 실행 및 선택창 한글화가 통과했고 이슈 #4는 종료됐습니다. [독립 검증 결과](https://github.com/rodetoast/southpaw-development-hub/issues/4#issuecomment-7403819988)

| 미서명 자산 | 바이트 | SHA-256 |
| --- | ---: | --- |
| `ase-viewer--0.5.8.4-team-3bf37dd.zip` | 22,085,231 | `2532c273c4cf9930cf882ef1f84cae55c9a97479a69123431560b1299edec2d2` |
| `catalog.json` | 30,014 | `497f0d6e8613aa4789c00b9044a6a8c47e576cdac85395980f069889c868a412` |
| `creative-group-launcher--rodetoast-launcher-0.2.4.zip` | 71,012,072 | `71cc3466d1a69a13c37e474976bfb7fdd3a5ba106075b2f17d7f26da1eb59667` |
| `pivot-fixer--0.3.3-team-80b84c9.zip` | 20,709,116 | `214c966925e9def3aeebeb0245359e355606bf3627c47b29d956a78e5ec37361` |
| `ps2ase--0.3.7-rc3-ac0d5d9.zip` | 59,384,136 | `1fb75f6656c44b2f92106e97f3f30ce420248456a18e5168c865dab8122c851b` |
| `tag-master--0.5.0-rc4-e2a5608.zip` | 42,465,559 | `61c2737694f28cbde950d807c8440a063bb4a76f9bda64f4a5bb8a0e120f5908` |
| `tilenamer--0.1.6-rc3-8ba7a1e.zip` | 54,046,715 | `aac38dc3a47dffe1a1cb7c2de3048922c4e45240df84ba6a6347107d67b9c3b4` |

서명 승인 후 생성할 `catalog.sig.json`을 더해 운영 자산은 8개입니다. 표의 카탈로그 SHA는 현재 확정 후보 바이트이며, 서명 전 기준 채널이나 자산이 바뀌면 기존 지침에 따라 재검토합니다. ZIP을 재빌드·재압축하지 않았습니다. Tag Tools EXE SHA-256 `1dada04404cde52d296e3d9b3f29c8d5a6854def18b9d5e46b06382431aa372a` 및 표준 노트 원문 SHA-256 `b87ae3369fe621bdef3741685272aa1d2bceb1c367d7f40ccacd47b2cecfca6a`를 확인했습니다. 런처 ZIP의 내장 아이콘과 제품 확정 PNG는 동일 바이트입니다. Bootstrap v4 ZIP·교체 명세·공개 신뢰 리소스 및 다른 정식 도구 4개의 ZIP과 카탈로그 항목은 Rod17과 같습니다. Toast9, 시험11과 기존 Setup 두 개를 확인했습니다.

- 별도 격리 루트에서 런처 **0.2.3**과 **0.2.4**의 실제 QML 업데이트 버튼과 기존 설치 엔진으로 같은 0.4.0 → RC4를 적용했습니다. 서명 검증에는 메모리의 시험키, 전달에는 원본 ZIP을 사용했습니다. 0.2.4에서 표준 노트 분류를 확인하고 런처 버튼으로 RC4 Windows 주 창을 열어 정상 종료했습니다.
- 양쪽에서 실제 RC4 EXE 해시, 기존 `tag-master` 설치 관계, 사용자 사전·설정·오류 로그의 합성 데이터를 확인했습니다. 0.2.4 패키지 자체의 관리형 갱신과 ready/confirmed 및 실패 보호는 검증된 동일 바이너리의 기존 결과를 재사용했습니다.
- Photoshop/Aseprite 호스트 기능, 공개 HTTPS 운영 경로 및 직원 PC 적용은 이번에 반복 시험하지 않았습니다. 승인된 다음 작업은 아직 없습니다. 운영 서명, Draft 및 게시·Latest 변경에는 별도 사용자 승인이 필요합니다.

## Rod18 정식 배포

[Rod 카탈로그18](https://github.com/rodetoast/creative-group-releases/releases/tag/rodetoast-catalog-000018)을 정식 공개하고 운영 Latest로 지정했습니다. Release ID `468797389`, 저장소 ID `1462539740`, catalog ID `creative-group-launcher-rodetoast-1462539740`, sequence `18`입니다. 런처 0.2.4와 (3) Aseprite Tag Tools 0.5.0을 승인된 원본 ZIP 그대로 게시했습니다. Tag Tools release_id는 `0.5.0-rc4-e2a5608`이며 표준 릴리스 노트와 확정 제품 아이콘을 사용합니다.

Draft와 공개 HTTPS 각각에서 8자산을 재다운로드해 크기·SHA-256, 운영 Ed25519 서명과 순번을 검증했습니다. Rod17 신뢰 상태와 Toast9 Bridge의 내장 Rod 정책에 따라 공개 Rod18을 조회·수락했습니다. 18 수락 후 17은 거부됐습니다. Bootstrap v4, 다른 도구 4개의 ZIP과 카탈로그 항목, Toast9, 시험11, 기존 Setup과 이전 Rod Release를 보존했습니다.

0.2.4 관리형 기동과 Tag Tools 설치·실행·데이터 보존은 확정 후보의 기존 격리 Windows 결과를 재사용했습니다. 직원별 업데이트와 운영 게시 후 Windows 및 Aseprite 호스트 기능은 시험 범위에 포함되지 않았습니다.

| 공개 자산 | 바이트 | SHA-256 |
| --- | ---: | --- |
| `ase-viewer--0.5.8.4-team-3bf37dd.zip` | 22,085,231 | `2532c273c4cf9930cf882ef1f84cae55c9a97479a69123431560b1299edec2d2` |
| `catalog.json` | 30,014 | `497f0d6e8613aa4789c00b9044a6a8c47e576cdac85395980f069889c868a412` |
| `catalog.sig.json` | 239 | `2c5ddc83370367fe44da94a995b498b0b6df6f6df8165a4f6d8a4dab5628b0e2` |
| `creative-group-launcher--rodetoast-launcher-0.2.4.zip` | 71,012,072 | `71cc3466d1a69a13c37e474976bfb7fdd3a5ba106075b2f17d7f26da1eb59667` |
| `pivot-fixer--0.3.3-team-80b84c9.zip` | 20,709,116 | `214c966925e9def3aeebeb0245359e355606bf3627c47b29d956a78e5ec37361` |
| `ps2ase--0.3.7-rc3-ac0d5d9.zip` | 59,384,136 | `1fb75f6656c44b2f92106e97f3f30ce420248456a18e5168c865dab8122c851b` |
| `tag-master--0.5.0-rc4-e2a5608.zip` | 42,465,559 | `61c2737694f28cbde950d807c8440a063bb4a76f9bda64f4a5bb8a0e120f5908` |
| `tilenamer--0.1.6-rc3-8ba7a1e.zip` | 54,046,715 | `aac38dc3a47dffe1a1cb7c2de3048922c4e45240df84ba6a6347107d67b9c3b4` |
