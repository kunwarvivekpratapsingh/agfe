---
id: ti-token-age-no-lift
kind: table-insight
tags: [token, provisioning, dead-end]
tables: [provisioning, authorization]
status: rejected
source_problem: token-ato-realtime
reused_by: []
---

# Dead end: token age at spend does not separate fraud in this data

Evidence (token-ato-realtime): avg token age at spend — fraud 355d vs legit
378d. The auth's `token_id` references the cardholder's ORIGINAL wallet token;
the ATO fingerprint is the extra RE_PROVISION event on the card, which the
riding token never carries.

**Rule:** for ATO problems, build provisioning risk at CARD level
([[feat-card-prov-risk]]), not from the age of the token riding the auth.
Re-test token-level age only if the data source starts linking fraudulent
auths to the fraudster's own token.
