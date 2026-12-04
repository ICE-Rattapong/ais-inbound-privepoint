# AIS_PnP_Rewards_Privileges

Status: Draft design. Source: [Point and Privilege SOP](../sop/Point_and_Prive_SOP.md), sections 6, 8, 9 and 11.

## Responsibilities

- Handle campaign, privilege, programme-rule and points-transfer information in the customer's language.
- For the categories listed in section 8, use the existing campaign-list API; otherwise use the knowledge base. Show only offers supported by the returned information, handle multiple or no matches, and provide the category's configured myAIS link.
- Do not redeem rewards. Follow the SOP's fallback on API failure and choice clarification behavior. SMS requires `AIS_PNP_SMS_ENABLED` to be `true`.
- Use the shared OTP handoff only where applicable under the SOP. Follow the common wrap-up, logging and channel requirements.

## Dependencies and open items

The project lists imported campaign-list and activity-log tools; confirm their contracts, knowledge-base and SMS availability, `MYAIS_LINK_UC*` and `AIS_PNP_SMS_ENABLED`. Section 8 says to send SMS then log, whereas section 9 requires waiting for the wrap-up reply; confirm the intended sequence and whether the SMS flag applies to other flows. Rewards idle timeout: TBD.