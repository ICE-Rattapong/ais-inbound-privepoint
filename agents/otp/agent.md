# AIS_Pnp_OTP_Agent

Status: Draft design. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 6 and 11.

## Responsibilities

- Serve as a shared FLOW agent called by handoff and return `otp_status`, `otp_reason`, `otp_verified_mobile` and `otp_verified_at` to the calling agent (same contract as the Kore_AI `Agent_OTP`).
- Reuse a verified current number only for the same number and session for less than 10 minutes; do not retain other numbers or OTP codes for reuse. Otherwise send an OTP using the parameters in section 6 and request four digits, including spoken digits on voice.
- Validate format and confirmation, handle expiry and retry questions, and return failure after the specified three-attempt limit. OTP validity is five minutes; idle timeout is 600 seconds.
- Do not add the unclear-answer apology prefix when re-asking retry or expiry questions. Preserve the read-only verified number semantics specified by the SOP.

## Dependencies and open items

The project lists `gsso_px_pointpriv__sendotpviasmsoremail` and `gsso_px_pointpriv__confirmonetimepassword`. Confirm their complete input and response contracts, protected OTP handling, and concurrent or resumed verification behavior before implementation. The five-minute OTP lifetime is separate from the less-than-ten-minute verification reuse window.

On 2026-12-09, GSSO tool discovery returned an empty object schema with `additionalProperties: false` for each request object. This conflicts with the nested request currently sent by the draft; the actual contract and runtime validation behavior remain unverified. Project PII detection and output redaction were enabled, but no custom PII patterns were listed. This does not establish that OTP input, tool payloads, and traces are protected. Do not send live OTPs until the contract and protection are verified.

The previously tested `TestKhingMCP` flow used the same GSSO server URL, with different project tool declarations for the request wrappers and a custom `otp_verification_code` pattern. These are useful implementation references, but the target project's tool binding and privacy behavior still require validation.

On 2026-12-09, after suggesting the inventory's `SendOneTimePWRequest` wrapper with a five-minute request, the user reported a successful send in the target project. The exact request and returned lifetime were not independently verified. The project tool declaration still differs from that wrapper; agent runtime binding and confirmation remain unverified. For confirmation, the agreed success condition is code `2000` and description `SUCCESS`; other responses must fail closed rather than be classified as wrong or expired without an approved mapping.

The user subsequently supplied a successful send response with a five-minute lifetime. Its business payload was an object under `content[0].text` and included both `oneTimePassword` and `expirePassword`; both must be treated as sensitive. The response was not independently verified, and it does not establish whether an agent receives that envelope or the decoded payload. The current secret path covers only `oneTimePassword` at the payload root, so its handling of the supplied envelope and `expirePassword` remains unverified. A separately issued challenge is not automatically available in the isolated agent session.

The user also supplied a successful confirmation response under `content[0].text`, with code `2000`, description `SUCCESS`, `isSuccess` equal to `"true"`, and a transaction ID matching the supplied send response. It includes a sensitive `expirePassword` field. This is evidence from the user's tool test, not an independently verified agent execution; the confirm tool's agent binding, payload normalization, and protection remain unverified.

The isolated draft now checks both root-level payloads and object payloads under `content[0].text`, rejecting an explicit MCP `isError` before business-result checks. A separate no-tool synthetic probe exercised root and envelope extraction, an explicit transport error, and an empty content array. In this runtime, `COALESCE` with an absent array path failed even when the root payload was present; conditional branching avoided that failure. These tests do not establish the shape returned by an actual agent tool call or validate tool result secrecy. The isolated draft remains gated and its tool signatures still produce W721 warnings.

As a temporary user-approved exception to the SOP, a well-formed non-success confirmation shares the three-attempt limit with invalid-format input. After the first and second failures, the Thai prompt says "กรุณากรอก OTP ใหม่อีกครั้ง เหลืออีก 2 ครั้ง" and "กรุณากรอก OTP ใหม่อีกครั้ง เหลืออีก 1 ครั้ง", respectively. Transport failures and ambiguous responses still fail closed. Revisit this behavior when GSSO supplies the wrong-code and expiry mappings; the SOP itself remains unchanged by this exception.

An isolated platform draft remains blocked from calling GSSO. No-tool synthetic tests checked matching success, generic failure, and transaction mismatch. A mixed invalid-format/business-failure sequence and three business failures produced the expected two-remaining, one-remaining, and retry-limit responses.

The project now has an enabled `otp_verification_code` pattern scoped to customer messages when expected, with tokenized default rendering and a plaintext Tool Input override. A subsequent no-tool test masked a synthetic code in the chat and redacted the gathered field in the displayed trace. However, the Studio Debug Data view still exposed the synthetic code in `input` and `_raw_input`, and the synthetic transaction ID in session context. Adding `sensitive_display: redact` did not fix that exposure. The user accepted exposure in Dev Debug Data for testing; access restrictions have not been independently verified. These tests do not establish protection of model input or actual tool payloads and responses, or validate the target tool binding. The project-wide pattern may affect other flows that explicitly expect it.

The isolated draft follows the earlier `Agent_OTP` pattern: sensitive gather with `pii_pattern_ref`, model-hidden OTP and transaction session fields, hidden object parameters, `store_result: false`, a send-result secret path, and cleanup. The input exposed in Debug Data is the customer message and session context, not proof that the object parameter was exposed. Object parameter hiding and the send-result secret path have not been independently tested against the target MCP tool or its response envelope.

In a further no-tool test, a mock request object built with `SET` showed a tokenized synthetic OTP but an unmasked synthetic transaction ID in Debug Data. A mock response object built with `SET` showed its synthetic secret. This did not invoke a tool, so it did not exercise hidden tool parameters or `RESULT_SECRETS`; it cannot establish how actual MCP requests or responses are protected.

In another no-tool test, clearing `input` and `_raw_input` after collecting a synthetic OTP removed those values from the current Debug Data view. It did not establish that the values were absent before the clear, from retained traces, or from invalid-input and tool paths; it is not an end-to-end privacy fix and was not retained in the draft. The platform documents `SECURE_INPUT` for secret collection without raw values entering session state or traces, but its documented DTMF/speech and delivery requirements do not establish compatibility with this Studio chat and GSSO MCP integration. A supported secure input and delivery path still needs platform-owner confirmation and synthetic validation.

The draft was restored to fail-closed and compiled. Tool integration, spoken digits, expiry handling, and same-session verification reuse still need implementation or validation before enabling the flow.
## Local v0.3.0 rework (not applied to the platform)

At the user's direction, the local workflow files were reworked to remove the hardcoded number and to follow the Kore_AI handoff contract. These changes compile through temporary review copies but have not been applied to the platform agents. The same OTP logic, with a test-only number prompt, completed a real SMS send and a successful confirm in the isolated test agent. The full Front Door → Points_Account → OTP flow has not been tested.

- Front Door (`0.3.0`): the session `verified_msisdn` with a hardcoded initial value was removed and is no longer passed to Points_Account.
- Points_Account (`0.4.0`): no channel number (chat `verified_msisdn` or voice ANI) is trusted. The own number is only a number this session verified by OTP in under 10 minutes (`current_verified_number`, `current_verified_session_id`, `current_verified_at`). The handoff passes `otp_mobile` and `conv_lang` and maps back `otp_status`, `otp_reason`, `otp_verified_mobile` and `otp_verified_at`; success counts only when `otp_verified_mobile` equals `otp_mobile`.
- OTP agent (`0.3.0`): built from the isolated draft with the gate removed. It sends the request wrappers `SendOneTimePWRequest: {sendOneTimePW: {...}}` and `ConfirmOneTimePWRequest: {confirmOneTimePW: {...}}`. Passing the bare `sendOneTimePW` object against the empty project schema reached GSSO with empty params and returned `2006 WRONG_INPUT_PARAMETER`. It uses a five-minute lifetime, three attempts with the approved retry message, and fail-closed handling.

Apply order: OTP agent first, then Points_Account (its handoff map fails to compile against the old OTP agent), then Front Door. W721 remains even when the agent copies the project tool DSL exactly, and the existing agents show it too. Hyphenated `X-*` parameters are discarded by the agent signature parser and were removed. Spoken digits and protection of actual tool payloads and responses remain unverified.

### Return values fix
- The child must not CLEAR `otp_mobile` (owned by the parent).
- `otp_success` SETs `otp_verified_mobile`, then `otp_success_clear` clears the work fields. Clearing `otp_digits` in the same step returned `otp_verified_mobile = "null"` to the parent.
