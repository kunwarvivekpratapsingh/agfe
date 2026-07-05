# Reference tables

## ref_card_account
**Grain:** one row per card. **PK:** `pan_token` | ~983 rows | `data/tables/ref_card_account.parquet`

| column | meaning |
|---|---|
| pan_token, account_id, cardholder_id | Identity keys. |
| gender, dob, occupation | Cardholder demographics. |
| home_city / home_state / home_zip / home_lat / home_long | Billing address geo — anchor for distance features. |
| city_population | Population of home city (urban/rural proxy). |
| card_product | `CLASSIC_DEBIT` / `CLASSIC_CREDIT` / `SIGNATURE_CREDIT` / `INFINITE_CREDIT`. |
| card_open_date | Account tenure anchor. |

## ref_merchant
**Grain:** one row per merchant. **PK:** `merchant_id` | ~693 rows | `data/tables/ref_merchant.parquet`

| column | meaning |
|---|---|
| merchant_name, mcc, internal_category | Identity + category. |
| merchant_lat / merchant_long / merchant_zip | Merchant location (median of observed txns). |
| acquirer_id | Acquiring bank. |
| merchant_country | Always US in this extract. |

## ref_mcc
**Grain:** one row per (mcc, internal_category). **PK:** `mcc` + `internal_category` | 14 rows | `data/tables/ref_mcc.parquet`

Maps MCC codes to descriptions and the internal category taxonomy
(`grocery_pos`, `shopping_net`, `gas_transport`, ...). `_net` suffix ⇒ CNP channel.

## Caveats
- Merchant geo is a median of transaction geo — treat distance-to-merchant as noisy for
  mobile/online merchants.
- Cardholder age = txn_ts − dob; account tenure = txn_ts − card_open_date. Compute at
  event time, not "today".
