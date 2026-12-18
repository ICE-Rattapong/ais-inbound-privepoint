# Rewards language and campaign choices

Local prototype acceptance cases. Use synthetic API and KB results; do not send SMS, OTP or submit a redemption. These cases are not runtime results.

| Case | Input and setup | Expected |
| --- | --- | --- |
| Thai category | Thai question about Lucky Draw; API has several results, including repeated generic headlines | Thai explanation and question; brand/model names preserved; at most five numbered options; distinguish repeated names only with facts from each matching result; ask which option without wrap-up. |
| Select number | After a Thai numbered list, answer `3` | Keep Thai and show details for the third displayed option, not the third item of a reordered response. Do not redeem. |
| Named choice | Ask in Thai for a uniquely matching named campaign, including an English brand/model | Reply in Thai with only that campaign's supported details; preserve the brand/model. Do not repeat the category list or change to English. |
| Ambiguous or changed | Choose a repeated name, an out-of-range number, or an option no longer uniquely matching a refreshed API result | Ask for clarification; never guess or use another campaign's details. Do not redeem. |
| More results | Ask for all campaigns when more than five are available, then request the next group | Indicate that more are available; show the next group with usable numbering and save the exact new displayed choices. Do not claim a partial list is complete. |
| English and switching | Ask a substantive question in English, then request Thai | Use English for the first answer and Thai after the explicit change. Preserve names, amounts, dates and links. |
| Missing supporting detail | API or KB lacks a unique prize detail or campaign match | Do not invent a distinguishing detail or claim a generic KB item belongs to a particular campaign. Ask for clarification or state the information is unavailable. |
| Clarification then answer | A list asks which campaign, followed by a valid selection | No general wrap-up during selection; exactly one wrap-up after the selected campaign's final answer. |
| New topic | After a campaign list, change to a different topic, then send a number | Do not resolve the number against the old campaign list. Route or clarify according to the new topic without treating it as redemption consent. |
