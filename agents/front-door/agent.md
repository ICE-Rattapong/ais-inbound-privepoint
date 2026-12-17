# AIS_PnP_Front_Door

Status: Local ABL synchronized with the Artemis v0.4.0 working draft, not published or deployed. The common return-to-Front-Door flow remains unverified. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 1, 2, 9 and 11.

## Local Text topic switching

The local Text routes to all three specialists are configured to return the latest customer message on a switch. Replay routes do not rely on the previous intent category or pass a verified number. The earlier parcel-to-LINE Sticker trial verified one path using a narrower draft. The combined draft compiled, but the first Points-to-Info switch did not show Front Door resuming and returned a generic error. See [Routing](./routing.md) for the trial results and acceptance cases.

## Purpose and routing

The intended topology has five agents: Front Door, Points Account, Rewards & Privileges, Problems and OTP. The supervisor routes to the three domain specialists with full history. The local Text handoffs expect a return; Voice handoffs do not. OTP remains a shared specialist.

- Human-agent requests and points problems go to `AIS_PnP_Problems`.
- Rewards requests containing the SOP's parcel or delivery keywords go to `AIS_PnP_Problems`.
- Product information, rewards and privileges requests go to `AIS_PnP_Rewards_Privileges`. This includes the former Product Information categories.
- Greetings, balance, registration, and all other requests go to `AIS_PnP_Points_Account`.
- An inability to check points is problem 4, even without the USSD code; problem intent takes priority over balance mentions.
- The legacy Product Information and Register Point agents still exist, but the current Front Door draft has no direct handoff to either.

## Constraints and dependencies

- Support Thai and English, chat and voice. Copy the channel fields defined in section 2 at session start; `channel_caller_ani` is read-only.
- Front Door idle timeout: 120 seconds.
- Actual Chat and Voice channel mappings and transfer behavior remain TBD. The draft gate allows `web_debug`, `chat`, `voice`, `voice_gateway` and `telephony`; do not assume these values are trustworthy or complete.
- The all-route unknown-channel safe stop remains unverified. A CLI registration test asked for the channel, but its actual channel and handoff trace were not established.

## Historical v0.6.0 test observations

Studio tests routed Thai and English registration and a balance request to Points Account, a LINE Sticker request and Food Delivery request to Rewards, and an undelivered parcel to Problems. No OTP or registration was submitted. A Thai request to transfer points instead routed to Points Account and received a generic scope response. A registration-conditions question routed to Rewards instead of Points Account. Routing is not yet reliable. Voice and end-to-end flows remain unverified.

## Historical v0.5.0 working draft

The working draft was updated and compiled on 2026-12-14, not published or deployed. It adds a Register Point handoff and a provisional channel gate on all handoffs. Actual Chat and Voice channel mappings are TBD; Studio was observed using `session.channel = "web_debug"`. Unknown-channel safe-stop behavior with the all-route gate has not yet been verified. Do not deploy this draft.

Studio tests through Front Door routed a Food Delivery request to Product Information, a missing-delivery request to Problems, and Thai and English registration requests to Register Point. The registration agent asked for a number; an invalid-number follow-up was rejected. No OTP or registration was submitted.
## v0.4.0 routing (applied to the platform 2026-12-11, not deployed)

- New intent `product_information_request` → `AIS_PnP_Product_Information`.
- The supervisor routes by reasoning ("Deterministic Intent Routing Deferred To Reasoning"). The LLM may still pick the Rewards_Privileges handoff for these questions. For that case:
  - A `rewards_privileges_request` that contains an Info category keyword (food, grab, line man, sticker, package, entertain, lucky, appliance, premium delivery, points transfer, plus the Thai equivalents) goes to Info.
  - The Rewards_Privileges condition excludes those keywords.
- Bug fixed: the SOP parcel regex contains `deliver`, which matched "Food Delivery". Rewards was blocked, and the runtime fell back to Problems.
  - The Info route uses a strict parcel regex without `deliver` or `จัดส่ง`: parcel, tracking, พัสดุ, ตีกลับ, ชำรุด, ยังไม่ได้รับ, not received.
  - The SOP-wide regex still applies to other rewards requests.
- The Info keyword list is a routing aid, not an SOP rule. It needs business review.

| Message | Routed to | Result |
| --- | --- | --- |
| ส่วนลด Food Delivery มีอะไรบ้างคะ | Product_Information | PASS. v0.4.0 first build went to Problems. |
| แลกสติกเกอร์ LINE ใช้กี่คะแนนคะ | Product_Information | PASS. One run answered in English (intermittent). |
| มีแพ็กเกจ AIS อะไรให้แลกบ้างคะ | Product_Information | PASS |
| สั่งตู้เย็นแลกพอยท์ไปแล้ว ยังไม่ได้รับพัสดุค่ะ | Problems | PASS |
| อยากเช็คคะแนนค่ะ | Points_Account | PASS |
| ขอคุยกับเจ้าหน้าที่ค่ะ | Problems (handover to staff by chat) | PASS |
