# AIS_Points_Registration_101 (test version 0.7.0)

## Parallel Register Point work

The P2P reference project was inspected read-only: it separates an inbound supervisor, chat and voice routers, channel specialists, and channel fallbacks. The parallel Register Point structure is not connected to the existing Front Door.

[AIS_PnP_Register_Point.agent.abl](./abl/workflows/AIS_PnP_Register_Point.agent.abl) is an isolated draft derived from the test flow below. It removes customer-visible test markers and includes a disabled-by-default OTP bypass for controlled testing. It was updated and compiled in Artemis on 2026-12-14 with warnings, but is not connected to the entry agent. Studio tests with invalid input returned the expected Thai and English error messages, including switching back to Thai. The initial standalone prompt was Thai even when the Studio language was set to English; this remains open. English on the initial handoff has not been tested.

In a new Studio session with the approved test number and bypass temporarily enabled, the trace showed `test_bypass`, followed by the points API returning `20000`; the agent reported an existing membership. No actual OTP verification or registration was performed. The trace also reported evaluation errors in the expiry-date expressions, so expiry output remains unverified. A non-allowlisted number was not tested because that could send a real OTP.

After testing, `REG_TEST_OTP_BYPASS_ENABLED` was set to `false` and the temporary plaintext `REG_TEST_OTP_BYPASS_NUMBERS` allowlist was deleted. The original test agent uses that same allowlist without the additional enable flag; re-adding it can enable bypass there too. Both the bypass and its configuration must be removed before production. A number match is not proof of ownership.

Chat/voice routing, spoken-number input, fallback and return-to-router behavior are not yet implemented or verified. The real OTP and registration branches have not been retested in the isolated agent. Unknown channels must not be guessed. The original test agent below is unchanged.

On 2026-12-14, the first Front Door handoff test incorrectly treated the initial registration request as a phone number. The registration agent was updated and compiled to distinguish that initial message from subsequent invalid input. A Thai Studio handoff now asks for a number and rejects `123`; an English request asks for a number in English. No OTP or registration was submitted in these tests.

Front Door v0.6.0 routes registration to Points Account, not this isolated agent. It has a provisional channel gate on all routes. Studio identifies its channel as `web_debug`; actual Chat and Voice mappings are still unconfirmed. An earlier gate on the registration route alone allowed fallback to Points Account when the channel was unavailable. The all-route gate has not yet been verified for an unknown channel. Do not publish or deploy this draft until channel mappings and safe-stop behavior are validated.

Standalone agent for testing SOP §4 (Registering for AIS Points) before it is joined to the main flow (Front Door → Points_Account).

- ABL: [AIS_Points_Registration_101.agent.abl](./abl/workflows/AIS_Points_Registration_101.agent.abl)
- Test cases: [registration_test_cases.md](./tests/registration_test_cases.md)

## Flow
Follows the business flow diagram (registration branch) shared on 2026-12-09.

1. Ask "สนใจสมัครสมาชิก AIS Points ไหมคะ กรุณาแจ้งหมายเลขโทรศัพท์ 10 หลักที่ต้องการสมัครค่ะ" (`reg_ask_mobile`). 66-prefixed numbers are converted to 0; re-ask when invalid.
2. Owner verification by OTP (added in v0.5.0, replaces the v0.2.0 "is this your number?" question): handoff to `AIS_Pnp_OTP_Agent` (`silent_delegate`, passes `otp_mobile` and `conv_lang`, same pattern as Points_Account). Success requires `otp_verified_mobile == otp_mobile` and `otp_verified_at` set.
   - Success → step 3.
   - Fail (wrong code 3 times, send failure, verification unavailable …) → `reg_otp_failed`: "register yourself in the myAIS app or with *550#" (iKM KB text and myAIS deeplink TBD) → wrap-up. This text is sent in the same message as the wrap-up question (`reg_lead`), because a separate message in the turn that returns from the OTP agent was shown twice.
3. `nlp_px_pointpriv__getcustomerpointslistlegacyapi` (mobileNo, transId `PRF-yymmdd-HHmmss000`):
   - 20000 → already a member: balance and, when `pointsBucket[0]` exists, the nearest expiry → wrap-up.
   - 20012 / 20021 → Check Customer Profile (step 4). The diagram shows only 20012; 20021 is kept per the SOP (decided 2026-12-09).
   - Other / call failure → service unavailable with the myAIS suggestion → wrap-up.
4. Check Customer Profile runs **before the registration question** (changed in v0.4.0; the diagram asks first, but the user chose on 2026-12-09 to ask only numbers that can register): `atn_px_pointpriv__getsubscriptionprofilebymobileorsim` (channel/username `IVRACC`, mobileNo 0-prefixed, correlationId = session id). Only `subscriptionState` and `ds3customerCategory` are kept; the raw profile is cleared.
   | Profile result | Outcome |
   | --- | --- |
   | Call failure, or a code that is neither 20000 nor 4xxxx, or empty state/category | Service unavailable, suggest myAIS (`profile_error`) |
   | resultCode 4xxxx (seen: `40401` "Data not found") | Not an AIS number, invite to join AIS (`non_ais`) |
   | `subscriptionState` not Active | Number not in service (`not_in_service`) |
   | `ds3customerCategory` not `residential` (seen: `business`) | Corporate number (`corporate`). KB content TBD |
   | Active + residential | "would you like to register?" (step 5) |
5. Consent reply (fixed rules, negative words checked first). No, or unclear twice → declined → wrap-up. Yes → step 6.
6. `nlp_px_pointpriv__redeemprivilegelegacyapi` (shortcode `*550#`, transactionID `RDP-yymmdd-HHmmss000`, msisdn 0-prefixed). 20000 → "registration in progress, please wait for the confirmation SMS" (the SMS is sent by the NLP side); anything else → service unavailable.
7. Wrap-up "มีอะไรให้ช่วยเพิ่มเติมไหมคะ":
   - Accept (ขอบคุณ, ไม่มี, พอแล้ว, no thanks …) → survey when `reg_survey_enabled` (off; template TBD) → activity log.
   - Ask more (a question or request) → activity log → in the main flow, return to intent classification. This test agent just ends.
   - Before the wrap-up reply is handled, `reg_sms` sets `reg_sms_status`: `pending_tool` when the outcome is `otp_failed` (the diagram sends the Kore.AI SMS `createSmsIndividual` with the AIS Points link; the tool `srps_px__createsmsindividual` is not on the platform yet), otherwise `none`.
   - Activity log: `im_px_pointpriv__createexternalactivitylogrequest` with the same parameters as Points_Account `log_activity`; `RequestDetailSubTopic` = outcome. A failed call does not stop the flow.

## Messages (v0.6.0)
Customer messages follow the wording of the boxes in the business flow diagram, in Thai and English (same `{{#if lang_th}}` / `{{#if lang_en}}` pattern as Points_Account).
- Language: `conv_lang` from the parent (main flow), then each message the customer types: any Thai character → Thai, Latin letters only → English, digits only → unchanged. `conv_lang` is passed to the OTP agent, so its messages follow too.
- The myAIS link comes from the project config `AIS_POINTS_ACCOUNT_LINK` and is added after "myAIS" only when it is set (TBD, currently empty).

| Diagram box | Thai | English |
| --- | --- | --- |
| Interested? ask number | สนใจสมัครสมาชิก AIS Points ไหมคะ กรุณาแจ้งหมายเลขโทรศัพท์ 10 หลักที่ต้องการสมัครค่ะ | Are you interested in registering for AIS Points? Please tell me the 10-digit mobile number you want to register. |
| OTP fail: register on myAIS / T&C + deeplink | คุณลูกค้าสามารถสมัครสมาชิก AIS Points ได้ด้วยตัวเองผ่านแอป myAIS หรือกด *550# แล้วโทรออกจากเบอร์ที่ต้องการสมัครค่ะ | You can register for AIS Points yourself in the myAIS app or by dialling *550# from the number you want to register. |
| Customer already register points member (balance, latest expiry) | คุณลูกค้าเป็นสมาชิก AIS Points อยู่แล้วค่ะ เบอร์ … มีคะแนน AIS Points คงเหลือ N คะแนน โดย E คะแนนจะหมดอายุวันที่ … ค่ะ | You're already registered with AIS Points. Number … has N AIS Points. E points expire on … |
| Not register points member, want to proceed? | เบอร์ … ยังไม่ได้เป็นสมาชิก AIS Points ต้องการสมัครสมาชิกไหมคะ | Number … is not registered for AIS Points. Would you like to register? |
| Sorry, Service is unavailable … myAIS and myAIS deeplink (points, profile and registration errors) | ขออภัยค่ะ ขณะนี้ระบบไม่สามารถให้บริการได้ กรุณาลองใหม่อีกครั้งภายหลังค่ะ คุณลูกค้าสามารถสมัครสมาชิก AIS Points ได้ทางแอป myAIS ค่ะ | Sorry, the service is unavailable right now. Please try again later. You can register for AIS Points on the myAIS app. |
| Invite customer to join AIS (Non-AIS) | เบอร์ … ไม่ใช่เบอร์ AIS ค่ะ ขอเชิญคุณลูกค้าร่วมเป็นลูกค้า AIS เพื่อสะสมคะแนนและรับสิทธิพิเศษจาก AIS Points ค่ะ | Number … is not an AIS number. We'd like to invite you to join AIS to collect AIS Points and enjoy privileges. |
| Information about how Corporate number can register | เบอร์ … เป็นเบอร์ในนามองค์กรค่ะ (KB text TBD) | Number … is a corporate number. (KB text TBD) |
| Register points member on process, please wait for SMS | ระบบกำลังดำเนินการสมัครสมาชิก AIS Points ให้เบอร์ … ค่ะ กรุณารอรับ SMS ค่ะ | Your AIS Points registration for number … is in process. Please wait for an SMS. |
| Accept information / Ask More | มีอะไรให้ช่วยเพิ่มเติมไหมคะ | Is there anything else I can help you with? |
| (not in the diagram) number not Active | เบอร์ … ไม่ได้อยู่ในสถานะใช้งาน จึงไม่สามารถสมัครสมาชิก AIS Points ได้ค่ะ | Number … is not in active service, so it cannot be registered for AIS Points. |

## OTP test bypass (v0.7.0, original test agent only)
Lets the steps after OTP be tested without the test phone.
- `reg_otp_start` reads the project config variable `REG_TEST_OTP_BYPASS_NUMBERS` (Studio → Settings → Config Variables): comma-separated 0-prefixed numbers. Spaces are ignored and only whole numbers match.
- A listed number skips the OTP agent: no OTP is sent or stored, `reg_owner = "test_bypass"`, then step 3. Unlisted numbers get the real OTP. Unset or empty = no bypass.
- The variable must be **Plaintext**, not Secret: the platform replaces secret values in the customer's message with `[REDACTED]`, so a listed number typed in chat is lost (seen 2026-12-09).
- Put the numbers only in Studio, never in repository files. It does not test a real OTP success (TC-REG-21 still needs the test phone).

## Test-only parts to remove before joining the main flow

Merged into `AIS_PnP_Points_Account` v0.6.0 on 2026-12-11 without these parts. The config variable `REG_TEST_OTP_BYPASS_NUMBERS` was temporarily re-added for the isolated Register Point test and then deleted; the original test agent does not have the additional enable flag.
- The `[TEST]` lines that print the API status.
- The OTP test bypass in `reg_otp_start` and the config variable `REG_TEST_OTP_BYPASS_NUMBERS`.
- Taking the number from chat. In the main flow the "Already have mobile no.?" branch of the diagram should reuse the session number (TBD).

## Not yet implemented (TBD)
- Whether all 4xxxx profile codes mean "not an AIS number" (only `40401` seen) and the full list of `ds3customerCategory` values.
- Corporate registration information from the knowledge base.
- The survey template and its on/off config.
- The activity-log `RequestSubTopic` for registration (the Points_Account value "AIS Points Enquiry" is reused).
- The myAIS registration link `AIS_POINTS_ACCOUNT_LINK` (the value is TBD, so the channels message has no URL).
- Import `srps_px__createsmsindividual` and send the registration SMS after an OTP failure.
- iKM KB text for the information step and the OTP-fail step.
