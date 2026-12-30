<br><br>

> ### 12월 17일 Swift.org — Swift SDK for MCP가 1.0과 Tier 1이 됐다

2026년 12월 16일 GitHub에 modelcontextprotocol/swift-sdk `1.0.0` 릴리스가 올라왔습니다<br>
17일에는 Swift.org와 MCP 블로그가 같은 소식을 전했습니다<br>
Swift.org 글의 제목은 「The Official Swift SDK for MCP Reaches 1.0」이고, MCP 프로젝트가 이 SDK를 Tier 1으로 지정했습니다.

MCP(Model Context Protocol)는 LLM 앱이 다른 프로그램의 도구를 찾아 호출하고, 자료를 읽고, 프롬프트를 쓰게 해 주는 열린 규격입니다<br>
코딩 에이전트와 IDE가 빌드 도구·데이터베이스·캘린더를 붙이는 길이고, 이제 그 서버와 클라이언트를 Swift로 만들 수 있습니다.

1.0이 남긴 것은 두 가지입니다<br>
API가 처음으로 안정됐고, Tier 1 답게 지원 응답 시간이 숫자로 정해졌습니다.

이 글은 12월 17일 Swift.org 글과 MCP 블로그, 1.0.0 릴리스 노트, 마이그레이션 문서를 기준으로<br>
무엇이 약속됐는지, 서버와 클라이언트를 어떻게 쓰는지, 2026-07-28 스펙과 Foundation Models 연결은 어떤지<br>
0.12.1에서 옮기면 무엇이 바뀌는지를 정리했습니다.

![Swift 공식 MCP SDK 1.0 — 2026년 12월 16일 릴리스와 Tier 1 지정](images/07/07-1-title-card.png)

> ### Tier 1 — 무엇이 약속됐나

MCP 프로젝트의 SDK 등급표에서 Tier 1은 완전 지원을 뜻합니다<br>
지금 Tier 1에는 TypeScript, Python, C#, Go, Rust, Ruby가 있고, Swift가 그 자리에 함께 섰습니다.

약속은 세 줄입니다<br>
새 스펙이 나오면 그날 지원하고, 이슈는 2영업일 안에 확인하며, 치명 버그는 7일 안에 고칩니다.

시험 성적도 함께 공개됐습니다<br>
MCP 공식 적합성 시험에서 클라이언트와 서버 모두 100%를 받았습니다<br>
채점 대상인 두 스펙 버전(2025-11-25, 2026-07-28) 모두에서 기준선 항목 0개로 통과했다고 릴리스 노트가 적습니다.

![Swift SDK for MCP 1.0 — Tier 1 약속과 요구 사항](images/07/07-2-tier1-requirements.png)

숫자 뒤의 과정도 적혀 있습니다<br>
CI는 적합성 시험을 macOS와 Linux에서 돌리고, Go·Python SDK와 상호운용을 시험합니다<br>
TypeScript SDK로는 Tasks와 MCP Apps를 2025-11-25 스펙에서 대조합니다<br>
문서는 공개 선언마다 주석을 달고 DocC 경고를 오류로 처리하며, 시맨틱 버저닝을 따르고 공개 API를 직전 릴리스와 비교합니다.

이 프로젝트는 2025년 2월 Mattt이 시작해 0.12까지 커뮤니티가 이끌었습니다<br>
2026년 10월 Apple 유지보수자들이 합류해 1.0과 Tier 1 작업을 맡았고, 지금은 커뮤니티가 Apple과 협력해 유지합니다.

> ### 요구 사항과 설치 — Swift 6.2.3, iOS 18부터

Swift 6.2.3 이상이 필요하고, 이는 Xcode 26.2에 들어 있는 버전입니다<br>
Apple 플랫폼은 macOS 15, iOS 18, Mac Catalyst 18, tvOS 18, watchOS 11, visionOS 2부터입니다<br>
Linux는 glibc와 정적 musl SDK를 지원하고, Windows는 아직 없습니다.

Package.swift에는 최소 버전과 패키지 두 줄을 적습니다.

```
platforms: [.macOS("15.0"), .iOS("18.0")],
dependencies: [
    .package(url: "https://github.com/modelcontextprotocol/swift-sdk.git", from: "1.0.0")
],
targets: [
    .target(name: "MyTarget", dependencies: [.product(name: "MCP", package: "swift-sdk")])
]
```

Foundation Models 연결을 쓰려면 실행 시점 OS가 macOS 26, iOS 26, visionOS 26 이상이어야 합니다<br>
릴리스 노트에는 watchOS 27이 함께 적혀 있습니다<br>
이 연결은 `#if canImport(FoundationModels)`와 가용성 검사로 감싸여 있어서, 쓰지 않으면 앱의 배포 타깃이 올라가지 않습니다.

macOS 15나 iOS 18보다 오래된 기기를 지원해야 한다면 0.12에 남습니다<br>
MCP 블로그는 그 경우 0.12를 쓰라고 안내합니다.

> ### 서버 — 스무 줄이면 도구 하나가 뜬다

서버는 `Server`를 만들고 `addTool`로 도구 하나를 붙인 뒤 stdio로 시작합니다.

```
import MCP

let server = Server(name: "hello-server", version: "1.0.0")

await server.addTool(
    Tool(
        name: "greet",
        description: "Greets someone by name",
        inputSchema: [
            "type": "object",
            "properties": ["name": ["type": "string", "description": "Who to greet"]],
            "required": ["name"],
        ])
) {
    arguments, _ in
    let name = arguments["name"]?.stringValue ?? "world"
    return .text("Hello, \(name)!")
}

try await server.start(transport: StdioTransport())
try await server.waitUntilFinished()
```

`addTool`가 맡는 일은 세 가지입니다<br>
도구를 `tools/list`에 올리고, `tools/call`을 이 핸들러로 보내고, 서버의 `tools` 기능을 켭니다. 따로 선언할 것이 없습니다.

빌드해서 코딩 에이전트나 MCP Inspector 같은 MCP 호스트가 실행하게 하면 `greet`를 바로 부를 수 있습니다<br>
저장소에는 stdio와 HTTP 서버·클라이언트를 다루는 빠른 시작과 실행 예제가 함께 있습니다.

![MCP 서버와 클라이언트 최소 예제 — addTool이 맡는 세 가지 일](images/07/07-3-server-client.png)

> ### 타입 있는 도구와 리소스 — Decodable 하나로

입력은 `Decodable`, 결과는 `Encodable` 타입으로 받습니다<br>
도구 인자를 구조체로 디코딩하고, 결과 값은 구조화된 콘텐츠와 JSON 텍스트로 함께 나갑니다.

```
struct ForecastQuery: Decodable, Sendable {
    let city: String
    let days: Int
}

struct Forecast: Encodable, Sendable {
    let city: String
    let highs: [Double]
}

await server.addTool(forecastTool, arguments: ForecastQuery.self, output: Forecast.self) {
    query, _ in
    guard (1...7).contains(query.days) else {
        throw MCPError.invalidParams("days must be between 1 and 7")
    }
    return Forecast(city: query.city, highs: (1...query.days).map { 18 + Double($0) })
}
```

인자 디코딩이 실패하면 모델은 프로토콜 오류가 아니라 고칠 수 있는 도구 오류를 받습니다<br>
이 동작이 조금 특이한 지점입니다. 모델이 다음 호출에서 인자를 고칠 여지를 남기는 쪽으로 오류가 전달됩니다.

리소스도 같은 방식이고, URI 템플릿의 변수는 디코딩된 채로 핸들러에 옵니다<br>
`addResourceTemplate`에 `file:///project/{+path}` 같은 템플릿을 등록하면 `variables["path"]`로 값을 꺼내 씁니다.

![타입 있는 도구 등록과 오류 처리 — Decodable 입력, Encodable 결과](images/07/07-4-typed-tools.png)

등록은 하나하나 지울 수 있습니다<br>
`addTool`, `addPrompt`, `addResource`, `addResourceTemplate`, `addCompletion`은 등록 핸들을 돌려줍니다<br>
그 `remove()`를 부르면 실행 중인 서버에서 항목이 빠지며, 연결된 클라이언트에 `list_changed` 알림이 갑니다. 두 스펙 버전 모두에서 그렇습니다<br>
도구 목록이 앱 상태에 따라 달라지는 경우를 이 훅으로 처리하게 됩니다.

세부 제어가 필요하면 `setHandler(for:_:)`로 임의의 MCP 메서드 핸들러를 직접 설치할 수 있습니다<br>
도구 인자를 입력 스키마로 검증하는 일은 SDK가 하지 않으므로, 핸들러 안에서 확인하는 편입니다.

> ### 클라이언트 — HTTP로 붙어 도구를 부르기

클라이언트는 `Client`를 만들고 전송 계층을 연결한 뒤 도구 목록을 읽습니다.

```
import Foundation
import MCP

let client = Client(name: "my-app", version: "1.0.0")
let serverURL = URL(string: "http://localhost:8080/mcp")!
try await client.connect(transport: HTTPClientTransport(endpoint: serverURL))

let tools = try await client.listTools().tools
let result = try await client.callTool(name: "greet", arguments: ["name": "Swift"])
print(result.content.first?.textValue ?? "")
```

`listTools()`와 `callTool(name:arguments:)`처럼 메서드마다 타입이 붙은 함수가 있습니다<br>
각 MCP 메서드는 `Codable` 인자와 결과를 가진 Swift 타입입니다<br>
`Client`와 `Server`, 모든 전송 계층은 액터이고, 핸들러는 `async` 클로저이며, 라이브러리는 엄격한 동시성 검사로 빌드됩니다.

타임아웃과 재시도는 기본으로 꺼져 있고 켜는 방식입니다<br>
요청별 타임아웃은 진행 알림이 오면 다시 리셋되고, 재시도 정책은 지수 백오프와 `Retry-After` 헤더를 따르며, 기본값으로는 반복해도 안전한 메서드만 재시도합니다.

> ### HTTP와 2026-07-28 — 세션 없는 서버

`StatelessHTTPServerTransport`는 2026-07-28 스펙 클라이언트에게 세션 없이 HTTP로 응답합니다<br>
HTTP 전송 계층은 소켓을 직접 열지 않습니다<br>
여러분의 HTTP 서버가 요청을 `HTTPRequest`로 바꿔 전송 계층에 넘기고 응답을 다시 쓰는 구조라서, 쓰고 있는 서버 프레임워크 위에 그대로 얹힙니다.

저장소의 SwiftNIO 예제는 한 엔드포인트에서 상태를 가진 세션과 무상태 요청을 함께 처리합니다<br>
한 서버 코드가 두 시대의 클라이언트를 모두 받습니다.

| 스펙 갈래 | 1.0이 다루는 것 |
| --- | --- |
| 무상태 2026-07-28 | `server/discover`, 요청별 `_meta`의 프로토콜 버전·기능, `subscriptions/listen`, 봉인된 `requestState`를 쓰는 다회 왕복 요청, SEP-2243 표준 헤더, 캐시 힌트 |
| 핸드셰이크 2024-11-05~2025-11-25 | 기존 stdio와 Streamable HTTP 클라이언트가 그대로 동작. HTTP에서는 구버전 클라이언트마다 `Server` 하나를 세션 단위로 둡니다 |
| 뺀 것 | 2025년 3월에 Streamable HTTP로 대체된 옛 HTTP+SSE 전송은 넣지 않았습니다 |
| 검증 범위 | 도구 인자의 입력 스키마 검증은 SDK가 하지 않으므로 핸들러에서 확인합니다 |

2026-07-28 스펙의 확장과 인증도 들어 있습니다.

- Tasks : 오래 걸리는 도구 호출을 클라이언트가 조회·갱신·취소. 2025-11-25 형식과 2026-07-28 Tasks 확장(SEP-2663)을 둘 다 구현
- Skills(SEP-2640) : 서버가 제공하고 클라이언트가 크기·다이제스트·머리말을 검증해 읽음
- Server Cards(SEP-2127) : 서버 설명 문서를 엔드포인트 옆에 두고 클라이언트가 받아 확인
- MCP Apps(SEP-1865) : `ui://` 대화형 뷰. View-Host 브리지는 아직 없음
- 다회 왕복 요청(SEP-2322) : 서버가 `input_required`로 입력을 요청하면 클라이언트가 답을 붙여 다시 보냄<br>구버전에는 기존 방식으로 요청을 보냄
- 인증 : `HTTPClientTransport`가 OAuth 2.1 디스커버리, CIMD, 동적 등록을 지원<br>- 인증 : 클라이언트 자격 증명, 기업 관리 인증(EMA), 실험적 JWT bearer와 DPoP
- 폐기 예고(SEP-2577) : Roots, Sampling, Logging은 폐기 표시가 붙었지만 해당 스펙 버전에서는 계속 동작

Tasks, Skills, Server Cards는 아직 Beta라서 마이너 릴리스에서 전송 형식이 바뀔 수 있습니다<br>
MCP 앱의 View-Host 브리지가 빠진 것도 이 단계의 상태입니다.

![MCP 2026-07-28 스펙 지원 범위와 이중 시대 전송](images/07/07-5-protocol-scope.png)

> ### Foundation Models — 앱 안 모델과 MCP를 양방향으로

macOS 26, iOS 26, iPadOS 26, visionOS 26 이상에서 SDK는 MCP와 Foundation Models 프레임워크를 양쪽으로 잇습니다<br>
방향이 두 개라서 헷갈리기 쉬운 자리입니다.

서버 쪽은 이미 가진 `FoundationModels.Tool`을 그대로 MCP 도구로 게시합니다<br>
`@Generable` 인자가 MCP 입력 스키마로 바뀌어서, 같은 도구가 앱 안 `LanguageModelSession`과 원격 MCP 클라이언트 양쪽에 쓰입니다.

```
import FoundationModels

struct UVIndexTool: FoundationModels.Tool {
    let name = "get_uv_index"
    let description = "Today's UV index for a city"

    @Generable
    struct Arguments {
        @Guide(description: "City name")
        var city: String
    }

    func call(arguments: Arguments) async throws -> String {
        "The UV index in \(arguments.city) is 5."
    }
}

try await server.addTool(UVIndexTool(), annotations: [.readOnly])
```

클라이언트 쪽은 반대입니다<br>
`client.listLanguageModelTools(approval:)`로 원격 MCP 도구를 기기 안 모델에 넘기고, 모델이 도구를 부를 때마다 승인 콜백이 먼저 돕니다.

```
let tools = try await client.listLanguageModelTools {
    tool, arguments in await askUserToApprove(tool, arguments)
}
let session = LanguageModelSession(
    tools: tools,
    instructions: "Answer weather questions with the tools.")
let response = try await session.respond(to: "How strong is the sun in Zürich today?")
```

저장소의 `FoundationModelsExample` 타깃은 같은 도구 묶음을 온디바이스 세션과 외부 MCP 클라이언트가 함께 쓰는 예제입니다<br>
이 연결은 앞에서 말한 대로 조건부 컴파일로 감싸여 있어서, 채택하지 않는 앱의 배포 타깃은 그대로입니다.

> ### 0.12.1에서 옮기면 — 무엇이 깨지나

릴리스 노트와 마이그레이션 문서가 0.12.1과 1.0.0 사이의 공개 API 변경을 전부 적어 두었습니다<br>
1.0.0부터는 메이저 릴리스에서만 소스 호환이 깨진다고 문서에 적혀 있습니다.

가장 먼저 만나는 것은 이름 바뀜입니다<br>
0.12.1의 이름을 비활성 표식으로 남겨 두어 컴파일러가 고칠 위치를 알려 주므로, fix-it을 따라가면 상당 부분이 끝납니다.

| 영역 | 0.12.1 | 1.0.0 |
| --- | --- | --- |
| 메타 필드 | `_meta` 속성과 인자 이름 | `meta` (전송 키 `_meta`는 그대로) |
| 메서드 핸들러 | `withMethodHandler` | `setHandler(for:_:)`와 `Server.HandlerContext`·`Client.HandlerContext` |
| 알림 핸들러 | `onNotification` | `addNotificationHandler(for:_:)`가 등록 핸들로 반환, `Client`의 `async` 제거 |
| 요청 핸들 | `RequestContext`, `requestID` | `RequestHandle`, `id`에 `progress`와 `cancel(reason:)` 추가 |
| 콘텐츠 블록 | 나뉜 블록 타입, `.text(text:)` | `ContentBlock`으로 통합, `.text(_:)` 라벨 제거, 이미지·오디오는 `Data` |
| 클라이언트·서버 정보 | `Client.Info`, `Server.Info` | `Implementation` 하나로 통일, 표시 메타데이터는 `init(info:)` |
| 오류 코드 | `MCPError.code`가 `Int` | `MCPError.Code`, 새 케이스 `resourceNotFound`·`headerMismatch`·`unsupportedProtocolVersion` 등 추가 |
| 서버 전송 | — | `HTTPServerTransport` 프로토콜, `HTTPResponse`는 구조체, `HTTPRequest.value(forHeader:)` |
| 초기 접속 검사 | `initializeHook` | `Server.init(..., admissionCheck:)` |
| OAuth 설정 | 개별 설정 | `.authorizationCode`, `.clientCredentials`, `.jwtBearer`, `.enterpriseManaged` 팩토리 |

핸들러 등록이 바뀌면서 클로저가 문맥을 받습니다<br>
`Server.currentHandlerContext`는 사라졌습니다<br>
알림이나 진행 보고는 `context.notify(...)`, `context.reportProgress(...)`로 보내게 됩니다

`RequestHandle.value`는 기다리는 쪽이 취소되면 요청도 취소합니다<br>
취소 없이 기다리려면 `Task { try await handle.value }.value`로 감싸는 문장이 마이그레이션 문서에 있습니다.

`MCPError`의 오류 케이스가 늘고 `serverError`가 `data`를 싣게 바뀌어서, 모든 케이스를 나열하는 `switch` 문은 손봐야 합니다<br>
`Notification`은 `Hashable`·`Codable` 적합성을 내려놓았고 SDK 알림은 케이스 없는 열거형이 됐습니다.

> ### 다음 — Events 확장과 2027-03-30 스펙

Swift.org 글은 다음 작업 두 가지를 예고합니다<br>
새 메일이 오거나 저장소에 푸시가 들어온 것 같은 사건에 에이전트가 반응하는 MCP Events 확장(SEP-3415)입니다<br>
또 MCP 클라이언트가 모델 응답 옆에 상호작용 화면을 띄우는 View-Host 브리지도 예고돼 있습니다.

다음 MCP 스펙은 2027년 3월 30일에 나올 예정이고, Swift SDK는 나오는 날 지원하는 것을 계획에 적어 두었습니다<br>
로드맵 문서가 구현한 SEP와 남은 항목을 하나씩 추적합니다.

> ### 지금 확인할 것 — 체크리스트

![Swift SDK for MCP 1.0 도입 체크리스트 12항목](images/07/07-6-checklist.png)

- Swift 6.2.3(Xcode 26.2) 이상인가
- 배포 타깃이 macOS 15·iOS 18 이상인가. 아니면 0.12에 남는가
- 패키지 주소와 `from: "1.0.0"`, 제품 이름 `MCP`를 맞췄는가
- 서버에서 `addTool`이 `tools` 기능을 켜 준다는 점을 알고 그대로 쓰는가
- 도구 인자 디코딩 실패를 도구 오류로 전달하는 흐름을 확인했는가
- 입력 스키마 검증을 핸들러 안에서 따로 하는가
- 동적으로 바뀌는 목록의 `remove()`와 `list_changed` 알림을 확인했는가
- 클라이언트 타임아웃·재시도를 필요할 때만 켜는가
- 무상태 HTTP 전송을 지금 쓰는 서버 프레임워크에 어떻게 붙이는지 정했는가
- 구버전 클라이언트용 HTTP 세션 하나당 `Server` 하나 구조를 잡았는가
- Foundation Models 연결을 쓰는 경우 OS 최소 버전과 가용성 검사를 확인했는가
- 0.12.1에서 옮긴다면 마이그레이션 문서의 표를 코드에 적용했는가

> ### 정리

12월 16일의 1.0.0은 Swift로 MCP 서버와 클라이언트를 쓰는 API를 안정시켰습니다<br>
12월 17일에는 MCP 프로젝트가 이 SDK를 Tier 1으로 올렸고, 새 스펙 당일 지원과 2영업일 확인, 7일 치명 버그 수정이 약속이 됐습니다.

시작은 Package.swift 두 줄과 `Server`·`Client` 몇 줄입니다<br>
`addTool`이 목록·라우팅·기능 선언을 맡고, 인자는 `Decodable`, 결과는 `Encodable`로 다룹니다<br>
2026-07-28 스펙의 무상태 HTTP와 다회 왕복 요청, OAuth 2.1 인증은 같은 코드에서 두 스펙 갈래를 함께 받습니다.

실무에서 먼저 재 볼 곳은 배포 타깃과 OS 조건입니다<br>
기준이 macOS 15·iOS 18이고, Foundation Models 연결은 26 이상에서만 켜집니다<br>
0.12에서 1.0으로 옮기는 팀은 마이그레이션 표를 먼저 훑는 편이 좋습니다.

작성자의 경우 도구 목록이 상태에 따라 바뀌는 사내 도구 서버를 떠올리며 이 글을 정리했습니다 (가상의 예시)<br>
도구가 붙었다 빠지는 자리가 `remove()`와 `list_changed`입니다<br>
모델이 인자를 틀렸을 때 고칠 수 있게 오류를 돌려주는 쪽이 도구 안내 문구보다 중요해 보였습니다.

<br><br>

> #### 🤖 실무에 바로 쓰는 AI 프롬프트

- 대괄호 항목만 프로젝트에 맞게 바꿔 붙여 넣으면 됩니다
- 출력은 초안입니다. 아래 검수 포인트를 한 번씩 확인하는 편이 좋습니다

```
너는 Swift 6.2.3과 Swift SDK for MCP 1.0으로 MCP 서버를 설계하는 iOS 개발자다.
아래 정보를 읽고, 도입 계획과 도구 목록 초안을 써라.

[앱] 예: iOS 18+ · macOS 15+ · Swift 6.2.3 / Xcode 26.2
[공개할 기능] 예: 프로젝트 상태 조회, 빌드 로그 요약, 사내 공지 검색
[전송 방식] 예: stdio / 상태 있는 HTTP / 무상태 HTTP(2026-07-28)
[동적 도구] 예: 로그인 상태에 따라 도구가 붙거나 빠짐
[Foundation Models] 예: 온디바이스 세션에서도 같은 도구를 쓰려 함
[기존 코드] 예: 0.12.1에서 작성한 서버 있음 / 없음

출력 형식
1) 요구 사항 점검: Swift 버전, 배포 타깃, Linux 필요 여부
2) Package.swift 초안과 타깃 구성
3) 도구 초안 3~5개: 이름 / 설명 / Decodable 인자 / Encodable 결과 / 오류 조건
4) 서버 코드: addTool 등록, remove()와 list_changed 처리 지점
5) 클라이언트 코드: 타임아웃·재시도 옵션, listLanguageModelTools 승인 콜백
6) 2026-07-28 스펙 대응표: 무상태 HTTP, 다회 왕복 요청, Tasks·Skills·Server Cards·MCP Apps 중 쓸 항목
7) 0.12.1에서 옮길 때 바꿀 코드 목록

조건
- 마이그레이션 문서에 있는 표를 기준으로 바꿀 코드를 적고, 없는 API 이름을 지어내지 않는다.
- Tasks, Skills, Server Cards가 Beta라는 점을 표시한다.
- 도구 인자 스키마 검증은 SDK가 하지 않는다는 점을 전제로 핸들러 검증을 넣는다.
```

AI 결과물 검수 포인트

- 0.12.1의 `withMethodHandler`·`currentHandlerContext`를 그대로 쓰는 답이 흔합니다<br>1.0.0의 `setHandler(for:_:)`와 `HandlerContext`인지 확인합니다
- 도구 인자 검증을 스키마에 맡긴 답이 있습니다. SDK가 검증하지 않으므로 핸들러 안 확인이 들어갔는지 봅니다
- 배포 타깃을 확인하지 않고 Foundation Models 코드를 섞는 답이 있습니다. 기준 OS와 `canImport`·가용성 검사가 있는지 확인합니다

<br><br>

> #### 참고 출처

-   Swift.org — The Official Swift SDK for MCP Reaches 1.0 (2026-12-17) : https://www.swift.org/blog/swift-sdk-for-mcp-reaches-1.0/
-   Model Context Protocol Blog — The Official Swift SDK for MCP Reaches Tier 1 (2026-12-17) : https://blog.modelcontextprotocol.io/posts/swift-sdk-tier-1/
-   GitHub — modelcontextprotocol/swift-sdk 1.0.0 Release (2026-12-16) : https://github.com/modelcontextprotocol/swift-sdk/releases/tag/1.0.0
-   GitHub — swift-sdk Migration guide (0.12.1 → 1.0.0) : https://github.com/modelcontextprotocol/swift-sdk/blob/main/docs/migration.md
-   GitHub — swift-sdk Quick start : https://github.com/modelcontextprotocol/swift-sdk/blob/main/docs/quick_start.md
-   GitHub — swift-sdk Examples (http-server, foundation-models) : https://github.com/modelcontextprotocol/swift-sdk/tree/main/Examples
-   GitHub — swift-sdk ROADMAP : https://github.com/modelcontextprotocol/swift-sdk/blob/main/ROADMAP.md
-   MCP — SDK tiers : https://modelcontextprotocol.io/community/sdk-tiers
-   MCP — Conformance suite : https://github.com/modelcontextprotocol/conformance
-   Swift.org — What's new in Swift: December 2026 Edition (2026-12-18) : https://www.swift.org/blog/whats-new-in-swift-december-2026/
-   Apple Developer Documentation — Foundation Models : https://developer.apple.com/documentation/foundationmodels
-   3daysofswiftconcurrency — This Week in Swift: 14–21 December 2026 (2026-12-21) : https://www.3daysofswiftconcurrency.com/post/this-week-in-swift-14-21-december-2026

<br><br>

> #### 이어지는 글

-   Xcode 27.3 업데이트는 [Xcode 27.3 GitHub Copilot과 .aea 전환 주의점](https://smkdir.tistory.com/50)에 정리해 두었습니다
-   iOS 27.3의 Siri AI ToolIntent와 App Shortcuts 전환은 [iOS 27.3 ToolIntent와 App Shortcuts 주의점](https://smkdir.tistory.com/48)에 있습니다
-   앱을 새 번들 ID로 옮기는 흐름은 iOS 실무 노트 06편 원고(저장소 `iOS/실무/`, 발행 대기)에 있습니다
-   도구 설계와 검수 기준은 [기획 11편 - 지표·퍼널 및 이벤트 로그 정의서](https://smkdir.tistory.com/24)와 [기획 12편 - QA·TC와 배포 체크리스트](https://smkdir.tistory.com/25)에 있습니다
-   MCP 서버를 운영에 붙이는 이야기는 MCP운영 시리즈 원고(저장소 `MCP운영/`, 발행 대기)에 있습니다

<br><br>

> ##### 본 블로그 글은 작성자의 기준에서 작성된 내용이며 참고용으로만 이용해주세요
