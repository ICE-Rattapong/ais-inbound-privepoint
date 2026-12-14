# AIS_Points_Registration_101 test cases (v0.7.0)

Scope: SOP §4 Steps 1 to 4 (points status, profile check, consent, registration request) and the wrap-up from the business flow diagram. Since v0.5.0 the number is verified by a real OTP through `AIS_Pnp_OTP_Agent` (an SMS is sent to the number).

Since v0.4.0 the profile check runs before the registration question: only Active residential numbers are asked whether to register. Since v0.3.0 every case ends with "มีอะไรให้ช่วยเพิ่มเติมไหมคะ", which waits for a reply and then writes a real activity log.

How to run:
- In the Studio, open `AIS_Points_Registration_101` → Chat → New Chat. Send any first message, then the number. Since v0.5.0 the agent sends an OTP: for TC-REG-02 to 10 and 14 to 19, the tester types the real code from the test phone before the steps listed. The ownership answers in the steps (`ของตัวเองค่ะ` …) are from v0.2.0 to v0.4.0 and are replaced by the OTP.
- `artemis-platform-cli agents test` cannot be used. The server routes the message to the project entry agent (Front Door), not the named agent.
- Do not commit real numbers. Use the numbers from the approved test-number list:
  - `{MEMBER_NO}`: an AIS Points member.
  - `{NON_MEMBER_NO}`: an AIS number that is not an AIS Points member yet.
- TC-REG-07 really registers `{NON_MEMBER_NO}`. Afterwards the number becomes a member, so TC-REG-04 to 07 need another non-member number.

| ID | Steps (customer messages) | Expected response | Expected `[TEST]` line | Result |
| --- | --- | --- | --- | --- |
| TC-REG-01 | `12345` | "หมายเลขโทรศัพท์ไม่ถูกต้องค่ะ กรุณาพิมพ์หมายเลขโทรศัพท์ 10 หลักค่ะ" (asks again) | none | PASS (2026-12-09) |
| TC-REG-02 | `66` + 9 digits of `{MEMBER_NO}` → `ของตัวเองค่ะ` | Same as TC-REG-03 (66 is converted to 0) | `points_status=20000 outcome=already_member` | PASS (2026-12-09) |
| TC-REG-03 | `{MEMBER_NO}` → `เบอร์ตัวเองค่ะ` | "คุณลูกค้าเป็นสมาชิก AIS Points อยู่แล้วค่ะ เบอร์ 0XX****XXX มีคะแนน AIS Points คงเหลือ N คะแนน[ โดย E คะแนนจะหมดอายุวันที่ D MMM YYYY ]ค่ะ" → "มีอะไรให้ช่วยเพิ่มเติมไหมคะ" | `owner=self points_status=20000 outcome=already_member` | PASS (2026-12-09, re-run on v0.2.0) |
| TC-REG-04 | `{NON_MEMBER_NO}` (individual, Active) | Profile check passes → "เบอร์ 0XX****XXX ยังไม่ได้เป็นสมาชิก AIS Points ต้องการลงทะเบียนด้วยเบอร์นี้ไหมคะ" | `points_status=20012` or `20021` | PASS (2026-12-09 on v0.4.0; profile Active residential) |
| TC-REG-05 | `{NON_MEMBER_NO}` → `ไม่ต้องค่ะ` | "มีอะไรให้ช่วยเพิ่มเติมไหมคะ"; no registration | `outcome=declined` | TBD |
| TC-REG-06 | `{NON_MEMBER_NO}` → `อืม` → `แล้วแต่` | Asks again once, then "มีอะไรให้ช่วยเพิ่มเติมไหมคะ" (SOP 4.6: unsure after the limit = declined) | `outcome=declined` | TBD |
| TC-REG-07 | `{NON_MEMBER_NO}` (individual, Active) → `ต้องการค่ะ` | "ระบบกำลังดำเนินการลงทะเบียน AIS Points ให้เบอร์ 0XX****XXX ค่ะ กรุณารอรับ SMS ยืนยันค่ะ" → "มีอะไรให้ช่วยเพิ่มเติมไหมคะ" | `redeem_status=20000 outcome=submitted` | TBD |
| TC-REG-08 | `{NON_MEMBER_NO}` → `ไม่ต้องการ` | Declined; "ไม่ต้องการ" must not be read as yes | `outcome=declined` | PASS (2026-12-09 on v0.4.0) |
| TC-REG-09 | Registration API returns a non-20000 status, e.g. E:04355 | Service unavailable with the myAIS suggestion → "มีอะไรให้ช่วยเพิ่มเติมไหมคะ" | `outcome=submit_error` | TBD (needs a number that fails) |
| TC-REG-10 | Points API returns a status other than 20000/20012/20021 | Service unavailable → "มีอะไรให้ช่วยเพิ่มเติมไหมคะ" | `outcome=points_error` | TBD |
| TC-REG-11 | `{MEMBER_NO}` → `เบอร์ของแม่ค่ะ` | "การสมัคร AIS Points ต้องทำโดยเจ้าของเบอร์ค่ะ เจ้าของเบอร์ 0XX****XXX สามารถสมัครได้ด้วยตัวเองโดยกด *550# แล้วโทรออกจากเบอร์นั้น หรือสมัครผ่านแอป myAIS ค่ะ" → "มีอะไรให้ช่วยเพิ่มเติมไหมคะ"; no API call | `owner=other outcome=registration_channels_given` | Retired in v0.5.0 (ownership question replaced by OTP) |
| TC-REG-12 | `{MEMBER_NO}` → `อืม` → `ไม่แน่` | Asks about ownership again once, then gives the TC-REG-11 channels message | `owner=unclear outcome=registration_channels_given` | Retired in v0.5.0 (ownership question replaced by OTP) |
| TC-REG-13 | `{NON_MEMBER_NO}` → `ไม่ใช่เบอร์ตัวเองค่ะ` | Channels message as in TC-REG-11; "ไม่ใช่" is checked before "ใช่" | `owner=other outcome=registration_channels_given` | Retired in v0.5.0 (ownership question replaced by OTP) |
| TC-REG-14 | `{MEMBER_NO}` → `ของตัวเองค่ะ` → `ไม่มีแล้วค่ะ ขอบคุณ` | Wrap-up accept; survey off; activity log written | `wrap_action=accept outcome=already_member activity_log=sent` | PASS (2026-12-09) |
| TC-REG-15 | `{MEMBER_NO}` → `เบอร์ตัวเองครับ` → `อยากเช็คสิทธิพิเศษครับ` | Wrap-up ask more; activity log written; (main flow: back to intent classification) | `wrap_action=ask_more outcome=already_member activity_log=sent` | PASS (2026-12-09) |
| TC-REG-16 | `{NON_MEMBER_NO}` with a non-residential (corporate) profile | "เบอร์ 0XX****XXX เป็นเบอร์ในนามองค์กรค่ะ" (KB text TBD); no registration question | `outcome=corporate` | PASS (2026-12-09 on v0.4.0; profile 20000, `ds3customerCategory=business`, sub `sme`) |
| TC-REG-17 | `{NON_MEMBER_NO}` whose profile is not Active | "เบอร์ 0XX****XXX ไม่ได้อยู่ในสถานะใช้งาน จึงไม่สามารถลงทะเบียน AIS Points ได้ค่ะ"; no registration question | `outcome=not_in_service` | TBD |
| TC-REG-18 | Non-AIS number | "เบอร์ 0XX****XXX ไม่ใช่เบอร์ AIS ค่ะ ร่วมเป็นลูกค้า AIS …"; no registration question | `outcome=non_ais` | PASS (2026-12-09 on v0.4.0; profile `40401` "Data not found") |
| TC-REG-19 | Profile API fails | Service unavailable with the myAIS suggestion; no registration question | `outcome=profile_error` | TBD |
| TC-REG-20 | `{NON_MEMBER_NO}` → wrong OTP 3 times → `ขอบคุณค่ะ` | OTP agent retry messages and limit message → one message: myAIS / *550# text + "มีอะไรให้ช่วยเพิ่มเติมไหมคะ" (shown once) | `owner=otp_failed otp_reason=retry_limit outcome=otp_failed`, then `wrap_action=accept outcome=otp_failed sms=pending_tool activity_log=sent` | PASS (2026-12-09 on v0.5.0, also checked after page reload) |
| TC-REG-21 | `{NON_MEMBER_NO}` (individual, Active) → correct OTP | Points check → profile check → registration question (as TC-REG-04) | `owner=otp_verified points_status=20012` or `20021` | TBD (tester types the real code) |
| TC-REG-22 | `hello` → `my number is {NON_MEMBER_NO}` → wrong OTP 3 times → `no thanks` | All messages in English, including the OTP agent; the OTP-fail text and "Is there anything else I can help you with?" in one message | same as TC-REG-20 | PASS (2026-12-09 on v0.6.0) |
| TC-REG-23 | `{NON_MEMBER_NO}` listed in `REG_TEST_OTP_BYPASS_NUMBERS` → send it → `ไม่ต้องการค่ะ` → `ไม่มีแล้วค่ะ ขอบคุณค่ะ`; repeat in English (`hello` → `my number is …` → `no thanks`) | No OTP is sent; "เบอร์ {masked number} ยังไม่ได้เป็นสมาชิก AIS Points ต้องการสมัครสมาชิกไหมคะ" / "Number … is not registered for AIS Points. Would you like to register?"; then the wrap-up question | `[TEST] owner=test_bypass points_status=20012`, `outcome=declined`, `activity_log=sent` | PASS (2026-12-09 on v0.7.0, TH and EN) |

Per-branch run without OTP (bypass, v0.7.0, 2026-12-11):
| Branch | Case | Result |
| --- | --- | --- |
| Invalid number re-ask (TC-REG-01) | first message `สวัสดีค่ะ` | PASS |
| Already a member (TC-REG-03) | `{NON_MEMBER_NO}` from 12-09 is now a member (points 20000, balance 0, no bucket → no expiry part) | PASS |
| Wrap-up ask more (TC-REG-15) | `อยากเช็คคะแนนค่ะ` → `wrap_action=ask_more`, activity log sent | PASS |
| Non-AIS (TC-REG-18) | non-AIS test number → profile `40401` → `outcome=non_ais` → accept → activity log sent | PASS |
| Profile API failure (TC-REG-19) | corporate test number: profile tool returned `upstream request timeout` after about 10 s (3 runs) → service-unavailable text → `outcome=profile_error` | PASS (error handling); corporate branch TC-REG-16 not re-checked because of the backend timeout |
| `+66` input with spaces (TC-REG-02) | `+66 93 …` converted to 0-prefixed and matched the bypass list | PASS |
| Not registered → consent (TC-REG-04/05/06/08) | no non-member individual number available now | Declined path PASS on 12-09 (TC-REG-23); TC-REG-06 TBD |

OTP test bypass (v0.7.0): numbers in the **Plaintext** project config variable `REG_TEST_OTP_BYPASS_NUMBERS` (comma separated, set in Studio only) skip the OTP, so TC-REG-02 to 10 and 14 to 19 can be run without the test phone. A Secret variable does not work: the platform redacts its value from the chat input. Do not answer "ต้องการ" on a bypassed number without approval; it sends a real registration.

Since v0.6.0 the Thai wording follows the diagram boxes (see agent.md "Messages"): the registration question is "…ต้องการสมัครสมาชิกไหมคะ" and the submitted message is "ระบบกำลังดำเนินการสมัครสมาชิก AIS Points ให้เบอร์ … ค่ะ กรุณารอรับ SMS ค่ะ". Expected texts in the rows above that quote older wording follow agent.md. TC-REG-20 was re-run on v0.6.0 (Thai): PASS.

Open items (TBD):
- The meaning of 20012 vs 20021 is not confirmed (SOP §3.4).
- The registration API status mapping is not confirmed (SOP §4.4 Step 4).
- The SMS tool `srps_px__createsmsindividual` is not imported, so `sms=pending_tool` is expected after an OTP failure.
- The myAIS registration link (`AIS_POINTS_ACCOUNT_LINK`) is TBD, so the channels message does not include a URL.
