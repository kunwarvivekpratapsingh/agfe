# clearing_settlement

**Grain:** one row per cleared (captured) transaction.
**Primary key:** `clearing_id` | **FK:** `auth_id` → authorization
**Rows:** ~1.25M | **File:** `data/tables/clearing_settlement.parquet`

The money-movement record. Only APPROVED auths clear; clearing lags authorization by
0.5–3 days. Settled amount can differ from auth amount (tips, fuel completion).

| column | type | business meaning |
|---|---|---|
| clearing_id | str | PK. |
| auth_id | str | Authorization this clearing belongs to. |
| pan_token | str | Card token. |
| merchant_id | str | Merchant. |
| mcc | int | Merchant category code. |
| amount | float | Original authorized amount. |
| clearing_ts | timestamp | When the transaction cleared (auth + 0.5–3 days). |
| settled_amount | float | Final captured amount (≥ amount for tip/fuel categories). |
| interchange_fee | float | Interchange charged (higher rate for CNP). |
| settlement_batch_date | date | Batch settlement date. |
| settlement_status | str | `SETTLED` / `REVERSED` / `CHARGEBACK_PENDING`. |

## Caveats
- **Leakage risk:** clearing happens AFTER authorization. Features computed from
  clearing rows must only use clearings whose `clearing_ts` < the scoring auth's
  `txn_ts` — never the clearing of the transaction being scored.
- auth-to-clearing amount delta (tip ratio) is a behavioral signature per cardholder.
- `CHARGEBACK_PENDING` correlates with later fraud confirmation but arrives late.
