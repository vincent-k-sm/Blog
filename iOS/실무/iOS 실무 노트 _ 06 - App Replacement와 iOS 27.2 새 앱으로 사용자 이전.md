<br><br>

> ### 12월 14일 Apple 공지 — 새 앱이 옛 앱 자리와 데이터를 넘겨받는다

2026년 12월 14일 Apple Developer News에 App Replacement 공지가 올라왔습니다<br>
제목은 「Migrate your current users to a new app with App Replacement」입니다<br>
iOS 27.2와 iPadOS 27.2부터, 같은 목적의 새 앱이 기존 앱의 데이터와 설정을 물려받고 그 자리를 대신하는 기능입니다.

새 앱이 옛 앱을 업데이트하는 것은 아닙니다<br>
새 앱은 별도의 App Store 기록과 번들 ID로 출시되고, 사용자가 새 앱을 처음 열 때 시스템이 이전을 제안합니다.

공지의 흐름은 네 줄입니다<br>
새 앱을 처음 실행하면 데이터와 설정을 옮길지 묻고, 확인하면 새 앱이 설정을 물려받아 홈 화면 아이콘과 자리를 대신하며, 이전이 끝나면 시스템이 기존 앱을 자동으로 삭제합니다.

번들 ID는 빌드를 한 번 올리면 바꿀 수 없습니다<br>
Xcode 문서가 그렇게 안내하므로, 구조를 새로 짜거나 브랜드를 바꿀 때 새 앱 기록을 만드는 일이 생깁니다<br>
그때마다 사용자에게 다시 받고, 다시 로그인하고, 옛 앱을 지워 달라고 부탁해야 했습니다.

이 글은 12월 14일 공지와 entitlement 문서, Apple 지원 문서를 기준으로<br>
이전 흐름, 자격 조건, entitlement 설정, 넘어가는 것과 문서에 없는 것, TestFlight 검증 순서를 정리했습니다.

![App Replacement — iOS 27.2 새 앱으로 기존 사용자 옮기기 타이틀 카드](images/06/06-1-title-card.png)

> ### 사용자가 보는 화면은 네 단계다

첫 화면은 시스템이 띄웁니다<br>
사용자가 App Store 제품 페이지에서 새 앱의 '열기'를 눌러 처음 실행하면, 기존 앱의 데이터와 설정을 새 앱으로 옮길지 묻는 창이 나타납니다.

![App Replacement 사용자 흐름 — 새 앱 첫 실행부터 기존 앱 삭제까지 네 단계와 '이동하지 않음' 갈래](images/06/06-2-user-flow.png)

9to5Mac이 9월 16일 iOS 27.2 베타 1 코드에서 확인한 문구는 이랬습니다 (베타 기준)<br>
"The developer recommends moving your existing … app data and settings to the new … app."<br>
"iPhone can do this for you now, before you start using your new app."<br>
"Afterwards, the old app will be deleted from this iPhone."

선택지는 두 개입니다<br>
'Move App Data and Settings(데이터와 설정 이동)'와 'Don't Move Anything(아무것도 옮기지 않음)'입니다.

이동을 고르면 이어지는 일은 이렇습니다.

- 새 앱이 기존 앱의 설정과 지원되는 데이터를 물려받습니다
- 새 앱이 홈 화면에서 기존 앱의 아이콘과 자리를 대신합니다. Dock 자리도 같습니다
- 이전이 끝나면 시스템이 기기에서 기존 앱을 삭제합니다

옮기지 않기를 고르면 새 앱을 바로 쓸 수 있고, 데이터와 설정은 그대로 남습니다<br>
대신 Apple 지원 문서는 일부 데이터는 나중에 옮기지 못할 수 있다고 적습니다.

제안은 첫 실행에서 한 번만 나옵니다<br>
entitlement 문서의 표현은 "first-run activity and runs only once"입니다. 한 번 거절한 사용자에게는 다시 묻지 않습니다.

> ### 자격 조건 세 가지 — 같은 계정, 같은 목적, entitlement

공지가 내건 조건은 세 가지입니다<br>
두 앱이 같은 Apple Developer Program 계정에 속해야 하고, 주된 목적과 기능이 실질적으로 같아야 합니다<br>
새 앱에는 App Replacement entitlement가 들어 있어야 합니다.

![App Replacement 자격 조건 세 가지와 entitlement plist 예시](images/06/06-3-requirements-entitlement.png)

'실질적으로 같은 목적'의 원문은 "substantively the same primary purpose and functionality"입니다<br>
재작성했거나 이름을 바꾼 같은 앱은 해당하고, 인기 앱을 통해 무관한 앱을 설치하게 하는 용도는 해당하지 않습니다.

Apple은 이 문장 말고 다른 심사 기준을 공개하지 않았습니다<br>
요청 양식은 개발자 로그인 뒤에 있고, 처리 기간도 안내돼 있지 않습니다<br>
그래서 개발자들 사이에서는 승인을 전제로 일정을 짜기보다 요청을 일찍 넣어 두고 수동 이전 경로도 함께 남겨 두라는 조언이 나옵니다.

entitlement의 키는 `com.apple.developer.superseded-application-identifiers`입니다<br>
값은 문자열 배열이고, 기존 앱의 식별자를 우선순위 순서로 적습니다.

```
<key>com.apple.developer.superseded-application-identifiers</key>
<array>
    <string>com.example.app-v3</string>
    <string>com.example.app-v2</string>
    <string>com.example.app-v1</string>
</array>
```

Xcode에서 붙이는 순서는 이렇습니다.

- 프로젝트 내비게이터에서 앱 타깃을 고르고 Signing & Capabilities 탭을 엽니다
- + Capability를 누르고 App Replacement를 찾아 두 번 눌러 추가합니다
- entitlements 파일에서 App Replacement 항목을 열어 식별자 배열을 편집합니다
- 식별자는 Apple Developer 포털의 해당 앱 기록에서 확인합니다

문서에는 최소 버전이 iOS 27.1+·iPadOS 27.1+로 적혀 있습니다<br>
공지 본문은 iOS 27.2·iPadOS 27.2부터라고 하고, Game Center 문서는 27.3 이상을 적습니다<br>
iOS 27.2는 10월 26일, 27.3은 12월 14일에 배포됐습니다.

> ### 식별자 목록은 우선순위 — 설치된 첫 일치 앱 하나만 제안한다

시스템은 entitlement에 적힌 식별자를 순서대로 확인합니다<br>
기기에 설치된 첫 번째 일치 앱을 찾으면, 그 앱을 새 앱으로 대체할지 제안합니다.

![식별자 목록의 우선순위 처리 — 설치된 첫 일치 앱만 제안하고 나머지는 다음 기회로](images/06/06-4-priority-order.png)

목록에 세 개를 적었다고 세 앱이 하나로 합쳐지지는 않습니다<br>
문서는 첫 번째로 일치하는 설치 앱에 대한 제안 하나만 설명합니다. 옛 앱 두 개를 함께 쓰는 사용자는 한 앱만 이전되고, 다른 앱은 그대로 남습니다.

그래서 목록의 순서가 중요합니다<br>
가장 많은 사용자가 쓰는 앱을 맨 위에 둡니다. Apple 문서의 예시도 최신 식별자를 먼저 적습니다.

같은 계정에 옛 앱이 여러 개 있으면 순서를 맞춰 두시면 좋습니다<br>
v3, v2, v1 순으로 적어 두면 v3를 쓰는 사용자는 v3가 이전되고, v3가 없는 기기에서는 다음 식별자로 넘어갑니다.

양도(App Transfer)와 방향이 반대인 조건도 있습니다<br>
App Store Connect의 앱 양도 도움말이 그 반대 조건을 적습니다<br>
App Replacement entitlement를 쓰는 앱은 양도 전에 entitlement를 제거하고 업데이트를 내보내라고 안내합니다<br>
회사나 계정을 옮길 계획이 있다면 순서를 먼저 그려 보시면 됩니다.

> ### 넘어가는 것 — Apple 지원 문서가 나열한 일곱 가지

Apple 지원 문서 「Move app data and settings when an app is replaced」(12월 14일)가 기준입니다<br>
사용자가 'Move App Data and Settings'를 고를 때 옮겨지는 항목을 이 문서가 나열합니다.

![App Replacement로 넘어가는 일곱 항목과 문서에 없는 항목](images/06/06-5-what-moves.png)

| 항목 | 옮겨지는 내용 |
| --- | --- |
| 문서와 데이터 | 데이터, 파일과 폴더, iCloud에 저장된 해당 데이터 |
| 설정 | 앱에서 고른 환경설정과 지원되는 설정 |
| 개인정보·보안 설정 | 위치 서비스, 연락처, 사진, Bluetooth, 로컬 네트워크, 마이크, 카메라, 건강 접근 선택 |
| 기본 앱 선택 | 브라우저, 이메일, 메시지, 통화, 암호 및 코드, 키보드 |
| 알림 | 알림 허용, 경고, 사운드, 배지 등 지원되는 선택 |
| 홈 화면 배치 | 홈 화면과 Dock에서 기존 앱의 자리를 대신함 |
| 스크린 타임 | 앱 제한·시간 허용, 해당 콘텐츠 및 개인정보 보호 제한 |

9to5Mac은 베타 코드에서 몇 가지를 더 봤습니다 (베타 기준)<br>
집중 모드, 앱 잠금 설정, CarPlay 아이콘 순서, 위젯 배치, 라이브 액티비티, 액세서리 연결이 그 목록입니다<br>
베타 코드에서 본 항목이라 정식 배포 전에 바뀔 수 있습니다.

사용자가 'Don't Move Anything'을 고르면 기존 데이터와 설정은 새 앱으로 넘어오지 않습니다<br>
알림이나 위치 권한처럼 지원 문서가 말한 항목을 다시 허용해야 할 수 있습니다. 베타 코드에서는 이 선택 뒤 두 번째 확인 경고가 나왔다고 9to5Mac이 전했습니다.

> ### Apple 문서가 비워 둔 것 — 결제, 구독, 평점

App Replacement 페이지에는 인앱 구매, 구독, 영수증, 평점, 리뷰, 순위, 로그인에 대한 문장이 없습니다<br>
데이터와 설정을 물려받는다는 문장이 결제 쪽에서 어디까지를 말하는지, 문서만으로 판단하기 어렵습니다.

개발자 해설이 공통으로 짚는 것도 이 지점입니다<br>
구독은 앱을 샀던 App Store 기록에 붙어 있고, 새 앱은 별도 기록으로 출시됩니다<br>
새 앱의 StoreKit이 옛 앱에서 산 구독을 그대로 보는지는 Apple 문서에 적혀 있지 않습니다.

가장 안전한 경로는 앱 자체 계정입니다<br>
새 앱에서 로그인하게 하고, 서버에 남아 있는 이용 기록으로 권한을 되살리는 방식입니다. 기기 안 영수증만으로 권한을 확인하는 앱은 이전 뒤에 권한이 끊길 위험이 가장 큽니다.

TestFlight으로는 이 질문을 끝낼 수 없습니다<br>
TestFlight 빌드는 항상 StoreKit 샌드박스에서 돌고, 고객 기기의 옛 앱에는 실제 App Store 구매가 있습니다.

평점과 리뷰도 새 앱 기록에서 새로 시작합니다<br>
앱 양도는 평점과 리뷰를 그대로 가져가지만, 새 앱 기록을 만드는 App Replacement에는 그런 문장이 없습니다<br>
별점이 전환에 큰 앱이라면 이 비용을 먼저 계산해 두시면 좋습니다.

키체인과 앱 그룹도 문서에 없습니다<br>
다만 두 앱이 같은 개발자 계정에 있으면 키체인 access group이나 앱 그룹을 공유하도록 설정해 직접 읽을 수 있습니다<br>
Game Center 앱은 아예 같은 앱 그룹을 요구합니다.

롤백 절차도 공개 문서에는 없습니다<br>
이전이 끝나면 시스템이 옛 앱을 지웁니다. 새 앱에서 데이터 형식 변환이 실패했을 때 되돌리는 절차는 Apple이 안내하지 않습니다.

> ### 게임은 조건이 하나 더 붙는다 — Game Center 그룹

게임용 문서 「Replacing a Game Center app」은 iOS·iPadOS 27.3 이상을 기준으로 따로 있습니다<br>
두 앱이 같은 Game Center 그룹과 같은 앱 그룹에 속해야 하고, 새 앱에 같은 entitlement를 붙입니다.

이 경우 함께 넘어가는 데이터가 따로 있습니다.

- 리더보드와 업적
- 플레이어 점수와 진행도

거절했을 때의 동작도 게임 문서에는 적혀 있습니다<br>
플레이어가 제안을 거절하면 기존 앱과 새 앱이 둘 다 남고, 각자 자기 버전의 게임 리소스에 접근합니다. 일반 문서는 거절 뒤 동작을 설명하지 않습니다.

게임 쪽은 TestFlight에서 볼 것이 하나 늘어납니다<br>
Game Center 그룹과 앱 그룹을 양쪽 앱에 같은 값으로 넣고, 업적과 리더보드가 새 앱에서 보이는지 확인하게 됩니다.

> ### 왜 지금 나왔나 — 번들 ID와 EU 브라우저

App Store의 앱은 번들 ID에 묶여 있고, 번들 ID는 빌드를 한 번 올리면 바꿀 수 없습니다<br>
앱 양도는 평점과 리뷰를 그대로 유지하지만 번들 ID와 기록도 그대로입니다. 새 기록이 필요한 팀은 사용자 한 명 한 명을 설득해야 했습니다.

MacRumors는 이 기능을 EU 브라우저 규정과 연결해 설명했습니다<br>
비WebKit 엔진을 쓰는 브라우저는 EU 전용으로 별도 앱을 내야 해서, Mozilla 같은 회사가 사용자를 새 앱으로 옮기는 문제를 안고 있었습니다.

다만 Apple 공지는 브라우저나 EU를 언급하지 않습니다<br>
MacRumors는 유럽연합 집행위원회가 Apple과 대화 중이라는 보도를 근거로 들었고, 연결은 추정입니다. 일반 앱의 재작성·리브랜딩·앱 합치기에도 같은 기능이 열려 있습니다.

> ### 도입 순서 — 요청에서 TestFlight 검증까지

Apple은 배포 전에 내부·외부 TestFlight에서 전체 이전 흐름을 시험해 보기를 권합니다<br>
단계를 순서대로 적어 보면 이렇습니다.

- 두 앱이 같은 계정인지, 주된 목적과 기능이 같은지 확인합니다
- App Replacement Request 양식으로 entitlement를 요청합니다
- Xcode에서 App Replacement capability를 추가하고 식별자를 우선순위대로 적습니다
- 옛 앱을 설치한 테스트 기기에 실제 데이터를 쌓고, 새 앱 빌드를 TestFlight으로 설치해 첫 실행을 봅니다
- 이전 뒤 앱 안 데이터가 새 스키마로 읽히는지, 로그인과 권한이 이어지는지 확인합니다
- 결제·구독 권한을 서버 계정 기준으로 되살리는 경로를 먼저 정합니다
- 구버전 iOS 사용자를 위한 수동 이전 경로와 옛 앱 유지 기간을 정합니다

3번까지는 공식 절차만 따라가면 끝납니다<br>
시간이 걸리는 쪽은 4~7번입니다. 옛 앱을 지우는 순간이 바로 이전 완료 시점이라, 변환 실패를 미리 잡아 두는 테스트가 그만큼 중요해집니다.

작성자의 경우 새 앱 기록을 만들 일이 생기면 첫 화면 문구부터 적어 둡니다<br>
이전 제안은 한 번만 뜨고, 사용자는 그 전에 새 앱이 무엇을 대신하는지 알지 못하기 때문입니다.

> ### 지금 확인할 것 — 체크리스트

![App Replacement 도입 전 확인 체크리스트 12항목](images/06/06-6-checklist.png)

- 두 앱이 같은 Apple Developer Program 계정에 있는가
- 주된 목적과 기능이 실질적으로 같은가
- App Replacement Request로 entitlement를 요청했는가
- 최소 버전이 iOS 27.2인지 확인했는가 (문서에는 27.1, Game Center는 27.3)
- Signing & Capabilities에 App Replacement가 추가됐는가
- superseded-application-identifiers에 식별자를 우선순위대로 적었는가
- 가장 많이 쓰는 옛 앱을 목록 맨 위에 두었는가
- 옛 앱을 두 개 쓰는 사용자의 다른 앱은 남는다는 점을 안내했는가
- 앱 양도 계획이 있으면 양도 전에 entitlement를 뺄 순서를 정했는가
- 결제·구독 권한을 서버 계정으로 복구하는 경로를 만들었는가
- TestFlight에서 실제 데이터를 넣어 이전·변환·삭제까지 시험했는가
- 평점·리뷰가 새 기록에서 시작한다는 점을 계산에 넣었는가

> ### 정리

12월 14일 공지의 새 기능은 새 앱이 옛 앱의 자리, 데이터, 설정을 물려받는 것입니다<br>
두 앱이 같은 계정에 있고 주된 목적이 같아야 하며, Apple에 요청한 entitlement가 새 앱에 들어가야 합니다.

사용자에게는 첫 실행에서 한 번 제안이 뜹니다<br>
이동을 고르면 설정과 데이터가 넘어가고 옛 앱은 지워지며, 옮기지 않기를 고르면 새 앱을 바로 씁니다.

문서가 다루지 않는 쪽이 실제 위험 지점입니다<br>
결제와 구독, 평점과 리뷰, 키체인, 롤백은 Apple 문서에 없습니다. 이 네 가지를 서버 계정과 TestFlight으로 직접 확인해 두는 편이 좋습니다.

작성자의 경우 StoreKit 문서를 읽을 때 상품 쪽과 트랜잭션 쪽을 나눠 적어 둡니다<br>
이번 기능은 앱 밖의 기록(App Store 등급·리뷰·구매)을 건드리지 않아서, 앱 안의 코드보다 운영 쪽 준비가 더 오래 걸릴 것으로 보입니다.

<br><br>

> #### 🤖 실무에 바로 쓰는 AI 프롬프트

- 대괄호 항목만 프로젝트에 맞게 바꿔 붙여 넣으면 됩니다
- 출력은 초안입니다. 아래 검수 포인트를 한 번씩 확인하는 편이 좋습니다

```
너는 iOS 앱을 새 번들 ID의 후속 앱으로 옮기는 릴리스 담당 개발자다.
아래 앱 정보를 읽고, App Replacement 도입 계획과 확인 목록을 정리해라.

[옛 앱] 예: bundle id com.example.app-v2 · iOS 26 사용자 1.2만
[새 앱] 예: bundle id com.example.app-v3 · SwiftUI 재작성
[계정] 예: 같은 Apple Developer Program 계정
[결제] 예: 옛 앱 월 구독 있음 / 새 앱은 월 구독 + 평생 구매
[로그인] 예: 자체 계정 서버 있음
[게임 여부] 예: Game Center 사용 / 미사용
[iOS 최소 버전] 예: 27.0 (이전 제안은 27.2 필요)

출력 형식
1) 자격 조건 점검: 계정 / 목적·기능 / entitlement
2) 식별자 목록 우선순위와 이유
3) entitlement plist 초안
4) 테스트 시나리오: 옛 앱 데이터를 넣는 방법, TestFlight 내부·외부 배분, 확인 항목
5) 문서에 없는 항목별 대응: 구독 승계, 평점·리뷰, 키체인, 롤백, 구버전 사용자
6) 배포 후 3개월 운영 계획: 옛 앱 업데이트·판매 유지 기간, 안내 문구
7) 첫 실행 화면 문구 초안 (이전 제안은 1회만 뜬다는 전제)

조건
- Apple 문서에 없는 동작(구독 승계, 평점 이전, 롤백)은 반드시 "문서에 없음"으로 표시한다.
- 이전 제안은 첫 실행에서 한 번만 뜬다는 점을 전제로 쓴다.
- 식별자 목록은 세 앱을 하나로 합치는 기능이 아니라는 점을 적는다.
```

AI 결과물 검수 포인트

- 식별자 목록을 여러 옛 앱을 한 번에 합치는 기능으로 쓰는 답이 흔합니다. 첫 번째로 설치된 일치 앱 하나만 제안된다는 점을 적었는지 봅니다
- 구독이 새 앱으로 자동 승계된다고 단정하는 답이 있습니다. Apple 문서에 없다는 사실과 서버 계정 기준 대안을 함께 적었는지 확인합니다
- 최소 버전을 한 가지로 못 박는 답이 있습니다. 공지 27.2, entitlement 문서 27.1, Game Center 문서 27.3으로 나뉜다는 점을 봅니다

<br><br>

> #### 참고 출처

-   Apple Developer News — Migrate your current users to a new app with App Replacement (2026-12-14) : https://developer.apple.com/news/migrate-users-with-app-replacement
-   Apple Developer Documentation — App Replacement (com.apple.developer.superseded-application-identifiers) : https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.superseded-application-identifiers
-   Apple Developer Documentation — Replacing a Game Center app : https://developer.apple.com/documentation/appstoreconnectapi/replacing-an-app
-   Apple Support — Move app data and settings when an app is replaced (2026-12-14) : https://support.apple.com/en-us/148930
-   Apple Developer — App Replacement Request : https://developer.apple.com/contact/request/app-replacement/
-   App Store Connect Help — Overview of app transfer : https://developer.apple.com/help/app-store-connect/transfer-an-app/overview-of-app-transfer/
-   9to5Mac — iOS 27.2 will help users move data and settings from an old app to its replacement (2026-09-16) : https://9to5mac.com/2026/09/16/ios-27-2-will-help-users-move-data-and-settings-from-an-old-app-to-its-replacement/
-   MacRumors — Apple Adds App Replacement Option That Could Help EU Browser Makers (2026-12-14) : https://www.macrumors.com/2026/12/14/apple-app-replacement-feature/
-   trystorewatch — App Replacement in iOS 27.2: move users to a new app : https://trystorewatch.com/blog/app-replacement-ios-27-2
-   adrianborlido — App Replacement: a new iOS app can now take over an old one's users (2026-12-16) : https://adrianborlido.com/en/writing/apple-app-replacement-move-users-to-new-app
-   DEV Community — How to Migrate Users from an Old iOS App to a New App Safely (2026-12-23) : https://dev.to/howledev/how-to-migrate-users-from-an-old-ios-app-to-a-new-app-safely-apple-app-replacement-vs-app-groups-1jen

<br><br>

> #### 이어지는 글

-   Apple 구독 단체 구매와 StoreKit 2 좌석 판매는 iOS 실무 노트 05편 원고(저장소 `iOS/실무/`, 발행 대기)에 있습니다
-   Xcode 27.3 업데이트는 [Xcode 27.3 GitHub Copilot과 .aea 전환 주의점](https://smkdir.tistory.com/50)에 정리해 두었습니다
-   iOS 27.3의 Siri AI ToolIntent와 App Shortcuts 전환은 [iOS 27.3 ToolIntent와 App Shortcuts 주의점](https://smkdir.tistory.com/48)에 있습니다
-   배포 전 체크리스트는 [기획 12편 - QA·TC·배포 체크리스트](https://smkdir.tistory.com/25)에 있습니다

<br><br>

> ##### 본 블로그 글은 작성자의 기준에서 작성된 내용이며 참고용으로만 이용해주세요
