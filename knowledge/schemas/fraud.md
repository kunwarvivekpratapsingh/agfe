# fraud

**Grain:** one row per confirmed fraud report (label table).
**Primary key:** `fraud_id` | **FK:** `auth_id` → authorization
**Rows:** ~5.6K | **File:** `data/tables/fraud.parquet`

The ground truth. A transaction is fraud iff its `auth_id` appears here.
Base rate ≈ 0.45% of approved auths.

| column | type | business meaning |
|---|---|---|
| fraud_id | str | PK. |
| auth_id | str | The fraudulent authorization. |
| pan_token | str | Compromised card. |
| account_id | str | Account. |
| report_ts | timestamp | When fraud was CONFIRMED/reported — 2 to 45 days AFTER the transaction. |
| fraud_type | str | `CARD_NOT_PRESENT` / `COUNTERFEIT` / `LOST_STOLEN` / `TOKEN_ACCOUNT_TAKEOVER`. |
| report_source | str | `CARDHOLDER_DISPUTE` / `ISSUER_DETECTION` / `MERCHANT_REPORT`. |
| chargeback_flag | bool | Whether a chargeback was raised. |
| confirmed_fraud_amount | float | Confirmed loss amount. |

## Caveats — READ BEFORE BUILDING LABELS
- **Label maturity:** fraud is reported up to 45 days late. Training windows must
  leave a ≥45-day maturation gap before the label cutoff, or recent legit labels
  are contaminated with not-yet-reported fraud.
- **Point-in-time discipline:** features may use PAST fraud rows only where
  `report_ts` (not txn_ts!) < scoring time. "Card had confirmed fraud before" must
  use report_ts or it leaks the future.
- Declined fraud attempts are absent here (no loss occurred) — the fraud table
  undercounts attack pressure; use auth declines for that.
