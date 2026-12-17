# Artemis Platform Status

This document records verified platform changes and their evidence. It is a point-in-time record, not a live inventory. Update it after each change and verification; never include secrets or customer data.

## Target

- Project: `ais-inbound-privepoint`
- Project ID: `01a23606-0474-7350-b9c8-8256a5a3e519`
- Source requirements: [Point and Privilege SOP](../agents/sop/Point_and_Prive_SOP.md)

## Agent Status

On 2026-12-14, the project inventory contained the five main agents below and `AIS_Profile_Check_Test`. The standalone profile test remains on the platform; profile eligibility checking is already part of the Points Account working draft. The inventory and handoff review do not establish whether external callers or published versions depend on an agent.

On 2026-12-04, the five main agents were created as incomplete drafts without Arch AI. Points Account was later updated directly through Artemis CLI; its working copy was read back and matched the local file at the time. The initial validation below is historical, not a current deployment-readiness assessment.

On 2026-12-15, six Artemis working drafts were synchronized to the unversioned local ABL files listed below. A later readback found Points Account had changed on Artemis; its local file was refreshed, and the other five drafts were rechecked. Historical local agent files and versioned drafts were retained. These snapshots are not evidence of deployment or runtime readiness; do not publish, deploy, or use them for customer interactions without the required review and validation.

| SOP agent name | Local ABL draft | Platform agent ID | Active version |
| --- | --- | --- | --- |
| `AIS_PnP_Front_Door` | [Front Door](../agents/front-door/abl/workflows/AIS_PnP_Front_Door.agent.abl) | `01a24042-994e-7422-8940-235b8703238d` | None reported |
| `AIS_PnP_Points_Account` | [Points Account](../agents/points-account/abl/workflows/AIS_PnP_Points_Account.agent.abl) | `01a24042-9628-7d16-80a0-bcfa265d1ee8` | None reported |
| `AIS_PnP_Problems` | [Problems](../agents/problems/abl/workflows/AIS_PnP_Problems.agent.abl) | `01a24042-973c-71d2-a06b-8316bbad86b1` | None reported |
| `AIS_PnP_Rewards_Privileges` | [Rewards and Privileges](../agents/rewards-privileges/abl/workflows/AIS_PnP_Rewards_Privileges.agent.abl) | `01a24042-9844-7c1b-a3ec-d1b9f4ab596e` | None reported |
| `AIS_Pnp_OTP_Agent` | [OTP](../agents/otp/abl/workflows/AIS_Pnp_OTP_Agent.agent.abl) | `01a24040-e870-7aa8-9250-10f098300773` | None reported |
| `AIS_Profile_Check_Test` | [Profile Check Test](../agents/profile-check-test/abl/workflows/AIS_Profile_Check_Test.agent.abl) | `01a25a34-7b6b-7b74-845e-4c535e21c4ea` | TBD |

The complete project export was not copied into the repository because configuration contained a phone-like value requiring review. Local tools and configuration are therefore not a synchronized project package.

On 2026-12-17, the six current Artemis working drafts were read again for local reconciliation. OTP and Profile Check Test already matched. The four main local drafts retain the experimental topic-switching changes, which are not on Artemis; they are not exact copies of the live drafts. Points Account follows the current Artemis SMS timing and `AIS_PNP_SMS_ENABLED` gate, while retaining the local signup-information and clickable-link changes. Its live draft no longer included those local changes at this readback. Front Door's live initial phone value was deliberately not copied; its reset setting was retained without the value. Problems' local return cleanup and feedback flow remain unverified prototypes. No agent was updated on Artemis during this reconciliation.

In the initial 2026-12-04 validation, the five initial files and the Points Account UC101 draft passed local syntax validation. The original platform readback reported `warning` for each and `activeVersions: null`; diagnostics included `MODEL_FALLBACK_SELECTED`. At that time, no runtime behavior, handoff, or tool integration had been tested.

## Dependencies and Blockers

- On 2026-12-04, a later Artemis CLI `tools list` returned 17 imported MCP tools across the four supplied server inventories. Tool names are listed in the SOP; response contracts and required parameter sources are not fully verified.
- The MCP connection attempt failed: `Device authorization verification URL does not match the connected Studio origin.` Resolve the authentication configuration before using that MCP connection to inspect platform dependencies.
- The SOP requires existing tools, knowledge bases, and configuration variables to be reused. Some have been exercised in controlled tests, but their complete contracts and production readiness remain unverified. Review the target and obtain explicit approval before importing project tools; do not create new backend tools.
- Intent switching is not verified for all paths; OTP input and Voice behavior remain pending. Controlled trial results and limitations are recorded in the [SOP](../agents/sop/Point_and_Prive_SOP.md).
- On 2026-12-15, package validation reported four pre-existing OTP/tool issues. A temporary immediate-SMS prototype had the same four issues and was restored after testing; it is not the current working draft.
- The historical [Front Door candidate](../agents/front-door/abl/workflows/AIS_PnP_Front_Door.v0.2.0.agent.abl) and [Points Account UC101 draft](../agents/points-account/abl/workflows/AIS_PnP_Points_Account.v0.2.0.agent.abl) are not the current working drafts.

## Recorded Changes

- 2026-12-17: Updated only the Points Account working draft for current-versus-other number scope and post-log cleanup. The candidate passed isolated package validation with handoff stubs; compilation succeeded with warnings and source readback matched apart from trailing whitespace. Static checks covered the OTP reuse guards and unchanged OTP, SMS and activity-log calls. No OTP, SMS or transaction was executed. Runtime reuse, handoffs, inactivity and cleanup across agents remain unverified. No version was published or deployed; the local prototype includes the memory changes alongside its separate experimental routing changes.
- 2026-12-15: With user approval, updated the Points Account working draft to `0.6.0` with immediate SMS after the OTP retry limit. Source readback matched the local draft apart from trailing newlines; compilation succeeded with warnings. One approved Studio text session exercised three malformed entries: the SMS tool returned `200` before wrap-up, and the user confirmed receiving that SMS. The acknowledgement led to feedback and an activity-log call without a second SMS call. OTP delivery, campaign redemption and voice remain unverified. The displayed myAIS balance USSD lost its asterisks to Markdown rendering. No version was published or deployed.
- 2026-12-14: Updated and compiled the Points Account and Rewards working drafts for UC101 membership information and follow-up registration. Source readback matched the submitted drafts apart from trailing newlines; compilation reported warnings. A new Studio session reached Points Account, exercised the no-number/decline path, and observed test bypass, points status `20012`, a registration offer and decline without profile or registration calls. Other branches remained untested. A subsequent correction to suppress internal KB labels was compiled but not runtime-verified. The existing verified-number default and test OTP bypass were retained at the user's request; they are not production-ready. No publication or deployment was performed. Local ABL files were not synchronized at that time.
- 2026-12-03: Deleted `AIS_Chat_Inbound_Router` and `AIS_Inbound_Supervisor` from the target project at the user's request. Artemis CLI subsequently reported no agents.
- 2026-12-04: Created the five draft agents listed above through Artemis CLI MCP and verified their source readback. No tools were created or imported, and no agent version was published or deployed as part of this work.
- 2026-12-04: Updated the Points Account working copy to the UC101 local draft through Artemis CLI and verified source readback. The platform lists a new draft snapshot `draft-1796377535405-83a75244` (`01a24071-e3b0-7a26-adff-82bbd0d4d4c6`); the previous draft snapshot remains. No version was published and no deployment was performed as part of this update.
- 2026-12-14: With user approval, deleted `AIS_PnP_Product_Information`, `AIS_PnP_Register_Point`, `AIS_Pnp_OTP_Isolated_Test`, and `AIS_Points_Registration_101` from the target project. The CLI inventory afterward showed the five main agents and `AIS_Profile_Check_Test`. The Points Account working draft already calls the profile API and checks registration eligibility; the standalone test's developer-facing diagnostic output was not added to it. No agent source was updated, published, or deployed in this deletion.

## Future Change Records

For each agent created or changed on Artemis, record the agent name and ID, immutable version, environment, date, linked source files or exported package, validation and test outcomes, deployment status, and any unresolved issues. Verify the target and obtain explicit approval before applying imports or deployments.