# AIS_PnP_Points_Account

Status: Working draft, compiled with warnings, not published or deployed. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 3-6, 9-11.

On 2026-12-14, the Artemis working draft was updated for the user-provided UC101 diagram: membership information is retrieved from the KB, followed by number selection and a points lookup. For this information flow, a non-member is asked for consent before profile lookup and registration. Unknown `4xxxx` profile results fall back to service unavailable for this flow rather than asserting non-AIS. The existing verified-number and test OTP-bypass behavior was retained as requested; neither is production-ready.

In one new Studio session, information and the no-number/decline path reached the wrap-up. A test-number lookup used `test_bypass`, called the points API, received `20012` and asked for registration confirmation. Declining proceeded to wrap-up without a profile or registration call. This is a test API response, not independent proof of membership status. The preceding prompt said an OTP would be sent even though the test bypass skipped it. The customer-visible answer also exposed an internal KB label, so the draft's KB instructions were adjusted and compiled again; that last correction is not runtime-verified. Existing-member and OTP failure branches remain untested. Compilation reported warnings. The local ABL is not synchronized with this platform draft.

With explicit customer approval, a later attempt in that same session used the test bypass, received points status `20012`, obtained registration confirmation, and called the profile and registration APIs. The profile returned `20000` and the registration API returned `20000`/`SUCCESS`; the agent said registration was in progress and to wait for SMS. Final membership activation and SMS delivery were not verified.

## Responsibilities

- Handle points balance and expiry, membership registration, registration information, greetings, and requests outside the agent's scope as described in the SOP.
- For balance, always ask whether the customer has an AIS number and then whether to check the current or another number, even if a number was provided earlier. Validate exactly 10 digits starting with `0`; the SOP routes the third invalid number to the OTP-failed path.
- For another number, hand off to `AIS_Pnp_OTP_Agent` before accessing its points. Keep `verified_msisdn` and `channel_caller_ani` read-only and mask phone numbers in replies.
- Handle registration and the distinct registration-information flow according to sections 4 and 5, including consent before the profile call and the section 5 exception to the usual current/other-number flow.
- Use fixed Thai/English yes/no rules before model fallback, then follow the common wrap-up, SMS, and activity-log procedure in section 9. Idle timeout: 300 seconds.

## Dependencies and open items

The project lists imported points, profile, registration, OTP and activity-log tools. Their response contracts, required parameter sources, SMS and knowledge-base capabilities, and `AIS_POINTS_ACCOUNT_LINK` must be confirmed before implementation. Exact re-ask limits and the registration API confirmation SMS responsibility require confirmation where the SOP marks them unspecified or open.

The current Front Door draft routes registration and balance requests here instead of to a separate Register Point agent. Initial Thai and English registration requests and a balance request reached this agent in Studio without sending an OTP or submitting registration. The latest draft adds an explicit-confirmation guard before the registration call; its full flow remains unverified. The existing `PA_TEST_OTP_BYPASS_NUMBERS` bypass must be removed from both code and configuration before production.

On 2026-12-14, a real OTP test through Front Door verified the number, but the subscription account and profile lookups did not find data. The flow did not call the points lookup or submit a registration. Profile returned `40401` (`Data not found`) for a number the user confirmed is an active AIS number, so the draft's conclusion that it is not AIS is unreliable. The result was initially displayed twice; the working draft was updated and compiled with warnings, and a second OTP test displayed the result once together with the wrap-up question. Other result branches still require duplicate-message tests.

For registration, the working draft was then aligned with `AIS_Points_Registration_101`: after OTP or reuse of a session-verified number, it checks Points first. A member result shows the balance; statuses `20012`/`20021` continue to profile and eligibility checks before the registration question. Balance checks retain their existing subscription-account step, and redemption retains its confirmation step. A real OTP test through Front Door returned an existing-member result, displayed the balance and wrap-up once, and did not call profile or submit registration. The non-member and registration-submission paths still require testing with an eligible test number and explicit consent. The interpretation of profile `40401` remains unresolved.

## Subscription account check (v0.5.0, applied to the platform)
For balance checks, after OTP verification (or reuse of a number verified in this session within 10 minutes) and before the points call, the flow calls `atn_px_pointpriv__getsubscriptionaccountinformation` with the 66-prefixed number, `channel` and `username` `IVRACC`, and the session ID as `correlationId`. Registration now follows the reference sequence described above instead.

- `resultCode` `20000` with `resultData.subscriptionAccount.subscriptionState`: keep only the state (`pb_sub_state`, `_meta.pnp_sub_state`), clear the raw result, and continue to the points check.
- `20000` without a subscription account, or a `4xxxx` code: treat as no data and go to Check Customer Profile (`check_profile`, v0.6.0).
- Any other result or a tool error: service unavailable.

A live probe with the test number returned the result at the top level (`resultCode` `20000`, state `Active`). TBD: the exact ATN "no data" code, and whether `IVRACC` is the approved channel/username (the inventory example uses `KOREAI`).

### Registration offer answer (applied to the platform)
- `not_registered` now reads the customer's reply (`ON_INPUT` → `pre_label` → `route_reply`).
  - Yes → `reg_yes` → `redeem_register` (`*550#`) → `registered` → "anything else?".
  - No → `register_declined` → `ask_wrap_up` → "anything else?" (verified live).

## Check Customer Profile before the registration question (v0.6.0, applied to the platform)

Merged from the `AIS_Points_Registration_101` test agent after per-branch tests without OTP (see `agents/points-registration/tests/registration_test_cases.md`). The test lines and the OTP bypass were not carried over, and the `REG_TEST_OTP_BYPASS_NUMBERS` config variable was deleted.

On 2026-12-14, platform source review confirmed that this draft already calls the profile API and uses the result for eligibility. `AIS_Profile_Check_Test` remains a separate developer diagnostic; its test-only prompts and field display are not part of the customer-facing flow. The merged non-member path still requires end-to-end testing, and the `40401` interpretation remains unresolved.

- Points `20012`/`20021` (not a member), or subscription "no data" → `check_profile` calls `atn_px_pointpriv__getsubscriptionprofilebymobileorsim` (`IVRACC`, session ID as `correlationId`). Only the code, state and category are kept; the raw profile is cleared.
- `4xxxx` → `join_ais`: "เบอร์ … ไม่ใช่เบอร์ AIS ค่ะ ขอเชิญคุณลูกค้าร่วมเป็นลูกค้า AIS …" → "anything else?".
- Other code, missing state/category, or tool error → `register_myais`: service unavailable with the myAIS registration suggestion.
- State not `Active` → `reg_not_in_service`. Category not `residential` → `corporate_info` (KB text TBD).
- Active residential → `not_registered`: "เบอร์ … ยังไม่ได้เป็นสมาชิก AIS Points ต้องการสมัครสมาชิกไหมคะ".
- Yes → `redeem_register` → `registered`: "ระบบกำลังดำเนินการสมัครสมาชิก AIS Points ให้เบอร์ … ค่ะ กรุณารอรับ SMS ค่ะ". A registration failure now goes to `register_myais`.
- TBD: exact non-AIS code, corporate KB text, live check of the merged flow with a real OTP.

## Campaign redeem handed over by Product Information (v0.8.0 to v0.8.1, applied to the platform)

- `rdm_entry` takes `redeem_shortcode`, `redeem_name` and `redeem_points` from AIS_PnP_Product_Information. Then it runs the current/other-number and OTP steps, `rdm_confirm`, and `rdm_redeem` (`redeemprivilegelegacyapi`, shortcode = ussdNo), ending in `rdm_success`, `rdm_failed` or `rdm_declined`.
- v0.8.1 adds a **TEST-only** OTP bypass in `otp_start`. Numbers listed in the Studio config variable `PA_TEST_OTP_BYPASS_NUMBERS` are marked verified without sending an OTP (`otp_reason = "test_bypass"`).
  - Delete the config variable after testing.
  - Remove the bypass before production.
- Redeem error codes are TBD. A test on 2026-12-11 returned `E:04309` "UNLUCKY" and went to `rdm_failed`.
