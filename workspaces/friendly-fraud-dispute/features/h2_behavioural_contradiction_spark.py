"""
H2 — Behavioural-contradiction features (friendly fraud).  PySpark, PRODUCTION.

The standout family: these use a FUTURE window relative to the disputed
transaction — legal ONLY because the Understanding Space classified this problem
OFFLINE (scoring at dispute time). See knowledge/temporal_framework.md §3 case 2.

as-of = dispute_open_ts.  Legal window for these features:
    (disputed_txn.txn_ts , dispute_open_ts]
i.e. the cardholder's own behaviour AFTER the transaction they later disputed,
up to the moment they filed. Continued use of a merchant you claim never
delivered / you never authorized is the strongest friendly-fraud tell.

Requires the proposed `dispute` table (Understanding §data gap) — until it
lands this cannot be validated, only shipped as a spec.
"""

from pyspark.sql import DataFrame, functions as F


def build_h2_features(dispute: DataFrame, auth: DataFrame) -> DataFrame:
    # the disputed transaction's own timestamp + merchant
    d = dispute.select(
        "dispute_id", "acct_id", "auth_txn_id", "dispute_open_ts", "dispute_reason_cd")
    disputed_txn = auth.select(
        F.col("auth_txn_id").alias("d_auth_txn_id"),
        F.col("txn_ts").alias("disputed_txn_ts"),
        F.col("mrch_id").alias("disputed_mrch_id"))
    d = d.join(disputed_txn, d.auth_txn_id == disputed_txn.d_auth_txn_id, "left")

    # all of the account's auths, to be windowed into the post-transaction gap
    a = auth.select(
        "acct_id", "mrch_id", "txn_ts", "recur_pymt_ind",
        F.col("auth_txn_id").alias("post_auth_id"))

    j = d.join(a, on="acct_id", how="left").where(
        (F.col("txn_ts") > F.col("disputed_txn_ts")) &
        (F.col("txn_ts") <= F.col("dispute_open_ts"))      # FUTURE-of-txn, past-of-decision
    )

    same_merch = F.col("mrch_id") == F.col("disputed_mrch_id")

    return j.groupBy("dispute_id").agg(
        # H2.1 continued use of the disputed merchant after the disputed date
        F.sum(same_merch.cast("int")).alias("acct_merch_use_after_txn_cnt"),
        F.min(F.when(same_merch,
              F.datediff(F.col("txn_ts"), F.col("disputed_txn_ts"))
              )).alias("days_to_next_same_merch_txn"),
        # H2.2 subscription still renewing on that merchant after a dispute
        F.max((same_merch & (F.col("recur_pymt_ind") == "Y")).cast("int"))
         .alias("subscription_active_after_dispute_flag"),
        # overall post-dispute-window activity level (context / normalizer)
        F.count("post_auth_id").alias("acct_txn_cnt_txn_to_dispute"),
    ).na.fill({
        "acct_merch_use_after_txn_cnt": 0,
        "subscription_active_after_dispute_flag": 0,
        "acct_txn_cnt_txn_to_dispute": 0,
    })
    # days_to_next_same_merch_txn intentionally stays NULL when they never
    # returned to the merchant — informative missingness.
