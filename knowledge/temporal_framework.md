# Temporal feature framework

How the pipeline decides WHICH windows a problem needs — short-term, long-term,
ratios, recency, or future-looking — from the problem statement. Loaded by
fe-understand (to fix the temporal design) and fe-features (to generate the
right window classes). This framework is the difference between "generate some
velocity features" and a defensible temporal design.

## 1. Decision-time class — the FIRST temporal question

Read the problem statement and classify when the score/output is consumed.
This determines what data is legal, before any feature is designed.

| class | problem-statement cues | data horizon |
|---|---|---|
| **REAL_TIME** | "at authorization", "real-time", "approve/decline", "in the auth flow" | strictly `< txn_ts`. Future data NEVER exists. Clearing of the scored txn doesn't exist yet either. |
| **NEAR_TIME** | "daily scoring", "next-day review queue", "case prioritization" | up to last batch close (e.g., txn_ts truncated to previous midnight). The scored event's own clearing may exist. |
| **OFFLINE** | "investigate", "post-transaction analysis", "recovery", "portfolio review", "AML lookback" | past AND a bounded future window around the event are legal — the analysis happens weeks later. State the as-of date explicitly. |
| **LABEL_DESIGN** | "predict X within N days", "will the customer...", "identify accounts that will..." | the TARGET is a future window (outcome/performance window). Features remain past-only relative to the observation point. |

**Rule:** every Understanding Space names the class and the exact as-of rule.
If the problem statement is ambiguous (often), default to REAL_TIME (strictest)
and raise it as an open question with that default.

## 2. Past-window taxonomy

| class | windows | what it captures | fraud examples |
|---|---|---|---|
| **burst** | 5m, 1h, 6h, 24h | attack-speed behavior; monetization runs | txn/decline velocity, spray across merchants |
| **short** | 1d–7d | recent shift from norm | new device activity, post-provisioning spend |
| **medium** | 14d–30d | current habits baseline | amount distribution, active hours, usual MCCs |
| **long** | 60d–365d | stable profile, seasonality | spend level, travel radius, category mix |
| **lifetime** | since open | tenure & maturity | account age, lifetime distinct merchants |
| **recency** | time-since-last-X | gap signals | hours since last provisioning / last CNP / last decline |

**The strongest family is usually the RATIO: short ÷ long.**
`card_txn_cnt_1h / (card_txn_cnt_30d / 720)` — burst relative to the card's own
baseline. Raw short-window counts punish naturally heavy users; ratios don't.
Whenever a burst window is generated, generate its baseline-normalized ratio too.

**Pairing rule:** medium/long profile features need a `history_depth` companion
so models can discount thin profiles (new cards).

## 3. Future windows — when "looking forward" is legal

Three legitimate cases, one illegal one:

1. **Outcome/performance window (LABEL_DESIGN):** "fraud reported within 45d",
   "chargeback within 120d", "account busts out within 90d". The future window
   defines the TARGET, not a feature. Must respect maturity: if outcomes take
   up to M days to arrive, the training population ends M days before the label
   snapshot (see ti-label-maturity).
2. **OFFLINE investigation features:** scoring happens at as-of date T, event at
   t < T. Windows in (t, T] are legal features — e.g., "activity in the 7 days
   AFTER the suspicious provisioning event" when building a case-review model.
   Document the minimum lag between event and scoring, or the model silently
   becomes unusable in faster settings.
3. **NEAR_TIME spillover:** the scored transaction's own downstream facts
   (its clearing amount) if and only if batch close guarantees their arrival.
4. **ILLEGAL:** any future window in REAL_TIME. If a sub-hypothesis needs one
   ("fraudulent auths are followed by..."), it is an OFFLINE/label insight —
   either re-express it as a past-window feature or move it to label design.

## 4. The generation grid

Features are points in this space — enumerate deliberately, prune by hypothesis:

```
ENTITY      × MEASURE                × WINDOW            × TRANSFORM
card/pan      count (txns/declines)    burst: 1h/24h       raw
account       sum/avg/max amount       short: 7d           ratio short÷long
merchant      distinct partners        medium: 30d         z-score vs own history
token         (merchants, MCCs,        long: 90d/365d      percentile vs population
device         states, devices)        lifetime            flag (first-time / never-before)
mcc           gap statistics           recency             share-of-total
card×merchant night/CNP/xborder share  future (if legal)   time-decay weighted
```

Selection discipline: each SUPPORTED sub-hypothesis licenses a small region of
the grid (entity + measure it names, 2–3 windows spanning one burst and one
baseline, + the ratio). Do not carpet-bomb the grid — scientists must defend
every feature to model-risk review.

## 5. Point-in-time patterns (SQL + PySpark)

Every generated feature carries BOTH forms. The patterns below are
leakage-safe by construction; adapt entity/measure/window, don't improvise.

**Trailing window, current row excluded — SQL (duckdb/ANSI):**
```sql
SUM(amount) OVER (PARTITION BY pan_token ORDER BY txn_ts
  RANGE BETWEEN INTERVAL 24 HOURS PRECEDING AND INTERVAL 1 SECOND PRECEDING)
```

**Same in PySpark** (timestamps cast to epoch seconds; `rangeBetween` upper
bound −1s excludes the current row AND same-second peers):
```python
from pyspark.sql import functions as F, Window
w24 = (Window.partitionBy("pan_tokn_id")
       .orderBy(F.col("txn_ts").cast("long"))
       .rangeBetween(-24 * 3600, -1))
df = df.withColumn("card_amt_sum_24h", F.sum("txn_amt").over(w24))
```

**Recency — SQL:** `date_diff('hour', MAX(event_ts) FILTER (...), txn_ts)` via
point-in-time join; **PySpark:** `F.lag` or a time-bounded left join:
```python
cond = ((p.pan_tokn_id == a.pan_tokn_id) & (p.prov_ts < a.txn_ts))
joined = a.join(p, cond, "left")  # then max(prov_ts) per auth, datediff
```

**Cross-table point-in-time join (the only safe shape):**
```python
(e.entity_key == a.entity_key) & (e.event_ts < a.txn_ts)
  & (e.event_ts > a.txn_ts - F.expr("INTERVAL 30 DAYS"))
```
For fraud-history features the event timestamp is **report_ts**, never the
fraud transaction's own txn_ts.

**Outcome window (labels only):**
```python
label = fraud.join(auth, "auth_txn_id").where(
    F.col("fraud_rpt_ts") <= F.col("txn_ts") + F.expr("INTERVAL 45 DAYS"))
```

## 6. Temporal red flags (reject in review)

- A REAL_TIME feature windowed on load/processing timestamps (`rec_load_ts`) —
  warehouse time is not event time.
- `RANGE ... AND CURRENT ROW` on sums of the scored value (self-inclusion).
- Windows on `clearing_ts` of the scored transaction in REAL_TIME.
- A "days until X" feature anywhere outside OFFLINE/label design.
- Batch-computed scores (e.g. `issr_batch_score`, `ato_propensity_score`)
  used in REAL_TIME without checking their refresh lag.
