# AIS: AIS Points Information & Business Conditions (Use Case 101) Standard Operating Procedure

> Historical design: the user-provided UC101 flow on 2026-12-14 also includes membership lookup and a consented registration path. It supersedes this document's UC101-only boundary below for the current Artemis working draft. The complete revised SOP and test evidence remain to be reconciled.

**Document:** AIS PnP SOP, use case 101, AIS Points program information and business conditions
**Domain:** Telecommunications, loyalty programme (AIS Points)
**Purpose:** Source document for building the AIS Points program information and T&C inquiry flow with Arch (agent platform MCP)
**Version:** 1.0 (aligned with AIW_VIB_PnP, AIS_PnP_Points_Account, and AIS_PointsPrivileges_Inbound_TDD_v0.3, 2 Dec 2026)
**Audience:** AIS contact centre, AI Engineering
**Target project:** https://agents-al.cdc.ais.th/projects/01a23606-0474-7350-b9c8-8256a5a3e519

---

**Assumptions**
- Reuse the existing agents, MCP tools, knowledge base, and config variables in the target project. Do not create new tools.
- Thai and English, chat and voice. Answer in the customer's language.
- Always mask phone numbers in replies and logs, for example `093****645`.
- This SOP covers only **Use Case 101** (general program rules, earning rates, point validity/expiry rules, member eligibility, and Terms & Conditions). Registration (`UC102`), balance/expiry lookup (`UC103`), redemption (`UC001–UC010`), and problems (`UC201–UC209`) are handled by their respective flows.

**Temporary implementation:** Until the Knowledge Base and SMS bindings are available, the local UC101 draft uses the fixed response `Knowledge not found`. An SMS request recognized during wrap-up receives the same response; no SMS is sent. The draft does not yet write the required activity log. This is a temporary fallback, not a grounded answer or a complete implementation of this SOP. Language selection, handoff behavior, and runtime execution still require verification before use.

---

## 1. Introduction

The customer asks general questions about the AIS Points loyalty programme—such as how AIS Points work, how to earn points, point validity/expiration rules, eligible customer segments, or program Terms & Conditions. Because this is an informational inquiry, no customer profile lookup or OTP verification is required. The agent retrieves the grounded answer from the AIS Points Knowledge Base, delivers a concise response (with optional SMS link for T&C or program details when applicable), and runs the common wrap-up: "anything else?", optional SMS, and activity log.

Agents involved:

| Agent | Role in use case 101 |
| --- | --- |
| AIS_PnP_Front_Door | Classifies program information / T&C requests and routes to `AIS_PnP_Points_Account` with full conversation history and channel metadata |
| AIS_PnP_Points_Account | Handles UC101 via Knowledge Base retrieval (`AIS Points Knowledge`), delivers the grounded response, and executes the common wrap-up (`UC101` activity log & optional SMS) |

---

## 2. AIS Points Information & Business Conditions

### 2.1 Purpose
Provide accurate, grounded answers about AIS Points programme rules, earning mechanisms, point validity, eligibility conditions, and Terms & Conditions without requiring account lookup or OTP authentication.

### 2.2 Trigger Conditions
- **English:** "What is AIS Points?", "How do I earn AIS Points?", "How long do AIS Points last?", "What are the terms and conditions for AIS Points?", "Who can join AIS Points?".
- **Thai:** "AIS Points คืออะไร", "สะสมคะแนน AIS Points ยังไง", "คะแนน AIS Points มีอายุกี่ปี", "เงื่อนไขโครงการ AIS Points", "ใครสมัคร AIS Points ได้บ้าง".
- A greeting followed by a general question about the AIS Points programme.
- A follow-up question about programme rules raised during "anything else?" after another use case (e.g., after `UC102` registration or `UC103` balance check).

### 2.3 Required Information

| Field | Required | Notes |
| --- | --- | --- |
| Customer inquiry / topic | Yes | Natural language question about AIS Points rules, earning, validity, eligibility, or T&C |
| Language | Yes | Thai (`th`) or English (`en`), detected from the customer's message or channel metadata |
| Channel | Yes | `chat` or `IVR` (voice), used for response formatting and activity logging |
| Mobile number | Optional | Not asked in UC101. Used only if already present in session context (e.g., `channel_caller_ani` or `verified_msisdn`) when sending an optional T&C SMS |
| OTP code | No | Not required for informational inquiries |

### 2.4 Process Flow

**Step 1: Route**
- `AIS_PnP_Front_Door` classifies general AIS Points program or T&C questions under the Point Account domain (`UC101`) and hands off to `AIS_PnP_Points_Account` with conversation history and channel fields.
- **Boundary Checks (Route Elsewhere):**
  - Customer asks to **register** for AIS Points ("สมัคร AIS Points") → route to **UC102 (Register AIS Points)**.
  - Customer asks to **check their personal balance or expiry date** ("คะแนนเหลือเท่าไหร่", "คะแนนหมดอายุเมื่อไหร่") → route to **UC103 (Check AIS Points)**.
  - Customer asks how to **redeem** specific rewards or transfer points → route to **Rewards & Privileges Agent (`UC001–UC010`)**.
  - Customer reports a **problem** (e.g., missing points from a bill payment or top-up) → route to **AIS_PnP_Problems (`UC201–UC209`)**.

**Step 2: Retrieve Knowledge & Formulate Grounded Answer**
- Query the grounded knowledge source (`AIS Points Knowledge` / approved FAQ & T&C repository) for the customer's specific question.
- **No OTP and No Profile API Call:** Do not ask for the customer's mobile number, do not ask "Do you already have an AIS number?", and do not call `nlp_px_pointpriv__getcustomerpointslist_v2` or `gsso_px_pointpriv__*`.
- Formulate a concise, accurate answer in the customer's language (`TH` or `EN`) based strictly on the retrieved knowledge:
  - **Voice (`IVR`) Formatting:** Keep spoken responses concise, avoid reading out raw URLs, and pronounce USSD codes as words (e.g., `*550#` → TH: "ดอกจัน ห้าห้าศูนย์ สี่เหลี่ยม" / EN: "star five five zero pound").
  - **Chat Formatting:** Present clear, structured bullet points and include the official myAIS / AIS Points T&C reference link (`{AIS_POINTS_INFO_LINK}` or `{AIS_POINTS_ACCOUNT_LINK}`) when relevant.

**Step 3: Check for Follow-up Intent Pivot vs. Wrap-up**
- If the customer's answer naturally leads into an actionable request (e.g., after learning about eligibility, the customer says "I want to register now" or "Check my points"), transition cleanly to **UC102** or **UC103** via the router/flow without forcing an awkward loop.
- Otherwise, set the UC101 outcome (`info_provided`) and proceed directly to **Step 4 (Wrap-up)**.

**Step 4: Wrap-up**
- **4.1 Ask:**
  - EN: "Is there anything else I can help you with?"
  - TH: "มีข้อมูลด้านอื่นให้ดูแลเพิ่มเติมไหมคะ"
- **4.2 Label the reply** with fixed rules:
  - `no` or `thanks` → proceed to **4.5 End**.
  - `yes` (wants more help without stating the topic yet) → proceed to **4.5 More help**.
  - `any other text` → treat as a **New question** and route back to `AIS_PnP_Front_Door`.
- **4.3 Optional SMS (`srps_px__createsmsindividual`):**
  - Only send if the customer explicitly requested an SMS link for T&C/details (or if configured for the specific T&C sub-topic) **and** a valid 10-digit AIS mobile number (`verified_msisdn` or confirmed number) is available in session context.
  - Parameters: sender `"AIS"`, ServiceNumber `AgenticAI_Normal`.
- **4.4 Write the activity log (`im_px_pointpriv__createexternalactivitylogrequest`):**
  - Record the UC101 interaction once per attempt after the customer responds to "anything else?" (or upon explicit handoff/exit).
  - Payload fields: channel (`chat` or `IVR`), masked number (if available in session, otherwise omit/null per schema), outcome (`info_provided` or `no_info_found`), transaction type (`UC101`), and status.
- **4.5 Closing / Routing Action:**
  - **End:**
    - EN: "Thank you for contacting AIS."
    - TH: "ขอบคุณที่ใช้บริการ AIS ค่ะ"
  - **More help:**
    - EN: "Sure, what can I help you with?" (hand back to `AIS_PnP_Front_Door`).
    - TH: "ยินดีค่ะ ต้องการสอบถามเรื่องใดเพิ่มเติมแจ้งได้เลยนะคะ" (hand back to `AIS_PnP_Front_Door`).
  - **New question:** Hand back to `AIS_PnP_Front_Door` with the new utterance.

### 2.5 Business Rules
- **Zero-Auth Principle:** UC101 never triggers OTP verification and never asks the customer to provide their mobile number unless they ask to send T&C details via SMS and no number is on file.
- **Strict Grounding:** Never invent earning rates, point conversion ratios, expiry periods, or partner rules. Only state policies verified in the `AIS Points Knowledge` base.
- **No Unsolicited Registration/Balance Flow:** Do not launch the UC102 registration flow or UC103 balance check unless the customer explicitly asks to register or check their points.
- **Read-Only Session Variables:** `verified_msisdn` and `channel_caller_ani` are READONLY. The model must never write or overwrite them.
- **Logging & SMS Timing:** No SMS and no activity log are triggered before the customer replies to "Is there anything else I can help you with?".
- **Resilience:** An SMS failure never blocks the activity log. An activity log failure is never exposed to the customer.
- **Idle Timeout:** `300 s` in `AIS_PnP_Points_Account`.

### 2.6 Exception Handling

| Scenario | Resolution |
| --- | --- |
| Question is outside the Knowledge Base / policy detail not found | Do not hallucinate. Apologize, provide the official AIS Points portal / myAIS app reference (`{AIS_POINTS_INFO_LINK}`), and offer to connect to a live agent if they need further assistance. Set outcome `no_info_found` and go to Step 4. |
| Customer asks a mix of general info + personal balance (e.g., "How do points expire and how many do I have?") | Briefly answer the general expiry rule from Knowledge Base, then immediately transition to **UC103 (Check AIS Points)** to check their personal balance. |
| Customer asks to register after hearing eligibility rules | Transition cleanly to **UC102 (Register AIS Points)**; log UC101 outcome before/upon transition per IM logging rules. |
| Customer asks about specific reward privileges (e.g., coffee, dining, partner points transfer) | Route to **Rewards & Privileges Agent (`UC001–UC010`)**. |
| Customer reports missing points or system error | Route to **AIS_PnP_Problems (`UC201–UC209`)**. |
| Customer asks for a human agent | Hand over to live agent (Nuance on Voice / Genie on Chat) with conversation summary and log UC101 outcome. |
| Customer is silent at "anything else?" | Session ends on idle (`300 s`). Follow configured session-end workflow for activity logging. |

---

## 3. FAQs for Use Case 101

### 3.1 Purpose
Provide standardized, grounded responses to the most frequent general inquiries about AIS Points.

### 3.2 Trigger Conditions
- General informational queries about programme mechanics, earning, validity, eligibility, and T&C.

### 3.3 FAQ Categories and Standard Responses

*(Note: Exact numeric rates and dates must always mirror the active `AIS Points Knowledge` base.)*

| Question Category | Standard Response Guidance |
| --- | --- |
| **What is AIS Points?** | AIS Points is AIS's loyalty programme allowing eligible AIS mobile and AIS Fibre customers to earn points from usage/payments and redeem them for rewards, discounts, privileges, and partner points via the myAIS app. |
| **Who is eligible to join?** | Individual (consumer) AIS Postpaid, AIS One-2-Call! (Prepaid), and AIS Fibre customers are eligible. Corporate/enterprise accounts and non-AIS/GOMO numbers are not eligible for consumer AIS Points registration. |
| **How do I register?** | You can register for free via the myAIS app or by dialing `*550#` (or I can help register your AIS number right now if you'd like—triggers **UC102**). |
| **How do I earn AIS Points?** | Customers earn points from eligible monthly bill payments (Postpaid/Fibre), top-ups or package purchases (Prepaid), and participating AIS/partner campaigns, subject to current programme Terms & Conditions. |
| **When do AIS Points expire?** | Earned AIS Points have a fixed validity period as defined in the programme Terms & Conditions (typically expiring at the end of the designated calendar year cycle). You can check your exact expiring balance in the myAIS app, via `*550*2#`, or I can check your number for you (**UC103**). |
| **Where can I read the full Terms & Conditions?** | You can view the full AIS Points Terms & Conditions in the myAIS app under the AIS Points menu or on the official AIS Points webpage (`{AIS_POINTS_INFO_LINK}`). |

### 3.4 Escalation & Cross-Domain Triggers
- Customer wants to register their number → **UC102 (Register AIS Points)** inside `AIS_PnP_Points_Account`.
- Customer wants to check their personal points balance or expiry date → **UC103 (Check AIS Points)** inside `AIS_PnP_Points_Account`.
- Customer wants to redeem a reward, view privileges, or transfer points → **Rewards & Privileges Agent (`UC001–UC010`)**.
- Customer disputes missing points, point deduction, or expired points → **AIS_PnP_Problems (`UC201–UC209`)**.
- Customer explicitly requests a human agent → Escalate to live agent with context summary.

---

## 4. Build Notes for Arch

- **Execution Mode:** Implement UC101 inside `AIS_PnP_Points_Account` using grounded Knowledge Base retrieval (`AIS Points Knowledge`) paired with the shared wrap-up sub-flow (`Step 4`).
- **No Backend Account/OTP Calls:** Do **not** invoke `nlp_px_pointpriv__getcustomerpointslist_v2`, `gsso_px_pointpriv__sendotpviasmsoremail`, or `gsso_px_pointpriv__confirmonetimepassword` in UC101.
- **Yes/No & Wrap-up Rules:** Reuse the exact lower-case regex matching rules from `AIS_PnP_Points_Account` for the "anything else?" step (do not use `\s` in `matches`; use `[ ,.!?]`).
- **Tools:**
  - Knowledge Base: `AIS Points Knowledge` (grounded FAQ & T&C).
  - Optional SMS: `srps_px__createsmsindividual` (only when sending T&C link to a confirmed number).
  - Activity Log: `im_px_pointpriv__createexternalactivitylogrequest` (log with transaction type `UC101`).
- **Config Variables:** `AIS_POINTS_INFO_LINK` / `AIS_POINTS_ACCOUNT_LINK` (official myAIS / AIS Points T&C deep link).
- **Versioning:** Every change in Arch creates a new agent version. Never overwrite an existing published version.