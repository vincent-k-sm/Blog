# 「iOS 실무 노트」 — 화제 이슈와 대응 정리

> **기획자였던 개발자의 아카이브** · iOS 실무 노트
> 블로그 발행본 : https://smkdir.tistory.com/ (카테고리 `iOS > 실무`)
> 현재 상태 : **01편 원고 완료 · 발행 대기 (2026-12-20 작성)**

iOS 개발자가 실제로 부딪히는 변화를 공식 공지·문서만으로 정리하는 트랙입니다. 뉴스 요약에서 끝내지 않고, 날짜와 에러 코드, 지금 확인해 볼 체크리스트까지 한 편에 담습니다. 확인되지 않은 경험은 쓰지 않고, 수치와 날짜에는 공식 출처를 답니다.

- 다른 트랙 : [기획/README.md](../기획/README.md) · [게임기획/README.md](../게임기획/README.md) · [외주/README.md](../외주/README.md) · [MCP운영/README.md](../MCP운영/README.md)
- 2022년 회고 : `iOS/회고/워크다이어리/` 8편

---

## 1. 원고 목록

상태 기호 : `✅ 발행` / `🟡 원고 완료 · 발행 대기` / `⬜ 집필 전`

| 편 | 제목 | 상태 | 주 키워드 | 원본 | 블로그 |
| --- | --- | --- | --- | --- | --- |
| 01 | iOS 대란 정리: CocoaPods·Xcode 27 UIScene 대응 | 🟡 2026-12-20 | CocoaPods trunk 읽기 전용 | [01 - CocoaPods trunk 읽기 전용과 Xcode 27 UIScene 대응](<iOS 실무 노트 _ 01 - CocoaPods trunk 읽기 전용과 Xcode 27 UIScene 대응.md>) | 발행 대기 |

## 2. 01편 구성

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

- 01편 발행 제목 : `iOS 대란 정리: CocoaPods·Xcode 27 UIScene 대응` (40자) — 발행 뒤 주소는 [tools/발행-제목.md](../../tools/발행-제목.md)에 반영합니다.
- 01편 작성 기준일 : 2026-12-20. 공식 출처 링크는 원고 하단 `참고 출처`에 모아 두었습니다.

## 5. 시각 자료 (01편)

- `images/01/01-1-two-deadlines-timeline.png` — 두 날짜 타임라인 (2024-11-30 → 2027-04)
- `images/01/01-2-what-breaks-what-holds.png` — 끊기는 것 · 그대로인 것
- `images/01/01-3-spm-migration-steps.png` — SPM 마이그레이션 다섯 단계
- `images/01/01-4-uiscene-before-after.png` — Xcode 26 빌드 vs Xcode 27 빌드
- `images/01/01-5-itms-90725-april-2027.png` — 2027년 4월 기준과 ITMS-90725 메일
- `images/01/01-6-checklist-now.png` — 지금 해 둘 것 체크리스트
