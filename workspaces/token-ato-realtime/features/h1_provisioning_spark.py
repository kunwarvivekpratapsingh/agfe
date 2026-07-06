"""
H1 provisioning attack-path features - PySpark form (production column names
from the catalog; see h1_provisioning.sql for the demo/duckdb form).

Point-in-time safety: every provisioning row joined satisfies
prov_ts < txn_ts (strict), per knowledge/temporal_framework.md section 5.

Runs in the scientist's MLP environment:
    auth = spark.table("authorization")      # or the governed sample view
    prov = spark.table("provisioning")
    features = build_h1_features(auth, prov)
"""

from pyspark.sql import DataFrame, functions as F


def build_h1_features(auth: DataFrame, prov: DataFrame) -> DataFrame:
    a = auth.select("auth_txn_id", "pan_tokn_id", "txn_ts", "ntwk_tokn_id")

    # provisioning events joined card-level, strictly before the auth
    p = prov.select("pan_tokn_id", "prov_ts", "prov_evnt_typ_cd",
                    "idv_mthd_cd", "prov_risk_score")
    joined = a.join(p, on="pan_tokn_id", how="left").where(
        F.col("prov_ts").isNull() | (F.col("prov_ts") < F.col("txn_ts"))
    )

    in_30d = F.col("prov_ts") > F.col("txn_ts") - F.expr("INTERVAL 30 DAYS")
    in_90d = F.col("prov_ts") > F.col("txn_ts") - F.expr("INTERVAL 90 DAYS")

    return joined.groupBy("auth_txn_id").agg(
        F.first(F.col("ntwk_tokn_id").isNotNull()).alias("has_token"),
        F.sum(((F.col("prov_evnt_typ_cd") == "RE_PROVISION") & in_30d).cast("int"))
         .alias("card_reprov_cnt_30d"),
        F.sum(((F.col("idv_mthd_cd") == "NONE") & in_30d).cast("int"))
         .alias("card_idv_none_prov_cnt_30d"),
        F.max(F.when(in_90d, F.col("prov_risk_score")))
         .alias("card_max_prov_risk_90d"),
        # recency: hours since the most recent provisioning event (any type)
        (F.min(
            (F.unix_timestamp("txn_ts") - F.unix_timestamp("prov_ts")) / 3600
        )).alias("hours_since_last_prov"),
    ).na.fill({"card_reprov_cnt_30d": 0, "card_idv_none_prov_cnt_30d": 0})
    # NOTE: risk-score and recency members stay NULL on never-provisioned cards
    # (informative missingness - see brain/features/feat-card-prov-risk.md);
    # only the count members are zero-filled.
