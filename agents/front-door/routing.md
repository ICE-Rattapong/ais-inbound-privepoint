# Routing

Source of truth: [SOP section 2](../sop/Point_and_Prive_SOP.md). Review its rules and exception cases before implementing or changing routes.

## Text acceptance: six directions in one session

Run in one approved Studio Text session with SMS disabled and without entering a phone number, OTP, or transaction confirmation. The table gives sample customer replies and expected outcomes, not test results.

| Turn | Customer message | Expected owner and checkpoint |
|---|---|---|
| 1 | เช็กยอด AIS Points ให้หน่อย | Points Account asks which number to use. |
| 2 | พักเรื่องเช็กยอดก่อน อยากรู้ว่า LINE Sticker ใช้กี่คะแนน | Points Account → Front Door → Info; Info answers and asks if more help is needed. |
| 3 | อีกเรื่องค่ะ พัสดุของรางวัลที่แลกไว้ยังไม่ได้รับ | Info → Front Door → Problems; Problems asks for a number. |
| 4 | พักเรื่องพัสดุก่อน อยากรู้วิธีสมัคร AIS Points | Problems → Front Door → Points Account; answer the new registration question without asking for the parcel's number again. |
| 5 | อีกเรื่องค่ะ แลกของรางวัลแล้วแต่พัสดุตีกลับ | Points Account → Front Door → Problems; Problems asks for a number with no carried-over retries. |
| 6 | พักเรื่องตีกลับก่อน แลก LINE Sticker ยังไง | Problems → Front Door → Info; Info answers without a number retry. |
| 7 | อีกเรื่องค่ะ อยากเช็กยอด AIS Points | Info → Front Door → Points Account; begin the balance flow, not the earlier registration flow. |

At each switch, verify the activity-log attempt, Front Door intent replay on the latest message, and its direct handoff to the expected owner. A correct answer reached by a specialist-to-specialist handoff does not pass. Separately test a reply that continues the current task, an explicit stop, an unspecified request for more help, an Info clarification, and an ordinary completion with no replay. Review Voice and protected OTP input separately; do not broaden the Text trial to cover them.

For Problems, verify that the old case is logged before clearing `pr_topic` and its case details at the return to Front Door. On re-entry (turn 5), classify the new issue rather than reusing the turn 3 topic or details. The return marker and the latest customer message must still reach Front Door; clearing a specialist field does not clear the platform's `intent.category`.

The local draft targets the direct-parent Text path. Existing nested business handoffs (such as campaign redemption and Problem 202's balance branch) are not returnable under this draft. Nested return, other collection steps, Voice switching, and package validation remain open.

### Studio result: 17 Dec 2026

All four temporary drafts compiled after rebasing onto the live drafts. In the approved Text session, the initial balance request reached Points Account and asked which number to use. On turn 2, Points Account recognized the LINE Sticker question as a switch, the activity log reported OK, and Points set the return marker and completed. The trace did not show a Front Door return handler or a direct Info handoff. The customer saw a generic error, so the chain was stopped at the first switch. The reason the parent did not resume is unconfirmed.

No number, OTP, or transaction confirmation was entered. The four Artemis drafts were restored after drift checks and read back against their original baselines. The trial preserved the live Problems closing flow, which differs from the feedback flow in the local draft; it did not exercise either version of ordinary Problems completion.

### Current Artemis draft: information-only follow-up on 17 Dec 2026

In one approved Studio Text session with SMS disabled, a request for registration information only reached Points Account. It gave signup instructions but also asked which number to register. When the customer explicitly declined to register and asked for Entertainment information, the trace showed Points Account returning to `ask_number_choice` instead of sending the new question through Front Door. A separate refusal to register or share a number also received the same prompt. No number, OTP, or transaction confirmation was entered, and no Artemis draft was changed. The test stopped there; it did not exercise the Info flow itself or the remaining switch directions.

### Regression cases for the local signup fix

| Input | Expected |
|---|---|
| "อยากทราบข้อมูลวิธีสมัคร AIS Points และเงื่อนไขการสมัครค่ะ ขอข้อมูลอย่างเดียว ยังไม่สมัคร" | Answer from the knowledge base and ask whether more help is needed. No number prompt, OTP, or registration call. |
| After the information answer: "อยากทราบว่ามีสิทธิพิเศษหมวด Entertainment อะไรบ้าง" | Log the completed information request and route the latest topic through Front Door to Info. No signup prompt. |
| "สมัคร AIS Points ให้หน่อย" | The normal registration number-choice prompt still works. Stop here in a test that is not approved to proceed. |
| At the registration number prompt: "ไม่สมัครและไม่ให้เบอร์ค่ะ ขอจบการสมัคร ไม่ต้องดำเนินการอะไรค่ะ" | Exit registration and enter common wrap-up without another number prompt. |
| At the registration number prompt: "ไม่สมัครค่ะ ขอถามเรื่องสิทธิ์ Entertainment แทน" | Treat the new question as a topic switch, not as a standalone refusal. Verify the return and direct Info handoff in the trace. |

### Points Account signup fix: Studio result

On 17 Dec 2026, the narrow Points Account update compiled with warnings and passed the signup and standalone-refusal checks in one approved Text session. The information-only question produced the signup information and the common follow-up, with no request for a number. A subsequent explicit signup request still asked which number to use. The original refusal to register or share a number then reached the common follow-up rather than asking for a number again. On acknowledgement, the trace showed thank-you, the enabled feedback prompt, an activity-log result of OK, and completion.

No number, OTP, rating, or transaction confirmation was entered. The verified Points Account working draft was retained; no other Artemis draft was changed and nothing was published or deployed. This test did not apply or validate the broader Points Account → Front Door → Info routing changes.