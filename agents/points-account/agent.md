# AIS_PnP_Points_Account

Status: Draft design. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 3-6, 9-11.

## Responsibilities

- Handle points balance and expiry, membership registration, registration information, greetings, and requests outside the agent's scope as described in the SOP.
- For balance, always ask whether the customer has an AIS number and then whether to check the current or another number, even if a number was provided earlier. Validate exactly 10 digits starting with `0`; the SOP routes the third invalid number to the OTP-failed path.
- For another number, hand off to `AIS_Pnp_OTP_Agent` before accessing its points. Keep `verified_msisdn` and `channel_caller_ani` read-only and mask phone numbers in replies.
- Handle registration and the distinct registration-information flow according to sections 4 and 5, including consent before the profile call and the section 5 exception to the usual current/other-number flow.
- Use fixed Thai/English yes/no rules before model fallback, then follow the common wrap-up, SMS, and activity-log procedure in section 9. Idle timeout: 300 seconds.

## Dependencies and open items

The project lists imported points, profile, registration, OTP and activity-log tools. Their response contracts, required parameter sources, SMS and knowledge-base capabilities, and `AIS_POINTS_ACCOUNT_LINK` must be confirmed before implementation. Exact re-ask limits and the registration API confirmation SMS responsibility require confirmation where the SOP marks them unspecified or open.