# AIS: AIS Points and Privileges (PnP) Customer Service Standard Operating Procedures

**Document:** AIS PnP Customer Service SOPs
**Domain:** Telecommunications, loyalty programme (AIS Points)
**Purpose:** Source document for direct multi-agent implementation on Agent Platform
**Version:** 1.0 (built from project ais-inbound-privepoint, 4 Dec 2026)
**Audience:** AIS contact centre, AI Engineering
**Target project:** https://agents-al.cdc.ais.th/projects/01a23606-0474-7350-b9c8-8256a5a3e519

---

**Assumptions**
- Reuse existing MCP tools, knowledge bases and config variables in the target project. Do not create or import project tools without explicit approval.
- Every agent works in Thai and English, on chat and voice. The agent answers in the customer's language.
- Phone numbers are always masked in replies, for example 093****645.
- Agent names are exact and must not be renamed. Tool names shown in this SOP distinguish server-discovered names from project tool names; confirm the latter and their contracts before use.

---

## 1. Introduction

This document describes how AIS answers customer requests about AIS Points (the AIS loyalty programme). The AI system has one route-only front door and four specialist agents. It answers in Thai or English, on chat and voice (IVR / Genesys).

Covered workflows:
- **Routing (Front Door):** classifies every request and hands it to one specialist.
- **Checking AIS Points balance:** gives the balance and expiry for the customer's number.
- **Registering for AIS Points:** enrols an AIS number in AIS Points.
- **AIS Points registration information:** explains registration conditions and terms, then asks whether more help is needed. A request for information is not a request to register.
- **Mobile number verification (OTP):** verifies ownership of the number used for a protected flow.
- **AIS Points problems:** nine problem types after redeeming, with transfer to a human agent or a trouble ticket.
- **Rewards and privileges information:** campaigns, privileges and points transfer, from knowledge bases and the campaign-list API.
- **Common wrap-up, SMS and activity log:** the same end of every use case.

Agent topology (must be kept):

| Agent | Type | Role |
| --- | --- | --- |
| AIS_PnP_Front_Door | Supervisor, route only | Classifies intent, hands off. Never answers. |
| AIS_PnP_Points_Account | FLOW agent | Balance, registration, registration information. Default for any other request and greetings. |
| AIS_PnP_Problems | FLOW agent | AIS Points problems 1 to 9, human-agent requests, transfers. |
| AIS_PnP_Rewards_Privileges | FLOW agent | Campaigns, privileges, programme rules, points transfer. |
| AIS_Pnp_OTP_Agent | FLOW agent, shared | OTP check. Called by HANDOFF and returns to the caller agent. |

### 1.1 Common customer-facing language and wording

- Customer-facing agents use Thai or English consistently for each reply. Follow an explicit language request; otherwise use the language of the customer's latest substantive message. For a number, short selection or product name alone, retain the previous conversation language. If none is known, use the configured default.
- Use concise, natural, polite language. In Thai use "ค่ะ", "พอยท์" and "สิทธิ์" where appropriate; in English use "points" and "chance" where appropriate. Preserve brand names, product models, amounts, dates and links exactly; translate surrounding descriptions and terms without changing their meaning.
- Answer the question actually asked. When several options match, distinguish them using supported details and ask the customer to select one; do not guess a selection. Retain the displayed order for a numbered reply and clarify if the choice is ambiguous or unavailable.
- Ask one question at a time. While waiting for an option or other clarification, do not append the general wrap-up question. Give the wrap-up after the answer is complete.
- These are shared requirements, not proof of implementation across agents. The Rewards local prototype is being adapted first; other agents and chat/voice behavior require verification.

---
 ห
## 2. Routing (Front Door)

### 2.1 Purpose
Front Door is the sole authority for classifying a new customer request and choosing its specialist. Replies that continue an active task and protected verification input are not new requests merely because they are new messages.

### 2.2 Trigger Conditions
- Every new session and every message that returns to the router.

### 2.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Customer message | Yes | Thai or English |
| genesys_conversation_id | Conditional | Voice. From session.genesysConversationId and similar keys |
| channel_caller_ani | Conditional | Caller number on voice. READONLY. Passed to children |
| channel_called_dnis, channel_call_id, channel_session_id | No | Passed to children for logging |
| sms_recipient | No | From user.registered_mobile. Passed to Rewards only |

### 2.4 Process Flow

**Step 1: Read channel data at session start**
- Copy the Genesys conversation id, ANI, DNIS, call id and session id into session memory.

**Step 2: Classify the intent**
- human_agent_request: the customer asks for a person.
- pnp_problem_request: any problem after redeeming (see Section 7).
- rewards_privileges_request: discover, compare or use offers, privileges, programme rules, eligibility, points transfer.
- any_request: balance, expiry, registration, greetings, small talk, and any other AIS service question.

**Step 3: Hand off**
- human_agent_request or pnp_problem_request → AIS_PnP_Problems.
- rewards_privileges_request with a parcel or delivery word (parcel, deliver, tracking, พัสดุ, จัดส่ง, ตีกลับ, ชำรุด, ยังไม่ได้รับ) → AIS_PnP_Problems.
- Other rewards_privileges_request → AIS_PnP_Rewards_Privileges.
- Everything else → AIS_PnP_Points_Account.
- Pass full history and the channel fields. The current Artemis working draft uses `EXPECT_RETURN: false`; this describes the existing behavior, not an implementation of the central-routing requirement below.

### 2.5 Business Rules
- The Front Door never replies to the customer, never asks a clarifying question, and never uses emoji.
- Classify by the customer's goal. "Which offers can I get?" is Rewards. "I redeemed and got nothing" is a problem.
- "I can't see or check my points" is Problem 4, even without "USSD" or "*550*2#".
- A problem intent always goes to Problems, even if the message mentions the balance.
- No ESCALATE in the Front Door. Human-agent requests go to Problems, which logs and transfers.

### 2.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Greeting only ("สวัสดีค่ะ", "hi") | any_request → Points_Account, which offers help |
| Request outside AIS Points (billing cycle, Wi-Fi, roaming) | any_request → Points_Account, which states its scope |
| Classifier sends a parcel problem to Rewards | Keyword rule above sends it to Problems |
| Unclassifiable message | any_request → Points_Account |

### 2.7 Multi-question and unclear requests (approved guidance; implementation pending)

- Front Door alone classifies each new intent and decides its destination, including each question in a multi-intent message and a change of topic during an active conversation. Specialists answer or perform their own assigned work; they may recognize that a request is outside the current task and return the latest non-sensitive question, but must not choose another specialist for a new intent.
- A specialist-to-specialist handoff must not substitute for Front Door's decision on a new intent. Preserve existing handoffs that are steps within the same authorized task, such as OTP verification and campaign redemption, without treating sensitive verification input as a new intent; their contracts and cancellation behavior must remain intact.
- For one AIS Points and Privileges question and one out-of-scope question, answer the AIS Points and Privileges question first, then hand the conversation to Genesys/Genie. The transfer integration and its contract remain TBD; do not report a successful transfer without confirmation.
- For two AIS Points and Privileges questions, answer the first, clarify the next question, classify its intent, and answer it.
- If the system cannot understand the customer's question, ask whether they want to talk to a live agent. If they decline, ask whether they need other help and close if they do not.
- The appropriate activity-log status when a transfer is unavailable is TBD. Do not represent an unavailable transfer as successfully completed.
- These rules are not yet verified end-to-end across agents or channels.
- If a customer changes topics during an unfinished registration or redemption, cancel the pending transaction; a later attempt must start again. Preserve the existing test-only verified-number and OTP-bypass settings.
- When a customer changes intent or asks a question outside the active topic, return control and the customer's new question to Front Door for classification, then respond or route according to scope. Do not replay an old question, an earlier transaction confirmation, or sensitive verification input. For an out-of-scope request, follow the transfer requirement above rather than inventing an answer.
- This requirement applies in both directions among Points Account, Rewards/Information, and Problems: Points → Rewards, Rewards → Points, Points → Problems, Problems → Points, Rewards → Problems, and Problems → Rewards. It also applies when the active agent was reached through another specialist; direct specialist-to-specialist handoff alone does not satisfy the Front Door reclassification requirement.
- Acceptance requires repeated switching in the same session, not just one successful handoff in separate sessions. Use Points → Rewards/Information → Problems → Points → Problems → Rewards/Information → Points as a minimum chain covering all six directions. At each switch, confirm in the trace that Front Door classifies the latest request and hands it to the correct owner, with no replay of the previous task, routing loop, or carried-over retry. Also check that an in-topic reply stays with its current owner and a plain request to stop closes rather than reroutes.
- Exercise the chain without submitting a phone number or OTP: switch at the Points and Problems collection prompts and after a Rewards/Information answer. Test switching during an Information clarification and after a nested specialist handoff separately. The OTP exception still applies: an active verification must not forward OTP input for topic classification.
- A Front Door-only `primary_queue` trial on 14 Dec 2026 did not satisfy the required sequencing or the mid-flow topic switch in Text chat; the previous Front Door working draft was restored. The OTP interruption and voice paths were not tested.
- The initial trial was restricted to Front Door; the user has since allowed changes to other agents. The project Reasoning Pipeline is currently disabled; documentation says the supervisor's `parentReturn` setting requires it. Whether enabling it can safely interrupt the current FLOW agents and cancel an unfinished request is unverified.
- A second Front Door-only trial temporarily enabled the project Reasoning Pipeline and compiled successfully. In one new test session, both a two-question message and an unclear message returned a generic error; the CLI trace request returned 404 and the session was not resumable in Studio. The cause was not established. The Front Door working draft and project Pipeline setting were restored and verified; no other agents were updated and no transactions were performed.
- A user-approved Studio retry with the same Front Door draft and Pipeline enabled produced an answer, but answered both P&P questions together rather than clarifying the second. During registration, an explicit cancellation and new topic, followed by an unclear message, each repeated the number-selection question. No registration was submitted. The Front Door baseline and disabled Pipeline setting were restored again. P&P plus out-of-scope, OTP interruption and voice remain unverified.
- In the Studio trace for the topic-change turn, Points Account remained active and proceeded from number choice to reply classification and re-asking; the request was not returned to Front Door. A return handler can replay a forwarded customer message only after control actually returns. How Front Door alone can interrupt the active FLOW and safely cancel its pending work remains unverified.
- A return-handoff trial was prepared from the current Points Account working draft after the user approved using it as the baseline. Package validation reported a circular dependency between Points Account and Front Door. The two agents compiled individually, with warnings, and were temporarily updated for one Studio session with user approval.
- In that session, a request to cancel registration and ask about food privileges while the number choice was pending was classified as a switch. The trace showed Points Account returning to the waiting Front Door, which routed to Rewards; the customer received a food-privileges response. No registration, redemption or transfer transaction was submitted during the test. This is one direct-path result, not proof of package validity or general correctness.
- Both working drafts were restored and their readback matched the pre-trial snapshots. The trial does not cover nested agent paths, number-entry turns or protected OTP input; ordinary replies, mixed consent and new questions, and preservation of verified-number/OTP bypass behavior were not runtime-tested. Stale parent markers and cancellation-state handling also require review before broader use.
- A separate approved Studio session tested the restored drafts without changing agents. After Rewards answered an information request, a new problem request was routed directly from Rewards to Problems, not through Front Door. The Rewards activity-log tool returned OK. While Problems was asking for a number, a request to cancel the problem and ask about another privilege was treated as an invalid number and the number was requested again; the new intent was not returned or answered. No number or OTP was entered, and no registration, redemption or ticket was submitted. A topic switch during an Information clarification remains untested.
- In the same session, a further request to cancel the problem and ask about registration was also treated as an invalid number; Problems remained active and did not return the question to Front Door. No number or OTP was entered.
- A later approved trial temporarily changed the direct Front Door → Problems route and guarded the Points and Rewards routes to Problems. In one Studio session, an invalid synthetic numeric reply was re-asked as before; then a request for registration information caused Problems to return to Front Door. The trace showed Front Door → Rewards → Points Account, and Points Account answered the information request. When the customer then asked about food privileges while Points Account awaited number choice, it asked the number question again. No real number or OTP was entered and no ticket, registration or redemption was submitted.
- All four working drafts were restored and verified after that trial. The Points snapshot preserved changes found on Artemis immediately before the trial. The Problems prototype only handles the direct-parent number-entry case; nested return paths, other input steps and OTP remain untested. Individual compile success does not resolve the previously observed package dependency cycle, and the trial is not a completed implementation.
- On 15 Dec 2026, an isolated synthetic two-agent package using a conditional `RETURN_HANDLERS` replay validated without errors or warnings and without a child-to-parent handoff edge. A separate synthetic package with reciprocal sibling handoffs failed dependency validation for a cycle. These validator results alone do not prove runtime behavior; existing reciprocal specialist routes require redesign rather than assuming the synthetic result validates the project.
- A subsequent approved Text Studio session tested a temporary conditional-return draft on the direct Front Door → Points Account path. While Points Account was waiting for a number choice, the customer changed to a privileges-information question. The trace showed the switch marker set, Points Account returning to Front Door, Front Door resuming intent classification, and a handoff to Rewards, which answered the new question. No number, OTP, registration or redemption was submitted.
- The four trial agent drafts were restored after checking for drift, and each readback matched its pre-trial baseline; the Points baseline included the latest pre-trial SMS and closing changes. This single result does not establish correct ordinary completion, mixed replies, nested paths, every input step, voice, OTP interruption, state preservation or full project package validation. The restored drafts do not implement this trial.
- A further approved one-session Text trial made Rewards → Points returnable and attempted to propagate the switch marker through Rewards to Front Door. The first request unexpectedly entered Points before Rewards. A subsequent registration-information request produced a generic error; the trace reported consecutive empty model responses in Rewards. A retry reached Points from Rewards but also produced a generic error before the intended number-choice prompt. Thus nested return and propagation were not exercised; the trace does not establish the cause of the second error. Rewards called the activity-log tool. No number or OTP was entered and no registration, redemption, transfer or ticket was submitted. All four working drafts were restored after drift checks and verified against their baselines.
- The locally installed CLI parser's return-handler parsing recognizes `RESPOND`, `CLEAR`, `CONTINUE` and `RESUME_INTENT`, but does not recognize `RESUME_INTENT_WHEN`. This does not by itself establish the server runtime's behavior; it makes the earlier synthetic validation and positive switch test insufficient evidence that the condition prevents replay on ordinary completion. Do not rely on that conditional guard until server support and the no-switch return path are verified.
- In a further approved one-session Text trial, a temporary test-only branch completed Points Account without setting the switch marker or sending a response. The trace showed return to Front Door with `handoff_return_continue` and no resumed intent; the customer saw a generic error. In the same session, a new balance request followed by a switch to rewards set the marker and produced `handoff_return_resume_intent`, followed by a Rewards answer. This distinguishes the two marker outcomes in this controlled direct-parent test despite the local parser discrepancy; it does not prove normal customer-facing completion works, because the test branch intentionally produced no response. Nested propagation, all input stages and safe handling of sensitive input remain unverified. No number, OTP or transaction was submitted. All four working drafts were restored after drift checks and their readbacks matched their baselines.
- In the next approved one-session Text trial, Front Door → Rewards → Points reached the number-choice prompt. On a new problem request, Points detected the switch and returned to Rewards, but Rewards resumed its old points-routing state and invoked Points again rather than returning to Front Door. The customer saw a generic scope response rather than an answer to the problem. The trace also showed the switch-classification model writing both control markers through `__set_context__`; those markers therefore require model-write protection before use. No number, OTP or transaction was submitted. The four trial drafts were restored and verified.
- A subsequent approved Text trial compiled the revised prototype and repeated the nested scenario. Points returned to Rewards, which cleared the old handoff state and completed to Front Door. However, the trace showed Front Door continuing its prior route into Rewards again, then Rewards → Points → Problems; it did not show the conditional resume-intent handler at the nested Front Door return. Problems asked for a number, but the route did not meet the requirement for Front Door to classify the new question before proceeding. No number or OTP was entered and no registration, redemption, transfer or ticket was submitted. All four working drafts were restored after drift checks and verified against their baselines. This trial does not prove ordinary completions, marker protection against attempted model writes, or the remaining paths.
- A further approved Text trial used conditional resume-intent handling at both nested return levels. For one Rewards → Points → problem-switch case, the trace showed Points returning to Rewards, Rewards resuming intent and returning to Front Door, and Front Door resuming intent and handing off to Problems. Problems then asked for a number. When the customer changed the question again while Problems awaited that number, Problems treated it as an invalid number instead of returning it to Front Door. No number or OTP was entered and no registration, redemption, transfer or ticket was submitted. The four trial drafts were restored and verified; the Points restore preserved SMS changes found on Artemis immediately before this trial. This single successful nested path does not establish full coverage, ordinary completion safety, protected-input handling or package validity.
- Another approved Text trial added a number-entry switch guard for Problems only when Front Door was its direct waiting parent. The initial problem request instead routed Front Door → Rewards → Problems, where the guard was deliberately disabled because Rewards did not wait for Problems to return. A short invalid synthetic numeric reply was re-asked; a subsequent change of topic was also treated as an invalid number. Thus the intended direct-parent switch was not exercised, and nested Problems return remains unsupported by this prototype. No real number or OTP was entered and no registration, redemption, transfer or ticket was submitted. All four working drafts were restored and verified, including the current Points SMS changes.
- A further approved Text trial made Rewards → Problems returnable to test nested propagation. Its initial information request produced a generic error; the trace included a maximum-iterations warning at the Points Account `to_rewards` step. A retry reached Problems through Points Account, not through the intended Rewards → Problems route, so the proposed nested return was not exercised. No number or OTP was entered and no registration, redemption, transfer or ticket was submitted. All four drafts were restored and verified. The cause of the generic error was not established.
- In an approved Text session using the restored drafts and a real test device, the OTP flow reached its protected code prompt after the send step. A request to cancel the points check and ask about rewards instead was treated as an invalid OTP attempt; the OTP agent remained active and reported two attempts remaining. The request arrived more than five minutes after the OTP prompt, so this does not establish behavior within the configured OTP lifetime. No OTP was entered or read, and no points lookup, registration, redemption, transfer or ticket was performed. SMS delivery to the device was not verified.
- In a further approved Text trial, a temporary prototype made Rewards → Problems returnable. When the customer changed from a problem to rewards while Problems awaited a number, the trace showed Problems → Rewards → Front Door, resume-intent at both returns, and Front Door → Rewards. Rewards answered the new topic, but its response was in English despite a Thai question. A subsequent change from the rewards clarification to a points-balance request went directly from Rewards to Points, bypassing Front Door, so the trial did not meet the full routing requirement. No number, OTP or transaction was submitted. All four drafts were restored and verified; normal completion, other input steps and package validation remain unverified.
- On 18 Dec, two approved Text trials isolated a direct Points → Front Door → Rewards switch. The first handoff was permanent despite a matching returnable route and produced an error; replacing the existing Points route rather than adding a duplicate yielded a successful direct return and Rewards answer in the second trial. The latter used unconditional intent replay and does not establish safe ordinary completion, multi-intent handling, or other directions. Activity logs were called; no phone number, OTP, SMS, or registration, redemption, or transfer transaction was submitted. Both working drafts were restored and verified. See [routing trial details](../front-door/routing.md#direct-return-trials-18-dec-2026).
- A subsequent approved Text trial traced all six requested switches through Front Door in one session, but repeated the registration-information answer, asked to register when only information was requested, and answered a Thai Rewards request in English. Multi-intent, nested handoffs, protected inputs, voice, and package validation remain open. All four drafts were restored and verified; see [six-direction trial](../front-door/routing.md#six-direction-trial-18-dec-2026).
- The platform documentation states that a resident reasoning step continues to own subsequent messages without rerunning upstream input gates, and that some digressions during an unfinished gather are queued rather than interrupting it. These documented behaviors must be accounted for before extending the prototype to rewards clarifications and protected OTP input; they do not establish that a safe universal interrupt is available. See [FLOW](https://docs.kore.ai/agent-platform/abl/reference/flow) and [flow digressions](https://docs.kore.ai/agent-platform/abl/how-to/handle-flow-digressions).

---

## 3. Checking AIS Points Balance (use case 1)

### 3.1 Purpose
Tell the customer the AIS Points balance and the points that expire soon for a number they own.

### 3.2 Trigger Conditions
- "How many points do I have?", "เช็คคะแนน AIS Points", "points balance for 08x…", "when do my points expire?"

### 3.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Has an AIS number | Yes | Yes/no question, decided by fixed TH/EN rules |
| Current number or another number | Yes | Always asked after any yes |
| Mobile number | Yes | 10 digits, starts with 0 |
| OTP | Conditional | Required unless a current-number verification is reusable under Section 6 |

### 3.4 Process Flow

**Step 1: Ask "Do you already have a mobile number registered with AIS?"**
- Decide yes/no with fixed Thai and English rules first (no and unsure rules before yes rules). Use the model only as a fallback, and only for yes or no.
- A reply that is only a number does not count. Ask the same question again.

**Step 2: Ask "Would you like to check the current number you are using, or another number?"**
- Always ask this after any yes. Never skip it, even if the customer typed a number earlier.
- On the first request, do not ask "Is 09x your current number?". For a later request in the same conversation, confirm the masked, previously verified current number before reusing it, as specified in Section 6.

**Step 3a: Current number**
- Obtain and validate the 10-digit number. Verify it by OTP before the points lookup unless the current-number verification is reusable under Section 6.

**Step 3b: Another number**
- Ask for the 10-digit number and say an OTP will be sent by SMS. Hand off to AIS_Pnp_OTP_Agent (Section 6).
- OTP failed → Step 6.

**Step 4: Points balance lookup**
- Imported project tool: `nlp_px_pointpriv__getcustomerpointslistlegacyapi`, from `nlp_px_pointpriv` / `getCustomerPointsListLegacyApi`. The previously named `getcustomerpointslist_v2` does not appear in the supplied inventory.
- The project tool declaration lists `mobileNo: string` and `transId: string`; a supplied MCP `tools/call` example uses both. Use approved synthetic data in tests; the transaction ID generation rule remains unverified.
- The supplied successful MCP response has `isError: false` and a JSON payload in `content[0].text`. The payload example contains string `status` `"20000"`, `description` `"SUCCESS"`, numeric `balancePoints`, and a `pointsBucket` array with numeric `points` and string `expiredDate` values. It also contains `mobileNo`, `customerId`, `transId`, and `registerDate`; treat customer identifiers and mobile numbers as sensitive.
- Confirm whether the imported project tool returns this MCP envelope or the decoded payload, the complete output schema, date semantics, and how to select points that expire soon. The example alone does not establish the full contract or equivalence to the previous tool.
- The observed success status is `"20000"`; the original handling for `20012`, `20021`, and other statuses remains unverified. Confirm their meaning before implementing the registration branch or other error handling.

**Step 5: Wrap-up** (Section 9).

**Step 6: OTP failed**
- Say "Sorry, this number couldn't be verified right now." and give the fixed OTP-failed information with the myAIS link (config AIS_POINTS_ACCOUNT_LINK).
- SMS-3 (OTP failed, with link) follows the wrap-up reply except when the OTP retry limit is reached.
- After three wrong OTP attempts, start the existing SMS-3 flow immediately rather than waiting for the wrap-up reply. Keep the existing campaign-redemption exception: do not send SMS-3 for a failed campaign redemption. A failed or unconfirmed SMS request must not be reported as sent.
- On 15 Dec 2026, the Points Account `0.6.0` working draft was updated and compiled with warnings. In one approved Studio text session, three malformed entries reached the retry limit and one SMS call returned `200` before wrap-up; the user confirmed receiving that SMS. After acknowledgement, the trace showed feedback, an activity-log call and completion without another SMS call. OTP delivery, campaign redemption, other failure cases and voice were not verified.
- The myAIS balance answer in that session displayed the USSD without its asterisks because the chat rendered them as Markdown emphasis. This needs correction and verification.
- An approved temporary trial counted three deliberately malformed entries under the existing OTP draft, then called SMS-3 before the wrap-up question. The SMS tool returned `resultCode` 200; delivery was not verified. The follow-up acknowledgement ended its turn in the reasoning step before `wrap_sms` ran, so the duplicate-prevention and post-wrap-up logging paths remain unverified. The temporary Points draft was restored and its readback matched the pretrial draft. This trial does not validate the pending four-digit input requirement.
- Package validation reported four existing OTP/tool issues both before and after the prototype; the full package did not validate.

### 3.5 Business Rules
- A number is valid only if it has exactly 10 digits and starts with 0.
- Invalid number: ask again, up to 3 times. After 3, go to the OTP-failed path.
- Unclear yes/no: ask again with "Sorry, I didn't quite catch that." prefix, up to the re-ask limit.
- verified_msisdn and channel_caller_ani are READONLY. The model must never write them.
- SMS-1 (balance) is sent to the checked number after the wrap-up reply.

### 3.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Customer gives the number before being asked | Ignore it for routing. Still ask current/other, then the number |
| Points API timeout | Service unavailable message with myAIS link |
| Customer says "no" to having a number | Explain registration needs an AIS number. Offer join AIS. Go to wrap-up |
| Customer asks a new question mid-flow | Treat as a new request at wrap-up and route again |

---

## 4. Registering for AIS Points (use case 2)

### 4.1 Purpose
Enrol an AIS number that is not yet an AIS Points member.

### 4.2 Trigger Conditions
- "Register me for AIS Points", "สมัคร AIS Points", or a balance check that returns status 20012 / 20021.

### 4.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Mobile number | Yes | Same number steps as Section 3 |
| Consent to register | Yes | Yes to "Would you like to register for AIS Points?" |
| Subscriber profile | Yes | Imported tool `atn_px_pointpriv__getsubscriptionprofilebymobileorsim`; confirm its contract |

### 4.4 Process Flow

**Step 1: Get the number** (Section 3, Steps 1 to 3), then call the points API.
- 20000 → "Your number is already registered" and give the balance.
- 20012 / 20021 → Step 2.

**Step 2: Ask "Would you like to register for AIS Points?"**
- Fixed yes/no rules in Thai and English ("สนใจ", "interested" count as yes).
- No → outcome "Customer declined registration" → wrap-up.

**Step 3: Only after yes, call the profile API**
- Imported tool: `atn_px_pointpriv__getsubscriptionprofilebymobileorsim`. Its declaration requires `channel`, `username`, and `correlationId`; their approved sources and its response schema are TBD.
- Profile call fails → "You can register for AIS Points in the myAIS app: {link}" → wrap-up.
- Number not in service → "This number isn't in service, so it can't be registered for AIS Points." → wrap-up.
- Corporate number → search the knowledge base for corporate registration information and say it → wrap-up.
- Not an AIS number → "This number isn't an AIS number. Join AIS to collect AIS Points and enjoy member privileges." → wrap-up.
- Individual AIS number → Step 4.

**Step 4: Registration request**
- Imported tool: `nlp_px_pointpriv__redeemprivilegelegacyapi`. Confirm its input and response schemas and suitability for registration before implementation.
- The originally specified body is transactionID (RDP-yymmdd-HHmmss000), msisdn and shortcode "*550#"; confirm these fields against the actual tool contract.
- The original outcomes are 20000 → registration in progress and wait for confirmation SMS; other → service unavailable. Confirm the status mapping before use.

### 4.5 Business Rules
- The profile API runs only after the customer says yes to registration.
- Only individual AIS numbers in service can be registered.
- The bot does not send its own registration SMS. The registration API sends the confirmation (to confirm with AIS).

### 4.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Registration API returns an error code (for example E:04355) | Service unavailable message → wrap-up |
| Customer is unsure about registering | Re-ask. After the limit, treat as declined |
| Customer asks about conditions before deciding | Answer from the knowledge base, then ask again |

---

## 5. AIS Points Registration Information (use case 3)

### 5.1 Purpose
Explain AIS Points registration, business conditions and terms without starting a transaction.

### 5.2 Trigger Conditions
- "How do I join AIS Points?", "AIS Points conditions", "เงื่อนไขการสมัคร AIS Points".

### 5.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Question topic | Yes | Searched in the knowledge base |

### 5.4 Process Flow

**Step 1: Answer from the knowledge base.** Do not ask for a mobile number or start OTP for an information-only request.

**Step 2: Ask whether the customer needs more help.** Follow the common wrap-up in Section 9. An explicit new request to register or check a balance can start its own flow under Section 4 or 3, respectively.

### 5.5 Business Rules
- The KB answer is given in the customer's language.

### 5.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| KB has no answer | Say the requested information is not available and direct the customer to myAIS |
| Membership conditions sent to Rewards by the Front Door | Known routing gap. Accept the Rewards answer |

---

## 6. Mobile Number Verification (OTP)

### 6.1 Purpose
Prove the customer owns a number before showing or changing its data.

### 6.2 Trigger Conditions
- HANDOFF from an authorized caller with otp_mobile set, when the number requires ownership verification.

### 6.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| otp_mobile | Yes | 10 digits, sent as 66XXXXXXXXX |
| OTP code | Yes | Exactly 4 digits |

### 6.4 Process Flow

**Step 1: Identify the number and verification scope**
- Retain the verified current number while the customer continues the same conversation; a new question or a handoff must not clear it. Before reusing it for a later request, show the masked number and obtain the customer's confirmation.
- Reuse its verification only for the same number in the same session, less than 10 minutes after successful verification. Missing, future or expired verification timestamps require a new OTP.
- Another number requires a new verification. Retain it only until the activity log has been attempted, then clear the number and its other-number state; do not retain it for another request or replace the verified current number with it. Preserve any closing work that needs the number before clearing it.
- When the customer has no further questions and ends the conversation, clear the retained current number and its verification state after any closing work that requires them. Never retain an OTP code for reuse.

Implementation status: the 2026-12-17 Points Account working draft was updated to distinguish current and other numbers and clear transaction fields after the activity-log attempt. Compilation and source readback passed, but verification reuse, cleanup, handoffs, inactivity and conversation-end behavior remain untested at runtime. Other agents' session-end behavior has not been verified.

**Step 2: Send the OTP**
- Imported tool: `gsso_px_pointpriv__sendotpviasmsoremail`. Confirm its input and response schema before implementation.
- Original required values: service "IVRACC", otpChannel "sms", otpDigit 4, refDigit 4, accountType "all". Verify the actual parameter names against the tool schema.
- Failure → "Sorry, this number couldn't be verified right now." Return failed.

**Step 3:** Say "We've sent a 4-digit one-time password by SMS. Please tell me the code." On voice, accept spoken digits.

**Step 4: Validate the code format.** Not 4 digits → "Sorry, the request is invalid. Please try again." The 3rd invalid code counts as a wrong OTP.

**Step 5: Confirm the OTP** using imported tool `gsso_px_pointpriv__confirmonetimepassword` and the transactionID from Step 2. Confirm its input and response schema before implementation.
- Original success condition: code 2000 + SUCCESS → return success. Confirm this mapping against the actual tool response.
- Wrong → "Sorry, the mobile number verification was not successful. Would you like to try again?" Yes → new OTP. No → return failed.

**Step 6: Expired code** → "Your verification code has expired. Would you like us to send the OTP again?"

### 6.5 Business Rules
- Maximum 3 code attempts. Then "Sorry, you have reached the retry limit. Please try again later." Return failed.
- While OTP verification is in progress, do not switch to another topic. The user requested that only a submitted four-digit code count as an attempt; the Chat textbox and Voice input behavior are pending confirmation, so the existing collection behavior has not yet been changed.
- An OTP is valid for 5 minutes.
- Re-asking the retry or expired question must not add "Sorry, I didn't quite catch that."
- Return otp_status ("success" or "failed") and otp_reason to the calling agent.

### 6.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| GSSO send fails | Return failed, reason send |
| Customer gives letters or spaces | Invalid input re-ask |
| Unclear yes/no to retry | Re-ask the same question |
| Idle for 600 s | Session ends |

---

## 7. AIS Points Problems

### 7.1 Purpose
Find the customer's AIS Points problem, collect the details, and solve it, raise a ticket or transfer to a human agent.

### 7.2 Trigger Conditions
- Any problem after redeeming, a complaint, a delivery problem, or "talk to an agent" / "ขอคุยกับเจ้าหน้าที่".

### 7.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Mobile number | Yes | Has a number → current or another → number. No OTP |
| Subscriber profile | Yes | getsubscriptionprofilebymobileorsim. Used for state and chargeType |
| Problem details, campaign, USSD | Conditional | Per problem type |

### 7.4 Process Flow

**Step 1: Human-agent request** → log, then transfer with call_transfer (Genesys routing). If the transfer is unavailable, say so and ask "anything else?".

**Step 2: Get the number and the profile.** Imported tool: `atn_px_pointpriv__getsubscriptionprofilebymobileorsim`; confirm its contract and required parameter sources before use. Number not active → offer transfer. Profile error → service unavailable.

**Step 3: Route by problem**
- P1: points deducted but promotion or package not received → ask "Were points deducted?" Yes → summary and transfer. No → "Your points have not been deducted. Please try redeeming again."
- P2: no code after redeem, or shop did not accept → ask details and campaign → deducted check → summary and transfer.
- P3: cannot find the code after closing the app → ask campaign or USSD and redeem time. Same day and over 15 minutes → transfer. Not the same day → "the code can't be checked". Otherwise → "You can find the code in the myAIS app: AIS Points → redeem history" + SMS with MYAIS_CODE_INFO_LINK.
- P4: cannot check balance with *550*2# → "Did you dial *550*2#?" Yes → transfer. No → KB answer, offer a balance check (hand to Points_Account).
- P5: cannot redeem a campaign or privilege → KB guidance. Still needs help → transfer.
- P6: did not receive AIS Points → split by chargeType (Pre-paid or other). Ask whether the date to receive points has passed. Passed → transfer. Not passed → KB information.
- P7: complaint → ask campaign, what happened, brand or branch → imported tool `im_px_pointpriv__createtroubleticketcase` → "Thank you for your feedback." Confirm the contract and required category, symptom, owner and other values before implementation.
- P8: any other problem → ask details, confirm a short summary → transfer.
- P9: premium delivery → tracking (ask item and delivery period; within period → wait message; still want help → transfer), returned parcel → transfer, incorrect / missing / faulty / damaged item → transfer.

**Step 4: Transfer summary.** Before every transfer, say the masked number, the problem, and the collected details, then "Transferring you to an agent, please wait."

**Step 5: Wrap-up** (Section 9).

### 7.5 Business Rules
- Every transfer is logged first.
- P3 transfer only when redeemed the same day and more than 15 minutes ago.
- Unclear answers are re-asked. After the limit, the problem's default is transfer.

### 7.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Transfer fails | "Sorry, I couldn't transfer you to an agent right now. Please try again later." → anything else? |
| Ticket API fails | Apologise, log, wrap-up |
| Customer asks for balance inside a problem | Hand to Points_Account |

---

## 8. Rewards and Privileges Information

### 8.1 Purpose
Answer questions about AIS Points campaigns, privileges, programme rules and points transfer.

### 8.2 Trigger Conditions
- "What can I redeem?", "food privileges", "LINE sticker", "Grab / LINE MAN", "lucky draw", "transfer points to a partner".

### 8.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Use case / category | Yes | UC001 to UC010, UC104 |
| Chosen offer | Conditional | When several match |
| Transfer direction | Conditional | AIS transfer or partner transfer |

### 8.4 Process Flow

Working-draft deviation approved by the user: Food Delivery uses the campaign-list API, with the KB for deeplinks and fallback. The original process below remains the SOP baseline; production contracts and behavior still require confirmation.

**Step 1:** Understand the turn and pick the language.
**Step 2:** Pick the use case. For premium delivery, lucky draw, entertainment and telecom packages, use imported tool `nlp_px_pointpriv__getcampaignlistlegacyapi` after confirming its request/response contract. Otherwise search the knowledge base.
**Step 3:** Judge relevance. One match → show it. Several → list options and ask which one. None → no-match message.
**Step 4:** Show the item with the myAIS deep link for its category (MYAIS_LINK_UC* config).
In Studio chat, display myAIS link labels as `คลิก` (Thai) or `Click` (English), with the original approved URL as the destination. If there is no link, do not show a clickable label. This presentation change does not replace the URL in SMS or introduce an API field.
**Step 5:** Send the SMS with the link (only if AIS_PNP_SMS_ENABLED is "true"), then log.

### 8.5 Business Rules
- Redemption by the bot is disabled.
- Never read or guess an offer that is not in the API or KB result.

### 8.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Campaign-list API fails | Fall back to the KB. If that fails, service unavailable |
| Unclear offer choice | Clarify once, then show categories |

---

## 9. Common Wrap-up, SMS and Activity Log

### 9.1 Purpose
End every use case the same way in all agents.

### 9.2 Trigger Conditions
- Any use case reaches its result.

### 9.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| pb_outcome / txn type and status | Yes | Set by each use case |
| Channel | Yes | chat or IVR |

### 9.4 Process Flow

**Step 1:** Ask "Is there anything else I can help you with?"
**Step 2:** Label the reply by fixed rules: no / thanks → end; yes → offer help; any other text → a new question.
**Step 3:** Send the SMS for the use case (SMS-1 balance, SMS-3 OTP failed, Problems code SMS) with srps_px__createsmsindividual, sender "AIS", unless SMS-3 was already attempted immediately after the OTP retry limit.
**Step 4:** Write an activity log with the channel (chat or IVR) and outcome using imported tool `im_px_pointpriv__createexternalactivitylogrequest`. Confirm its contract and required parameter sources before implementation.
**Step 5:** End → "Thank you for contacting AIS." More help → "Sure, what can I help you with?" and back to the router. New question → back to the router.

### 9.5 Business Rules
- No SMS before the customer replies to "anything else?", except SMS-3 after the OTP retry limit. No activity log before that reply.
- An SMS failure never blocks the log.
- Idle timeouts: Front Door 120 s, Points_Account and Problems 300 s, OTP 600 s.

### 9.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Customer is silent at "anything else?" | Session ends on idle. Log through the session-end workflow (open item) |
| Log API times out | Continue. Do not tell the customer |

### 9.7 Approved Common Wrap-up Change
- The requirements below supersede the sequence in Section 9.4 as the approved target; existing drafts may still follow the earlier sequence.
- Apply the common question and follow-up flow to the main project agents except the OTP agent. OTP returns to its caller without an additional wrap-up question. The standalone developer-only Profile Check Test is excluded.
- When the current request is resolved, ask “มีอะไรให้ช่วยเพิ่มเติมไหมคะ” (“Is there anything else I can help you with?”) and wait for the customer's reply. Resolving the current request is not the same as ending the conversation. If the customer has already explicitly asked to end the conversation, do not ask again.
- When the customer is finished: thank the customer, show feedback when enabled, attempt the activity log, then finish.
- When the customer wants help with another topic: record the previous outcome and return the new question to Front Door for classification. If the topic is not yet provided, ask what help is needed first.
- Preserve the verified current number across follow-up questions and handoffs; clear it at conversation end. Clear another number and its state after the activity log has been attempted, as specified in Section 6.
- Preserve the immediate SMS-3 exception after the OTP retry limit and the campaign-redemption exception in Section 3.
- These requirements are not yet implemented consistently. Front Door return handling, nested specialist handoffs, feedback and activity logging require validation.
- Profile checking is part of Points Account. The user confirmed that the separate developer-only `AIS_Profile_Check_Test` is outside the scope of this change; it is not deleted or exposed to customers.
- In one approved Studio text session, a temporary Front Door and Rewards prototype answered a rewards-information question. When the customer requested more help without specifying a topic, Rewards attempted the activity log and asked what help was needed. A subsequent registration-information question returned to Front Door, which resumed intent routing and handed off to Points Account. No number, OTP or transaction was submitted. The two drafts were restored and their readbacks matched their baselines. This trial does not verify a direct new question at wrap-up, end-of-conversation feedback, nested handoffs, other agents, voice or full package validation.
- In a second approved text session with the same temporary prototype, a direct new Rewards question caused an activity-log call, then returned to Front Door, which resumed intent routing and handed off to Rewards. After the answer, a thank-you reply unexpectedly caused Rewards to hand off to Points Account; the response was "ยินดีค่ะ". The trace did not show the intended final feedback and activity-log sequence. This trial therefore failed the common closing requirement. No number, OTP or transaction was submitted. Both drafts were restored after a drift check, and readbacks matched their baselines.
- In a third approved text session, a revised temporary Rewards prototype handled the same direct-new-question scenario: the previous activity-log call was followed by Front Door intent resumption and a Rewards handoff. Rewards answered and asked the common question. A thank-you reply led to a thank-you response, an enabled feedback prompt, an activity-log call reported as OK, and completion. No feedback rating, number, OTP or transaction was submitted. Both drafts were restored after a drift check, and readbacks matched their baselines. This single successful path does not prove reliability, the acknowledgement fallback, nested specialist handoffs, other agents, voice or full package validation.
- In an approved direct Problems text session, a temporary closing-flow draft compiled with warnings. The profile result led to the existing non-AIS branch, whose result-code interpretation remains unresolved. After the wrap-up question and an acknowledgement, the trace showed thank-you, the enabled feedback prompt, an activity-log call reported as OK, and completion. No rating, OTP, SMS or transaction was submitted. The Problems draft was restored after a drift check and matched its baseline on readback. This does not validate normal problem resolution, another-topic routing, nested handoffs, voice or package validation.
- A later approved text trial rebased the temporary Front Door and Rewards prototypes on the current platform drafts, preserving the newer verified-number and Food Delivery SMS logic. After a Rewards answer, a new problem question caused a successful activity-log call and a return to Front Door with `handoff_return_resume_intent`. Front Door attempted Problems but its handoff was blocked because `intent.category` still held the earlier Rewards intent. Front Door then handed back to Rewards, which handed directly to Problems. The requested Front Door routing therefore did not pass. No number, OTP, SMS or transaction was submitted. Both drafts were restored after a drift check and matched their current baselines on readback.
- In the next approved text trial, the Rewards baseline had gained SMS handling for additional reward topics, so the trial was merged onto that newer draft. A temporary Front Door variant used semantic route guidance with channel availability guards rather than requiring the previous intent category. Both trial drafts compiled with warnings, but the first general rewards question did not produce an answer: Front Door sent it to Rewards, Rewards set its status to Points, and subsequent handoffs between Rewards and Points ended in a generic error. The intended Rewards-to-Front-Door-to-Problems switch was not reached, so semantic routing remains unverified. No number, OTP, SMS or transaction was submitted. After a drift check, both drafts were restored and their readbacks matched the baselines immediately preceding this trial.
- In a further approved text trial using the same temporary drafts, a LINE Sticker information question reached Rewards and displayed an answer and the wrap-up question. A subsequent undelivered-reward question led to an activity-log call reported as OK, a return to Front Door with `handoff_return_resume_intent`, and a successful direct Front Door handoff to Problems, which asked for a number. No number, OTP, SMS or transaction was submitted. Both drafts were restored after a drift check and matched their baselines on readback. This is one successful switch case, not validation of the other directions, general rewards questions, ordinary completion, voice, or package validation.
- In one approved Studio Text trial of the reverse switch, Problems was waiting for a number for a parcel question when the customer asked about LINE Sticker instead. The trace showed an activity-log call reported as OK, `handoff_return_resume_intent` at Front Door, and a direct handoff from Front Door to Rewards/Information. The chat answered the sticker question without asking for the number again. No number or OTP was entered. Both temporary drafts were restored after a drift check and matched their baselines on readback. This single case does not verify ordinary Problems completion, non-switch or numeric replies, nested or repeated switches, Voice, or package validation.

---

## 10. Company FAQs

### 10.1 Purpose
Standard answers for common AIS Points questions. Detailed answers come from the project knowledge bases.

### 10.2 Trigger Conditions
- General AIS Points questions with no customer-specific data.

### 10.3 FAQ Categories and Standard Responses

**Balance and registration**

| Question | Response |
| --- | --- |
| How do I check my points? | Dial *550*2#, use the myAIS app, or ask me to check. |
| How do I register? | Dial *550#, use the myAIS app, or ask me to register you. |
| Who can join? | Individual AIS numbers that are in service. |
| How do I earn points? | 25 Baht of usage = 1 point. |

**Problems**

| Question | Response |
| --- | --- |
| Where is my redeem code? | myAIS app → AIS Points → redeem history. |
| Points were deducted but I got nothing | I will check and transfer you to an agent. |

### 10.4 Escalation Triggers
- The customer asks for a human agent.
- Problems P1, P2, P3 (same day, over 15 minutes), P4 (dialed *550*2#), P6 (date passed), P8, P9 returned or damaged.
- Any re-ask limit is reached in a problem flow.

---

## 11. Build Notes

- Build every specialist as a FLOW agent. The model only labels replies. Every route is fixed in the flow.
- Yes/no is decided by fixed Thai and English regex rules before the model. Avoid \s in `matches`, use `[ ,.!?]`.
- Supplied `nlp_px_pointpriv` server inventory: `getCustomerPointsHistoryLegacyApi`, `checkPrivilegeLegacyApi`, `getPointRedeemHistory`, `getCustomerPointsListLegacyApi`, `getCustomerPrivilegeRedeemHistoryLegacyApi`, `getCampaignListLegacyApi`, `getCustomerPointRedeemHistoryLegacyApi`, and `redeemPrivilegeLegacyApi`. These are discovered server tool names, not verified project tool names or contracts.
- Supplied `gsso-px-pointpriv` inventory: `confirmOneTimePassword` and `sendOtpViaSmsOrEmail`.
- Supplied `atn_px_pointpriv` inventory: `getCurrentActiveMobilePackage`, `getSubscriptionAccountInformation`, `getSubscriberServiceProfile`, and `getSubscriptionProfileByMobileOrSim`.
- Supplied `im_px_pointpriv` inventory: `commandCreateCaseGenericFlow`, `createExternalActivityLogRequest`, and `createTroubleTicketCase`.
- On 2026-12-04 the project tool library listed all 17 tools from the four supplied server inventories. Confirm each project tool's contract before use. Obtain explicit approval before importing additional tools; do not create new backend tools.
- The SMS, `call_transfer`, and project KB search capabilities referenced above are not shown in the supplied inventories. Their availability and contracts are TBD; do not replace them with unrelated tools or implement dependent operations until verified. Retain the OTP and other security requirements.
- Config variables: AIS_POINTS_ACCOUNT_LINK, MYAIS_CODE_INFO_LINK, MYAIS_LINK_UC*, AIS_PNP_SMS_ENABLED.
- OTP is a shared agent called with HANDOFF and a silent return.
- Every change is a new agent version. Never overwrite.