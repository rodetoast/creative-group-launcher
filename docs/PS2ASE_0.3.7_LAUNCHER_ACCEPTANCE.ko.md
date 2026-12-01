# (1) Photoshop ↔ Aseprite 0.3.7 RC3 런처 검증

2026-12-01 · 런처 GUI 0.2.3 / Bootstrap v4 · 실제 Windows 격리 프로그램·데이터·APPDATA/LOCALAPPDATA·임시 폴더 · 제품 소스 ac0d5d96c4f33859f18e191e3eef63cc280fd1f2.

## 입력과 계약

[제품 인계](https://github.com/rodetoast/PS2ASE/blob/60a57b52d99299f3d4a2da2039a3941e125acbd5/docs/RELEASE_0.3.7_HANDOFF.md#launcher-acceptance-036-to-037) · [원본 RC3](https://github.com/rodetoast/PS2ASE/releases/tag/v0.3.7-rc3-ac0d5d9).

| 항목 | 확인 결과 |
| --- | --- |
| Rod | rodetoast-catalog-000016 / 순번 16 / 저장소 1462539740 / Release 458864111 / catalog ID creative-group-launcher-rodetoast-1462539740 |
| Toast | production-catalog-000009 / 순번 9 / 저장소 1447701732 / Release 452305050 / catalog ID creative-group-launcher |
| 운영 기준 | 두 서명과 기존 자산 크기·해시 대조. 실제 ps2ase 0.3.6 ZIP SHA-256 1945520ea353e584520f0984de65b4de0dbd4e3c206087fa5741ee74282a53d9. |
| RC3 ZIP | ps2ase--0.3.7-rc3-ac0d5d9.zip / 59,384,136 bytes / 1fb75f6656c44b2f92106e97f3f30ce420248456a18e5168c865dab8122c851b |
| 내부 EXE | bridge_ui.exe / 688716f07540ebe689fca6b3766780363551748d0869b23bcbb7bc47842538a2 |

공개 HTTPS에서 확인한 RC3를 승인 ZIP 가져오기와 실제 Installer에 사용했습니다. 원본 ZIP 바이트를 유지했습니다. 임시 시험키로 만든 앱 카탈로그 116→117의 차이는 ps2ase 한 항목입니다. app_id, 분류, bridge.ico, onefile, 실행 파일과 작업 디렉터리, required_paths=[] 및 preserve_paths=["temp"]를 유지했습니다. 다른 회사 도구 4개와 런처의 앱 카탈로그 메타데이터는 동일했습니다. 별도 실행용 격리 GUI seed만 시험 정책을 넣고 다시 포장했으며 GUI와 Bootstrap EXE는 Rod16의 동일 바이트를 사용했습니다.

## 실제 Windows 검증

| 경로 | 결과 |
| --- | --- |
| Rod 업데이트, 기존 링크 | 실제 0.3.6을 실행 중인 상태에서 업데이트가 차단됐습니다. 실행 종료 후 동일 앱 루트에서 0.3.7로 전환됐습니다. 기존 링크 해시, 0.3.6 영수증·temp 원본과 새 릴리스의 허용 temp 파일이 유지됐습니다. 시험용 Lua는 새 경로로 이전되지 않았습니다. 핵심 APPDATA 설정값과 격리 Aseprite 스크립트·키·Trust 및 Photoshop 설정 표식이 유지됐습니다. |
| Rod 별도 신규 설치 | 처음부터 RC3 설치 후 기본 실행 경로와 새 링크의 명령으로 실제 창이 열렸습니다. |
| 기본 실행과 v4 | 0.2.3 QML의 기본 실행 경로, Windows 링크에서 읽은 대상·인수·작업 폴더를 사용한 실제 v4 실행을 각각 확인했습니다. 격리 환경을 명시적으로 전달하기 위해 링크 명령을 실행했으며 Explorer 더블클릭은 별도입니다. 패키징 GUI의 ready/confirmed·정상 종료를 확인했습니다. |
| 실패·복구 | 손상 ZIP과 초기 취소에서 활성 버전을 보호했습니다. 실제 파일 이동 뒤 활성 포인터 기록 직전 시험 프로세스를 종료시켜 activating 저널을 남겼습니다. 기존 설치와 빈 설치 모두 기존 복구 엔진이 불완전 릴리스를 격리했습니다. 기존 0.3.6 창이 다시 열렸고 두 경로에서 같은 RC3로 재설치했습니다. 카탈로그 순번 117은 유지했습니다. |
| Toast Bridge | 기존 v4 Bridge 경로를 복제해 nested Rod 홈을 사용했습니다. 서명된 시험 카탈로그에서 동일 앱을 업데이트해 기존 링크 명령과 실제 새 EXE 실행, 데이터 표식 보존을 확인했습니다. 공개 Toast9에서 최초 Bridge 진입은 반복하지 않았습니다. |
| 표시명·링크 개수 | Photoshop ↔ Aseprite가 기존 ps2ase 카드 하나와 상세 화면에 표시됐습니다. 갱신 과정 중에는 기존 링크 하나가 그대로 유지됐습니다. 업데이트 뒤 사용자가 바로가기 만들기를 다시 선택하면 표시명으로 파일명을 짓는 기존 방식 때문에 새 이름의 링크가 추가됩니다. 두 링크의 실행 대상은 같은 app_id이며 기존 링크를 덮어쓰지 않습니다. |

[QML 검토 화면과 결과 요약](ui-reviews/ps2ase-037-rc3-launcher/README.md). 0.3.6의 시험 프로필에서 첫 설정 안내가 떠 일반 창 닫기 자동화가 지연됐습니다. 실행 확인 후 정확한 시험 EXE 프로세스만 종료했으므로 Bridge 자체의 일반 사용자 종료는 별도입니다. 실제 직원 설치, 물리 단축키, 실제 호스트 전송·Trust, 공개 업데이트 적용을 이번에 시행하지 않았습니다. 기존 제품 검증 결과를 재사용합니다.

## 운영 후보 계획

공개 Rod Latest가 여전히 16인 경우에만 다음 순번은 **Rod17 / rodetoast-catalog-000017**입니다. 동일 RC3 ZIP과 검증한 표시명·기존 계약을 반영하고 기존 런처 ZIP 및 다른 네 도구 ZIP·메타데이터를 유지합니다. 변경 바이트는 ps2ase ZIP, catalog.json, catalog.sig.json입니다. 기존 바로가기 재생성의 중복 제약을 공개 전에 검토합니다. 운영 서명, Draft, 공개와 Latest 지정은 별도 승인 후 진행합니다. 운영은 PS2ASE 0.3.6 / Rod16 / Toast9입니다.

## Rod17 운영 배포 (2026-12-01)

[Rod 카탈로그17](https://github.com/rodetoast/creative-group-releases/releases/tag/rodetoast-catalog-000017)을 정식 공개하고 Latest로 지정했습니다. 저장소 ID `1462539740`, Release ID `464392452`, catalog ID `creative-group-launcher-rodetoast-1462539740`, 순번 `17`입니다. 사용자가 바로가기 재생성의 추가 링크 제약을 승인했습니다.

정식 카탈로그에는 **Photoshop ↔ Aseprite 0.3.7**을 `ps2ase` 한 항목으로 게시했습니다. 기존 승인 RC3의 `release_id=0.3.7-rc3-ac0d5d9` 및 원본 ZIP 바이트, `bridge_ui.exe`, 작업 디렉터리 `.`, `required_paths=[]`, `preserve_paths=["temp"]`, onefile·분류·아이콘을 유지했습니다. 런처 0.2.3 / Bootstrap v4 및 다른 네 도구의 ZIP과 서명 카탈로그 내 앱 항목은 Rod16과 일치합니다.

Draft와 공개 HTTPS에서 각각 8개 전체를 다시 받아 크기·SHA-256 및 운영 Ed25519 서명을 검증했습니다. 공개 ZIP 내부 EXE SHA-256은 `688716f07540ebe689fca6b3766780363551748d0869b23bcbb7bc47842538a2`입니다. 기존 Rod16 신뢰 상태를 넣은 프로바이더와 Toast9 Bridge에 내장된 Rod 정책을 사용한 프로바이더 양쪽이 공개 Rod17을 조회·수락했습니다. 17 수락 후 16 재수락은 거부됐습니다. Toast Latest9, 시험 Latest11, 기존 Setup 두 개 및 기존 Rod Release 메타데이터·자산은 유지했습니다. 운영 게시 후 직원 PC 적용, 실제 Toast 전환 재실행과 Photoshop·Aseprite 기능 재시험은 수행하지 않았습니다. 위 격리 Windows 결과를 배포 전 근거로 재사용했습니다.

| 자산 | 바이트 | SHA-256 |
| --- | ---: | --- |
| `ase-viewer--0.5.8.4-team-3bf37dd.zip` | 22085231 | `2532c273c4cf9930cf882ef1f84cae55c9a97479a69123431560b1299edec2d2` |
| `catalog.json` | 27766 | `1754f52ab3bfa18c3631efcfe3a6937013e1c7cd4b0c85ac934dab8221d9314d` |
| `catalog.sig.json` | 239 | `99d91654c1802dfc98fd8eb75b930649748e4c2244cb512325505e355ec62cc4` |
| `creative-group-launcher--rodetoast-launcher-0.2.3.zip` | 70951055 | `f8af61ed21beec2382796e1bf10a51a59f1089cd9c8cfbfd4d02ca95c62f888e` |
| `pivot-fixer--0.3.3-team-80b84c9.zip` | 20709116 | `214c966925e9def3aeebeb0245359e355606bf3627c47b29d956a78e5ec37361` |
| `ps2ase--0.3.7-rc3-ac0d5d9.zip` | 59384136 | `1fb75f6656c44b2f92106e97f3f30ce420248456a18e5168c865dab8122c851b` |
| `tag-master--0.4.0-team-7263f8d.zip` | 38813495 | `80865038ddab9a1b9050d04cbb48cb777edf4e6419caafb05b8b51c0f6962299` |
| `tilenamer--0.1.6-rc3-8ba7a1e.zip` | 54046715 | `aac38dc3a47dffe1a1cb7c2de3048922c4e45240df84ba6a6347107d67b9c3b4` |
