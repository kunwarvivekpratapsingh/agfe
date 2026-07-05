"""
Build the Visa-style 5-core-table data model from the raw Sparkov fraud dataset.

Raw input : data/raw/credit_card_transaction_train.csv  (1.29M simulated card txns)
Outputs   : data/tables/*.parquet   (full tables)
            knowledge/samples/*.csv (500-row samples for the agent to read)

Core tables
    pre_auth             pre-authorization holds (fuel, travel, dining)
    authorization        every auth attempt (approve + decline)
    clearing_settlement  cleared/settled transactions
    provisioning         token provisioning events (wallets)
    fraud                confirmed fraud reports (labels live HERE, not on auth)

Reference tables
    ref_card_account     card/cardholder dimension
    ref_merchant         merchant dimension
    ref_mcc              MCC code reference

Everything simulated is seeded -> fully reproducible.
"""

import hashlib
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw" / "credit_card_transaction_train.csv"
OUT = ROOT / "tables"
SAMPLES = ROOT.parent / "knowledge" / "samples"
OUT.mkdir(parents=True, exist_ok=True)
SAMPLES.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(42)

# ---------------------------------------------------------------- helpers
def h(s: pd.Series, prefix: str, n: int = 16) -> pd.Series:
    """Deterministic opaque id from a natural key."""
    return prefix + s.astype(str).map(
        lambda v: hashlib.sha256(v.encode()).hexdigest()[:n]
    )

CATEGORY_MCC = {
    "grocery_pos":    (5411, "Grocery Stores, Supermarkets"),
    "grocery_net":    (5411, "Grocery Stores, Supermarkets"),
    "gas_transport":  (5541, "Service Stations (Fuel)"),
    "shopping_pos":   (5311, "Department Stores"),
    "shopping_net":   (5964, "Direct Marketing - Catalog/E-commerce"),
    "misc_pos":       (5999, "Miscellaneous Retail Stores"),
    "misc_net":       (5968, "Direct Marketing - Subscription Merchants"),
    "entertainment":  (7996, "Amusement Parks, Circuses, Fortune Tellers"),
    "food_dining":    (5812, "Eating Places, Restaurants"),
    "health_fitness": (7997, "Membership Clubs (Sports, Health)"),
    "home":           (5200, "Home Supply Warehouse Stores"),
    "kids_pets":      (5945, "Hobby, Toy and Game Shops"),
    "personal_care":  (7230, "Beauty and Barber Shops"),
    "travel":         (4722, "Travel Agencies and Tour Operators"),
}

print("reading raw ...")
df = pd.read_csv(
    RAW,
    dtype={"cc_num": str, "zip": str, "merch_zipcode": str},
    parse_dates=["trans_date_trans_time", "dob"],
).rename(columns={"trans_date_trans_time": "txn_ts", "amt": "amount"})
df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")])
df["merchant"] = df["merchant"].str.replace("fraud_", "", regex=False)
n = len(df)
print(f"{n:,} raw transactions")

# ---------------------------------------------------------------- ids
df["auth_id"] = "A" + df["trans_num"].str[:20]
df["pan_token"] = h(df["cc_num"], "T")
df["account_id"] = h(df["cc_num"] + "|acct", "AC", 12)
df["merchant_id"] = h(df["merchant"], "M", 12)
df["mcc"] = df["category"].map(lambda c: CATEGORY_MCC[c][0]).astype("int32")
df["channel"] = np.where(
    df["category"].str.endswith("_net"), "CNP", "CP"
)  # card-not-present vs card-present

# ---------------------------------------------------------------- ref_mcc
ref_mcc = (
    pd.DataFrame(
        [(mcc, desc, cat) for cat, (mcc, desc) in CATEGORY_MCC.items()],
        columns=["mcc", "mcc_description", "internal_category"],
    )
    .drop_duplicates(subset=["mcc", "internal_category"])
    .sort_values("mcc")
)

# ---------------------------------------------------------------- ref_card_account
cards = df.sort_values("txn_ts").groupby("pan_token", as_index=False).first()
ref_card = pd.DataFrame({
    "pan_token": cards["pan_token"],
    "account_id": cards["account_id"],
    "cardholder_id": h(cards["first"] + cards["last"] + cards["cc_num"], "CH", 12),
    "gender": cards["gender"],
    "dob": cards["dob"],
    "home_city": cards["city"],
    "home_state": cards["state"],
    "home_zip": cards["zip"],
    "home_lat": cards["lat"],
    "home_long": cards["long"],
    "city_population": cards["city_pop"],
    "occupation": cards["job"],
})
card_rng = np.random.default_rng(7)
ref_card["card_product"] = card_rng.choice(
    ["CLASSIC_DEBIT", "CLASSIC_CREDIT", "SIGNATURE_CREDIT", "INFINITE_CREDIT"],
    size=len(ref_card), p=[0.35, 0.35, 0.22, 0.08],
)
first_seen = df.groupby("pan_token")["txn_ts"].min()
ref_card["card_open_date"] = (
    ref_card["pan_token"].map(first_seen)
    - pd.to_timedelta(card_rng.integers(200, 2000, len(ref_card)), unit="D")
).dt.normalize()

# ---------------------------------------------------------------- ref_merchant
merch = df.groupby("merchant_id", as_index=False).agg(
    merchant_name=("merchant", "first"),
    mcc=("mcc", "first"),
    internal_category=("category", "first"),
    merchant_lat=("merch_lat", "median"),
    merchant_long=("merch_long", "median"),
    merchant_zip=("merch_zipcode", "first"),
)
mrng = np.random.default_rng(11)
merch["acquirer_id"] = "ACQ" + pd.Series(
    mrng.integers(1, 25, len(merch)), index=merch.index
).astype(str).str.zfill(3)
merch["merchant_country"] = "US"
ref_merchant = merch

# ---------------------------------------------------------------- provisioning
# ~45% of cards are tokenized in a wallet. Fraud-linked cards additionally get a
# suspicious re-provisioning event shortly before their first fraud txn (ATO pattern).
prov_rng = np.random.default_rng(13)
tokenized = ref_card.sample(frac=0.45, random_state=13)[["pan_token", "account_id"]].copy()
tokenized["provisioning_ts"] = (
    tokenized["pan_token"].map(first_seen)
    - pd.to_timedelta(prov_rng.uniform(5, 200, len(tokenized)), unit="D")
)
tokenized["wallet_type"] = prov_rng.choice(
    ["APPLE_PAY", "GOOGLE_PAY", "SAMSUNG_PAY"], len(tokenized), p=[0.5, 0.38, 0.12]
)
tokenized["id_verification_method"] = prov_rng.choice(
    ["APP_TO_APP", "SMS_OTP", "CALL_CENTER", "NONE"],
    len(tokenized), p=[0.42, 0.40, 0.10, 0.08],
)
tokenized["provisioning_channel"] = prov_rng.choice(
    ["WALLET_APP", "ISSUER_PUSH", "MERCHANT_COF"], len(tokenized), p=[0.72, 0.18, 0.10]
)
tokenized["event_type"] = "INITIAL_PROVISION"

fraud_first = (
    df[df["is_fraud"] == 1].groupby("pan_token")["txn_ts"].min().rename("first_fraud_ts")
)
ato_cards = fraud_first.sample(frac=0.35, random_state=17).reset_index()
ato = pd.DataFrame({
    "pan_token": ato_cards["pan_token"],
    "account_id": ato_cards["pan_token"].map(
        ref_card.set_index("pan_token")["account_id"]
    ),
    "provisioning_ts": ato_cards["first_fraud_ts"]
    - pd.to_timedelta(prov_rng.uniform(0.5, 12, len(ato_cards)), unit="D"),
    "wallet_type": prov_rng.choice(["APPLE_PAY", "GOOGLE_PAY"], len(ato_cards)),
    "id_verification_method": prov_rng.choice(
        ["NONE", "SMS_OTP"], len(ato_cards), p=[0.7, 0.3]
    ),
    "provisioning_channel": "WALLET_APP",
    "event_type": "RE_PROVISION",
})
provisioning = pd.concat([tokenized, ato], ignore_index=True)
provisioning["token_id"] = h(
    provisioning["pan_token"] + provisioning["provisioning_ts"].astype(str), "TK"
)
provisioning["device_id"] = h(
    provisioning["token_id"] + "dev", "D", 12
)
provisioning["device_type"] = prov_rng.choice(
    ["PHONE", "WATCH", "TABLET"], len(provisioning), p=[0.85, 0.10, 0.05]
)
provisioning["provisioning_risk_score"] = np.where(
    provisioning["event_type"] == "RE_PROVISION",
    prov_rng.uniform(55, 99, len(provisioning)).round(1),
    prov_rng.uniform(1, 70, len(provisioning)).round(1),
)
provisioning = provisioning[
    ["token_id", "pan_token", "account_id", "provisioning_ts", "event_type",
     "wallet_type", "provisioning_channel", "id_verification_method",
     "device_id", "device_type", "provisioning_risk_score"]
].sort_values("provisioning_ts")

# ---------------------------------------------------------------- authorization
arng = np.random.default_rng(19)
auth = df[[
    "auth_id", "txn_ts", "pan_token", "account_id", "merchant_id", "mcc",
    "amount", "channel",
]].copy()
auth["currency"] = "USD"

# token usage: CNP txns after an initial provisioning may ride the token
prov_first = provisioning[provisioning["event_type"] == "INITIAL_PROVISION"] \
    .set_index("pan_token")[["provisioning_ts", "token_id"]]
auth = auth.join(prov_first, on="pan_token")
use_token = (
    auth["provisioning_ts"].notna()
    & (auth["txn_ts"] > auth["provisioning_ts"])
    & (arng.uniform(size=n) < np.where(auth["channel"] == "CNP", 0.55, 0.25))
)
auth["token_id"] = auth["token_id"].where(use_token)
auth = auth.drop(columns=["provisioning_ts"])

is_fraud = df["is_fraud"].to_numpy() == 1
cp = (auth["channel"] == "CP").to_numpy()
tok = auth["token_id"].notna().to_numpy()
entry = np.select(
    [cp & tok, cp & ~tok, ~cp & tok, ~cp & ~tok],
    ["07_CONTACTLESS_TOKEN",
     np.where(arng.uniform(size=n) < 0.8, "05_CHIP", "90_MAGSTRIPE"),
     "10_CREDENTIAL_ON_FILE_TOKEN", "81_ECOMMERCE"],
    default="81_ECOMMERCE",
)
auth["pos_entry_mode"] = entry

# CVV/AVS results (CNP only) - degraded on fraud
mism = np.where(is_fraud, 0.35, 0.03)
u1, u2 = arng.uniform(size=n), arng.uniform(size=n)
auth["cvv2_result"] = np.where(cp, "NOT_PROVIDED", np.where(u1 < mism, "N", "M"))
auth["avs_result"] = np.where(cp, "NOT_PROVIDED", np.where(u2 < mism, "N", "Y"))

# decision: frauds get declined more often (issuer rules caught some)
p_decline = np.where(is_fraud, 0.25, 0.035)
declined = arng.uniform(size=n) < p_decline
auth["auth_decision"] = np.where(declined, "DECLINED", "APPROVED")
auth["response_code"] = np.select(
    [~declined, declined & is_fraud, declined],
    ["00_APPROVED",
     np.where(arng.uniform(size=n) < 0.6, "59_SUSPECTED_FRAUD", "05_DO_NOT_HONOR"),
     np.where(arng.uniform(size=n) < 0.5, "51_INSUFFICIENT_FUNDS", "05_DO_NOT_HONOR")],
    default="00_APPROVED",
)
auth["issuer_risk_score"] = np.clip(
    np.where(is_fraud, arng.normal(72, 18, n), arng.normal(22, 14, n)), 0, 99
).round(1)
auth = auth.sort_values("txn_ts")

# ---------------------------------------------------------------- pre_auth
# Fuel and travel run as pre-auth holds; dining sometimes (tip completion).
pa_rng = np.random.default_rng(23)
pa_prob = df["category"].map(
    {"gas_transport": 0.95, "travel": 0.85, "food_dining": 0.30}
).fillna(0.0).to_numpy()
pa_mask = (pa_rng.uniform(size=n) < pa_prob) & (auth.sort_index()["auth_decision"] == "APPROVED").to_numpy()
pa = df.loc[pa_mask, ["auth_id", "txn_ts", "pan_token", "merchant_id", "mcc", "amount", "category"]].copy()
pa["preauth_id"] = "PA" + pa["auth_id"].str[1:]
pa["preauth_ts"] = pa["txn_ts"] - pd.to_timedelta(pa_rng.uniform(2, 90, len(pa)), unit="m")
hold = np.select(
    [pa["category"].eq("gas_transport"), pa["category"].eq("travel")],
    [np.maximum(pa["amount"] * 1.0, pa_rng.choice([1.0, 75.0, 100.0], len(pa), p=[0.3, 0.5, 0.2])),
     pa["amount"] * pa_rng.uniform(1.05, 1.25, len(pa))],
    pa["amount"] * pa_rng.uniform(1.10, 1.30, len(pa)),
)
pa["hold_amount"] = hold.round(2)
pa["hold_status"] = pa_rng.choice(
    ["COMPLETED", "EXPIRED", "REVERSED"], len(pa), p=[0.93, 0.04, 0.03]
)
pre_auth = pa[[
    "preauth_id", "auth_id", "preauth_ts", "pan_token", "merchant_id", "mcc",
    "hold_amount", "hold_status",
]].sort_values("preauth_ts")

# ---------------------------------------------------------------- clearing_settlement
crng = np.random.default_rng(29)
cl = auth[auth["auth_decision"] == "APPROVED"][
    ["auth_id", "txn_ts", "pan_token", "merchant_id", "mcc", "amount", "channel"]
].copy()
cl["clearing_id"] = "C" + cl["auth_id"].str[1:]
cl["clearing_ts"] = cl["txn_ts"] + pd.to_timedelta(crng.uniform(0.5, 3.0, len(cl)), unit="D")
tip_cats = cl["mcc"].isin([5812, 5541])
cl["settled_amount"] = np.where(
    tip_cats.to_numpy() & (crng.uniform(size=len(cl)) < 0.6),
    (cl["amount"] * crng.uniform(1.0, 1.25, len(cl))).round(2),
    cl["amount"],
)
cl["interchange_fee"] = (
    cl["settled_amount"] * np.where(cl["channel"] == "CNP", 0.0215, 0.0155) + 0.10
).round(4)
cl["settlement_batch_date"] = cl["clearing_ts"].dt.normalize() + pd.Timedelta(days=1)
cl["settlement_status"] = crng.choice(
    ["SETTLED", "REVERSED", "CHARGEBACK_PENDING"], len(cl), p=[0.975, 0.01, 0.015]
)
clearing_settlement = cl.drop(columns=["txn_ts", "channel"]).sort_values("clearing_ts")

# ---------------------------------------------------------------- fraud
frng = np.random.default_rng(31)
fr_src = auth[auth["auth_id"].isin(df.loc[is_fraud, "auth_id"]) & (auth["auth_decision"] == "APPROVED")]
fr = fr_src[["auth_id", "txn_ts", "pan_token", "account_id", "merchant_id", "amount", "channel", "token_id"]].copy()
fr["fraud_id"] = "F" + fr["auth_id"].str[1:]
fr["report_ts"] = fr["txn_ts"] + pd.to_timedelta(frng.uniform(2, 45, len(fr)), unit="D")
fr["fraud_type"] = np.select(
    [fr["token_id"].notna(),
     fr["channel"].eq("CNP"),
     frng.uniform(size=len(fr)) < 0.6],
    ["TOKEN_ACCOUNT_TAKEOVER", "CARD_NOT_PRESENT", "COUNTERFEIT"],
    default="LOST_STOLEN",
)
fr["report_source"] = frng.choice(
    ["CARDHOLDER_DISPUTE", "ISSUER_DETECTION", "MERCHANT_REPORT"],
    len(fr), p=[0.62, 0.30, 0.08],
)
fr["chargeback_flag"] = frng.uniform(size=len(fr)) < 0.7
fr["confirmed_fraud_amount"] = fr["amount"]
fraud = fr[[
    "fraud_id", "auth_id", "pan_token", "account_id", "report_ts",
    "fraud_type", "report_source", "chargeback_flag", "confirmed_fraud_amount",
]].sort_values("report_ts")

# ---------------------------------------------------------------- write
tables = {
    "pre_auth": pre_auth,
    "authorization": auth,
    "clearing_settlement": clearing_settlement,
    "provisioning": provisioning,
    "fraud": fraud,
    "ref_card_account": ref_card,
    "ref_merchant": ref_merchant,
    "ref_mcc": ref_mcc,
}
for name, t in tables.items():
    t.to_parquet(OUT / f"{name}.parquet", index=False)
    t.head(500).to_csv(SAMPLES / f"{name}_sample.csv", index=False)
    print(f"{name:22s} {len(t):>10,} rows  {list(t.columns)}")

print("\ndone.")
