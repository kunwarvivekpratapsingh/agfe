# authorization

**Grain:** one row per authorization attempt (approved AND declined).
**Primary key:** `auth_id`
**Rows:** ~1.30M | **Time span:** 2019-01 → 2020-06 | **File:** `data/tables/authorization.parquet`

The spine table. Every card transaction attempt lands here first. This is the table
features are almost always anchored on — the "event" whose fraud risk we score.

| column | type | business meaning |
|---|---|---|
| auth_id | str | Unique authorization id. PK. Joins to pre_auth, clearing_settlement, fraud. |
| txn_ts | timestamp | Authorization timestamp (event time). Use THIS for all point-in-time windows. |
| pan_token | str | Tokenized card number. Joins to ref_card_account, provisioning. |
| account_id | str | Account behind the card (one card per account in this data). |
| merchant_id | str | Joins to ref_merchant. |
| mcc | int | Merchant category code (see ref_mcc). |
| amount | float | Requested auth amount, USD. |
| channel | str | `CP` (card present) / `CNP` (card not present / e-commerce). |
| currency | str | Always USD in this extract. |
| token_id | str/null | Non-null when the auth rode a network token (wallet). Joins to provisioning. |
| pos_entry_mode | str | `05_CHIP`, `90_MAGSTRIPE`, `07_CONTACTLESS_TOKEN`, `81_ECOMMERCE`, `10_CREDENTIAL_ON_FILE_TOKEN`. |
| cvv2_result | str | `M` match / `N` no-match / `NOT_PROVIDED` (CP txns). |
| avs_result | str | Address verification: `Y` / `N` / `NOT_PROVIDED`. |
| auth_decision | str | `APPROVED` / `DECLINED`. Declines never appear in clearing_settlement. |
| response_code | str | `00_APPROVED`, `05_DO_NOT_HONOR`, `51_INSUFFICIENT_FUNDS`, `59_SUSPECTED_FRAUD`. |
| issuer_risk_score | float | Issuer real-time score 0–99 at auth time. Point-in-time safe, BUT in this DEMO data it is generated from the fraud label — treat as label-contaminated; do not use as a model feature on demo data. |

## Caveats
- **The fraud label is NOT here.** Join to `fraud` on `auth_id`. Absence of a fraud row = legit (or never reported).
- Declined transactions can still be fraud *attempts* — useful signal (velocity of declines), but they have no fraud-table row because nothing was lost.
- Cardholder geo lives in ref_card_account; merchant geo in ref_merchant. Distance features need both joins.
