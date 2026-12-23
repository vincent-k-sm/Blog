# 「iOS 실무 노트」 — 화제 이슈와 대응 정리

> **기획자였던 개발자의 아카이브** · iOS 실무 노트
> 블로그 발행본 : https://smkdir.tistory.com/ (카테고리 `iOS > 실무`)
> 현재 상태 : **02편·03편 발행(2026-12-22 /48 · 2026-12-24 /50) · 01편 원고 완료(발행 대기)** (01편 2026-12-20 · 02편 2026-12-21 · 03편 2026-12-24 작성)

iOS 개발자가 실제로 부딪히는 변화를 공식 공지·문서만으로 정리하는 트랙입니다. 뉴스 요약에서 끝내지 않고, 날짜와 에러 코드, 지금 확인해 볼 체크리스트까지 한 편에 담습니다. 확인되지 않은 경험은 쓰지 않고, 수치와 날짜에는 공식 출처를 답니다.

- 다른 트랙 : [기획/README.md](../기획/README.md) · [게임기획/README.md](../게임기획/README.md) · [외주/README.md](../외주/README.md) · [MCP운영/README.md](../MCP운영/README.md)
- 2022년 회고 : `iOS/회고/워크다이어리/` 8편

---

## 1. 원고 목록

상태 기호 : `✅ 발행` / `🟡 원고 완료 · 발행 대기` / `⬜ 집필 전`

| 편 | 제목 | 상태 | 주 키워드 | 원본 | 블로그 |
| --- | --- | --- | --- | --- | --- |
| 01 | iOS 대란 정리: CocoaPods·Xcode 27 UIScene 대응 | 🟡 2026-12-20 | CocoaPods trunk 읽기 전용 | [01 - CocoaPods trunk 읽기 전용과 Xcode 27 UIScene 대응](<iOS 실무 노트 _ 01 - CocoaPods trunk 읽기 전용과 Xcode 27 UIScene 대응.md>) | 발행 대기 |
| 02 | iOS 27.3 Siri AI ToolIntent와 App Shortcuts 전환 주의점 | ✅ 2026-12-22 | iOS 27.3 Siri AI ToolIntent | [02 - iOS 27.3 Siri AI ToolIntent와 App Shortcuts 전환 주의점](<iOS 실무 노트 _ 02 - iOS 27.3 Siri AI ToolIntent와 App Shortcuts 전환 주의점.md>) | [/48](https://smkdir.tistory.com/48) (2026-12-22) |
| 03 | Xcode 27.3 GitHub Copilot과 .aea 전환 주의점 | ✅ 2026-12-24 | Xcode 27.3 GitHub Copilot | [03 - Xcode 27.3 GitHub Copilot와 Coding Intelligence 스킬](<iOS 실무 노트 _ 03 - Xcode 27.3 GitHub Copilot와 Coding Intelligence 스킬.md>) | [/50](https://smkdir.tistory.com/50) (2026-12-24) |

## 2. 편별 구성

| 구역 | 다루는 내용 |
| --- | --- |
| iOS 대란 정리 — CocoaPods trunk 읽기 전용과 Xcode 27 UIScene | 두 변화와 세 날짜(2026-12-03 02:00 KST · 2027년 4월) 소개 |
| 두 날짜를 한 줄로 그리면 | 2024-11-30 계획 공지 → 2026-11-23 PR #616 → 2026-12-03 전환 → 2027-04 업로드 기준 |
| 무엇이 끊기고, 무엇이 그대로인가 | `POST /api/v1/pods`만 403 · Specs/CDN·`pod install`·사설 specs 유지 · 예외 창구 |
| pod trunk push 403 — CI에 걸리는 자리 | 503 대신 403을 쓴 이유, 릴리스 자동화에서 확인할 곳 |
| Swift Package Manager(SPM) 마이그레이션 — 다섯 단계 | 지원 확인 → `pod deintegrate` → `.xcworkspace` 정리 → Add Package Dependencies → `Package.resolved` |
| Xcode 27 UIScene — 빌드 SDK 기준으로 앱이 켜지지 않는다 | SDK 기준 트리거, 로그 문장, TN3187의 판단 기준 둘 |
| 최소 대응 — UIApplicationSceneManifest와 SceneDelegate | `Info.plist` 예시, `SceneDelegate` 코드, 생명주기 네 쌍 |
| 빌드 결과물에서 직접 확인하기 | `plutil`·`xcodebuild`·`xcrun` 확인 명령 |
| 2027년 4월 — iOS 27 SDK와 ITMS-90725 | Apple Developer News(2026-09-09), 메일 경고와 거부, Xcode 27 요구 사양 |
| 지금 해 둘 것 — 체크리스트 | 11항목 |
| 정리 · 🤖 AI 프롬프트 · 참고 출처 · 이어지는 글 | |

### 02편 구성

| 구역 | 다루는 내용 |
| --- | --- |
| iOS 27.3 Siri AI ToolIntent — App Shortcuts가 Siri에서 사라지는 이유 | 2026-12-14 공개, `@AppIntent(.tool)`와 핵심 주의 문장 |
| 27.3에서 바뀐 것 — Apple 앱 전반으로 넓어진 Siri AI | 앱 범위, 언어 4개 추가(한국어는 27.2부터), iPad 카메라 Siri 모드, 베타·일일 한도 |
| ToolIntent — @AppIntent(.tool)가 하는 일 | ToolIntent 프로토콜, title·description, 엔티티 description·Spotlight |
| 가장 큰 함정 — ToolIntent 하나가 App Shortcuts를 Siri에서 내린다 | 앱 단위 스위치, Spotlight·Action 버튼 유지, Developer Preview에서 외부 배포 무시 |
| 어떤 인텐트에 붙이나 — 세 가지 예외 | Siri 지원 스키마·perform 없는 인텐트·Shortcuts 전용 스키마(`schema:`) |
| 프라이버시 — IntentAuthenticationPolicy와 visibility: .internal | 기본 인증 없음, 속성·인텐트 레벨 정책, internal 속성, 27.3 수정 항목 |
| AFM 3 모델 세 가지 — 온디바이스와 Private Cloud Compute | Core(3B)·Core Advanced(20B)·Cloud(32K), entitlement·Small Business Program·quota |
| 개발·배포 범위 — 지금 고객에게 보이는 범위 | 개발 프로파일 실기기·내부 TestFlight만 동작, additive API, '봄' 제출, Siri Evaluations |
| Xcode 27.3 — xctrace와 그 밖의 변화 | 27C47·24C69(12-15 KST), `xctrace show --object-graph`, `xctrace triage` |
| 보너스 체크 — iOS 27.4 beta는 TLS 중간 인증서를 대신 받아 오지 않는다 | AIA `caIssuers` 자동 다운로드 폐지(192098607), openssl 점검 |
| 지금 해 둘 것 — 체크리스트 | 11항목 |
| 정리 · 🤖 AI 프롬프트 · 참고 출처 · 이어지는 글 | |

### 03편 구성

| 구역 | 다루는 내용 |
| --- | --- |
| Xcode 27.3 — 코딩 어시스턴트에 GitHub Copilot이 들어왔다 | 2026-12-14 공개(27C47), .xip 마지막 릴리스, 글의 기준 |
| 27.3에서 바뀐 것 — 한 장으로 보면 | Swift 6.4, 6개 OS SDK, macOS Tahoe 26.6 요구, 네 갈래 변화 |
| GitHub Copilot — 회사 계정으로 Xcode 안에서 | Coding Intelligence의 Copilot 지원, 계정·조직 정책 확인 |
| Coding Intelligence 스킬 — 에이전트에 붙은 도구들 | macos-touch-gestures·Foundation Models·Siri Evaluations·Localization |
| Swift Testing와 XCUIAutomation — UI 테스트의 자리 | XCUIAutomation, XCUIHinge(iPhone Duo), 프리뷰 |
| Instruments — xctrace 쪽 변화 | `xctrace triage`, Markdown·Mermaid 내보내기, View Body·View Properties 제거 |
| Device Hub와 시뮬레이터 — 드래그 설치 | .app/.ipa 드래그, 옵션 드래그 두 손가락, CarPlay USB 제약 |
| .xip은 마지막 — Apple Encrypted Archive(.aea)로 | `archiveutil extractXcodeAEA`, 자동 다운로드 스크립트 점검 |
| 지금 확인할 것 — 체크리스트 | 10항목 |
| 정리 · 🤖 AI 프롬프트 · 참고 출처 · 이어지는 글 | |

## 3. 파일 규칙

```
iOS/실무/
├── iOS 실무 노트 _ NN - 제목.md      # 편별 원본 (티스토리 발행본과 같은 본문)
├── images/NN/                        # 편별 본문 이미지
│   └── NN-K-english-slug.png
└── README.md                         # 이 문서 (트랙 인덱스)
```

- 본문은 티스토리 발행본과 같은 텍스트를 유지하고, 이미지는 GitHub 상대 경로(`images/NN/...`)로 연결합니다.
- 문체·검색어·태그와 발행 전 체크리스트는 [tools/집필-검수-규칙.md](../../tools/집필-검수-규칙.md)를 따릅니다.
- 발행 전 `python3 tools/style_check.py "iOS/실무/*.md" --strict --min-images 6`로 확인합니다.
- 편당 시각 자료는 5~6장입니다. 타임라인·비교 도해·흐름·체크리스트를 섞고, 가로 1400px PNG, 남색·파랑·초록 강조로 맞춥니다.

## 4. 발행 메타 (슬러그·태그·메타 설명)

| 편 | 슬러그 | 태그 | 메타 설명 |
| --- | --- | --- | --- |
| 01 | cocoapods-trunk-readonly-xcode27-uiscene | CocoaPods, CocoaPods trunk 읽기 전용, pod trunk push 403, Swift Package Manager, SPM 마이그레이션, Xcode 27, UIScene, UIApplicationSceneManifest, ITMS-90725, iOS 27 SDK | CocoaPods trunk 읽기 전용 전환과 Xcode 27 UIScene 필수화, 2027년 4월 iOS 27 SDK 업로드 기준을 공식 공지로 정리했습니다. ITMS-90725 대응 체크리스트를 담았습니다. |
| 02 | ios-27-3-siri-toolintent-app-shortcuts | iOS 27.3, Siri AI, ToolIntent, App Shortcuts, App Intents, @AppIntent, Apple Foundation Models, AFM 3 Cloud, Private Cloud Compute, Xcode 27.3 | iOS 27.3 Siri AI ToolIntent 도입 시 App Shortcuts가 Siri에서 빠지는 규칙과 AFM 3 모델·개발자 프리뷰 배포 범위, iOS 27.4 beta TLS 체크를 정리했습니다. |
| 03 | xcode-27-3-github-copilot-aea | Xcode 27.3, GitHub Copilot, Xcode 업데이트, Coding Intelligence, Instruments, xctrace, Apple Encrypted Archive, .aea, Swift Testing, iOS 개발 | Xcode 27.3에서 추가된 GitHub Copilot 지원과 Coding Intelligence 스킬 4종, xctrace·Device Hub 변화, .xip 마지막 릴리스와 .aea 전환을 정리했습니다. |

- 01편 발행 제목 : `iOS 대란 정리: CocoaPods·Xcode 27 UIScene 대응` (40자) — 발행 뒤 주소는 [tools/발행-제목.md](../../tools/발행-제목.md)에 반영합니다.
- 02편 발행 제목 : `iOS 27.3 ToolIntent와 App Shortcuts 주의점` (38자) — [/48](https://smkdir.tistory.com/48) (2026-12-22), 자동 슬러그 `iOS-273-ToolIntent와-App-Shortcuts-주의점`. [tools/발행-제목.md](../../tools/발행-제목.md) 반영.
- 03편 발행 제목 : `Xcode 27.3 GitHub Copilot과 .aea 전환 주의점` (38자) — [/50](https://smkdir.tistory.com/50) (2026-12-24), 카테고리 `iOS > 실무`, 홈주제 `직장·자기계발 > IT 인터넷`, 태그 10개. 문단 호흡 `<br />` 33 · 여백 57 · 이미지 6/6 MD5 일치.
- 01편 작성 기준일 : 2026-12-20. 02편 작성 기준일 : 2026-12-21. 03편 작성 기준일 : 2026-12-24. 공식 출처 링크는 원고 하단 `참고 출처`에 모아 두었습니다.

## 5. 시각 자료 (01편)

- `images/01/01-1-two-deadlines-timeline.png` — 두 날짜 타임라인 (2024-11-30 → 2027-04)
- `images/01/01-2-what-breaks-what-holds.png` — 끊기는 것 · 그대로인 것
- `images/01/01-3-spm-migration-steps.png` — SPM 마이그레이션 다섯 단계
- `images/01/01-4-uiscene-before-after.png` — Xcode 26 빌드 vs Xcode 27 빌드
- `images/01/01-5-itms-90725-april-2027.png` — 2027년 4월 기준과 ITMS-90725 메일
- `images/01/01-6-checklist-now.png` — 지금 해 둘 것 체크리스트

## 6. 시각 자료 (02편)

- `images/02/02-1-title-card.png` — 대표 타이틀 카드 (27.3 공개 · ToolIntent · 함정)
- `images/02/02-2-toolintent-app-shortcuts.png` — ToolIntent 전환 시 App Shortcuts 영향 구조도 (Before/After)
- `images/02/02-3-intent-decision-tree.png` — 어떤 인텐트에 @AppIntent(.tool)를 붙이나 (결정 트리)
- `images/02/02-4-afm-models.png` — AFM 3 Core·Core Advanced·Cloud 비교 (PCC 조건 포함)
- `images/02/02-5-developer-preview-scope.png` — Siri AI Developer Preview 개발·배포 범위 흐름도
- `images/02/02-6-checklist.png` — iOS 27.3·27.4 실무 체크리스트 11항목

## 7. 시각 자료 (03편)

- `images/03/03-1-title-card.png` — 대표 타이틀 카드 (27C47 · GitHub Copilot · .xip → .aea)
- `images/03/03-2-release-facts.png` — 릴리스 사실 정리 (빌드·SDK·요구 사양·배포)
- `images/03/03-3-coding-intelligence-skills.png` — Coding Intelligence 스킬 4종
- `images/03/03-4-xctrace-changes.png` — Instruments·xctrace 변화와 없어진 instrument
- `images/03/03-5-xip-to-aea.png` — .xip에서 .aea로 (archiveutil extractXcodeAEA)
- `images/03/03-6-checklist.png` — 업데이트 확인 체크리스트 10항목
