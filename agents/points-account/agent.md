# AIS_PnP_Points_Account

Status: Working draft, compiled with warnings, not published or deployed. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 3-6, 9-11.

On 2026-12-14, the Artemis working draft was updated for the user-provided UC101 diagram: membership information is retrieved from the KB, followed by number selection and a points lookup. For this information flow, a non-member is asked for consent before profile lookup and registration. Unknown `4xxxx` profile results fall back to service unavailable for this flow rather than asserting non-AIS. The existing verified-number and test OTP-bypass behavior was retained as requested; neither is production-ready.

In one new Studio session, information and the no-number/decline path reached the wrap-up. A test-number lookup used `test_bypass`, called the points API, received `20012` and asked for registration confirmation. Declining proceeded to wrap-up without a profile or registration call. This is a test API response, not independent proof of membership status. The preceding prompt said an OTP would be sent even though the test bypass skipped it. The customer-visible answer also exposed an internal KB label, so the draft's KB instructions were adjusted and compiled again; that last correction is not runtime-verified. Compilation reported warnings.

With explicit customer approval, a later attempt in that same session used the test bypass, received points status `20012`, obtained registration confirmation, and called the profile and registration APIs. The profile returned `20000` and the registration API returned `20000`/`SUCCESS`; the agent said registration was in progress and to wait for SMS. Final membership activation and SMS delivery were not verified.

On 2026-12-14, the Points Account working draft was updated to restore the reviewed UC101 changes and separate balance replies for text and voice. It checks for an empty expiry bucket before formatting expiry information. The draft compiled with warnings. A retest in the existing Studio session still ran the previous `show_balance` step and displayed an unresolved voice template. With approval, one new Studio text session tested the updated draft: a zero-balance response with an empty expiry bucket displayed the Thai balance, and the trace reached `show_balance_text` without the earlier balance SET warnings. A subsequent English request still produced a Thai balance response. Voice and non-empty expiry cases remain unverified. The draft has not been published or deployed.

The language handling was subsequently updated in the Points Account working draft to select Thai or English from the latest customer message and retain the prior language for digits-only input. In one approved new Studio text session, an English balance request, switching to Thai and then explicitly requesting English, and a later digits-only number response produced the expected language. The previously failing English current-number reply also returned the English balance. Compilation succeeded with warnings; voice, non-empty expiry, and other agents were not tested by this change.

On 2026-12-15, the local ABL was synchronized again after the Artemis working draft changed. The refreshed draft starts at `rdm_entry` and includes the latest feedback and SMS routing changes. Source synchronization does not establish runtime readiness.

After that synchronization, the local draft incorporated the closing and routing changes from `develop` v0.5.0 and moved the SMS attempt for `retry_limit` before the wrap-up, except for campaign redemption. On 2026-12-15, the user approved updating the Artemis working draft to version `0.6.0`. Readback matched the local ABL except for trailing newlines; compilation succeeded with warnings. No version was published or deployed.

On 2026-12-17, the Artemis working draft was read again and, per user choice, the local SMS flow was reconciled to that draft: SMS-3 follows wrap-up and requires `AIS_PNP_SMS_ENABLED`. The earlier immediate-SMS result below is historical and does not verify the current draft.

Later on 2026-12-17, the Artemis working draft was updated to distinguish current and other numbers, require an eligible same-session verification for current-number reuse, and clear transaction fields after the activity-log attempt. Compilation and source readback passed; isolated package validation used handoff stubs. The behavior has not been runtime-tested, including session end, inactivity and cross-agent handoffs. The local prototype also contains these changes but remains different from Artemis because it retains experimental routing and signup changes.

In one approved Studio text session, three malformed OTP entries reached the retry limit. The trace showed one SMS tool call returning `200` before the wrap-up question, and the user confirmed receiving the retry-limit SMS. After an acknowledgement, the trace showed feedback and an activity-log call, with no second SMS call, and the flow completed. OTP delivery, other failure paths, campaign redemption and voice remain unverified. In the visible myAIS answer the two asterisks in the balance USSD were rendered as Markdown emphasis, making the displayed code incorrect.

Source review of the refreshed draft found that UC101 asks for the current or another number directly after the KB answer. It uses a fixed registration-information query, can check profile before asking for registration consent, and treats profile `4xxxx` as non-AIS. Its balance step accesses the first expiry bucket without an empty-bucket guard and includes the Thai balance text in the Chat response regardless of language. These observations require runtime verification and reconciliation with the approved UC101 flow.

## Responsibilities

- Handle points balance and expiry, membership registration, registration information, greetings, and requests outside the agent's scope as described in the SOP.
- For balance, always ask whether the customer has an AIS number and then whether to check the current or another number, even if a number was provided earlier. Validate exactly 10 digits starting with `0`; the SOP routes the third invalid number to the OTP-failed path.
- For another number, hand off to `AIS_Pnp_OTP_Agent` before accessing its points. Keep `verified_msisdn` and `channel_caller_ani` read-only and mask phone numbers in replies.
- Handle registration and the distinct registration-information flow according to sections 4 and 5, including consent before the profile call and the section 5 exception to the usual current/other-number flow.
- Use fixed Thai/English yes/no rules before model fallback, then follow the common wrap-up, SMS, and activity-log procedure in section 9. Idle timeout: 300 seconds.
- The local Text routing draft checks for a topic switch at the AIS-number availability and number-choice prompts, and returns new wrap-up questions to Front Door. It does not change the OTP flow or inspect OTP input for topic switches. See the [routing acceptance cases](../front-door/routing.md).
- The Artemis working draft was updated with the registration-information and standalone-refusal fixes. In one approved Studio Text session, an information-only question produced the knowledge-base answer and common wrap-up with no number prompt. An explicit signup request still asked which number to use; a standalone refusal moved to wrap-up without retrying. The broader topic-switching changes remain local. See [the Studio result](../front-door/routing.md#points-account-signup-fix-studio-result).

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
