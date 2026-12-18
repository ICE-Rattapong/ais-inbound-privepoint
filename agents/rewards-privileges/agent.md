# AIS_PnP_Rewards_Privileges

Status: v0.2.0 working draft, updated and compiled in Artemis with warnings, not published or deployed. Points-transfer clarification remains broken. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 6, 8, 9 and 11.

On 2026-12-18, the local prototype was adjusted for shared language and wording guidance, distinguishable campaign choices and follow-up selections. Its prompt instructs the model to save displayed choices and uniquely match a refreshed campaign before using a selection; the compiler reports no visible population source for the new field. These changes have not been updated to Artemis or runtime-tested; see the [acceptance cases](tests/lucky_draw_language_and_choices.md). Shared rules are in [SOP section 1.1](../sop/Point_and_Prive_SOP.md#11-common-customer-facing-language-and-wording); they have not been applied to all agents.

The local ABL has been synchronized with the current Artemis draft, including the newer SMS handling. The common return-to-Front-Door flow remains unverified. An earlier update to hand membership, eligibility, business-condition and T&C questions to Points Account was compiled but not verified in the existing Studio session.

ABL: [AIS_PnP_Rewards_Privileges.agent.abl](abl/workflows/AIS_PnP_Rewards_Privileges.agent.abl).

## Responsibilities

- Handle campaign, privilege, programme-rule and points-transfer information in the customer's language.
- Includes the former Product Information categories. For AIS Package, Premium Delivery, Entertainment, Food Delivery and Lucky Draw, use the campaign-list API; use the knowledge base for deeplinks and Food fallback. Other topics use the knowledge base. Show only offers supported by returned information.
- A request to redeem an API campaign is handed to Points Account for OTP, confirmation and redemption. This is a user-approved deviation from SOP 8.5; Rewards does not redeem directly.
- The FLOW implements wrap-up, an activity-log call, and gated information-link SMS for Food Delivery, LINE Sticker, electric appliances and Lucky Draw. Lucky Draw SMS additionally requires campaign-list status `20000`. These newer SMS paths require runtime verification.
- The local Text routing draft separates clarification from final-answer wrap-up and returns a new Points Account or Problems clarification reply to Front Door. New wrap-up questions also return after the existing SMS and activity-log steps. See [routing acceptance cases](../front-door/routing.md); these changes are not Studio-verified.

## Dependencies and open items

Confirm the activity-log asset number, production channel values, SMS availability and sequence, and Rewards idle timeout. Replace mock KB data and STG links before production. Remove the Points Account OTP test bypass before production. Compiler warnings, including tool signature differences and the reply-classification step's input ownership, still require review. In the latest temporary routing trial, an initial general rewards question reached Rewards but was then handed to Points and ultimately produced a generic error; the requested topic-switch test was not reached.

## Studio test observations

| Date | Scenario | Observation |
| --- | --- | --- |
| 2026-12-11 | AIS Package and redeem request | Package list displayed; redeem request reached the Points Account number question. Redemption was not completed in this test. |
| 2026-12-14 | LINE Sticker, then no more help | Mock KB details, STG deeplink and wrap-up displayed; the activity-log tool returned OK. |
| 2026-12-14 | Grab, then more help | Mock Grab details and deeplink displayed; the offer to help again appeared. |
| 2026-12-14 | Points transfer | Direction and partner were requested and the Bangchak outbound link was shown, but wrap-up was asked during clarification and missing after the final answer. |
| 2026-12-14 | LINE Sticker in English, then points balance in Thai | English information displayed; the subsequent Thai balance request reached the Points Account number question. |
| 2026-12-14 | Undelivered reward | Reached the Problems number question. |
| 2026-12-14 | Refrigerator not in mock KB | Correctly reported no matching item and displayed alternatives, but did not enter wrap-up. |
| 2026-12-14 | Food Delivery through Front Door | Campaign API and KB were called; a retest displayed a list, STG deeplink and wrap-up. Offer relevance and language consistency still need review. An earlier check read only paragraphs and could not establish whether list items were displayed. |
| 2026-12-17 | Loyalty History in Studio Text (Thai `f06a4c4f`, English `8e29653a`) | Each reply rendered one clickable myAIS label (`คลิก` / `Click`) with the unchanged STG destination. No phone number, OTP, or transaction confirmation was entered. |
| 2026-12-14 | English AIS Points transfer to Bangchak | Returned the outbound STG link and wrap-up. |
| 2026-12-14 | Transfer from a bank, partner unspecified | Routed to Rewards, but `rw_answer` ended with consecutive empty model responses rather than asking for the partner. |
| 2026-12-14 | Registration conditions through Front Door | Incorrectly routed to Rewards. The raw response included `*550*2#`, but the Studio-rendered text displayed `5502#`; markdown rendering of USSD codes needs correction and retesting. |

After the FLOW instructions were updated and compiled, a refrigerator retest included wrap-up but listed categories instead of the available appliance items. Two new points-transfer sessions returned an empty-model-response error instead of a clarification. Both cases remain open.

## Product information (UC003, UC006, UC007)

The former [Product Information agent](../product-information/agent.md) remains on the platform as a legacy agent, but Front Door v0.6.0 routes its topics to Rewards. Consolidation is not yet validated across all categories, clarification and redeem handoffs.
