<br><br>

> ### 12월 14일 Apple 공지 — 구독을 좌석 단위로 판다

2026년 12월 14일 Apple Developer News에 「Scale your subscriptions with Group Purchases」 공지가 올라왔습니다<br>
사용자가 자동 갱신 구독을 좌석 단위로 한 번에 결제하고, 초대받은 사람과 나눠 쓰는 기능입니다.

새 구독 상품 유형을 만드는 것은 아닙니다<br>
개인 구매와 같은 상품 ID를 그대로 쓰고, 같은 구독을 개인에게도 단체에게도 팔 수 있습니다.

공지의 핵심은 세 줄입니다<br>
구매자는 Apple In-App Purchase 한 번으로 여러 좌석을 사고, 초대 흐름은 Apple이 처리하며, 참여자는 각자의 Apple Account로 들어옵니다.

이 기능은 App Store Connect의 다중 좌석(multiseat) 구매 설정으로 켜집니다<br>
공지 기준으로 이미 조정하지 않았다면 기본값이 켜짐입니다.

가격은 좌석당 균일 가격이 기본이고, 볼륨 할인을 쓰면 최대 다섯 단계의 가격 구간을 둘 수 있습니다<br>
앱 안에서 좌석 가격과 단체 구매를 팔려면 StoreKit 2의 multiseat API와 Xcode 27.3 이상이 필요합니다.

WWDC26 세션 391(2026년 6월 8일)에서 먼저 소개된 기능이고, 같은 문서에 기업·학교용 Volume Purchasing도 함께 들어 있습니다<br>
이 글에서는 개인이 앱 안에서 사는 Group Purchases를 중심으로, 가격 모델과 구매 API, 초대 방식, 좌석 변동 알림을 정리했습니다.

![Apple 구독 단체 구매 — 좌석 단위 구독과 StoreKit 2 타이틀 카드](images/05/05-1-title-card.png)

> ### 같은 상품 ID로 개인 구독과 단체 구독을 함께 판다

다중 좌석 구독(multiseat subscription)은 수량 1보다 크게 살 수 있는 자동 갱신 구독입니다<br>
한 좌석이 한 사람에게 구독 접근 권한을 줍니다.

사는 방법은 두 가지입니다<br>
Group Purchases는 구매자(그룹 구매자)가 앱 안에서 좌석을 사고 사람들을 초대합니다<br>
Volume Purchasing은 기업이나 학교가 Apple Business 또는 Apple School Manager에서 좌석을 사서 기기 관리로 배정합니다.

| 구분 | Group Purchases | Volume Purchasing |
| --- | --- | --- |
| 구매자 | 앱에서 개인 고객 | Apple Business·Apple School Manager의 조직 |
| 좌석을 받는 방법 | 그룹 구매자의 초대 | 조직의 배정 |
| 그룹 크기 | 구매자 포함 최대 100명 | 제한 없음 |
| 가격 | 좌석 균일가 또는 볼륨 할인 | 좌석 균일가 또는 볼륨 할인 |
| 구독 오퍼 | 지원 (오퍼 코드 제외) | 지원하지 않음 |
| Family Sharing | 그룹 구매자만 가능 | 지원하지 않음 |

그룹 구매자는 첫 좌석을 항상 쥐고, 비어 있는 좌석까지 전부 결제합니다<br>
그래서 좌석이 다 차지 않아도 금액은 같고, 모든 좌석이 같은 날짜에 함께 갱신됩니다.

`storeType`은 앱이 어느 스토어에서 왔는지를 알려 주는 값입니다<br>
트랜잭션의 값이 아니므로 구독 접근 권한을 판단하는 데 쓰지 않습니다.

> ### 가격은 두 모델 — 좌석 균일가와 볼륨 할인

좌석 가격은 두 모델 중 하나로 정합니다<br>
기본은 좌석 균일 가격(per-seat pricing)이고, 모든 좌석이 구독 가격 그대로입니다.

볼륨 할인(volume discount pricing)은 최대 다섯 개의 가격 구간을 둡니다<br>
뒤 구간일수록 좌석당 가격이 낮아야 하고, 좌석은 비싼 구간부터 먼저 채워집니다.

![좌석 가격 두 모델 — 균일가와 볼륨 할인, 8석 73.92달러 계산 예시](images/05/05-2-pricing-models.png)

Apple 문서의 예시를 그대로 계산해 보겠습니다<br>
1석부터 5석까지 좌석당 9.99달러, 6석부터 10석까지 좌석당 7.99달러이면, 8석은 5 × 9.99 + 3 × 7.99로 73.92달러입니다.

총액을 계산해 주는 API는 없습니다<br>
`priceTiers`를 단계별로 곱해서 더하고, 표시는 상품의 `priceFormatStyle`로 맞춥니다.

상품을 불러올 때는 `supportsMultiSeatPurchase`를 먼저 봅니다<br>
여러 개의 가격 조건은 `pricingTerms`에 있습니다<br>
각 항목의 `pricingModel`이 개인 구매용 `.singlePrice(_:)`인지 단체 구매용 `.seatBased(_:)`인지 구분합니다.

좌석 기반 가격 조건은 항상 선불 결제(`upFront`)입니다<br>
각 구간은 `minimumSeats`와 `maximumSeats`(마지막 구간은 최대값 없음)를 가지고, `billingInfo`에 그 구간의 좌석당 가격이 들어 있습니다.

```swift
guard product.supportsMultiSeatPurchase,
      let pricingTerms = product.subscription?.pricingTerms else { return }

for terms in pricingTerms {
    guard case .seatBased(let seatPricing) = terms.pricingModel else { continue }
    for tier in seatPricing.priceTiers {
        let seats = tier.maximumSeats.map { "\(tier.minimumSeats)-\($0)" } ?? "\(tier.minimumSeats)+"
        print("\(seats) seats: \(tier.billingInfo.displayPrice) per seat")
    }
}
```

StoreKit 뷰를 쓴다면 `SubscriptionStoreView`가 개인 가격과 단체 가격을 나란히 보여 줄 수 있습니다<br>
`SubscriptionPricingModelGroupSet`으로 두 모델을 각자의 그룹에 넣고<br>
`preferredSubscriptionPricingTerms(_:)`로 표시할 가격 조건을 고릅니다.

> ### 구매 버튼 하나로 좌석을 판다 — seats(_:)

단체 구독을 팔 때는 `purchase(options:)`에 `.seats(_:)` 옵션을 붙입니다<br>
값은 추가할 좌석 수가 아니라 구매가 끝난 뒤 구독이 가질 전체 좌석 수입니다.

8석짜리 구독에 4석을 더하려면 12를 넘깁니다<br>
App Store에서는 한 번에 최대 100석까지 살 수 있고, 구매는 iOS·iPadOS·macOS에서 됩니다.

![구매 흐름 — supportsMultiSeatPurchase 확인부터 seats(_:) 구매, 초대 시트와 오류 두 갈래](images/05/05-3-purchase-flow.png)

구매가 성공하면 그룹 구매자에게 트랜잭션 하나가 전달됩니다<br>
`purchasedQuantity`가 좌석 수이고, `multiSeatInfo`에 가격 구간과 초대 방식(`invitationManagement`)이 담깁니다.

실패는 두 갈래를 먼저 처리해 두면 좋습니다<br>
- `.multiSeatPurchaseDisabled` : 구독이 다중 좌석을 허용하지 않을 때 (iOS 27.3+)
- `.seatReductionNotAllowed` : 현재 좌석 수보다 적게 요청했을 때. 줄이기는 그룹 구매자가 구독 설정에서만 할 수 있습니다

Apple 호스팅 초대에서는 구매 직후 시스템이 초대 시트를 띄웁니다<br>
시트를 나중에 직접 띄우려면 `.multiSeatInvitationSheetSuppressed(true)`를 함께 넘깁니다<br>
그리고 `multiSeatInvitationSheet(isPresented:subscriptionGroupID:onCompletion:)`로 시트를 엽니다 (iOS 27.3+).

처음 초대를 보낸 뒤에도 좌석이 남아 있으면 다시 초대할 수 있습니다<br>
`showManageSubscriptions(in:subscriptionGroupID:)`로 구독 설정을 열어 주면 됩니다.

구독 오퍼도 단체 구매에 쓸 수 있습니다<br>
무료 체험·선불·후불 같은 모든 결제 모드의 오퍼가 모든 좌석에 적용되고, 오퍼 코드는 쓸 수 없습니다<br>
볼륨 할인 가격이 오퍼보다 하루 단가가 낮은 좌석은 오퍼 대상에서 빠집니다.

개인 구독의 도입 오퍼를 단체 구매에는 빼고 싶다면<br>
`introductoryOfferEligibility(compactJWS:)` 구매 옵션을 쓰거나<br>
`subscriptionIntroductoryOffer(applyOffer:compactJWS:)` 수정자로 자격을 지정합니다.

> ### App Store Connect — 기본값이 켜져 있다

다중 좌석 구매는 구독마다 붙는 설정이고, 별도 상품을 만들지 않습니다<br>
새 구독은 기본으로 허용됩니다<br>
기존 구독은 앱이 StoreKit 2를 쓰지 않거나 Family Sharing이 켜져 있으면 기본이 꺼짐으로 되어 있습니다 (App Store Connect 도움말).

바꾸는 경로는 이렇습니다<br>
- Apps → Monetization → Subscriptions → 구독 선택 → Purchase Options → Edit
- "Can a customer purchase multiple seats for this subscription?"에서 Yes 또는 No 선택
- "Where can a customer purchase this subscription?"에서 판매 채널을 고릅니다
- 판매 채널 : App Store · Apple Business · Apple School Manager
- 권한은 Account Holder, Admin, App Manager 중 하나가 있어야 합니다

| 설정 | 의미 |
| --- | --- |
| 다중 좌석 허용 | 고객이 여러 좌석을 살 수 있습니다. Apple Business·Apple School Manager 판매에 필요합니다 |
| Apple Business·Apple School Manager | 다중 좌석만 파는 채널입니다. 승인된 구독에서 이 채널은 빼는 것이 Account Holder 권한입니다 |
| Family Sharing과 함께 켜면 | 그룹 구매자만 가족과 공유할 수 있고, 나머지 좌석은 개인용입니다 |

허용을 끄면 새 고객은 여러 좌석을 살 수 없고, 구독은 Apple Business와 Apple School Manager에서 빠집니다<br>
이미 사 둔 고객은 그룹 구매자가 취소할 때까지 갱신을 이어 가고, 새 좌석을 더할 수는 없어도 줄이는 것은 할 수 있습니다.

Family Sharing을 한 번 켜면 다시 끌 수 없습니다<br>
둘을 함께 켤 때는 이 점을 확인해 두시면 좋습니다.

커스텀 앱(custom app)의 구독은 이 설정을 바꿀 수 없습니다<br>
Apple Business와 Apple School Manager에 자동으로 올라가고, 다중 좌석을 끌 수 없습니다.

> ### 초대 방식이 두 갈래 — Apple 호스팅과 개발자 호스팅

초대를 누가 처리하는지는 App Store Connect에서 앱 단위로 고르고, 그 뒤에 사는 구독부터 적용됩니다<br>
설정을 바꿔도 기존 그룹은 원래 방식을 유지하므로, 트랜잭션의 `multiSeatInfo`에서 `invitationManagement`를 읽어 구분합니다.

![초대 방식 비교 — Apple 호스팅과 개발자 호스팅의 차이와 공통 규칙](images/05/05-4-invitation-models.png)

Apple 호스팅(기본)은 초대 시트와 수락 흐름을 시스템이 제공합니다<br>
그룹 구매자가 구독 설정에서 멤버를 관리하고, 초대받은 사람은 같은 스토어프론트의 Apple Account와 Apple 기기에서 수락합니다.

수락한 멤버는 자기 트랜잭션을 받습니다<br>
`ownershipType`이 `.assigned`이고, 일반 구독과 같은 방법으로 접근 권한을 줍니다.

개발자 호스팅은 초대 흐름과 좌석 기록을 앱과 서버가 관리합니다<br>
어느 플랫폼·스토어프론트에서도 수락할 수 있는 대신, 초대 멤버는 App Store 트랜잭션을 받지 않아서 서버가 기준이 됩니다.

서버가 지켜야 할 의무가 둘 붙습니다<br>
하나는 App Store의 좌석 기록을 App Store Server API의 좌석 관리 엔드포인트로 최신 상태로 유지하는 일입니다<br>
엔드포인트는 Get Seat Info·Claim Seat·Associate Seat·Unclaim Seat입니다<br>
다른 하나는 연령에 맞는 사용자만 들이는 일로, 최소선은 DeclaredAgeRange API 요청입니다.

Apple의 보호자 통제도 함께 붙습니다<br>
초대받은 멤버의 계정에 Ask to Buy가 켜져 있으면 부모·보호자에게 계속 쓸지를 묻고, 거부하면 그 계정의 접근을 회수합니다.

멤버는 언제든 그룹을 떠날 수 있고, 좌석은 다시 비어 다른 사람을 초대할 수 있습니다<br>
환불이 아니므로 그룹 구매자의 결제는 그대로입니다.

> ### 접근 권한은 각자의 트랜잭션으로 판단한다

좌석이 있으면 접근 권한이 있다고 보는 대신, 사람마다 자기 트랜잭션을 봅니다<br>
`currentEntitlements`에서 검증되고 취소되지 않은 트랜잭션이 만료 전이면 접근을 줍니다<br>
`ownershipType`이 `.assigned`인 트랜잭션도 포함합니다.

| 좌석을 받은 사람 | 받는 것 | ownershipType |
| --- | --- | --- |
| 그룹 구매자 | 구매 트랜잭션 | `.purchased` |
| Apple 호스팅 초대 멤버 | 자기 트랜잭션 | `.assigned` |
| 조직에서 좌석을 배정받은 사람 | 자기 트랜잭션 | `.assigned` |
| 개발자 호스팅 초대 멤버 | App Store 트랜잭션 없음 | 서버의 좌석 기록으로 판단 |

배정된 트랜잭션은 각자 자기 `originalID`를 가지고, 초대 멤버의 트랜잭션에는 `appAccountToken`이 복사되지 않습니다<br>
멤버가 제거되면 `revocationType`이 `.assignmentRevocation`이 되고, 그룹 구독이 끝나면 초대 멤버의 접근도 함께 끝납니다.

배정된 트랜잭션을 받지 않는 App Store Server API 엔드포인트도 있습니다<br>
소비 정보 전송(Send Consumption Information), 계정 토큰 설정(Set App Account Token)<br>
갱신일 연장(Extend a Subscription Renewal Date)입니다<br>
이 셋을 부르기 전에 ownership type을 확인하는 편이 좋습니다.

그룹을 화면에 보여 주는 앱이라면 멤버 조회를 따로 씁니다<br>
서버에서 Get Customer Groups로 고객의 그룹을 찾고, Get Group Members로 멤버의 `appTransactionId`를 읽습니다.

다만 그룹 멤버라는 사실 자체가 접근 권한을 뜻하지는 않습니다<br>
공유 폴더나 팀 이름처럼 그룹이 함께 쓰는 경험이 있을 때만 조회하고, 구매자가 공유를 거부해도 앱이 동작하도록 설계합니다.

Group visibility 공유는 구매자가 정합니다<br>
`multiSeatDataSharingConsentEligibility`가 `.eligible`일 때만 요청 버튼을 보여 줍니다<br>
`multiSeatDataSharingConsentSheet(isPresented:subscriptionGroupID:onCompletion:)`를 띄울 때는 매번 다시 확인합니다<br>
확인 없이 띄우면 `StoreKitError.unsupported`가 납니다.

alreadyConsented·noOwnedActiveSubscription·notAppleManaged는 요청하면 안 되는 이유를 알려 주는 값입니다<br>
이미 답했거나, 구매자가 아니거나, 개발자 호스팅을 쓰는 경우입니다.

> ### 구매 뒤 좌석이 바뀌면 — 서버 알림 9가지

구매가 끝난 뒤에도 좌석은 바뀝니다<br>
그룹 구매자가 좌석을 더하거나 줄이고, 멤버가 나가고, 환불이 나면서 트랜잭션과 App Store Server Notifications가 서버로 옵니다.

서버에서는 두 가지를 나눠 봅니다<br>
그룹의 좌석과 가격은 그룹 구매자의 트랜잭션이 기록하고, 각 사람의 접근은 그 사람의 트랜잭션(개발자 호스팅은 서버의 좌석 기록)이 기록합니다.

| StoreKit | App Store Server API | 의미 |
| --- | --- | --- |
| `purchasedQuantity` | `quantity` | 트랜잭션이 덮는 좌석 수 |
| `priceTiers` | `multiSeatInfo.priceTiers` | 가격별로 산 좌석 |
| `revokedSeatQuantity` | `multiSeatInfo.revokedSeatQuantity` | 환불로 빠진 좌석 |
| `renewalQuantity` | `renewalQuantity` | 다음 갱신 때의 좌석 수 |
| `renewalPriceTiers` | `multiSeatInfo.renewalPriceTiers` | 다음 갱신 때의 좌석과 가격 |

![좌석 변동 6가지 — 좌석 추가·감축·갱신·멤버 제거·좌석 환불·만료와 서버 알림](images/05/05-5-lifecycle.png)

좌석을 더하면 남은 기간만큼 일할 계산해 지금 과금합니다<br>
새 트랜잭션이 생기고, 이 기간의 기존 트랜잭션도 `seatAddition` 사유를 함께 얻습니다. 기간의 결제 좌석 수는 취소되지 않은 트랜잭션의 수량을 더한 값입니다.

좌석을 줄이는 것은 그룹 구매자만 구독 설정에서 할 수 있고, 다음 갱신부터 적용됩니다<br>
앱은 좌석을 줄일 수 없으니 `showManageSubscriptions(in:)`로 구독 설정을 열어 주는 정도로 충분합니다.

| 이벤트 | 알림 | 서버에서 할 일 |
| --- | --- | --- |
| 좌석 추가 | `DID_CHANGE_RENEWAL_PREF` / `INCREASE_QUANTITY` | 이 기간 트랜잭션의 수량을 다시 합쳐 결제 좌석 계산 |
| 다음 갱신 크기 변경 | `DID_CHANGE_RENEWAL_PREF` / `DECREASE_QUANTITY` | `renewalQuantity`를 읽고 멤버 수와 비교 |
| 갱신 | `DID_RENEW` | 전체 좌석을 덮는 트랜잭션 하나를 기대 |
| 초대 수락 (Apple 호스팅) | `SUBSCRIBED` / `INITIAL_BUY` 또는 `RESUBSCRIBE` | 멤버의 트랜잭션으로 접근 부여 |
| 멤버 접근 종료 | `REVOKE` | 그 멤버의 접근 회수 |
| 좌석 환불 | `REFUND` / `SEATS` | 결제 좌석 수를 줄이고 환불이 뺀 멤버만 회수 |
| 구매 환불 | `REFUND` | 기간의 트랜잭션이 모두 취소되면 접근 회수 |
| 미사용 좌석 회수 (개발자 호스팅) | `UNCLAIM_SEATS` | 해당 좌석의 접근 회수 |
| 자동 갱신 중지·만료 | `DID_CHANGE_RENEWAL_STATUS` / `AUTO_RENEW_DISABLED`, `EXPIRED` | 기간 끝까지 유지하거나 그룹 전체 회수 |

갱신 때는 이전 기간의 트랜잭션을 보고 다음 기간을 예측하지 않습니다<br>
갱신은 전체 갱신 좌석을 덮는 트랜잭션 하나로 오고, `DID_RENEW` 알림과 함께 도착합니다.

멤버를 제거하거나 멤버가 나가면 즉시 적용됩니다<br>
`revocationType`이 `.assignmentRevocation`이 되고 `REVOKE` 알림이 오며, 그 좌석은 다시 비어 다른 사람을 초대할 수 있습니다.

좌석 환불은 `REFUND`의 `SEATS` 서브타입으로 옵니다<br>
결제 좌석 수를 줄이고, 환불로 빠진 멤버만 접근을 회수합니다. 구매 전체가 환불되면 기간의 모든 트랜잭션이 취소돼야 그룹 전체 접근이 끝납니다.

개발자 호스팅에서는 Claim Seat에 `requestIdentifier`를 함께 보냅니다<br>
재시도가 두 번째 좌석을 차지하지 않게 하려는 것이고, 응답의 `seatClaimId`는 멤버 기록에 남겨 둡니다.

> ### 샌드박스에서 좌석을 바꿔 본다

샌드박스에서는 App Store Connect 설정과 관계없이 구독이 항상 다중 좌석을 허용합니다<br>
그래서 운영에서 꺼 둔 구독도 샌드박스에서는 단체 구매 흐름을 시험할 수 있습니다.

초대 방식은 Sandbox Apple Account마다 따로 정합니다<br>
설정 → Developer → Sandbox Apple Account → Manage → Account Settings → Group Subscriptions에서 고릅니다<br>
"Invitations Provided by Apple" 또는 "Invitations Provided by Developer"이고, 기본은 Apple 호스팅입니다.

Sandbox Apple Account는 초대 링크를 수락하지 못합니다<br>
Apple 호스팅 그룹에 멤버를 넣으려면 그룹 구매자의 샌드박스 설정에서 멤버 계정 이메일을 직접 추가합니다.

TestFlight 빌드도 샌드박스에서 돕니다<br>
자기 Apple Account로 사는 테스터는 Apple 호스팅 기본값만 쓸 수 있고, 개발자 호스팅을 시험하려면 Sandbox Apple Account로 로그인합니다.

확인할 순서는 이렇게 잡아 보시면 됩니다<br>
- 그룹 구매자 계정으로 `seats(_:)` 구매 → `purchasedQuantity`와 가격 구간 합계 확인
- 다른 계정으로 같은 구독 1석 구매 → 일반 구독으로 처리되는지 확인
- Apple 호스팅 초대 시트가 뜨는지, `multiSeatInvitationSheetSuppressed(true)`면 안 뜨는지 확인
- 멤버 추가·제거·탈퇴 → `assigned` 트랜잭션과 `assignmentRevocation`·`REVOKE` 확인
- 좌석 추가(일할 과금)와 감축(다음 갱신) → `INCREASE_QUANTITY`·`DECREASE_QUANTITY` 확인
- 개발자 호스팅은 `https://api.storekit-sandbox.apple.com`의 Get Seat Info·Claim Seat·Associate Seat·Unclaim Seat로 확인

> ### 지금 확인할 것 — 체크리스트

![구독 단체 구매 적용 체크리스트 12항목](images/05/05-6-checklist.png)

연말 연휴 전에 확인해 둘 항목은 아래 열두 가지입니다.

- 구독이 StoreKit 2 기반인가
- App Store Connect의 기존 구독이 다중 좌석을 허용하고 있는가 (StoreKit 2를 안 쓰는 앱이나 Family Sharing이 켜져 있으면 기본 꺼짐)
- App Store · Apple Business · Apple School Manager 중 어디서 팔 것인가
- Purchase Options를 편집할 Account Holder·Admin·App Manager 권한이 있는가
- 가격 모델을 균일가로 할지 볼륨 할인(최대 5단계)으로 할지 정했는가
- `supportsMultiSeatPurchase`와 `pricingTerms`의 `.seatBased`를 읽는가
- 총액을 구간별로 계산해 `priceFormatStyle`로 보여 주는가
- `seats(_:)`에 구매 후 총 좌석 수를 넘기는가 (최대 100석)
- Apple 호스팅과 개발자 호스팅 중 무엇을 쓸지 정하고 `invitationManagement`를 읽는가
- `currentEntitlements`에서 `.assigned` 트랜잭션도 접근으로 처리하는가
- 서버에서 위의 아홉 알림을 처리하는가
- 샌드박스에서 초대 모델·좌석 변경·환불을 한 번씩 돌려 봤는가

> ### 정리

12월 14일 공지의 새 기능은 구독 상품에 좌석이라는 단위를 붙이는 것입니다<br>
새 상품 유형 없이 같은 상품 ID로 팔고, 그룹 구매자는 좌석을 전부 결제하고 초대로 사람을 채웁니다.

앱 쪽에서 먼저 볼 것은 세 가지입니다<br>
가격 조건(`.seatBased`)과 구매 옵션(`.seats(_:)`), 그리고 초대 방식(`invitationManagement`)입니다.

구매가 끝난 뒤에는 그룹의 좌석 수와 각 사람의 접근을 나눠 봅니다<br>
그룹 구매자의 트랜잭션은 좌석과 가격을, 멤버의 `.assigned` 트랜잭션은 그 사람의 접근을 기록합니다.

작성자의 경우 StoreKit 문서를 읽을 때 상품(Product) 쪽과 트랜잭션(Transaction) 쪽을 나눠 적어 둡니다<br>
이번 기능은 두 쪽에 새 값이 함께 들어와서, 상품 조회 코드와 서버 알림 처리를 같이 봐야 전체가 잡힙니다.

<br><br>

> #### 🤖 실무에 바로 쓰는 AI 프롬프트

- 대괄호 항목만 프로젝트에 맞게 바꿔 붙여 넣으면 됩니다
- 출력은 초안입니다. 아래 검수 포인트를 한 번씩 확인하는 편이 좋습니다

```
너는 iOS 앱의 StoreKit 2 구독을 다중 좌석(Group Purchases)으로 확장하는 개발자다.
아래 앱 정보를 읽고, 필요한 설정·코드·서버 처리를 정리해라.

[구독 상품] 예: Pro 월 구독 · 단일 상품 ID · 현재는 개인 구독만 판매
[최소 iOS 버전] 예: iOS 27.0
[현재 Xcode] 예: Xcode 27.3
[가격 모델] 예: 좌석 균일가 · 또는 볼륨 할인 3단계
[초대 방식] 예: Apple 호스팅 / 개발자 호스팅
[서버 알림 수신] 예: App Store Server Notifications V2 수신 중
[팀·그룹 기능] 예: 없음 / 공유 폴더 있음

출력 형식
1) App Store Connect 체크: 다중 좌석 허용 · 판매 채널 · Family Sharing 영향
2) 가격 표시 로직: supportsMultiSeatPurchase 확인, .seatBased 가격 구간 읽기, 총액 계산식
3) 구매 코드: purchase(options: [.seats(n)])와 오류 두 갈래 처리
4) 접근 권한 코드: currentEntitlements에서 .purchased·.assigned 처리
5) 서버 알림 9가지: 알림 / 서브타입 / 처리 동작 표
6) 샌드박스 테스트 순서: 계정 준비 → 초대 모델 선택 → 좌석 변경 → 환불

조건
- 총액을 계산하는 API는 없다는 전제로, 구간별 곱셈과 덧셈을 코드에 직접 쓴다.
- seats(_:)에는 추가할 좌석 수가 아닌 구매 후 총 좌석 수를 넘긴다.
- Apple 문서에 없는 API 이름·정책 값을 지어내지 말고 '확인 필요'로 남긴다.
- 초대 방식에 따라 멤버가 트랜잭션을 받는지 여부가 다르다는 점을 표시한다.
```

AI 결과물 검수 포인트

- 좌석을 추가할 때 "더할 좌석 수"를 `seats(_:)`에 넘기는 답이 흔합니다. 구매 후 총 좌석 수인지 확인합니다
- 멤버 접근을 그룹 구매자의 트랜잭션으로 판단하는 답이 있습니다. 각자의 트랜잭션(`.assigned`)으로 판단하는지 봅니다
- 좌석 감축을 앱에서 처리하도록 쓰는 답은 정확하지 않습니다. 구매자만 구독 설정에서, 다음 갱신부터 적용합니다
- 개발자 호스팅에서 멤버에게 App Store 트랜잭션이 온다고 쓴 답이 있습니다. 서버의 좌석 기록이 기준입니다

<br><br>

> #### 참고 출처

-   Apple Developer News — Scale your subscriptions with Group Purchases (2026-12-14) : https://developer.apple.com/news/scale-subscriptions-with-group-purchases
-   Apple Developer Documentation — Supporting multiseat purchases in your app : https://developer.apple.com/documentation/storekit/supporting-multiseat-purchases-in-your-app
-   Apple Developer Documentation — Managing the life cycle of multiseat subscriptions : https://developer.apple.com/documentation/storekit/managing-the-life-cycle-of-multiseat-subscriptions
-   Apple Developer Documentation — Testing multiseat subscriptions : https://developer.apple.com/documentation/storekit/testing-multiseat-subscriptions
-   Apple Developer Documentation — Hosting group invitations in your app : https://developer.apple.com/documentation/storekit/hosting-group-invitations-in-your-app
-   Apple Developer Documentation — Product.PurchaseOption.seats(_:) : https://developer.apple.com/documentation/storekit/product/purchaseoption/seats(_:)
-   App Store Connect Help — Manage purchase options for an auto-renewable subscription : https://developer.apple.com/help/app-store-connect/manage-subscriptions/manage-purchase-options-for-auto-renewable-subscriptions
-   Apple Developer — WWDC26 Session 391, Offer subscriptions to groups and organizations (2026-06-08) : https://developer.apple.com/videos/play/wwdc2026/391/

<br><br>

> #### 이어지는 글

-   Xcode 27.3 업데이트는 [Xcode 27.3 GitHub Copilot과 .aea 전환 주의점](https://smkdir.tistory.com/50)에 정리해 두었습니다
-   iOS 27.3의 Siri AI ToolIntent와 App Shortcuts 전환은 [iOS 27.3 ToolIntent와 App Shortcuts 주의점](https://smkdir.tistory.com/48)에 정리해 두었습니다
-   연령 확인과 DeclaredAgeRange API는 iOS 실무 노트 04편 원고(저장소 `iOS/실무/`, 발행 대기)에 있습니다
-   배포 전 체크리스트는 [기획 12편 - QA·TC·배포 체크리스트](https://smkdir.tistory.com/25)에 있습니다

<br><br>

> ##### 본 블로그 글은 작성자의 기준에서 작성된 내용이며 참고용으로만 이용해주세요
