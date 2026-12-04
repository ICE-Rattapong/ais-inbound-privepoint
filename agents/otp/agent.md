# AIS_Pnp_OTP_Agent

Status: Draft design. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 6 and 11.

## Responsibilities

- Serve as a shared FLOW agent called by handoff and return silently with `otp_status` and `otp_reason` to the calling agent.
- Reuse an existing session verification when applicable. Otherwise send an OTP using the parameters in section 6 and request four digits, including spoken digits on voice.
- Validate format and confirmation, handle expiry and retry questions, and return failure after the specified three-attempt limit. OTP validity is five minutes; idle timeout is 600 seconds.
- Do not add the unclear-answer apology prefix when re-asking retry or expiry questions. Preserve the read-only verified number semantics specified by the SOP.

## Dependencies and open items

The project lists `gsso_px_pointpriv__sendotpviasmsoremail` and `gsso_px_pointpriv__confirmonetimepassword`. Confirm their complete input and response contracts, protected OTP handling, and concurrent or resumed verification behavior before implementation.