<br><br>

> ### Xcode 27.3 — 코딩 어시스턴트에 GitHub Copilot이 들어왔다

2026년 12월 14일 Xcode 27.3(build 27C47)이 정식으로 공개됐습니다<br>
iOS 27.3(24C69)과 같은 날 나왔고, 12월 7일 RC와 같은 빌드 번호입니다.

이번 업데이트의 중심은 Coding Intelligence입니다<br>
Xcode 안의 코딩 어시스턴트가 GitHub Copilot을 지원하고, 에이전트에 붙는 스킬이 여러 개 늘었습니다.

그 옆에 배포 방식 변화가 하나 끼어 있습니다<br>
**Xcode 27.3이 .xip 형식을 지원하는 마지막 릴리스입니다**<br>
다음부터는 Apple Encrypted Archive(.aea)로 배포됩니다.

이 글은 Apple Developer의 Xcode 27.3 릴리스 노트와 9to5Mac 보도를 기준으로<br>
업데이트 뒤에 무엇을 확인하면 되는지 순서대로 정리했습니다.

> ### 27.3에서 바뀐 것 — 한 장으로 보면

![Xcode 27.3 핵심 정리 카드 - GitHub Copilot · Coding Intelligence 스킬 · .aea 전환](images/03/03-1-title-card.png)

릴리스 노트 첫 줄에는 지원 범위가 적혀 있습니다<br>
Xcode 27.3은 Swift 6.4와 iOS·iPadOS·tvOS·watchOS·macOS·visionOS 27.3 SDK를 포함합니다.

요구 사양도 함께 바뀌었습니다<br>
macOS Tahoe 26.6 이상에서 실행되고, iOS 17·tvOS 17·watchOS 10 이상 기기의 무선 디버깅을 지원합니다.

새 기능은 크게 네 갈래입니다<br>
코딩 어시스턴트와 에이전트 스킬, Instruments의 `xctrace`, Device Hub와 시뮬레이터, 그리고 배포 형식입니다.

![Xcode 27.3 릴리스 사실 정리 - 빌드 27C47 · Swift 6.4 · macOS Tahoe 26.6 이상](images/03/03-2-release-facts.png)

- Coding Intelligence : GitHub Copilot 지원, 에이전트용 스킬 4종 추가
- Instruments : `xctrace triage` 신설, 호출 트리·요약을 Markdown으로 내보내기
- Device Hub : 기기 위로 앱 드래그 설치, 옵션 드래그 두 손가락 제스처
- 배포 형식 : `.aea` 추가, `.xip` 지원은 이 버전이 마지막

> ### GitHub Copilot — 회사 계정으로 Xcode 안에서

릴리스 노트의 Coding Intelligence 항목 맨 위에 Copilot이 올라와 있습니다<br>
"GitHub Copilot is now available in the coding assistant" 한 줄입니다.

9to5Mac은 이 변화를 "회사가 GitHub Copilot으로 표준화한 팀에 특히 좋은 소식"으로 정리했습니다<br>
이미 다른 에이전트 통합을 Xcode에서 쓰던 방식 그대로, 선호하는 도구 안에서 쓸 수 있다는 설명입니다.

빌드 환경을 따로 손댈 필요는 없습니다<br>
Xcode 27.3을 설치한 뒤 Coding Intelligence 설정에서 GitHub Copilot을 고르는 흐름입니다.

회사 계정 정책이 걸린 팀이라면 설정을 하나 더 봐야 합니다<br>
개인 계정과 조직 계정이 섞이면 Copilot을 앱 코드에 붙여도 정책이 달라질 수 있습니다 (확인 필요: 조직 정책 문서).

- 개인 계정으로 먼저 켜 보고, 코드가 떠나는지 확인한 뒤 팀 정책을 맞추는 순서가 안전합니다
- CI에는 영향을 주지 않습니다. 어시스턴트는 편집기 안에서만 동작합니다

> ### Coding Intelligence 스킬 — 에이전트에 붙은 도구들

![Coding Intelligence 스킬 지도 - macos-touch-gestures · Foundation Models · Siri Evaluations · Localization](images/03/03-3-coding-intelligence-skills.png)

릴리스 노트에 새로 이름이 오른 스킬은 네 갈래입니다<br>
`macos-touch-gestures`, Foundation Models, Siri Evaluations, 그리고 로컬라이제이션입니다.

각각 어느 작업을 맡는지 보면 이렇습니다.

- `macos-touch-gestures` : 터치 화면이 있는 Mac에서 제스처 인식기 채택과 hover·메뉴·드래그·스크롤 문제 해결
- Foundation Models : 세션, 도구 호출, `@Generable` 가이디드 제너레이션, 에이전트 워크플로, 커스텀 모델 연동
- Siri Evaluations : 앱 인텐트와 엔티티를 Siri가 쓰는지 확인하는 테스트를 작성·실행·분석
- Localization : 현지화 가능한 코드를 쓰도록 돕고 흔한 현지화 문제를 찾는 스킬

Siri Evaluations 스킬은 실패한 시나리오의 원인을 설명해 주고, 앱이나 테스트에서 무엇을 바꿀지도 짚어 줍니다<br>
iOS 27.3에서 Siri AI 테스트 도구가 들어온 자리와 이어지는 부분입니다.

로컬라이제이션 쪽은 String Catalog를 에이전트가 직접 다룰 수 있게 도구가 붙었습니다<br>
문자열을 추가·삭제하고, 상태를 바꾸고, Swift 심벌로 문자열을 참조하는 일입니다.

릴리스 노트에는 "에이전트로 번역할 때 토큰이 줄었다"는 항목도 있습니다<br>
문자열을 통째로 프롬프트에 싣는 대신 도구로 다루기 때문에 생기는 차이로 보입니다.

> ### Swift Testing와 XCUIAutomation — UI 테스트의 자리

Swift Testing으로 UI 테스트를 쓸 수 있게 됐습니다<br>
릴리스 노트는 "Xcode now supports writing UI tests with Swift Testing and XCUIAutomation"이라 적고 있습니다.

새 기기 이름도 하나 드러납니다<br>
XCUIAutomation에 `XCUIHinge` 클래스가 추가됐고, iPhone Duo의 힌지 각도를 설정할 수 있습니다.

시뮬레이터 목록에도 같은 이름이 붙습니다<br>
캔버스 기기 선택기와 RenderPreview MCP 도구에 iPhone Duo 범주가 들어갔습니다.

- UI 테스트 : Swift Testing과 `XCUIAutomation` 조합이 새로 지원됩니다
- 접힘 기기 : `XCUIHinge`로 힌지 각도를 바꿔 시나리오를 만들 수 있습니다
- 프리뷰 : iPhone Duo에서의 미리보기 렌더 문제가 수정됐습니다

기존 XCTest 기반 UI 테스트가 사라진 것은 아닙니다<br>
새 테스트를 쓸 때 선택지가 하나 늘어난 것으로 읽으면 됩니다.

> ### Instruments — xctrace 쪽 변화

![xctrace 변화 정리 - triage 신설 · Markdown 내보내기 · SwiftUI instrument 안내](images/03/03-4-xctrace-changes.png)

`xctrace`에 `triage` 하위 명령이 생겼습니다<br>
여러 Instruments의 데이터를 합쳐, 트레이스 안의 멈춤(hang)을 한 장 요약으로 만들어 줍니다.

내보내기 형식도 넓어졌습니다<br>
호출 트리, 요약, 목록, 비용이 표시된 소스 코드를 일반 텍스트나 Markdown으로 내보낼 수 있습니다.

- `xctrace record --recording-options` : Allocations·Leaks·VM Tracker 옵션을 명령줄에서 지정
- `xctrace show --object-graph` : SwiftUI Cause & Effect 그래프, Swift Tasks Task Forest를 출력
- `--format markdown` : 그래프를 Mermaid 다이어그램으로 그려 주는 문서 형식
- Time Profiler·Display : 선택 구간의 평균 CPU 사용량과 평균 프레임 시간 요약 뷰 추가

없어진 것도 하나 있습니다<br>
View Body와 View Properties instrument가 Xcode에서 빠졌습니다.

SwiftUI 앱을 프로파일링할 때는 SwiftUI instrument를 쓰면 됩니다<br>
릴리스 노트 기준으로 iOS 26 이상을 지원합니다.

> ### Device Hub와 시뮬레이터 — 드래그 설치

Device Hub에서 기기 위로 파일을 끌어다 놓을 수 있게 됐습니다<br>
`.app`이나 `.ipa`를 놓으면 설치되고, 링크를 놓으면 기기에서 해당 링크를 엽니다.

시뮬레이터에 다른 파일을 떨어뜨리면 Files 앱에 저장됩니다<br>
빌드 결과물을 매번 install 명령으로 밀어 넣던 흐름이 조금 짧아졌습니다.

제스처 쪽에는 해결된 항목과 남은 제약이 함께 있습니다<br>
옵션 드래그로 두 손가락 터치를 흉내 내는 기능은 해결됐지만, Sidecar나 터치 디스플레이로 쓰면 두 손가락까지만 보낼 수 있습니다.

- CarPlay : 기기를 USB로 직접 연결해야 Device Hub 지원이 됩니다. 시뮬레이터는 지원 대상이 아닙니다
- 터치 디스플레이 : 세 번째 손가락부터는 macOS가 시스템 제스처로 해석합니다
- 해결 : Device Hub 사용 중 시뮬레이터 런타임이 갑자기 종료될 수 있는 문제 등

> ### .xip은 마지막 — Apple Encrypted Archive(.aea)로

![.xip에서 .aea로 - 배포 형식 전환과 archiveutil 명령](images/03/03-5-xip-to-aea.png)

릴리스 노트의 Xcode AEA 항목은 짧습니다<br>
Xcode가 Apple Encrypted Archive(`.aea`)로 배포되고, 명령줄에서 설치할 때는 `archiveutil extractXcodeAEA`를 씁니다.

그리고 한 줄이 더 붙습니다<br>
Xcode 27.3이 `.xip` 형식을 지원하는 마지막 릴리스라는 문장입니다.

Xcode를 자동으로 내려받는 스크립트가 있다면 여기를 먼저 봐야 합니다.

- 내려받는 파일 이름과 확장자 (`.xip` → `.aea`)
- 압축 해제 명령 (`xcodebuild -exportArchive` 계열이 아니라 `archiveutil extractXcodeAEA`)
- 내려받은 파일의 체크섬·서명 검증 단계

수동으로 설치하는 경우에는 큰 차이가 없습니다<br>
App Store에서 받거나 개발자 계정에서 내려받는 경로는 그대로입니다.

> ### 지금 확인할 것 — 체크리스트

![Xcode 27.3 업데이트 확인 체크리스트 10항목](images/03/03-6-checklist.png)

업데이트 직후에 확인해 둘 것은 아래 열 가지입니다.

- Xcode 27.3(27C47)과 macOS Tahoe 26.6 이상이 맞는가
- CI 러너의 macOS와 Xcode 버전이 같이 올라갔는가
- GitHub Copilot을 켤 계정과 조직 정책이 정해졌는가
- 에이전트 스킬 네 종 중 팀에 쓸 것을 골랐는가
- Siri Evaluations 테스트를 기존 인텐트에 한 번 돌려 봤는가
- String Catalog의 문자열 키 순서가 바뀌지 않았는가
- Instruments에서 View Body·View Properties를 쓰던 문서가 있는가
- `xctrace triage`로 최근 hang 트레이스를 한 번 열어 봤는가
- Device Hub의 USB 연결 CarPlay 제약을 팀에 공유했는가
- Xcode 자동 다운로드 스크립트의 `.aea` 전환 일정이 잡혀 있는가

> ### 정리

Xcode 27.3은 도구 쪽 변화가 큰 업데이트입니다<br>
Copilot이 어시스턴트에 들어오고, 에이전트에 붙는 스킬과 도구가 늘었고, `xctrace`와 Device Hub도 손봤습니다.

배포 형식 전환은 다음 버전부터 본격적으로 다가옵니다<br>
자동 설치 스크립트를 쓰는 팀은 이번 주에 `.aea` 대응 일정을 한 줄 적어 두는 편이 좋습니다.

작성자의 경우 Xcode 업데이트는 릴리스 노트의 Resolved·Known Issues 절부터 읽습니다<br>
새 기능보다, 어제까지 되던 빌드가 오늘 깨지는 자리를 먼저 찾는 편입니다.

<br><br>

> #### 🤖 실무에 바로 쓰는 AI 프롬프트

- 대괄호 항목만 프로젝트에 맞게 바꿔 붙여 넣으면 됩니다
- 출력은 초안입니다. 아래 검수 포인트를 한 번씩 확인하는 편이 좋습니다

```
너는 iOS 팀의 Xcode 업데이트를 점검하는 개발자다.
아래 팀 정보를 읽고, Xcode 27.3 업데이트 영향과 작업 목록을 정리해라.

[현재 환경] 예: Xcode 27.2, macOS Tahoe 26.5, CI는 macOS 러너
[Xcode 자동 설치 방식] 예: .xip 직접 내려받기 / App Store / CI 이미지
[쓰는 AI 도구] 예: GitHub Copilot 조직 계정 / 없음
[SwiftUI 코드 비중] 예: 높음 — Instruments에서 View Body 사용 중
[UI 테스트] 예: XCTest 기반 12건
[배포·수정 일정] 예: 다음 주 화요일 심사 제출

출력 형식
1) 필수 확인 항목: 요구 사양·CI 러너·빌드 번호
2) Coding Intelligence 스킬 4종 중 팀에 맞는 것과 아닌 것 (이유 한 줄)
3) GitHub Copilot 계정·조직 정책 질문 목록
4) Instruments에서 없어진 도구를 쓰는 테스트·문서 목록
5) .aea 전환 시 고칠 스크립트 줄과 검증 명령
6) 작업 목록: 담당 / 예상 시간 / 기한

조건
- 릴리스 노트에 없는 API·날짜·가격을 지어내지 말고 '확인 필요'로 남긴다.
- 기존 워크플로를 바꾸지 않아도 되는 항목은 '변경 없음'으로 적는다.
- 팀 정책이나 사내 정보는 추측하지 않는다.
```

AI 결과물 검수 포인트

-   릴리스 노트에 없는 스킬 이름이나 명령을 만들어 낸 답이 있습니다. Apple 문서에 있는 이름인지 확인합니다
-   View Body·View Properties가 없어진 자리를 XCTest로 바꾸라고 권하는 답이 있습니다. SwiftUI instrument를 안내했는지 봅니다
-   `.xip`이 곧바로 막힌다고 쓴 답이 있습니다. 27.3이 마지막 지원 버전이라는 표현인지 확인합니다

<br><br>

> #### 참고 출처

-   Apple Developer — Xcode 27.3 (27C47) Releases (2026-12-14) : https://developer.apple.com/news/releases/release-20261214h/
-   Apple Developer — iOS 27.3 (24C69) Releases (2026-12-14) : https://developer.apple.com/news/releases/release-20261214g/
-   Apple Developer Documentation — Xcode 27.3 Release Notes : https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes
-   9to5Mac — 「Xcode 27.3 adds GitHub Copilot support, expands agentic coding tools and skills, more」 (2026-12-14) : https://9to5mac.com/2026/12/14/xcode-27-3-adds-github-copilot-to-its-built-in-coding-assistant/
-   AppleWorld.Today — 「Apple has Xcode 27.3, adding three new features」 (2026-12-15) : https://appleworld.today/2026/12/apple-has-xcode-27-3-adding-three-new-features/

<br><br>

> #### 이어지는 글

-   iOS 27.3의 Siri AI ToolIntent와 App Shortcuts 전환은 [iOS 27.3 ToolIntent와 App Shortcuts 주의점](https://smkdir.tistory.com/48)에 정리해 두었습니다
-   CocoaPods trunk 읽기 전용과 Xcode 27 UIScene 대응은 iOS 실무 노트 01편 원고(저장소 `iOS/실무/`, 발행 대기)에 있습니다
-   배포 전 체크리스트는 [기획 12편 - QA·TC·배포 체크리스트](https://smkdir.tistory.com/25)에 있습니다

<br><br>

> ##### 본 블로그 글은 작성자의 기준에서 작성된 내용이며 참고용으로만 이용해주세요
