<br><br>

> ### iOS 27.3 Siri AI ToolIntent — App Shortcuts가 Siri에서 사라지는 이유

2026년 12월 14일 iOS 27.3이 공개되면서 Siri AI가 캘린더·메시지·Mail·Safari·사진·메모·지도·날씨·건강 앱 전반으로 넓어졌습니다<br>
같은 날 Xcode 27.3도 나왔고, 개발자 문서에는 앱 인텐트에 붙이는 `@AppIntent(.tool)` 매크로가 올라와 있습니다.

이 매크로가 붙은 인텐트를 ToolIntent라고 부릅니다<br>
Siri AI가 앱의 동작을 도구(tool)로 직접 골라 실행하는 구조입니다.

여기서 문장 하나를 먼저 짚어 두겠습니다<br>
**앱에 ToolIntent를 하나라도 더하면 기존 App Shortcuts가 Siri에서 사라집니다**<br>
Apple 개발자 문서 「Bringing custom actions and content to Siri」에 적힌 그대로입니다.

이 글은 iOS 27.3 공개 소식과 Siri AI Developer Preview 문서, Apple Foundation Models 문서를 기준으로<br>
ToolIntent로 옮길 때 무엇을 확인하면 되는지 순서대로 정리했습니다.

> ### 27.3에서 바뀐 것 — Apple 앱 전반으로 넓어진 Siri AI

![iOS 27.3 Siri AI와 ToolIntent·App Shortcuts 핵심 정리 카드](images/02/02-1-title-card.png)

Apple Newsroom 한국어 페이지(12월 14일)에 따르면 27.3 업데이트로<br>
Siri AI는 캘린더, 메시지, Mail, Safari, 사진, 메모, 지도, 날씨, 건강 앱에서 더 복잡한 작업을 처리합니다<br>
최근 여행 사진을 새 앨범으로 정리하거나, 지난 2주 동안 학교에서 온 메일을 폴더로 옮기는 요청을 예로 들고 있습니다.

건강 앱 질문처럼 개인 데이터가 걸린 요청은 온디바이스 처리와<br>
비공개 클라우드 컴퓨팅(Private Cloud Compute)으로 나눠 처리하고, 저장하지 않는다고 적혀 있습니다.

언어는 27.3에서 네 개가 늘었습니다<br>
중국어(번체), 노르웨이어, 튀르키예어, 베트남어입니다.

- 27.2부터 지원된 언어 — 한국어, 영어, 프랑스어, 일본어, 포르투갈어, 스페인어
- 27.3에서 추가된 언어 — 중국어(번체), 노르웨이어, 튀르키예어, 베트남어
- Apple TV 4K의 Siri AI — 한국어, 영어, 프랑스어, 일본어, 포르투갈어, 스페인어

한국어 사용자에게는 새 언어보다 다른 부분이 더 눈에 들어올 수 있습니다<br>
한국어 Siri AI는 27.2(2026년 10월 26일)부터 이미 지원됐고, 27.3은 앱 안에서 할 수 있는 일이 넓어진 업데이트입니다.

iPad 카메라 앱에는 Siri 모드가 들어갑니다<br>
Apple Pencil로 화면 어디든 원을 그려 비주얼 인텔리전스를 실행하는 기능도 함께 소개됐습니다.

Siri AI는 여전히 베타입니다<br>
Siri AI와 지능형 사진 편집 도구, '단축어'의 AFM 3 Cloud 모델처럼 서버 기반 모델을 쓰는 기능에는 일일 사용량 제한이 붙습니다.

> ### ToolIntent — @AppIntent(.tool)가 하는 일

Siri AI Developer Preview 문서는 이렇게 시작합니다<br>
Siri는 앱이 명시적으로 공개한 콘텐츠만 찾고, 명시적으로 공개한 동작만 수행합니다.

앱 인텐트를 도구로 넘기는 방법은 매크로 한 줄입니다<br>
새 인텐트든 기존 인텐트든 `@AppIntent(.tool)`를 붙이면 ToolIntent 프로토콜 채택이 더해집니다.

```swift
@AppIntent(.tool)
struct AddToCart: AppIntent {
    static let title: LocalizedStringResource = "장바구니에 담기"
    static let description = IntentDescription("상품을 장바구니에 추가합니다.")

    @Parameter(title: "상품", description: "장바구니에 담을 상품")
    var item: ProductEntity
}
```

모델이 도구를 고르기 때문에 이름과 설명이 중요해집니다<br>
인텐트의 `title`·`description`, 파라미터마다의 `title`·`description`을 보고 Siri가 어느 도구를 부를지 판단합니다.

콘텐츠 쪽도 같습니다<br>
앱 엔티티의 `@Property`, `@DeferredProperty`, `@ComputedProperty`마다 `description`을 붙이는 편이 좋습니다<br>
콘텐츠가 Spotlight에서도 찾아지도록 앱 엔티티를 띄워 두는 것도 문서가 함께 요구합니다.

> ### 가장 큰 함정 — ToolIntent 하나가 App Shortcuts를 Siri에서 내린다

![ToolIntent를 추가했을 때 App Shortcuts가 Siri에서 빠지고 Spotlight·Action 버튼에는 남는 구조도](images/02/02-2-toolintent-app-shortcuts.png)

Apple 문서에는 네 문장이 이어집니다<br>
"Adding any tool intent to your app makes your App Shortcuts unavailable to Siri."로 시작하는 문장입니다.

옮기면 이렇습니다<br>
- 앱에 ToolIntent를 하나라도 더하면 그 앱의 App Shortcuts는 Siri에서 쓰지 못합니다
- 기능이 겹치는 것만이 아니라 앱의 모든 App Shortcuts가 빠집니다 (앱 단위 스위치)
- App Shortcuts는 Spotlight와 Action 버튼 같은 다른 시스템 경험에서는 계속 쓸 수 있습니다
- 사용자가 Spotlight와 Action 버튼에서 App Shortcuts를 쓰기 때문에 앱에서 지우지 않습니다

PPC Land(2026-12-09)가 Hello Developer 2026년 12월호를 정리한 글도 같은 문장을 인용했습니다<br>
앱 하나만 공개해도 모든 App Shortcuts가 Siri에서 빠지므로, Siri로 들어오던 기능은 ToolIntent로 다시 만들어야 한다는 설명입니다.

문장에 Shortcuts 앱이 이름으로 적혀 있지는 않습니다<br>
Spotlight와 Action 버튼이 이름으로 남아 있으니, Shortcuts 앱에서의 동작은 테스트해 보시는 편이 좋습니다.

Developer Preview 단계라 지금 바로 고객에게 이 변화가 보이지는 않습니다<br>
Siri AI Developer Preview 문서는 이 API가 additive라서<br>
외부 TestFlight나 App Store로 배포된 앱에서는 시스템이 이 API를 무시한다고 적습니다.

그래서 지금은 ToolIntent 코드를 넣어 둔 앱에서도 기존 App Shortcuts가 Siri에서 그대로 동작합니다<br>
Apple이 '봄(in the spring)'으로 예고한 정식 제출이 열리고<br>
외부 배포 앱에서도 이 API가 동작하기 시작하면, 그때부터 이 스위치가 실제로 켜진다고 보시면 됩니다.

> ### 어떤 인텐트에 붙이나 — 세 가지 예외

![Siri 지원 스키마·동작 없는 인텐트·Shortcuts 전용 스키마를 거르는 결정 트리](images/02/02-3-intent-decision-tree.png)

문서는 모든 인텐트에 매크로를 붙이라고 하지 않습니다<br>
아래 세 경우를 먼저 걸러 냅니다.

- 이미 Siri를 지원하는 스키마를 채택한 인텐트 — 예: 메시지 앱의 `sendMessage`. 스키마만으로 이미 Siri에 노출되므로 매크로를 붙이지 않습니다
- `perform()`에 실행할 동작이 없는 인텐트 — 예: 위젯을 설정만 하게 하는 `WidgetConfigurationIntent`
- 위 예외는 Siri가 실행할 동작이 없어서입니다. 커스텀 동작용 `perform()`이 있다면 ToolIntent로 만들 수 있습니다
- Shortcuts에서는 되지만 Siri 지원 스키마가 아닌 인텐트 — 예: 저널 앱의 `createEntry`
- `@AppIntent(.tool, schema: .journal.createEntry)`처럼 schema를 지정해 승격합니다

iOS 27.3 릴리스 노트에는 Video 스키마 도메인이 tvOS·iOS·macOS·visionOS의 Siri AI 연동에 새로 열렸다고 적혀 있습니다<br>
앱이 이미 스키마 도메인에 속해 있다면, 매크로를 붙일지 여부보다 어느 도메인인지부터 확인하는 순서가 됩니다.

> ### 프라이버시 — IntentAuthenticationPolicy와 visibility: .internal

ToolIntent는 Siri가 엔티티와 인텐트 결과를 그대로 읽는 구조입니다<br>
문서는 기본값을 이렇게 적습니다: 앱 엔티티는 Shortcuts나 Siri가 정보를 보여 주기 전에 인증을 요구하지 않습니다.

민감한 정보는 개발자가 정책을 걸어야 합니다.

- 엔티티 전체 — static `authenticationPolicy`를 `.requiresAuthentication` 등으로 선언합니다
- 속성 하나 — `@Property(..., authenticationPolicy: .requiresAuthentication)`처럼 매크로 인자로 겁니다
- 기기 잠금 해제를 요구하려면 `.requiresLocalDeviceAuthentication`을 씁니다
- 속성에 건 정책은 Siri가 만든 응답에만 적용됩니다. 인텐트 결과로 민감한 값을 돌려주면 인텐트 레벨에도 인증 정책을 겁니다
- `visibility: .internal`을 단 속성은 Siri·Shortcuts·다른 시스템 기능이 읽거나 보여 주지 않습니다
- Spotlight 인덱싱 키와는 같이 쓰지 않습니다

```swift
struct BankAccount: AppEntity {
    static let authenticationPolicy: IntentAuthenticationPolicy = .alwaysAllowed

    @Property(title: "닉네임", description: "계좌에 붙인 이름",
              authenticationPolicy: .requiresAuthentication)
    var nickname: String

    @Property(title: "잔액", description: "대기 중 거래를 포함한 현재 잔액",
              authenticationPolicy: .requiresLocalDeviceAuthentication)
    var balance: IntentCurrencyAmount

    @Property(title: "계좌 번호", visibility: .internal)
    var routingNumber: String
}
```

Apple 문서의 예시가 은행 계좌 엔티티입니다<br>
닉네임은 인증 후, 잔액은 기기 잠금 해제 후, 계좌 번호는 앱 안에서만 보이게 나눠 둡니다.

여기서 자주 놓치는 부분이 속성 정책의 범위입니다<br>
속성 정책은 Siri 응답에만 적용되므로, 같은 값을 인텐트 결과로 돌려주는 경로가 있으면 인텐트 레벨에도 정책을 걸어야 하는 자리입니다.

iOS 27.3 릴리스 노트에는 잠금 해제가 필요한 `authenticationPolicy`를<br>
엔티티나 속성에 정의했을 때 Siri AI가 잠금 해제를 먼저 요청하지 않던 문제가 '수정됨'으로 올라 있습니다.

> ### AFM 3 모델 세 가지 — 온디바이스와 Private Cloud Compute

![AFM 3 Core·Core Advanced·Cloud의 파라미터·컨텍스트·대상 기기·호출 방법 비교](images/02/02-4-afm-models.png)

Siri AI와 앱이 부르는 Apple Foundation Models(AFM)은 세 종류입니다<br>
기기에는 온디바이스 AFM이 하나만 있고, 칩과 통합 메모리에 따라 Core 또는 Core Advanced가 자동으로 정해집니다.

- AFM 3 Core — 온디바이스, 30억 개(3B) 파라미터
- Core 컨텍스트는 27.0·27.1에서 4K, 27.2부터 A17 Pro·A18·A18 Pro·A19와 M2 계열 이상에서 8K입니다 (M1 계열은 4K)
- AFM 3 Core Advanced — 온디바이스, 200억 개(20B) 파라미터, 컨텍스트 8K
- Core Advanced 대상 기기 — A19 Pro·A20 Pro iPhone, M4 이상 12GB 이상 iPad, M3 이상 12GB 이상 Mac
- AFM 3 Cloud — 서버(Private Cloud Compute), 컨텍스트 32K. Apple Intelligence를 지원하는 기기에서 부를 수 있습니다

호출은 `SystemLanguageModel` 하나로 시작하고, `variant` 속성으로 Core와 Core Advanced를 구분합니다<br>
서버 모델은 `PrivateCloudComputeLanguageModel`을 씁니다.

AFM Cloud를 앱에서 쓰려면 조건이 붙습니다.

- `com.apple.developer.private-cloud-compute` entitlement가 있어야 합니다
- 없이 첫 프롬프트를 보내면 fatal error로 앱이 멈춥니다
- entitlement는 App Store Small Business Program 회원이면서 첫 다운로드가 200만 미만이어야 받습니다
- 기준을 넘거나 프로그램에서 빠지면 6개월 안에 PCC를 떠나는 일정이 잡힙니다
- 사용자마다 일일 사용량 한도가 있고, `model.quotaUsage.isLimitReached`로 한도 도달을 확인합니다. iCloud+ 요금제에 따라 한도가 올라갈 수 있습니다
- 한도에 걸리거나 오프라인이어도 PCC에서 온디바이스로 자동으로 내려가지는 않습니다. 앱이 직접 대체 경로를 정합니다

문서는 `PrivateCloudComputeLanguageModel`의 availability가 인증을 확인하지 않고도 `.available`을 돌려줄 수 있다고 경고합니다<br>
entitlement 없이도 사용 가능으로 보일 수 있으니, 권한과 한도를 따로 확인하는 편이 좋습니다.

> ### 개발·배포 범위 — 지금 고객에게 보이는 범위

![Siri AI Developer Preview가 개발 프로파일·내부 TestFlight에서만 동작하고 외부 배포에서는 무시되는 범위 흐름도](images/02/02-5-developer-preview-scope.png)

Siri AI Developer Preview를 테스트하려면 조건이 있습니다<br>
iOS·iPadOS·macOS·visionOS 27.3 이상이면서 Apple Intelligence를 지원하는 기기,<br>
Apple Intelligence와 Siri AI를 제공하는 지역이어야 합니다.

그 기기에서도 앱이 Preview 기능을 쓰는 경우는 두 가지뿐입니다.

- Xcode로 빌드해 개발용 프로파일로 서명하고 실기기에서 실행할 때
- TestFlight 내부 테스터에게 배포했을 때

외부 테스터용 TestFlight나 App Store에 올린 앱에서는 이 기능이 동작하지 않습니다<br>
이때 Siri AI는 시스템 정의 앱 스키마 도메인에 맞는 동작과 콘텐츠만 알아듣습니다.

API는 additive로 설계돼 있습니다<br>
그래서 ToolIntent, `tool` trait, `@AppIntent(.tool)`, `GenerableEntity`,<br>
`@AppEntity(.generable)`, `IntentAuthenticationPolicy`를 App Store 빌드에 넣어도 됩니다<br>
외부 사용자 기기에서는 시스템이 이 API를 무시하고, Preview 밖에서처럼 Siri AI가 동작합니다.

Xcode 27.3부터는 이 App Intents API에 Beta 라벨이 붙지 않는다고 문서가 적고 있습니다<br>
다만 Preview 기간에는 API와 Siri 기능이 바뀔 수 있다는 Important 문장은 그대로 남아 있습니다.

정식 App Store 제출은 Apple 표현으로 '봄(in the spring)'입니다<br>
연도는 명시하지 않았으니, 날짜를 2027년으로 단정해 쓴 외신이나 글은 Apple 원문을 한 번 더 보시는 편이 좋습니다.

테스트 도구는 Xcode의 Siri Integration Advisor와 Siri Evaluations 프레임워크입니다<br>
Siri Evaluations는 요청을 스크립트로 보내 Siri가 어떻게 처리하는지 측정하고, 인텐트를 바꿨을 때 응답이 달라지는 지점을 잡아 줍니다<br>
Xcode 27.3 릴리스 노트에는 코딩 에이전트가 Siri Evaluations 테스트를 쓰고 돌리고 분석하도록 돕는 스킬이 추가됐다고 적혀 있습니다.

> ### Xcode 27.3 — xctrace와 그 밖의 변화

Xcode 27.3(27C47)과 iOS 27.3(24C69)은 2026년 12월 15일(한국 시간)에 정식 공개됐습니다<br>
DevelopersIO가 12월 18일 정리한 글과 Apple 릴리스 노트에서 같은 빌드 번호를 확인했습니다.

Xcode 27.3은 Swift 6.4와 27.3 SDK들을 담고 있고, macOS Tahoe 26.6 이상에서 돌아갑니다.

이번 커맨드라인 도구에는 쓸 만한 것이 하나 추가됐습니다<br>
`xctrace show --object-graph <name>`이 SwiftUI Cause & Effect Graph나<br>
Swift Tasks Task Forest 같은 객체 그래프를 출력합니다<br>
`--format markdown`은 그래프를 Mermaid 다이어그램으로 그려 주고, `--format json`은 스크립트용 출력을 냅니다<br>
`--seed`와 `--depth`로 보고 싶은 노드 주변만 잘라 낼 수 있습니다.

같은 27.3에서 `xctrace triage`가 새로 생겨 트레이스의 hang 보고서를 뽑고,<br>
`xctrace`가 call tree와 요약, 비용 표시 소스 코드를 텍스트·Markdown으로 내보낼 수 있게 됐습니다<br>
대신 View Body와 View Properties instrument는 Xcode에서 빠졌으니, SwiftUI 프로파일링은 SwiftUI instrument로 바꿔야 합니다.

> ### 보너스 체크 — iOS 27.4 beta는 TLS 중간 인증서를 대신 받아 오지 않는다

iOS·iPadOS 27.4 beta 릴리스 노트의 Trust Evaluation > Deprecations에 문장 하나가 있습니다<br>
인증서 신뢰 평가가 TLS 핸드셰이크와 기본 X.509 정책 평가에서,<br>
빠진 중간 인증서를 Authority Information Access(AIA)의<br>
`caIssuers` URL에서 더 이상 받아 오지 않습니다 (192098607).

지금까지는 서버가 중간 인증서를 빼먹어도 iOS가 인증서의 AIA 주소를 보고 대신 받아 왔습니다<br>
27.4부터는 이 경로가 닫히므로, 서버가 중간 인증서를 직접 보내는 구조로 바꾸는 편이 좋습니다<br>
루트 인증서는 계속 빼도 됩니다.

영향을 받는 서버는 직접 설정한 API나 스테이징, 웹훅, 내부 게이트웨이처럼 브라우저로 잘 열지 않는 호스트입니다<br>
브라우저는 다른 사이트에서 받아 둔 중간 인증서를 기억해 두기 때문에, 브라우저에서 멀쩡한 서버가 기기에서는 실패할 수 있습니다.

서버가 실제로 몇 장을 보내는지 확인하는 방법이 있습니다.

```
echo | openssl s_client -connect api.example.com:443 -servername api.example.com 2>/dev/null | grep -c "BEGIN CERT"
```

1이 나오면 리프 인증서만 보내는 서버입니다<br>
2 이상이면 중간 인증서까지 보내는 서버라 이번 변경과는 상관이 없습니다.

nginx는 `ssl_certificate`에 `fullchain.pem`을 주고,<br>
Apache 2.4.8 이상은 중간 인증서를 `SSLCertificateFile`에 함께 넣습니다<br>
앱에서 서버 신뢰 평가 실패가 난다면 앱 코드보다 서버 체인부터 보시는 편이 빠릅니다.

이 항목은 27.4 beta의 변경이고, macOS 27.4 beta 노트에도 같은 번호로 올라 있습니다<br>
정식 배포 시점은 아직 정해지지 않았으니 다음 beta 노트에서 한 번 더 확인하시면 됩니다.

> ### 지금 해 둘 것 — 체크리스트

![iOS 27.3·27.4 실무 체크리스트 — Siri AI 전환 전에 확인할 11항목](images/02/02-6-checklist.png)

여기까지 읽고 나면 해 둘 일은 열한 가지로 줄어듭니다<br>
순서는 "App Shortcuts 목록을 적고, ToolIntent로 옮길 기능을 정하고, 인증 정책과 배포 범위를 확인한다"입니다.

- □ 01 iOS 27.3·Xcode 27.3(27C47·24C69)의 공개 날짜와 빌드를 릴리스 노트에서 확인합니다
- □ 02 앱의 App Shortcuts 목록과 Siri에서 하던 기능을 표로 먼저 적어 둡니다
- □ 03 `@AppIntent(.tool)`를 붙인 순간 그 앱의 모든 App Shortcuts가 Siri에서 빠진다는 점을 팀에 공유합니다
- □ 04 이미 Siri 지원 스키마인 인텐트(`sendMessage` 등)에는 매크로를 붙이지 않습니다
- □ 05 `perform()`이 없는 `WidgetConfigurationIntent`는 ToolIntent 대상에서 뺍니다
- □ 06 Shortcuts 전용 스키마는 `@AppIntent(.tool, schema: ...)`로 승격합니다
- □ 07 App Shortcuts는 지우지 않습니다. Spotlight와 Action 버튼에서 계속 쓰입니다
- □ 08 앱 엔티티의 `IntentAuthenticationPolicy`와 `visibility: .internal`을 점검합니다
- □ 09 민감한 값이 인텐트 결과로도 나가면 인텐트 레벨 인증 정책을 겁니다
- □ 10 AFM Cloud를 쓴다면 entitlement·일일 quota·6개월 전환 기한을 확인합니다
- □ 11 서버가 TLS 중간 인증서까지 보내는지 openssl로 점검합니다 (iOS 27.4 beta)

> ### 정리

- 2026년 12월 14일 iOS 27.3 공개 — Siri AI가 Apple 앱 전반으로 확대되고 언어 4개가 추가됐습니다
- `@AppIntent(.tool)`는 App Intent를 ToolIntent로 만들어 Siri AI가 도구로 부르게 합니다
- ToolIntent를 하나라도 더하면 기존 App Shortcuts가 Siri에서 빠집니다. Spotlight와 Action 버튼에서는 유지됩니다
- Developer Preview는 개발 프로파일 실기기와 내부 TestFlight에서만 동작합니다. 정식 제출은 Apple 표현으로 '봄'입니다
- AFM Cloud는 entitlement·Small Business Program·첫 다운로드 200만 미만·일일 quota 조건이 붙습니다
- iOS 27.4 beta는 서버가 보내지 않은 TLS 중간 인증서를 대신 받아 오지 않습니다

작성자의 경우 이번 변화에서 먼저 볼 것은 새 기능 목록보다 App Shortcuts와 ToolIntent가 겹치는 자리라고 봅니다<br>
앱에 이미 Siri용 App Shortcuts가 있다면, ToolIntent를 한 줄 붙이는 순간 Siri 쪽 입구가 통째로 바뀝니다<br>
지금은 외부 사용자에게 보이지 않으니, Preview 기간에 기존 기능을 ToolIntent로 옮겨 두고 Siri Evaluations로 비교해 보는 편이 순서상 편합니다.

<br><br>

> #### 🤖 실무에 바로 쓰는 AI 프롬프트

-   대괄호 항목만 프로젝트에 맞게 바꿔 붙여 넣으면 됩니다
-   출력은 초안입니다. 아래 검수 포인트를 한 번씩 확인하는 편이 좋습니다

```
너는 iOS 앱의 App Intents와 Siri 연동을 점검해 온 iOS 개발자다.
아래 프로젝트 정보를 읽고, iOS 27.3 Siri AI ToolIntent 전환 계획을 점검해라.

[앱 기능] 예: 메모 작성, 목록 공유, 타이머 시작
[현재 App Shortcuts] 예: "새 메모 만들기", "오늘 할 일 보기" — Siri에서 사용 중
[App Intents 코드 요약] 예: AddNoteIntent(AppIntent, perform 있음), WidgetConfigIntent(WidgetConfigurationIntent, perform 없음), SendMessageIntent(sendMessage 스키마)
[민감한 데이터] 예: 메모 본문, 계정 이메일
[배포] 예: App Store 출시 중, Xcode 27.3, 최소 지원 iOS 18
[AFM Cloud 사용 여부] 예: 사용 안 함 / 사용 예정

출력 형식
1) ToolIntent로 옮길 인텐트 목록: 인텐트 / 붙일 매크로(@AppIntent(.tool) 또는 schema:) / 이유
2) 붙이지 않을 인텐트 목록: 이미 Siri 지원 스키마·perform 없음 등 제외 사유
3) App Shortcuts 영향: ToolIntent 하나로 Siri에서 빠지는 기능 목록, Spotlight·Action 버튼에서 남길 항목
4) 프라이버시 점검: 엔티티·속성별 IntentAuthenticationPolicy, visibility: .internal 대상, 인텐트 레벨 인증이 필요한 자리
5) 테스트 계획: 개발 프로파일 실기기·내부 TestFlight 확인 항목, Siri Evaluations 시나리오 초안
6) 배포 전 확인: 확정되지 않은 날짜·API를 '확인 필요'로 남기고, iOS 27.4 beta TLS 체인 점검을 한 줄로

조건
- Apple 문서에 없는 API·날짜·요금을 지어내지 않는다. 모르면 '확인 필요'로 남긴다.
- App Store 제출 시점을 특정 연도로 단정하지 않는다.
- 기존 App Shortcuts를 삭제하는 제안을 하지 않는다.
```

AI 결과물 검수 포인트

-   ToolIntent 하나로 앱의 모든 App Shortcuts가 Siri에서 빠진다는 점을 빼먹은 답이 많습니다. 앱 단위 스위치라고 적었는지 봅니다
-   이미 Siri 지원 스키마인 인텐트(`sendMessage` 등)에 매크로를 또 붙이라고 한 답이 있습니다. 제외 대상을 구분했는지 확인합니다
-   프라이버시 정책을 엔티티에만 걸고 인텐트 결과 경로를 빠뜨린 답이 있습니다. 속성 정책은 Siri 응답에만 적용된다는 문장이 있는지 봅니다

<br><br>

> #### 참고 출처

-   Apple Newsroom KR — 「Apple, 27.3 소프트웨어 업데이트로 한층 강화된 Siri AI 기능, 새롭게 디자인된 건강 앱 및 Safari 신규 기능 등 다양한 개선 사항 제공」 (2026-12-14) : https://www.apple.com/kr/newsroom/2026/12/apple-expands-siri-ai-to-be-even-more-helpful-with-27-3-software-updates/
-   Apple Newsroom KR — 「Siri AI, 오늘부터 한국어로 이용 가능」 (2026-10-26) : https://www.apple.com/kr/newsroom/2026/10/siri-ai-is-available-today-in-more-languages/
-   Apple Developer Documentation — Bringing custom actions and content to Siri : https://developer.apple.com/documentation/appintents/bringing-custom-actions-and-content-to-siri
-   Apple Developer Documentation — Siri AI Developer Preview : https://developer.apple.com/documentation/appintents/siri-ai-developer-preview
-   Apple Developer Documentation — IntentVisibility : https://developer.apple.com/documentation/appintents/intentvisibility
-   Apple Developer Documentation — Detecting available Apple Foundation Models : https://developer.apple.com/documentation/foundationmodels/detecting-available-apple-foundation-models
-   Apple Developer — Hello Developer: December 2026 : https://developer.apple.com/hello/december26
-   Apple Developer Documentation — Xcode 27.3 Release Notes : https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes
-   Apple Developer Documentation — iOS & iPadOS 27.3 Release Notes : https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27_3-release-notes
-   Apple Developer Documentation — iOS & iPadOS 27.4 Beta Release Notes : https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27_4-release-notes
-   PPC Land — 「Apps that add Siri AI tools lose their App Shortcuts in Siri, Apple says」 (2026-12-09) : https://ppc.land/apps-that-add-siri-ai-tools-lose-their-app-shortcuts-in-siri-apple-says/
-   DevelopersIO — 「iOSアプリ開発の気になる変更まとめ（2026/12/18）：Xcode 27.3正式リリース、サブスクリプションのGroup Purchasesほか」 (2026-12-18) : https://dev.classmethod.jp/articles/ios-dev-weekly-changes-20261218/

<br><br>

> #### 이어지는 글

-   배포 전 체크리스트는 [기획 12편 - QA·TC·배포 체크리스트](https://smkdir.tistory.com/25)에 정리해 두었습니다
-   iOS 실무 노트 01편에서는 CocoaPods trunk 읽기 전용과 Xcode 27 UIScene 대응을 다뤘습니다 (저장소 `iOS/실무/` 원고, 발행 준비 중)
-   iOS 실무 노트는 01편에 이어 이 편에서 Siri AI를 다룹니다. 다음 소재도 같은 호흡으로 이어서 올리겠습니다

<br><br>

> ##### 본 블로그 글은 작성자의 기준에서 작성된 내용이며 참고용으로만 이용해주세요
