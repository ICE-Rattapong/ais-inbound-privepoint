# AIS_PnP_Front_Door

Status: Draft design. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 1, 2, 9 and 11.

## Purpose and routing

Route each new message to exactly one specialist without replying, asking questions, using emoji, or escalating directly. Preserve full history and the channel fields specified in the SOP; handoffs use `EXPECT_RETURN false`.

- Human-agent requests and points problems go to `AIS_PnP_Problems`.
- Rewards requests containing the SOP's parcel or delivery keywords go to `AIS_PnP_Problems`.
- Other rewards and privileges requests go to `AIS_PnP_Rewards_Privileges`.
- Greetings, balance, registration, and all other requests go to `AIS_PnP_Points_Account`.
- An inability to check points is problem 4, even without the USSD code; problem intent takes priority over balance mentions.

## Constraints and dependencies

- Support Thai and English, chat and voice. Copy the channel fields defined in section 2 at session start; `channel_caller_ani` is read-only.
- Front Door idle timeout: 120 seconds.
- Specialist agents and supported handoff semantics must be verified on the target platform. No runtime configuration or test result is implied by this document.