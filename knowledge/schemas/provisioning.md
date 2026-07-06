# provisioning

**Grain:** one row per token provisioning event (a card being added to a wallet/device).
**Primary key:** `token_id` | **FK:** `pan_token` → ref_card_account
**Rows:** ~700 | **File:** `data/tables/provisioning.parquet`

Records every time a card is provisioned into Apple Pay / Google Pay / Samsung Pay.
A card can have multiple events: the legitimate `INITIAL_PROVISION` and later
`RE_PROVISION` events (new device, or — critically — an account takeover where a
fraudster adds the victim's card to THEIR device).

| column | type | business meaning |
|---|---|---|
| token_id | str | PK. Network token created. Auths made with this token carry it in authorization.token_id. |
| pan_token | str | Underlying card. |
| account_id | str | Account. |
| provisioning_ts | timestamp | When the token was created. |
| event_type | str | `INITIAL_PROVISION` / `RE_PROVISION`. |
| wallet_type | str | `APPLE_PAY` / `GOOGLE_PAY` / `SAMSUNG_PAY`. |
| provisioning_channel | str | `WALLET_APP` / `ISSUER_PUSH` / `MERCHANT_COF`. |
| id_verification_method | str | Step-up used: `APP_TO_APP` / `SMS_OTP` / `CALL_CENTER` / `NONE` (yellow-path, weakest). |
| device_id | str | Device fingerprint. |
| device_type | str | `PHONE` / `WATCH` / `TABLET`. |
| provisioning_risk_score | float | Network risk score at provisioning time, 0–99. |

## Caveats
- **Demo-data disclosure:** the RE_PROVISION-before-fraud pattern in this table
  is deliberately planted by `data/build_tables.py`. Lifts measured on it
  validate the pipeline's machinery, not the real-world strength of the signal.
- Small table, but disproportionately predictive: token age at transaction time
  (txn_ts − provisioning_ts) is one of the strongest token-fraud features.
- `RE_PROVISION` with `id_verification_method = NONE` shortly before spend is the
  classic wallet account-takeover signature.
- Join to authorization via `token_id` (token-level) or `pan_token` (card-level).
