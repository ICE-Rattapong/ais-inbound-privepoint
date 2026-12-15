# AIS_PnP_Problems

Status: Draft design. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 7, 9-11.

## Responsibilities

- Handle human-agent requests and problem types P1-P9 using the detailed collection, decision and response rules in section 7.
- For normal problem flows collect the number and subscriber profile as specified; the SOP says no OTP for this flow. Handle a human-agent request as the separate first step.
- Before transfers, provide the masked-number/problem summary required by the SOP and log the transfer. Handle transfer and ticket failures as specified.
- For problem 3, transfer only for a same-day redemption more than 15 minutes ago. For a balance request inside a problem, hand off to `AIS_PnP_Points_Account`.
- Use the section 9 wrap-up and the SOP's 300-second idle timeout.

In the local closing-flow draft, an acknowledgement leads to a thank-you, feedback when enabled, and then an activity-log attempt. One direct text trial exercised the non-AIS branch and closing sequence; the platform draft was restored afterward. Other problem paths, new-topic routing, voice and package validation remain unverified.

## Dependencies and open items

The project lists imported profile, trouble-ticket and activity-log tools. Confirm their contracts and required parameter sources, and the availability of knowledge-base, transfer, SMS and `MYAIS_CODE_INFO_LINK` before implementation. Re-ask limits and missing campaign-specific rules remain TBD.