# Southpaw 도구 런처 개발 현황

확인일 2026-12-10 · 기본 브랜치 `main` · [개발 브랜치](https://github.com/rodetoast/creative-group-launcher/tree/codex/sprite-pivot-rod19-20261210) · [이전 운영 조사 기준 소스 커밋](https://github.com/rodetoast/creative-group-launcher/commit/c1d39e1552456ca2b443287ea0ddc70544d21004)

사내 직원이 제작 도구를 설치·실행·업데이트하는 통합 런처입니다.

- 제품 표시명 **Southpaw 도구 런처** · 런처 app_id `creative-group-launcher`
- 기술 구성 Python, PySide6/Qt Quick(QML), Windows Bootstrap/NSIS
- 구현 기능 도구 5개 관리, 서명 카탈로그 검증, GUI·Bootstrap 관리형 교체와 복구, Toast → Rod 전환, 설정과 테마

## 배포 상태

**0.2.5 / Bootstrap v4** · `rodetoast-launcher-0.2.5` · `creative-group-launcher--rodetoast-launcher-0.2.5.zip` (onedir) · 실행 파일 `CreativeGroupLauncher.exe`. [Rod 운영 카탈로그19](https://github.com/rodetoast/creative-group-releases/releases/tag/rodetoast-catalog-000019)

신규 직원은 [Rod Setup 0.1.6.0](https://github.com/rodetoast/creative-group-releases/releases/tag/employee-setup-0.1.6.0)을 사용합니다. 기존 직원은 바로가기와 업데이트 버튼을 사용합니다. [Toast9](https://github.com/toast-source/creative-group-releases/releases/tag/production-catalog-000009)의 Bridge 0.1.6이 기존 설치의 Rod 진입 경로입니다.

소스 저장소의 독립 Latest Release는 확인되지 않았습니다.

## 개발과 검증

GUI 0.2.5 / Bootstrap v4 / Rod Latest19 운영. 업데이트 확인 창에서 설치·대상 버전과 변경 내역을 확인하고 기존 버전을 실행할 수 있습니다.

**알려진 제약과 미검증** 과거 Bootstrap WinError 5의 정확한 원인은 미확정입니다. Windows 설치 목록 비노출은 기존 보고서의 제약입니다. 직원별 업데이트 완료는 미확인입니다.

2026-12-08 GitHub Latest와 보존된 Rod18·Toast9 자산의 크기·SHA-256을 대조하고 두 카탈로그의 운영 서명을 확인했습니다. 시험 Latest11과 양쪽 Setup은 원격 메타데이터로 확인했습니다. Windows 설치·실행·패키징은 기존 증거를 참조합니다.

## 0.2.4 업데이트 선택 정식 배포

[Rod18 정식 배포·검증](UPDATE_DIALOG_0.2.4.ko.md#rod18-정식-배포) · [Windows 화면](ui-reviews/0.2.4/README.md). 런처 0.2.4와 (3) Aseprite Tag Tools 0.5.0 RC4를 배포했습니다. 공개 8자산 검증과 Rod17·Toast9 Bridge의 조회 호환성을 확인했고, 격리 Windows 및 데이터 보존 증거를 재사용했습니다. 직원 PC 적용은 미확인입니다.

## 다음 런처 개발

- [#5 설치 완료 안내의 실행 버튼](https://github.com/rodetoast/southpaw-development-hub/issues/5): 신규 설치에서 업데이트 전용 실행 필드가 숨겨져 안내의 실행 요청도 차단되는 원인을 소스에서 확인했습니다. 사용자 PC 재현은 미확인입니다.
- [#6 바로가기 생성 성공·이미 존재 후 미표시](https://github.com/rodetoast/southpaw-development-hub/issues/6): 결과 전달·진단 부족은 소스에서 확인했습니다. 실제 Windows 바탕화면 경로 불일치가 원인 후보이며, 사용자 PC의 파일·Explorer 경로는 미확인입니다. 다음 개발 때 실행 계정과 DesktopDirectory, Explorer가 표시하는 폴더, 링크 경로·대상·인자를 읽기 전용으로 대조합니다.
- 두 이슈는 다음 개발 주기에 함께 처리하며 Rod19 배포 범위에서 제외했습니다.

## 작업 공간 후속 개발 (2026-11-25)

[설계·검증 기록](WORKSPACE_REFINEMENT.ko.md) · [Windows UI 검토 갤러리](ui-reviews/workspace-refinement-20261125/README.md)

- 전체·설치됨·업데이트 가능 필터와 목록 정렬을 저장합니다. 최근 업데이트순은 검증된 카탈로그의 개별 게시일을 사용합니다.
- 외부 도구 실행을 설치 경로로 감지하고 Windows가 허용할 때 기존 창으로 이동합니다. 설치 완료 안내 또는 상세 패널에서 새 Bootstrap의 버전 독립 바로가기를 만들 수 있습니다.
- Bootstrap 잠금 진입 순서를 수정해 확인된 중복 실행을 정상 안내로 처리합니다.
- 개발 PC의 소스 검증과 Windows Qt 화면을 확보했습니다. 서명된 패키징 Bootstrap을 통한 다섯 도구별 전환과 작업 표시줄 그룹화는 검증 대기입니다.
- 후속 마감에서는 정렬 화살표 대비, 설치 완료 소형 안내, 이중 상태 칩, 아이콘 액션 행과 실제 EXE 기반 안정 ICO 경로를 반영했습니다. [후속 UI 갤러리](ui-reviews/workspace-followup-20261125/README.md) · [독립 Windows 시험 인계](WORKSPACE_WINDOWS_HANDOFF.ko.md)
- 격리 Windows 시험용 GUI·Bootstrap 및 합성 도구 v1/v2를 작성하고 시험 저장소 인증 전용 Draft로 운송했습니다. 개발 PC에서 실제 구 Bootstrap worker의 0.2.2 → 시험 0.2.3 커밋을 확인했습니다. 첫 v3 교체용 Draft는 과거 시험 아카이브로 보관합니다.

## Bootstrap v4 교체 (2026-11-26)

[구현·시험과 미검증 범위](BOOTSTRAP_V4_0.2.3.ko.md). 기존 배포 v3를 교체할 수 있게 v4를 별도 작업 경로로 추가했습니다. 첫 v3 시험 묶음은 보관했습니다. 격리된 Rod 직접 설치 및 재구성한 Toast Bridge 경로에서 v4와 실제 Pivot Fixer 바로가기를 확인했습니다. 당시 운영은 GUI 0.2.3 / Rod Latest16과 Toast Latest9였습니다. 공개 HTTPS 자산과 두 채널의 조회 정책을 확인했고, 개별 직원 PC 적용과 작업 표시줄 그룹화는 미확인입니다.

## PS2ASE 0.3.7 RC3 런처 검증 (2026-12-01)

[검증 보고서](PS2ASE_0.3.7_LAUNCHER_ACCEPTANCE.ko.md). Rod와 격리 Toast Bridge의 업데이트, 별도 신규 설치, 복구와 동일 RC3 재시도를 확인했습니다. 기존 링크는 갱신에서 보존되며 새 표시명으로 링크를 다시 만들면 추가 링크가 생깁니다. 동일 RC3는 [Rod17](https://github.com/rodetoast/creative-group-releases/releases/tag/rodetoast-catalog-000017)에 정식 공개됐습니다. 공개 8개 자산과 운영 서명·순번, Rod16 및 Toast Bridge의 공개 카탈로그 조회 호환성을 확인했습니다. Toast9와 시험11은 유지됩니다. 직원 PC 적용은 미확인입니다.

## 패키징과 다음 단계

Windows PyInstaller 관리형 GUI 빌드 및 launcher-package.json. Setup은 별도 산출물입니다. [공통 배포 절차](https://github.com/rodetoast/southpaw-development-hub/blob/main/docs/RELEASE_GUIDE.md)

**다음 단계** 기존 직원은 현재 바로가기에서 업데이트 버튼을 사용합니다. 현장 오류가 들어오면 진입점 해시와 교체 기록을 보존해 분석합니다.

[README.md](https://github.com/rodetoast/creative-group-launcher/blob/c1d39e1552456ca2b443287ea0ddc70544d21004/README.md) · [docs/ARCHITECTURE.md](https://github.com/rodetoast/creative-group-launcher/blob/c1d39e1552456ca2b443287ea0ddc70544d21004/docs/ARCHITECTURE.md) · [docs/LAUNCHER_UI_AND_STARTUP.ko.md](https://github.com/rodetoast/creative-group-launcher/blob/c1d39e1552456ca2b443287ea0ddc70544d21004/docs/LAUNCHER_UI_AND_STARTUP.ko.md) · [docs/GITHUB_OWNER_COMPATIBILITY.ko.md](https://github.com/rodetoast/creative-group-launcher/blob/c1d39e1552456ca2b443287ea0ddc70544d21004/docs/GITHUB_OWNER_COMPATIBILITY.ko.md) · [개발 허브 요약](https://github.com/rodetoast/southpaw-development-hub/blob/main/projects/launcher.md)

2026-12-10: [Rod19 정식 배포 및 확인](SPRITE_PIVOT_ROD19.ko.md#rod19-정식-배포). 런처 0.2.5와 (2) Sprite Pivot v0.4.0을 공개했습니다. Draft·공개 자산 8개 및 운영 서명, 기존 관리형 롤포워드, Toast9 Bridge의 실제 Rod19 초기화를 검증했습니다. 직원별 적용은 미확인입니다.

2026-12-11: [0.2.6 설치 완료 안내·Windows 바로가기](LAUNCHER_0.2.6_SHORTCUTS.ko.md) 개발. #5 실행 경로와 #6 생성·갱신·제거를 수정하고 관련 시험 5개 및 Windows 격리 Shell 흐름을 확인했습니다. 실제 바탕화면의 자동 표시와 직원 환경은 미확인입니다. [#8 선택 자산 설계](CARD_ICON_CHANNEL.ko.md)는 STL V3 검토 대기입니다. 운영 Rod19 / 0.2.5를 유지합니다.
