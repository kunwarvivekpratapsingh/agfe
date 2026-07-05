# pre_auth

**Grain:** one row per pre-authorization hold.
**Primary key:** `preauth_id` | **FK:** `auth_id` → authorization
**Rows:** ~180K | **File:** `data/tables/pre_auth.parquet`

Pre-authorization holds placed before the final amount is known — dominated by fuel
pumps (MCC 5541), travel (4722), and dining with tip completion (5812). The hold amount
often differs from the final authorized/cleared amount.

| column | type | business meaning |
|---|---|---|
| preauth_id | str | PK. |
| auth_id | str | The final authorization this hold resolved into. |
| preauth_ts | timestamp | When the hold was placed (precedes txn_ts on authorization by minutes–hours). |
| pan_token | str | Card token. |
| merchant_id | str | Merchant. |
| mcc | int | Merchant category code. |
| hold_amount | float | Amount held. Fuel: often flat $1/$75/$100 status checks; travel: ~105–125% of final. |
| hold_status | str | `COMPLETED` / `EXPIRED` / `REVERSED`. |

## Caveats
- Only ~14% of auths have a pre-auth; join is LEFT from authorization.
- `hold_amount` vs final `amount` mismatch ratio is a known fraud signal ($1 status
  checks are used by fraudsters to test stolen cards before big purchases).
- EXPIRED/REVERSED holds with no subsequent spend can indicate card testing.
