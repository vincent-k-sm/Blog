<br><br>

> ### 12월 23일 Apple Developer 공지 — 연령 확인(Age assurance) 기준이 갱신됐다

2026년 12월 23일 Apple Developer News에 「Age assurance frameworks and updates」 공지가 올라왔습니다<br>
캘리포니아의 1월 1일 시행과 Declared Age Range API 요건을 한곳에 모은 업데이트입니다.

새 API 이름이 아니라, 지역별 연령 확인 의무의 일정이 바뀐 공지입니다<br>
12월 23일 기준으로 지원 문서의 Recent updates 절과 FAQ가 함께 고쳐졌습니다.

가장 가까운 날짜는 캘리포니아입니다<br>
2027년 1월 1일부터 캘리포니아에서 만 18세 미만 사용자가 새 Apple Account를 만들면 부모나 보호자의 연령 확인을 거쳐야 합니다.

앱을 배포하는 쪽에서 바뀌는 것은 하나입니다<br>
그 날짜 이후 만들어진 계정은 Declared Age Range API로 나이 범주를 요청하면 자동으로 공유됩니다.

같은 날 9to5Mac과 MacRumors가 이 변경을 보도했습니다<br>
두 매체가 짚은 핵심은 캘리포니아에서는 부모가 공유 여부를 고를 수 없고, 요청하면 범주가 바로 온다는 점입니다.

앨라배마는 반대입니다<br>
HB161은 1월 1일 시행이지만 세부 규칙 제정이 남아 있어, Apple이 이번에는 시행을 보류한다고 밝혔습니다.

이 글은 2026년 12월 23일 Apple Developer News와 Age assurance 지원 문서를 기준으로<br>
지역별 일정, Declared Age Range API, Significant Change API, 그리고 1월 1일 전에 확인할 것을 정리했습니다.

![Apple 연령 확인 API와 캘리포니아 1월 1일 대응 타이틀 카드](images/04/04-1-title-card.png)

> ### 지역별 시행 현황 — 한 장으로 보는 일정

![연령 확인 지역별 시행 일정 - 캘리포니아 1월 1일 · 텍사스 6월 4일 · 브라질 · 앨라배마 보류](images/04/04-2-region-timeline.png)

지원 문서의 Recent updates 절에 적힌 범위는 다섯 곳입니다<br>
이미 시행 중인 곳과 준비 중인 곳이 섞여 있습니다.

| 지역 | 상태 | 기준일 | API 요건 |
| --- | --- | --- | --- |
| 캘리포니아 | 시행 예정 | 2027-01-01 | iOS·iPadOS·macOS 27.3+ |
| 텍사스 | 시행 중 | 2026-06-04 | iOS·iPadOS 27.4+ |
| 브라질 | 시행 중 | 공지 기준 | iOS·iPadOS 27.1+ |
| 앨라배마 | 보류 | 2027-01-01 시행 예정 | Coming soon |
| 유타·루이지애나 | 준비 중 | — | Coming soon |

- 캘리포니아 : 1월 1일 이후 생성된 계정은 부모·보호자 확인 뒤 연령 범주가 자동 공유됩니다
- 텍사스 : 6월 4일 이후 생성된 계정에 적용되고, 사용자에게 공유 사실이 안내됩니다
- 브라질 : 사용자나 보호자가 공유에 동의하면 연령 범주와 확인 방법 신호를 함께 받습니다
- 앨라배마 : 시행일은 1월 1일이지만 규칙 제정이 남아 Apple이 보류했습니다
- 인도네시아·아랍에미리트 : 새 요건이 곧 적용될 예정이라고만 적혀 있습니다

한 줄로 줄이면 이렇습니다<br>
미국은 텍사스가 먼저 열었고, 캘리포니아가 1월 1일로 뒤를 잇습니다.

> ### Declared Age Range API — 생년월일 대신 나이 범주만 온다

![Declared Age Range API 흐름 - 나이 범주 요청부터 minor·verifiedAdult·unverifiedAdult·declinedSharing 분기](images/04/04-3-declared-age-range-flow.png)

Declared Age Range API는 이름 그대로 나이의 범위를 받는 API입니다<br>
생년월일을 받지 않고, 만 13세 미만·13~15세·16~17세·18세 이상 같은 범주만 돌려줍니다.

대부분 지역에서는 부모가 공유 방식을 고릅니다<br>
Always / Ask First / Never 세 가지이고, 고르지 않으면 앱은 범주를 받지 못합니다.

법으로 요구하는 지역은 다릅니다<br>
캘리포니아·텍사스처럼 요청만 하면 범주가 자동으로 공유되는 곳이 있고, 브라질처럼 동의를 받는 곳도 있습니다.

요청 전에 두 가지를 먼저 확인합니다<br>
`AgeRangeService.isEligibleForAgeFeatures`는 이 사용자가 추가 의무가 있는 지역에 있는지 알려 줍니다<br>
iOS 26.4부터는 `requiredRegulatoryFeatures`로 어떤 규제 기능이 필요한지 확인할 수 있습니다

```swift
let response = try await requestAgeRange(ageGates: 18)
let result = AgeRangeResult.from(response)

switch result {
case .minor(let ageRange):           // 만 18세 미만
case .verifiedAdult(let ageRange):   // 확인된 성인
case .unverifiedAdult(let ageRange): // 미확인 성인 — 인증 전까지 차단 가능
case .declinedSharing:               // 공유 거부
}
```

`AgeRangeService.shared.requiredRegulatoryFeatures`를 먼저 부르고, 비어 있지 않으면 흐름을 시작하는 순서입니다<br>
값은 사용자의 위치와 계정 설정으로 정해지므로, 앱이 지역 목록을 따로 들고 있을 필요가 없습니다.

iOS 26.5에서 바뀐 값 하나가 있습니다<br>
신용카드나 정부 신분증으로 확인된 사용자의 경우 `paymentChecked`, `governmentIDChecked` 같은 세부 값 대신 `confirmed` 하나만 돌아옵니다.

기존 코드가 `paymentChecked`를 분기하고 있다면<br>
26.5 SDK 이상으로 다시 빌드하고 `confirmed`를 처리하는 편이 좋습니다.

> ### Significant Change API — 부모 동의가 거둬지면 앱이 열리지 않는다

![Significant Change 흐름 - minor 요청 · verifiedAdult 고지 · unverifiedAdult 차단 · RESCIND_CONSENT](images/04/04-4-significant-change-flow.png)

Significant Change API는 PermissionKit 안에 들어 있습니다<br>
앱의 큰 변경이 생겼을 때, 미성년 사용자에게 부모 동의를 다시 받도록 만드는 흐름입니다.

변경이 중대한 변경(significant change)인지 판단하는 것은 개발자 몫입니다<br>
Apple은 약관이나 개인정보 처리방침 변경도 경우에 따라 해당할 수 있다고 안내합니다.

- 미성년 : 부모 동의를 받을 때까지 해당 기능이나 앱 접근을 막습니다
- 확인된 성인 : 성인 고지가 필요한 지역에서는 `showSignificantUpdateAcknowledgement`로 변경 사항을 알립니다
- 미확인 성인 : 설정에서 계정 확인을 마칠 때까지 차단 상태로 둡니다
- 동의 철회 : 부모가 동의를 거둬 가면 App Store 서버 알림 `notificationType`에 `RESCIND_CONSENT`가 옵니다. Apple은 앱 실행 자체를 막습니다

앱 쪽에서 할 일은 서버 알림을 받아 사용자 상태를 갱신하는 것입니다<br>
알림을 켜 두지 않으면, 부모가 이미 동의를 거둔 뒤에도 앱은 그 사실을 모릅니다.

> ### SDK 버전이 다섯 갈래로 갈린다

![연령 확인 SDK 요구 사항 - 26.2 · 26.4 · 26.5 · 27.3 · 27.4](images/04/04-5-sdk-versions.png)

지원 문서를 위에서 아래로 읽으면 버전이 이렇게 나뉩니다.

| 버전 | 무엇이 열리나 |
| --- | --- |
| iOS 26.2 + Xcode 26.2(17C52) | Declared Age Range·PermissionKit의 기본 토대 |
| iOS 26.4 | `requiredRegulatoryFeatures`, `showSignificantUpdateAcknowledgement` |
| iOS 26.5 | 확인된 사용자에게 `confirmed` 하나만 반환. 이 SDK 이상으로 재빌드 |
| iOS 27.3 | 캘리포니아 자동 공유 (iOS·iPadOS·macOS) |
| iOS 27.4 | 텍사스 자동 공유. 12월 22일 현재 베타 |

- 앱의 최소 버전과 무관하게, 이 기능들은 iOS 26.2 SDK 이상에서 빌드해야 보입니다
- iOS 27.4는 12월 22일 베타 1 v2(24D5036l)까지 나왔고 정식 배포는 내년 1월 말~2월 초로 보입니다 (9to5Mac 전망)
- iOS 18 이하 기기에서 쓰는 기존 계정은 이번 변경의 영향을 받지 않습니다

> ### 연령 등급 설문도 1월 12일이 마감이다

연령 확인과 별개로, App Store Connect 연령 등급 설문에도 새 항목이 생겼습니다<br>
2026년 11월 2일 공지의 Shared Location과 Dating and Relationships입니다.

- Shared Location : 실제 위치를 다른 사람이나 그룹과 공유하는 기능
- Dating and Relationships : 데이트·관계 연결 기능, 또는 성적·연애 맥락의 가상 동반자

Dating and Relationships를 선택하면 최소 연령 등급이 18+가 됩니다<br>
브라질에서는 Shared Location이 A16, Dating and Relationships가 A18입니다.

앱 업데이트를 제출할 때와 설문을 고칠 때 응답하게 되어 있고<br>
모든 앱이 1월 12일까지 두 항목을 마쳐야 합니다.

> ### 지금 확인할 것 — 체크리스트

![연령 확인 대응 체크리스트 12항목](images/04/04-6-checklist.png)

연말 연휴 전에 확인해 둘 항목은 아래 열두 가지입니다.

- iOS 26.2 SDK 이상과 Xcode 26.2(17C52) 이상으로 빌드되는가
- `isEligibleForAgeFeatures`와 `requiredRegulatoryFeatures`를 호출하는가
- Declared Age Range 권한(capability)을 Xcode 타깃에 추가했는가
- `.confirmed`를 처리하도록 26.5 SDK 이상으로 다시 빌드했는가
- `.declinedSharing`을 받았을 때의 화면과 기본 기능이 정해져 있는가
- 18+ 앱도 API를 호출하고 있는가 (등급과 별개로 요구됩니다)
- Significant Change API의 동의 요청·대기·차단 상태가 화면에 있는가
- App Store 서버 알림에서 `RESCIND_CONSENT`를 받아 처리하는가
- 샌드박스에서 지역별 시나리오를 한 번 돌려 봤는가
- App Store Connect 연령 등급 설문 두 항목을 1월 12일 전에 저장했는가
- 캘리포니아 1월 1일, 텍사스 27.4 요건을 릴리스 일정에 적어 두었는가
- 법적 의무 판단은 사내·외부 법률 검토로 확인했는가

> ### 정리

12월 23일 공지의 새 내용은 API가 아니라 일정입니다<br>
캘리포니아는 1월 1일부터, 앨라배마는 규칙 제정을 기다리며 보류에 들어갔습니다.

코드 쪽에서 가장 먼저 손보는 자리는 SDK 버전입니다<br>
26.2로 시작한 코드라면 26.5의 `confirmed`와 27.3·27.4의 자동 공유를 나눠 처리해야 합니다.

작성자의 경우 Apple 공지를 읽을 때 Recent updates 절을 먼저 봅니다<br>
기능 설명보다 날짜와 대상 지역이 먼저 바뀌기 때문입니다.

<br><br>

> #### 🤖 실무에 바로 쓰는 AI 프롬프트

- 대괄호 항목만 프로젝트에 맞게 바꿔 붙여 넣으면 됩니다
- 출력은 초안입니다. 아래 검수 포인트를 한 번씩 확인하는 편이 좋습니다

```
너는 iOS 앱의 연령 확인(Age assurance) 대응을 점검하는 개발자다.
아래 앱 정보를 읽고, Declared Age Range API와 Significant Change API 적용 목록을 정리해라.

[앱 정보] 예: 교육 앱 · 만 13세 미만 일부 허용 · 미국·브라질 배포
[최소 iOS 버전] 예: iOS 26.0
[현재 SDK·Xcode] 예: Xcode 27.3 · iOS 27.3 SDK
[서버 알림 수신 여부] 예: App Store Server Notifications v2 수신 중
[연령 등급] 예: 4+ / 일부 12+
[출시 일정] 예: 1월 첫째 주 업데이트 제출

출력 형식
1) 지역별 적용 여부 표: 지역 / 시행일 / 내 앱 해당 여부 / 필요한 API 버전
2) SDK 버전 점검: 26.2 · 26.4 · 26.5 · 27.3 · 27.4 중 내 앱에 필요한 것
3) Declared Age Range 분기 목록: minor / verifiedAdult / unverifiedAdult / declinedSharing
4) Significant Change 적용이 필요한 변경 유형 후보와 동의 UI 흐름
5) RESCIND_CONSENT 처리 순서 (서버 → 앱 상태 → 차단)
6) 12월~1월 작업 일정: 담당 / 기한 / 확인 방법

조건
- Apple 공지에 없는 날짜·API 이름·요금을 지어내지 말고 '확인 필요'로 남긴다.
- 법적 의무 판단은 단정하지 말고 법률 검토 항목으로 분리한다.
- iOS 18 이하 기존 계정은 영향 대상에서 뺀다.
```

AI 결과물 검수 포인트

-   캘리포니아와 텍사스의 시행일·API 버전을 바꿔 쓴 답이 있습니다. 캘리포니아 27.3+, 텍사스 27.4+인지 확인합니다
-   생년월일을 받아 오겠다고 쓴 답이 있습니다. API는 나이 범주만 돌려줍니다
-   18+ 앱은 API가 필요 없다고 쓴 답이 있습니다. 등급과 별개로 요청해야 합니다

<br><br>

> #### 참고 출처

-   Apple Developer News — Age assurance frameworks and updates (2026-12-23) : https://developer.apple.com/news/age-assurance-frameworks-and-updates
-   Apple Developer — Age assurance frameworks and updates (Support) : https://developer.apple.com/support/age-assurance/
-   Apple Developer Documentation — Implementing age assurance and permissions : https://developer.apple.com/documentation/declaredagerange/implementing-age-assurance-and-permissions
-   Apple Developer News — Upcoming: New age rating content descriptors in App Store Connect (2026-11-02) : https://developer.apple.com/news/?id=yxkh08us
-   9to5Mac — Apple details age assurance requirements for California, Alabama rollout paused (2026-12-23) : https://9to5mac.com/2026/12/23/apple-details-age-assurance-requirements-for-california-alabama-rollout-paused/
-   MacRumors — New Apple Account Rules for California Teens Start January 1 (2026-12-23) : https://www.macrumors.com/2026/12/23/apple-account-rules-california/
-   9to5Mac — iOS 27.4 release date: Here's when to expect new iPhone features (2026-12-23) : https://9to5mac.com/2026/12/23/ios-27-4-release-date-heres-when-to-expect-new-iphone-features/

<br><br>

> #### 이어지는 글

-   iOS 27.3의 Siri AI ToolIntent와 App Shortcuts 전환은 [iOS 27.3 ToolIntent와 App Shortcuts 주의점](https://smkdir.tistory.com/48)에 정리해 두었습니다
-   iOS 27.3과 Xcode 27.3 업데이트는 [Xcode 27.3 GitHub Copilot과 .aea 전환 주의점](https://smkdir.tistory.com/50)에 정리해 두었습니다
-   배포 전 체크리스트는 [기획 12편 - QA·TC·배포 체크리스트](https://smkdir.tistory.com/25)에 있습니다

<br><br>

> ##### 본 블로그 글은 작성자의 기준에서 작성된 내용이며 참고용으로만 이용해주세요
