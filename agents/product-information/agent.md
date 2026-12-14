# AIS_PnP_Product_Information

Status: v0.8.0, test version. It has been updated in Artemis and compiled. It is not deployed. Front Door v0.4.0 routes to it (intent `product_information_request`).

ABL: [AIS_PnP_Product_Information.agent.abl](abl/workflows/AIS_PnP_Product_Information.agent.abl)

## Purpose

This is the information agent for AIS Points rewards. It answers questions about AIS Points rewards and privileges and gives the matching myAIS deeplink. Its only source is the iKM information knowledge base.

It is separate from [AIS_PnP_Rewards_Privileges](../rewards-privileges/agent.md).

It runs in reasoning mode. The model:

1. Searches the knowledge base. If the deeplink is missing from the results, it searches again with "myAIS deeplink".
2. Answers only from the returned content.
   - If the customer names an item that the content does not mention (for example ตู้เย็น), it says the item is not in the data.
   - It then lists the items in that category.
3. Gives the `myAIS Deeplink (STG)` link exactly as written. For now it never gives the PRD link.
4. Never mentions `KB-TEST-` codes, use case numbers, document names or sources.
5. Asks whether the customer needs anything else.

## Knowledge base

| Item | Value |
| --- | --- |
| Knowledge base | `AIS_PnP_iKM_Information` (id `01a2633e-1ed4-7800-a922-0fd8e185218c`) |
| ABL tool | `search_kb_ais_pnp_ikm_information_25fff750`, description `Search the "AIS_PnP_iKM_Information" knowledge base` |
| Citations | Off: Settings → Citations → Enable citations. Answers show no sources. |

Documents:

| Document | Content |
| --- | --- |
| [KB-TEST-003](knowledge/test_kb/KB-TEST-003_electric_appliances.md) | Test data: electric appliances |
| [KB-TEST-006](knowledge/test_kb/KB-TEST-006_line_sticker.md) | Test data: LINE Sticker |
| [KB-TEST-007](knowledge/test_kb/KB-TEST-007_food_delivery.md) | Test data: Food Delivery |
| [myAIS_Deeplink.md](knowledge/info_kb/myAIS_Deeplink.md) | Converted from `Points & Privilege Information(myAIS Deeplink).csv`. It lists the STG and PRD link for each use case and page. Empty rows (203, 207–209) are skipped. |

The test documents are not real AIS content. Replace them with real iKM content when it is available.

The source CSV files are in `Infomation/` at the repo root. Their Thai text was lost when they were exported (every Thai character became `?`). Export them again as CSV UTF-8 before loading more of them.

To replace a document in Studio:

1. Go to Knowledge Base → Documents.
2. Select the old file and delete it.
3. Go to Overview → Browse files → Upload.
4. Wait until the document shows Indexed.

The old test knowledge bases `AIS_PnP_iKM_003/006/007` are no longer used.

## Test results (2026-12-11, Studio "Chat with Agent", v0.3.x)

| # | Message | Expected | Result |
| --- | --- | --- | --- |
| 1 | แลก LINE Sticker ใช้กี่พอยท์คะ | Sets 66/166 points, redeem steps, STG LINE Sticker deeplink, no sources or codes | PASS |
| 2 | ขอส่วนลด Grab ค่ะ | Grab campaign only, STG Grab deeplink | PASS |
| 3 | อยากแลกเครื่องใช้ไฟฟ้าค่ะ | Redeem steps, STG `myais://redeemElectrical` | PASS |
| 4 | อยากโอนพอยท์จาก KBank เข้า AIS Points ทำที่ไหนคะ | kbank / Transfer In STG deeplink | PASS |
| 5 | แลกตู้เย็นได้ไหมคะ | Says a fridge is not in the data and lists the items that are | v0.3.0 FAIL (said a fridge could be redeemed); v0.3.1 PASS |

Note: `agents test` in the CLI sends messages through the project entry agent, AIS_PnP_Front_Door, so it cannot reach this agent. Test this agent with "Chat with Agent" in Studio.

## Live campaigns and redeem handoff (v0.6.0 to v0.8.0)

- For AIS Package, Premium Delivery, Entertainment, Food and Lucky Draw the list comes from `nlp_px_pointpriv__getcampaignlistlegacyapi`.
  - The call uses exactly four arguments: `transactionID` ("PNP" + 20 digits), `pageNumber` 1, `resultPerPage` 50 and the English `privCategory`.
  - Other arguments returned status 40004 "Invalid category". On 40004 the agent retries once.
  - The knowledge base is used only for the deeplink.
- A redeem request ("แลกอันแรก") hands the customer to `AIS_PnP_Points_Account` with `redeem_shortcode` (the ussdNo), `redeem_name`, `redeem_points` and `conv_lang`. PA verifies the number by OTP, asks for confirmation and redeems.
- v0.8.0 adds a FLOW, because a pure reasoning agent cannot set memory. The handoff `WHEN: redeem_shortcode IS SET` stayed unresolved, and the trace showed "Agent Handoff blocked".
  - `info_answer` (REASONING) answers the question. For a redeem it calls the API again, because earlier results are compacted in the history, then sets the `redeem_*` vars and exits.
  - `to_redeem` calls `handoff_to_AIS_PnP_Points_Account`.
  - A FLOW reasoning step does not receive the agent INSTRUCTIONS, so the full rules now sit in the `info_answer` GOAL.

### Test results (2026-12-11, Studio "Chat with Agent", v0.8.0)

| # | Messages | Result |
| --- | --- | --- |
| 1 | มีแพ็กเกจ AIS อะไรให้แลกบ้างคะ | PASS: 5 campaigns from the API, in Thai, with the AIS Package deeplink |
| 2 | … → แลกอันแรกค่ะ → เบอร์อื่นค่ะ → 0611786685 → ใช่ค่ะ | Handoff to PA, OTP test bypass, confirmation, real redeem call. The API returned `E:04309` "UNLUCKY", and PA showed the redeem-failed message. |
| 3 | … → แลกอันที่สองค่ะ → เบอร์อื่นค่ะ → 0611786685 → ไม่ค่ะ | PASS: Thai campaign name, decline path, nothing redeemed |
| 4 | What food delivery discounts are there? | PASS: English list from the API |
| 5 | แลกสติกเกอร์ LINE ใช้กี่คะแนนคะ (after an English turn) | v0.8.0 first build FAIL (answered in English); after the Thai-character language rule PASS |

## Open items

- Get the `Infomation/` CSV files again as UTF-8. Then load Campaign Category and the use case list from Data Test into the knowledge base.
- Real iKM reward content to replace the test documents.
- Switch to the PRD deeplinks at go-live.
- After the information is shown, handle Accept or Ask.
- Send SMS with `createSmsIndividual`. The MCP server `srps-px` is not registered yet.
- Survey after Accept. The template is TBD.
- Write the activity log with `createExternalActivityLogRequest`.
- Return to intent classification.
- Meaning of redeem status `E:04309` ("UNLUCKY") and the other redeem error codes: TBD.
- PA redeem-failed text shows `*550*01*3#` with markdown italics (renders as 55001*3#).
