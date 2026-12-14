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
- **AIS Points registration information:** explains registration conditions and terms, then offers a balance check or registration.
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

---
 ห
## 2. Routing (Front Door)

### 2.1 Purpose
Classify each customer message into exactly one intent and hand it to the right specialist agent.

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
- Pass full history and the channel fields. EXPECT_RETURN false.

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
- Never ask "Is 09x your current number?".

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
- SMS-3 (OTP failed, with link) is sent after the wrap-up reply.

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
Explain AIS Points registration, business conditions and terms, then check points or register.

### 5.2 Trigger Conditions
- "How do I join AIS Points?", "AIS Points conditions", "เงื่อนไขการสมัคร AIS Points".

### 5.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Question topic | Yes | Searched in the knowledge base |
| Has an AIS number | Yes | Asked after the KB answer |
| Mobile number | Conditional | See flow |

### 5.4 Process Flow

**Step 1: Answer from the knowledge base**, then set the use case 3 flag.

**Step 2: Ask "Do you already have a mobile number registered with AIS?"**

**Step 3a: Yes**
- Ask "Please enter your 10-digit mobile number." Verify ownership as specified in Section 6 before calling the points API.
- Results follow use case 2 (Section 4, Step 1).

**Step 3b: No**
- Ask "Are you interested in registering for AIS Points membership?"
- Yes → ask for the number with the OTP notice → OTP (Section 6) → points API → use case 2 results. OTP failure follows Section 3, Step 6.
- No → outcome "Customer not interested in AIS Points registration" → wrap-up.

### 5.5 Business Rules
- The KB answer is given in the customer's language.
- Invalid number: ask the same use case 3 number question again.

### 5.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| KB has no answer | Say the information is not available and offer the myAIS link |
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

**Step 1:** Reuse a verified current number only when it is the same number in the same session and less than 10 minutes have elapsed since successful verification. Reject missing or future verification timestamps. Other numbers require a new verification and are not retained for reuse. Never retain the OTP code for reuse.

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
**Step 3:** Only now send the SMS for the use case (SMS-1 balance, SMS-3 OTP failed, Problems code SMS) with srps_px__createsmsindividual, sender "AIS".
**Step 4:** Write an activity log with the channel (chat or IVR) and outcome using imported tool `im_px_pointpriv__createexternalactivitylogrequest`. Confirm its contract and required parameter sources before implementation.
**Step 5:** End → "Thank you for contacting AIS." More help → "Sure, what can I help you with?" and back to the router. New question → back to the router.

### 9.5 Business Rules
- No SMS and no log before the customer replies to "anything else?".
- An SMS failure never blocks the log.
- Idle timeouts: Front Door 120 s, Points_Account and Problems 300 s, OTP 600 s.

### 9.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Customer is silent at "anything else?" | Session ends on idle. Log through the session-end workflow (open item) |
| Log API times out | Continue. Do not tell the customer |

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