# AIS_PnP_Problems

Status: Draft design. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 7, 9-11.

## Responsibilities

- Handle human-agent requests and problem types P1-P9 using the detailed collection, decision and response rules in section 7.
- For normal problem flows collect the number and subscriber profile as specified; the SOP says no OTP for this flow. Handle a human-agent request as the separate first step.
- Before transfers, provide the masked-number/problem summary required by the SOP and log the transfer. Handle transfer and ticket failures as specified.
- For problem 3, transfer only for a same-day redemption more than 15 minutes ago. For a balance request inside a problem, hand off to `AIS_PnP_Points_Account`.
- Use the section 9 wrap-up and the SOP's 300-second idle timeout.

In the local closing-flow draft, an acknowledgement leads to a thank-you, feedback when enabled, and then an activity-log attempt. One direct text trial exercised the non-AIS branch and closing sequence; the platform draft was restored afterward. Other problem paths, new-topic routing, voice and package validation remain unverified.

The local draft checks for explicit requests to stop or declines to share a number before validating the number reply. A matching reply uses the existing closing flow without consuming a number retry or checking the subscriber profile. In one approved Artemis Studio text trial through Front Door, a Thai refusal after the parcel issue's number prompt produced a thank-you and feedback instead of a number retry. Activity-log delivery and other inputs were not verified in this trial. The trial draft compiled with warnings, and the platform draft was restored and matched its pretrial baseline on readback.

On the current Artemis baseline, an approved text test switching from a parcel problem to LINE Sticker information at the number prompt still received an invalid-number reply. The local prototype checks digit-free replies for an Information request only in Text and only when Front Door enables the return. A switch attempts the activity log and completes with a return marker; a non-switch reply continues through the existing number check. In one approved Studio Text trial, the activity-log call reported OK, Front Door resumed intent and handed off directly to Rewards/Information, and the customer received a LINE Sticker answer instead of another number prompt. Both Artemis working drafts were restored and verified. Ordinary completion and non-switch replies still need regression testing; the trial does not cover Voice, nested returns, or other switch directions.

The combined local Text draft extends the number-prompt switch to Points Account topics and sends explicit new wrap-up questions back to Front Door. This extension has not been tested in Studio. See the [routing acceptance cases](../front-door/routing.md).

## Dependencies and open items

The project lists imported profile, trouble-ticket and activity-log tools. Confirm their contracts and required parameter sources, and the availability of knowledge-base, transfer, SMS and `MYAIS_CODE_INFO_LINK` before implementation. Re-ask limits and missing campaign-specific rules remain TBD.