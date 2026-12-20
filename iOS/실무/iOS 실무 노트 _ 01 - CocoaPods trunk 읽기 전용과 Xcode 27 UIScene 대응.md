<br><br>

> ### iOS 대란 정리 — CocoaPods trunk 읽기 전용과 Xcode 27 UIScene

CocoaPods trunk 읽기 전용 전환은 2026년 12월 3일 오전 2시(한국 시간)부터 적용됐습니다<br>
가을에 나온 Xcode 27로 빌드한 앱은 UIScene 생명주기를 쓰지 않으면 실행 즉시 멈춥니다.

그리고 2027년 4월부터는 iOS 27 SDK로 만든 빌드만 App Store Connect에 올라갑니다.

세 가지를 한 줄로 줄이면 이렇습니다<br>
`pod trunk push`는 이제 403을 돌려줍니다<br>
Xcode 27 빌드는 UIScene 없이는 켜지지 않습니다<br>
4월이 지나면 Xcode 26 빌드는 업로드되지 않습니다<br>
메일로 오는 `ITMS-90725` 경고가 그 마지막 날짜를 알려 줍니다.

겉으로 보면 "당장 내일 빌드가 깨지는 일"은 아닙니다<br>
이미 올라간 pod 버전은 그대로 받아지고, Xcode 26으로 만든 현재 앱도 iOS 27에서 잘 열립니다<br>
불편은 다음 업데이트를 올리는 날에 찾아옵니다<br>
그 업데이트에 필요한 라이브러리 보안 패치가 더 이상 오지 않는 순간에도 찾아옵니다.

이 글은 CocoaPods 공지와 trunk 서버 PR, Apple 개발자 문서에 적힌 내용만으로 정리했습니다<br>
Apple Developer News와 App Store Connect 릴리스 노트도 함께 봤습니다.

기억에 의존하면 헷갈리는 날짜와 에러 코드를 한곳에 모으고, 지금 확인해 볼 체크리스트까지 붙였습니다.

> ### 두 날짜를 한 줄로 그리면

![CocoaPods trunk 읽기 전용 전환과 iOS 27 SDK 업로드 의무화 일정을 한 줄로 그린 타임라인](images/01/01-1-two-deadlines-timeline.png)

시간 순서는 2024년 11월 30일의 예고에서 시작합니다<br>
CocoaPods 메인테이너 Orta Therox가 "CocoaPods Trunk Read-only Plan"을 올렸습니다.

2년 뒤에 trunk를 읽기 전용으로 바꾸겠다는 예고였습니다<br>
그 일정은 실제 전환까지 거의 그대로 지켜졌습니다.

2025년 5월에는 새 pod가 `prepare_command` 필드를 쓰는 것이 막혔습니다<br>
보안 연구자들이 podspec의 스크립트 실행을 악용한 사례가 이어지면서였습니다<br>
그때부터 새로 등록되는 pod에만 이 제한이 걸렸습니다.

2026년 11월 2일부터 6일까지는 예고 테스트가 열렸습니다<br>
새 podspec을 받지 않고 503으로 되돌려 주는 기간이었습니다.

자동화가 먼저 깨져 보도록 일부러 둔 시간이었고, 이때 응답은 잠시 뒤 다시 시도하면 되는 503이었습니다.

같은 달 11월 23일, trunk 서버 저장소에 읽기 전용 스위치 PR #616이 머지됐습니다<br>
코드에는 기준 시각이 `2026-12-02T12:00:00-05:00`으로 박혀 있습니다.

그 시각 이후 `POST /api/v1/pods`는 영구히 403을 돌려줍니다<br>
동부 표준시 정오가 한국 시간으로는 12월 3일 오전 2시입니다.

12월 4일 CocoaPods 블로그는 "Trunk is now read-only"라는 절에서 전환을 알렸습니다<br>
"이번 주에 긴급한 pod 업데이트 몇 건만 통과시켰고 곧 닫겠다"는 문장이 그 글에 있습니다<br>
"빌드는 깨지지 않지만 슬슬 Swift PM을 보고 있을 때"라는 말도 함께 적혔습니다<br>
같은 글에서 Xcodeproj와 Nanaimo의 유지보수가 fastlane 팀으로 넘어간다는 소식도 전해졌습니다.

> ### 무엇이 끊기고, 무엇이 그대로인가

![CocoaPods trunk 읽기 전용 이후 끊기는 것과 그대로 동작하는 것 정리](images/01/01-2-what-breaks-what-holds.png)

서버에서 막힌 것은 정확히 한 구간입니다<br>
trunk에 새 pod나 기존 pod의 새 버전을 올리는 `pod trunk push`, 즉 `POST /api/v1/pods` 하나입니다<br>
그래서 "CocoaPods가 죽었다"와 "내 `pod install`이 곧 깨진다"는 둘 다 사실과 거리가 있습니다.

그대로 남는 것도 분명히 적어 둘 필요가 있습니다<br>
이미 trunk에 올라간 버전과 Specs 저장소·CDN은 계속 제공됩니다.

기존 `Podfile.lock`으로 도는 `pod install`과 빌드도 그대로 유지됩니다<br>
사설 specs repo를 쓰거나 의존성을 프로젝트 안에 vendoring한 경우는 처음부터 영향이 없습니다.

-   끊기는 것 — trunk로 새 pod·새 버전 배포, trunk를 통한 의존성 업데이트(버그 수정·보안 패치 포함)
-   그대로인 것 — 기존 pod 버전 다운로드, `pod install`·기존 빌드, 사설 specs repo, `:path`·vendored 의존성
-   아직 열려 있는 것 — pod deprecate·버전 삭제·소유자 변경 엔드포인트(공지 기준 "당분간")

trunk로 배포하는 라이브러리 유지보수자에게는 예외 창구가 하나 있습니다<br>
중요한 보안 수정은 `info@cocoapods.org`로 pod 이름과 함께 메일을 보내는 경로입니다<br>
서버에는 특정 소유자·pod를 통과시키는 허용 목록도 있습니다<br>
다만 셀프서비스가 아니고, 12월 4일 공지도 예외를 "긴급한 pod 업데이트 몇 건"으로 좁혀 두었습니다.

불편은 나중에 옵니다<br>
어떤 라이브러리에 보안 패치가 나와도 trunk를 쓰는 앱에는 그 버전이 오지 않습니다<br>
CocoaPods는 "2026년 이후에도 빌드는 깨지지 않지만, 의존성 업데이트는 더 이상 받지 못한다"고 표현했습니다.

> ### pod trunk push 403 — CI에 걸리는 자리

전환이 503이 아닌 403으로 정해진 데에는 이유가 있습니다<br>
PR 설명에는 "클라이언트가 재시도할 대상으로 보지 않게 하려고 503 대신 403을 쓴다"고 적혀 있습니다<br>
그래서 `pod trunk push`를 실패 시 재시도하는 CI 작업은 이제 같은 자리에서 계속 멈춥니다.

```
$ pod trunk push MyPod.podspec
...
POST /api/v1/pods   →   HTTP 403
응답 본문 요약       →  trunk는 읽기 전용, 기존 pod·빌드는 영향 없음,
                       Swift Package Manager 안내, 긴급 보안 수정은 info@cocoapods.org
```

확인할 곳은 릴리스 자동화 스크립트입니다<br>
아래 셋 중 하나라도 해당하면 손볼 곳이 있다는 뜻입니다.

-   `pod trunk push`를 부르는 CI step·fastlane lane이 있는지
-   `pod lib lint` 뒤에 push까지 이어지는 오픈소스 배포 워크플로가 있는지
-   pod 소유자라서 새 버전을 올리던 스크립트가 있는지

사설 specs repo에 `pod repo push`를 쓰는 작업은 trunk를 거치지 않으니 그대로 둬도 됩니다<br>
`pod install`만 도는 CI는 손댈 곳이 없습니다<br>
기존 버전을 Specs 저장소에서 그대로 받기 때문이고, 공지도 "빌드는 깨지지 않는다"를 첫 문장에 적고 있습니다.

> ### Swift Package Manager(SPM) 마이그레이션 — 다섯 단계

![CocoaPods에서 Swift Package Manager로 옮기는 다섯 단계 흐름](images/01/01-3-spm-migration-steps.png)

trunk가 잠겨도 당장 뭘 해야 하는 건 아니지만, 새 버전과 보안 패치를 계속 받으려면 Swift Package Manager(SPM) 쪽으로 옮기는 편이 안전합니다<br>
CocoaPods 블로그도 "이 시점이면 Swift PM을 보고 있을 때"라고 적었습니다<br>
Firebase처럼 주요 SDK도 CocoaPods 배포를 끝내고 SPM·수동 설치로 안내를 바꿨습니다.

SPM 마이그레이션은 다섯 단계면 충분합니다.<br>
-   의존성 목록을 뽑고, 각 라이브러리가 `Package.swift`를 제공하는지 저장소와 공식 문서에서 확인합니다
-   변경을 커밋해 두고 Xcode를 닫은 뒤 `pod deintegrate`로 CocoaPods가 심은 설정을 걷어냅니다
-   CocoaPods가 만든 `.xcworkspace`와 `Pods/` 폴더를 지웁니다
-   File > Add Package Dependencies에서 저장소 URL과 버전 규칙(Version)을 고르고, 필요한 product를 target에 연결합니다
-   빌드와 테스트를 통과하면 `Package.resolved`를 커밋해 CI와 팀원이 같은 버전을 풀게 합니다

SPM으로 옮길 수 없는 라이브러리는 남겨 두는 선택지가 있습니다<br>
`:git` 태그나 커밋으로 버전을 고정하거나, 소스를 프로젝트 안에 vendoring하거나, 사설 specs repo·xcframework 배포로 가는 방법입니다.

이미 받아 둔 버전은 계속 동작하니, 한 번에 다 옮기지 않고 지원되는 것부터 바꿔도 무방합니다.

한 target에 CocoaPods와 SPM을 섞는 것은 피하는 편이 좋습니다<br>
Firebase 마이그레이션 문서에서도 "프로젝트 전체를 한 가지 설치 방식으로 모으는 것이 업계 모범 사례"라고 적고 있습니다<br>
섞으면 의존성 순환과 빌드 오류가 생기기 쉽다고 설명합니다.

> ### Xcode 27 UIScene — 빌드 SDK 기준으로 앱이 켜지지 않는다

![Xcode 26 빌드와 Xcode 27 빌드의 실행 차이 — AppDelegate만 있을 때와 SceneDelegate를 더했을 때](images/01/01-4-uiscene-before-after.png)

Apple 문서의 표현은 짧습니다<br>
"iOS 27, iPadOS 27, Mac Catalyst 27, tvOS 27, visionOS 27부터 최신 SDK로 빌드한 앱은<br>
scene 기반 생명주기를 받아들여야 하며, 그렇지 않으면 실행에 실패한다"고 적혀 있습니다.

이때 기준이 되는 것은 지원 최소 OS나 기기 OS 버전이 아니라, 앱을 빌드한 SDK입니다.

이 차이가 확인 방법을 가릅니다<br>
Xcode 26으로 빌드한 같은 앱은 iOS 27에서도 그대로 실행됩니다.

반대로 Xcode 27로 빌드한 앱이 `Info.plist`에 씬 설정이 없으면, iOS 27 기기든 시뮬레이터든 켜지는 순간 멈춥니다.

실행 로그에는 이런 문장이 남습니다<br>
`UIScene life cycle is required for apps built with this SDK.`<br>
`See Technote TN3187 for more information on migration.`

이 메시지는 갑자기 생긴 것이 아닙니다<br>
iOS 18.4부터 UIKit은 아래 문장을 로그로 찍었습니다<br>
`This process does not adopt UIScene lifecycle. This will become an assert in a future version.`

iOS 26에서는 예고가 조금 더 분명해집니다<br>
`UIScene lifecycle will soon be required. Failure to adopt will result in an assert in the future.`<br>
assert가 예고되었고, 그 예고가 Xcode 27에서 실행됐다고 보시면 됩니다.

기술 노트 TN3187이 옮겨야 하는지 가르는 기준으로 두 가지를 듭니다<br>
-   `Info.plist`에 `UIApplicationSceneManifest` 키가 없거나, 넣었어도 씬 구성이 비어 있는 경우
-   AppDelegate에 `application(_:configurationForConnecting:options:)`를 구현하지 않은 경우

둘 중 하나에 해당하면 옮길 대상입니다<br>
`UIApplicationSupportsMultipleScenes`만 켜 두고 `UISceneConfigurations`가 없는 manifest는<br>
씬 구성이 비어 있는 것으로 보고 옮길 대상에 넣습니다.

> ### 최소 대응 — UIApplicationSceneManifest와 SceneDelegate

가장 단순한 방법은 `Info.plist`에 씬 구성을 직접 넣는 것입니다<br>
Xcode에서 target의 General 설정으로 가면 Deployment Info 아래에 "Scene manifest" 항목이 있습니다<br>
여기에 키를 추가하면 됩니다.

```xml
<key>UIApplicationSceneManifest</key>
<dict>
    <key>UIApplicationSupportsMultipleScenes</key>
    <false/>
    <key>UISceneConfigurations</key>
    <dict>
        <key>UIWindowSceneSessionRoleApplication</key>
        <array>
            <dict>
                <key>UISceneConfigurationName</key>
                <string>Default Configuration</string>
                <key>UISceneDelegateClassName</key>
                <string>$(PRODUCT_MODULE_NAME).SceneDelegate</string>
                <key>UISceneStoryboardFile</key>
                <string>Main</string>
            </dict>
        </array>
    </dict>
</dict>
```

스토리보드 대신 코드로 루트 화면을 만든다면 `SceneDelegate`의 `scene(_:willConnectTo:options:)`에서 window를 씬에 붙입니다<br>
window는 `UIWindow(frame:)` 대신 `UIWindow(windowScene:)`로 만드는 것이 핵심입니다.

```swift
class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession,
               options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = scene as? UIWindowScene else { return }
        window = UIWindow(windowScene: windowScene)
        window?.rootViewController = YourRootViewController()
        window?.makeKeyAndVisible()
    }
}
```

AppDelegate에 두었던 생명주기 메서드도 짝을 찾아 옮깁니다<br>
Apple 문서에 나온 대응은 네 쌍입니다.

```
UIApplicationDelegate                  UISceneDelegate
applicationDidBecomeActive(_:)      →  sceneDidBecomeActive(_:)
applicationWillResignActive(_:)     →  sceneWillResignActive(_:)
applicationDidEnterBackground(_:)   →  sceneDidEnterBackground(_:)
applicationWillEnterForeground(_:)  →  sceneWillEnterForeground(_:)
```

한 가지 주의할 점이 있습니다<br>
씬 생명주기를 받아들이면 UIKit은 AppDelegate에 남아 있는 위 메서드를 더 이상 부르지 않습니다.

여러 씬을 합친 전체 상태가 필요하면 `UIApplication` 알림으로 받는 편이 좋습니다<br>
예를 들어 전면에 씬이 하나라도 있는지는 `willEnterForegroundNotification`으로 확인합니다.

여러 씬 지원은 필수가 아닙니다<br>
TN3187도 "씬 생명주기 채택만이 필수이고, 다중 씬 지원은 권장 사항"이라고 적고 있습니다<br>
옮기는 김에 `UIApplicationSupportsMultipleScenes`를 켜려면 씬 구성마다 이름을 다르게 주면 됩니다<br>
iPad의 Windowed Apps와 Stage Manager에서 한 번 실행해 보시면 좋습니다.

> ### 빌드 결과물에서 직접 확인하기

소스의 `Info.plist`보다 빌드된 `.app` 번들에서 확인하는 편이 확실합니다<br>
Flutter·React Native·Xcode 빌드 설정처럼 빌드 시점에 키를 더하거나 바꾸는 경우가 있기 때문입니다.

```
$ plutil -extract DTSDKName raw -o - MyApp.app/Info.plist
iphonesimulator27.1
$ plutil -extract UIApplicationSceneManifest xml1 -o - MyApp.app/Info.plist
...
$ xcodebuild -version
$ xcrun --sdk iphoneos --show-sdk-version
```

`DTSDKName`이 `iphoneos27.x`·`iphonesimulator27.x`면 iOS 27 SDK로 빌드된 것입니다<br>
`UIApplicationSceneManifest`를 못 찾으면(`Could not extract value`) 씬 manifest가 없는 빌드입니다<br>
그 빌드는 iOS 27에서 실행되지 않습니다<br>
`xcodebuild -version`은 빌드 머신이 어느 Xcode를 쓰는지 보여 줍니다.

> ### 2027년 4월 — iOS 27 SDK와 ITMS-90725

![2027년 4월 iOS 27 SDK 업로드 의무화 일정과 ITMS-90725 메일 읽는 법](images/01/01-5-itms-90725-april-2027.png)

Apple은 2026년 9월 9일 Developer News에서 다음 기준을 예고했습니다<br>
2027년 4월부터 App Store Connect에 업로드하는 앱은 iOS·iPadOS 27 SDK 이상으로 빌드해야 합니다.

tvOS·visionOS·watchOS도 각각 27 SDK 이상이어야 합니다<br>
제출 페이지에는 iOS·iPadOS 앱의 최소 지원 버전이 iOS 15 이상이어야 한다는 조건이 함께 붙어 있습니다.

정확한 날짜는 아직 나오지 않았습니다<br>
2026년 12월 20일 기준으로 Apple의 Upcoming Requirements 페이지에는 2027년 4월 항목이 아직 없습니다.

지금 유효한 기준은 2026년 4월 28일부터의 "Xcode 26 이상·iOS 26 SDK 이상"입니다<br>
올해 2월 뉴스에서 4월 28일이라는 날짜가 확정됐으니, 내년 봄에 그 페이지를 한 번 더 보시면 됩니다.

기존 기준 두 가지도 같이 기억해 두시면 좋습니다<br>
2026년 4월 28일부터는 Xcode 26 이상으로 빌드해야 하고, 9월 9일부터는 최소 지원 버전이 iOS 13 이상이어야 합니다<br>
참고로 이번 2027년 4월 목록에는 macOS 앱이 들어 있지 않습니다.

이 내용이 메일로도 옵니다<br>
제목이 `ITMS-90725: SDK version issue`인 App Store Connect 메일이고, 커뮤니티에 공유된 본문은 이런 모양입니다.

```
We noticed one or more issues with a recent delivery for the following app:
...
Although delivery was successful, you may want to correct the following issues in your next delivery.
...
ITMS-90725: SDK version issue - This app was built with the iOS 26.4 SDK.
Starting April 2027, iOS and iPadOS apps must be built with the iOS 27 SDK or later,
included in Xcode 27 or later, in order to be uploaded to App Store Connect or
submitted for distribution.
```

첫 줄이 "Although delivery was successful"면 이번 빌드는 들어갔고, 다음 빌드에서 고치라는 경고입니다<br>
기한이 지난 뒤에는 같은 번호라도 "Action needed"로 시작합니다.

이번 빌드를 받지 않는다는 뜻의 메일이 온다고 개발자들이 정리해 두었습니다<br>
Apple이 메일 전문을 공식 문서로 공개하지는 않으니, 경고인지 거부인지는 첫 줄로 가르시면 됩니다.

앱이 스토어에서 내려가는 일은 없습니다<br>
이 기준은 업로드에 걸리는 규칙이라, 이미 올라간 버전은 그대로 남습니다.

막히는 것은 업데이트를 올리는 길입니다<br>
급한 버그 수정이 있는 날에 그 사실을 알게 되는 편이 가장 곤란합니다.

한 가지 더, 메일 첫 문장에 적힌 SDK 버전이 단서입니다<br>
"iOS 26.4 SDK로 빌드됐다"는 문장은 그 빌드를 만든 머신이나 CI 이미지가 그 SDK를 썼다는 뜻입니다<br>
Xcode 27은 macOS Tahoe 26.6 이상, Apple 실리콘 맥에서만 돌아갑니다<br>
Swift 6.4와 iOS 27 SDK를 담고 있고, App Store Connect는 9월 14일부터 Xcode 27 빌드를 받았습니다<br>
27.2는 10월 30일, 27.3은 12월 14일에 열렸습니다.

> ### 지금 해 둘 것 — 체크리스트

![iOS 27 SDK 이전에 지금 해 둘 것 — ITMS-90725 확인부터 pod의 SPM 지원 조사까지 체크리스트](images/01/01-6-checklist-now.png)

여기까지 읽고 나면 해야 할 일은 많지 않습니다<br>
순서는 "내 빌드가 어느 SDK인지 확인하고, 씬 manifest를 보고, Xcode 27로 한 번 빌드하고, pod의 SPM 지원을 조사한다"입니다.

-   □ 01 App Store Connect 메일함에서 `ITMS-90725`를 검색합니다. 경고 메일에도 다음 기한이 적혀 있습니다
-   □ 02 빌드 머신에서 `xcodebuild -version`과 `xcrun --sdk iphoneos --show-sdk-version`을 확인합니다
-   □ 03 CI 이미지·EAS `image` 값이 `latest`라면 실제 버전을 확인하고 이름을 고정해 둡니다
-   □ 04 내 앱 `Info.plist`에 `UIApplicationSceneManifest`와 씬 구성이 있는지 봅니다
-   □ 05 AppDelegate 생명주기 메서드를 SceneDelegate로 옮기고 window를 `UIWindow(windowScene:)`로 만듭니다
-   □ 06 Xcode 27로 시뮬레이터·실기 빌드를 한 번 돌려, 로그에서 `UIScene life cycle is required`를 찾습니다
-   □ 07 `Podfile.lock`의 각 pod이 Swift Package Manager를 지원하는지 저장소와 공식 문서에서 확인합니다
-   □ 08 지원하지 않으면 `:git` 태그 고정·vendoring·사설 specs repo·xcframework 중 하나로 남겨 둡니다
-   □ 09 옮기기로 한 프로젝트는 `pod deintegrate` → `.xcworkspace` 정리 → 패키지 추가 → `Package.resolved` 커밋
-   □ 10 `pod trunk push`를 부르는 CI·fastlane lane을 찾아둡니다. 403은 재시도해도 그대로입니다
-   □ 11 pod을 배포하는 쪽이면 SwiftPM 배포로 옮기거나, 긴급 보안 수정은 `info@cocoapods.org`로 문의합니다

> ### 정리

**날짜는 두 개, 지금 할 일은 한 번 빌드해 보는 것입니다**

-   2026년 12월 3일 02:00 KST — CocoaPods trunk 읽기 전용 전환 완료, `pod trunk push`는 403
-   2027년 4월 — iOS 27 SDK(Xcode 27) 이상으로 빌드한 앱만 업로드 가능(정확한 날짜 미공지)
-   기존 pod 설치는 계속 동작합니다. 끊기는 것은 새 버전 배포와 trunk를 통한 의존성 업데이트입니다
-   Xcode 27로 빌드하려면 UIScene 생명주기를 먼저 옮겨야 하고, 안 옮기면 앱이 실행되지 않습니다

작성자의 경우 두 변화를 같은 흐름으로 봅니다<br>
trunk가 잠기면 라이브러리를 SPM으로 옮기게 되고, 그렇게 Xcode 27로 빌드하려고 하면 UIScene이 먼저 걸립니다<br>
어느 날 갑자기 터지는 것보다, 지금 Xcode 27로 한 번 빌드해서 켜 보는 편이 훨씬 조용하게 끝납니다.

<br><br>

> #### 🤖 실무에 바로 쓰는 AI 프롬프트

-   대괄호 항목만 프로젝트에 맞게 바꿔 붙여 넣으면 됩니다
-   출력은 초안입니다. 아래 검수 포인트를 한 번씩 확인하는 편이 좋습니다

```
너는 iOS 앱의 의존성과 앱 생명주기를 점검해 온 iOS 개발자다.
아래 프로젝트 정보를 읽고, 2027년 4월 iOS 27 SDK 업로드 기준 전에 해 둘 작업을 점검해라.

[프로젝트] 예: UIKit 앱, Xcode 26.6, 최소 지원 iOS 15, CocoaPods 9개·SPM 2개
[Podfile 핵심 줄] 예: pod 'Firebase/Analytics', pod 'Alamofire', '~> 5.9', pod 'SomeSDK', :git => '...'
[최근 업로드 메일] 예: ITMS-90725, iOS 26.4 SDK로 빌드, 2027년 4월부터 iOS 27 SDK 필요
[CI·빌드] 예: GitHub Actions macos-26, EAS image: latest
[Info.plist] 예: UIApplicationSceneManifest 있음/없음, SceneDelegate 구현 여부

출력 형식
1) UIScene 전환 필요 여부: 필요/불필요 + 판단 근거(확인한 키·메서드)
2) 씬 전환 체크리스트: Info.plist에 넣을 키, SceneDelegate에 옮길 생명주기 메서드, window 생성 방식
3) pod별 SPM 지원: 지원/미지원/확인 필요 + 미지원이면 남길 방법(버전 고정·vendoring·사설 specs)
4) 2027년 4월 전에 할 일을 "지금 / 2월 / 3월 / 4월 전"으로 나눠 순서대로
5) 이번 변경으로 건드리지 않아도 되는 것 한 줄

조건
- 공식 문서와 내가 준 정보에 없는 API·날짜를 지어내지 않는다. 모르면 '확인 필요'로 남긴다.
- Apple 메일 본문·정확한 마감 날짜를 추측하지 않는다.
- 마이그레이션 명령은 공식 문서에 있는 것만 적는다.
```

AI 결과물 검수 포인트

-   "UIScene이 필요 없다"고 답했다면 근거가 `Info.plist` 키와 AppDelegate 메서드인지 봅니다. SDK 버전을 기준으로 판단했는지도 확인합니다
-   pod 목록에서 지원 여부를 다 "지원"으로 채워 버리는 답이 많습니다. 확인한 출처가 없는 항목은 '확인 필요'로 남았는지 봅니다
-   날짜를 "2027년 4월 28일"처럼 특정 일로 적었다면 틀린 것입니다. Apple은 아직 월만 공지했습니다

<br><br>

> #### 참고 출처

-   CocoaPods Blog — The future of Xcodeproj (2026-12-04, "Trunk is now read-only") : https://blog.cocoapods.org/Future-of-Xcodeproj/
-   CocoaPods Blog — CocoaPods Trunk Read-only Plan (2024-11-30, 2025-05 갱신) : https://blog.cocoapods.org/CocoaPods-Specs-Repo/
-   CocoaPods trunk.cocoapods.org PR #616 "Sets up the read-only switch" : https://github.com/CocoaPods/trunk.cocoapods.org/pull/616
-   Apple Developer News (2026-09-09) — App Store submissions now open for the latest OS releases : https://developer.apple.com/news/?id=k1mtkt1k
-   Apple Developer — Submit your apps and games : https://developer.apple.com/app-store/submitting/
-   Apple Developer — Upcoming Requirements : https://developer.apple.com/news/upcoming-requirements/
-   Apple Developer — Transitioning to the UIKit scene-based life cycle : https://developer.apple.com/documentation/uikit/transitioning-to-the-uikit-scene-based-life-cycle
-   Apple Developer — TN3187: Migrating to the UIKit scene-based life cycle : https://developer.apple.com/documentation/technotes/tn3187-migrating-to-the-uikit-scene-based-life-cycle
-   Apple Developer — Xcode 27 Release Notes : https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes
-   App Store Connect Release Notes : https://developer.apple.com/help/app-store-connect/release-notes/
-   Firebase — Migrate from CocoaPods (SPM 전환 절차 참고) : https://firebase.google.com/docs/ios/cocoapods-deprecation

<br><br>

> #### 이어지는 글

-   배포 전 체크리스트는 [기획 12편 - QA·TC·배포 체크리스트](https://smkdir.tistory.com/25)에 정리해 두었습니다
-   iOS 실무 노트는 이 편부터 시작합니다. 다음 소재가 정해지면 같은 호흡으로 이어서 올리겠습니다

<br><br>

> ##### 본 블로그 글은 작성자의 기준에서 작성된 내용이며 참고용으로만 이용해주세요
