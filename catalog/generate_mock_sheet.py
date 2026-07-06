"""
Generate a mock production-scale business-terms sheet (~1,300 columns) that mirrors
what a Visa-grade authorization table looks like: wide, abbreviated names, many
near-duplicate variants (four kinds of "amount", a dozen risk scores, issuer-side
velocity counters, EMV tag fields, reserved filler columns).

Purpose: prove the column-catalog + search path works at production width.
The handful of columns that physically exist in the demo parquet are mapped via
availability='demo' + demo_column; everything else is availability='prod_only'.

Output: knowledge/business_terms.csv  (the "business sheet")
        knowledge/business_terms.xlsx (same content, if openpyxl available)
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_CSV = ROOT / "knowledge" / "business_terms.csv"

rows = []  # table, column_name, dtype, field_group, pii, availability, demo_column, description, search_terms


def add(table, col, dtype, group, desc, terms="", pii="N", avail="prod_only", demo=""):
    rows.append({
        "table": table, "column_name": col, "dtype": dtype, "field_group": group,
        "pii": pii, "availability": avail, "demo_column": demo,
        "description": desc, "search_terms": terms,
    })


A = "authorization"

# ---------------------------------------------------------------- demo-mapped core
demo_map = [
    ("auth_txn_id", "string", "identifiers", "Unique authorization transaction identifier assigned by the network.", "auth id key", "auth_id"),
    ("txn_ts", "timestamp", "datetime", "Authorization request timestamp in UTC (event time for all point-in-time windows).", "transaction time date event", "txn_ts"),
    ("pan_tokn_id", "string", "identifiers", "Tokenized primary account number (PAN surrogate). Card-level join key.", "card number pan token", "pan_token"),
    ("acct_id", "string", "identifiers", "Account identifier behind the card.", "account", "account_id"),
    ("mrch_id", "string", "merchant", "Card acceptor (merchant) identifier. Joins to merchant reference.", "merchant store acceptor", "merchant_id"),
    ("mrch_catg_cd", "int", "merchant", "Merchant category code (MCC) describing the merchant's line of business.", "mcc category", "mcc"),
    ("txn_amt", "decimal", "amounts", "Requested authorization amount in transaction currency. PRIMARY amount for spend features.", "amount value price spend", "amount"),
    ("txn_crncy_cd", "string", "amounts", "ISO currency code of the transaction amount.", "currency", "currency"),
    ("pos_cond_chnl_cd", "string", "pos_terminal", "Channel indicator: card-present (CP) vs card-not-present (CNP/e-commerce).", "channel ecommerce card present cnp", "channel"),
    ("ntwk_tokn_id", "string", "token_wallet", "Network token identifier when the auth rode a provisioned wallet token; null otherwise.", "token wallet applepay googlepay", "token_id"),
    ("pos_entry_md_cd", "string", "pos_terminal", "POS entry mode: chip, magstripe, contactless token, e-commerce, credential-on-file.", "entry mode chip contactless magstripe", "pos_entry_mode"),
    ("cvv2_rslt_cd", "string", "verification", "CVV2 verification result: match / no-match / not provided.", "cvv security code verification", "cvv2_result"),
    ("avs_rslt_cd", "string", "verification", "Address Verification Service result for CNP transactions.", "avs address verification billing zip", "avs_result"),
    ("auth_decn_cd", "string", "decision", "Issuer authorization decision: approved or declined.", "decision approve decline outcome", "auth_decision"),
    ("auth_resp_cd", "string", "decision", "Authorization response code (00 approved, 05 do not honor, 51 NSF, 59 suspected fraud).", "response code reason decline", "response_code"),
    ("issr_rt_score", "float", "risk_scores", "Issuer real-time risk score 0-99 available at decision time. CAUTION: in the DEMO data this is generated from the label - treat as label-contaminated for demo modeling.", "risk score realtime issuer", "issuer_risk_score"),
]
for col, dt, grp, desc, terms, demo in demo_map:
    add(A, col, dt, grp, desc, terms, avail="demo", demo=demo)

# ---------------------------------------------------------------- amounts (the ambiguity trap)
for base, d in [
    ("cardhldr_bill", "Amount converted to the cardholder's billing currency"),
    ("settl", "Expected settlement amount in settlement currency"),
    ("usd_conv", "Amount converted to USD at network rate"),
    ("cashbk", "Cash-back portion of the transaction amount"),
    ("surchrg", "Surcharge amount applied by the acceptor"),
    ("tip_grat", "Tip or gratuity amount if present at auth"),
    ("dcc_markup", "Dynamic currency conversion markup amount"),
]:
    add(A, f"{base}_amt", "decimal", "amounts", f"{d}.", "amount value")
    add(A, f"{base}_crncy_cd", "string", "amounts", f"Currency code for {base}_amt.", "currency")
    add(A, f"{base}_crncy_expnt", "int", "amounts", f"Decimal exponent for {base}_amt minor units.", "exponent decimal")

# ---------------------------------------------------------------- datetime
for col, d in [
    ("txn_local_ts", "Transaction timestamp in merchant local time"),
    ("txn_local_dt", "Transaction date in merchant local time"),
    ("auth_resp_ts", "Timestamp the issuer response was returned"),
    ("stlmt_expect_dt", "Expected settlement date"),
    ("card_exp_dt", "Card expiration date presented"),
    ("prev_auth_ts", "Timestamp of the previous authorization on this card (network-computed)"),
]:
    add(A, col, "timestamp", "datetime", f"{d}.", "time date")

# ---------------------------------------------------------------- merchant / acquirer / issuer
for col, d, terms, pii in [
    ("mrch_nm", "Card acceptor name as printed on statement", "merchant name descriptor", "N"),
    ("mrch_city_nm", "Merchant city", "city location", "N"),
    ("mrch_state_cd", "Merchant state/province code", "state location", "N"),
    ("mrch_cntry_cd", "Merchant country code", "country location cross border", "N"),
    ("mrch_pstl_cd", "Merchant postal/ZIP code", "zip postal location", "N"),
    ("mrch_tax_id", "Merchant tax identifier", "tax", "Y"),
    ("sub_mrch_id", "Sub-merchant identifier for payment facilitators", "payfac sub merchant", "N"),
    ("payfac_id", "Payment facilitator identifier", "payfac aggregator", "N"),
    ("acqr_bin", "Acquirer bank identification number", "acquirer bin bank", "N"),
    ("acqr_cntry_cd", "Acquirer country code", "acquirer country", "N"),
    ("acqr_pcr_id", "Acquirer processor identifier", "processor", "N"),
    ("issr_bin", "Issuer bank identification number (first digits of PAN range)", "issuer bin bank", "N"),
    ("issr_cntry_cd", "Issuer country code", "issuer country cross border", "N"),
    ("issr_pcr_id", "Issuer processor identifier", "processor", "N"),
    ("card_prod_cd", "Card product code (classic/signature/infinite, debit/credit)", "product tier debit credit", "N"),
    ("card_fund_src_cd", "Funding source: credit, debit, prepaid, deferred debit", "funding debit credit prepaid", "N"),
    ("card_issue_dt", "Date the card was issued", "tenure age issue", "N"),
    ("card_reissue_cnt", "Number of times this PAN has been reissued", "reissue replacement", "N"),
]:
    add(A, col, "string", "merchant" if col.startswith(("mrch", "sub", "payfac")) else "issuer_acquirer_card", f"{d}.", terms, pii)

# ---------------------------------------------------------------- POS / terminal
for col, d in [
    ("pos_term_id", "Terminal identifier at the point of sale"),
    ("pos_term_cap_cd", "Terminal entry capability (chip-capable, magstripe-only, contactless)"),
    ("pos_term_attnd_cd", "Attended vs unattended terminal indicator"),
    ("pos_term_typ_cd", "Terminal type (POS, ATM, mPOS, unattended kiosk)"),
    ("pos_pin_capt_cd", "PIN capture capability of the terminal"),
    ("pos_card_prsnt_cd", "Card presence indicator"),
    ("pos_cardhldr_prsnt_cd", "Cardholder presence indicator (mail order, phone, recurring, ecommerce)"),
    ("pos_motoec_cd", "Mail-order/telephone-order/e-commerce indicator"),
]:
    add(A, col, "string", "pos_terminal", f"{d}.", "pos terminal")

# ---------------------------------------------------------------- EMV / chip tags
emv = ["arqc_cryptogram", "cryptogram_info_data", "term_verif_rslt", "card_verif_rslt",
       "app_intrchg_prof", "app_txn_cntr", "unpredictable_num", "issr_app_data",
       "term_cntry_cd", "term_cap_prof", "iface_dev_serial", "app_pan_seq_num",
       "cvm_rslt", "form_factor_ind", "chip_cond_cd", "fallback_ind"]
for c in emv:
    add(A, f"emv_{c}", "string", "emv_chip", f"EMV chip data element: {c.replace('_', ' ')}.", "emv chip tag cryptogram")

# ---------------------------------------------------------------- verification & 3DS
for col, d, terms in [
    ("pin_verif_cd", "PIN verification result", "pin verification"),
    ("cvv_icvv_rslt_cd", "iCVV (chip) verification result", "cvv chip verification"),
    ("cavv_rslt_cd", "Cardholder Authentication Verification Value result (3-D Secure)", "3ds cavv authentication"),
    ("eci_cd", "Electronic Commerce Indicator - 3DS authentication level", "3ds eci ecommerce authentication"),
    ("threeds_ver_no", "3-D Secure protocol version used", "3ds version"),
    ("threeds_challenge_ind", "Whether a 3DS challenge was requested/performed", "3ds challenge stepup"),
    ("threeds_ds_txn_id", "Directory server transaction id for the 3DS flow", "3ds directory"),
    ("threeds_exemption_cd", "SCA exemption claimed (low value, TRA, recurring)", "3ds exemption sca psd2"),
    ("addr_zip_match_cd", "ZIP-only AVS match component", "avs zip"),
    ("addr_line_match_cd", "Street-line AVS match component", "avs street address"),
]:
    add(A, col, "string", "verification", f"{d}.", terms)

# ---------------------------------------------------------------- token / wallet / device
for col, d, terms in [
    ("tokn_rqstr_id", "Token requestor id (which wallet/merchant requested the token)", "token requestor wallet"),
    ("tokn_assur_lvl_cd", "Token assurance level from ID&V at provisioning", "token assurance verification idv"),
    ("tokn_expry_dt", "Token expiration date", "token expiry"),
    ("wallet_typ_cd", "Wallet type (Apple Pay, Google Pay, Samsung Pay, merchant COF)", "wallet applepay googlepay"),
    ("dev_id", "Device identifier presented with the transaction", "device fingerprint id"),
    ("dev_typ_cd", "Device type (phone, watch, tablet, desktop)", "device type"),
    ("dev_os_cd", "Device operating system", "device os android ios"),
    ("dev_ip_addr", "IP address of the initiating device (CNP)", "ip address network"),
    ("dev_ip_cntry_cd", "Country geolocated from device IP", "ip country geo location"),
    ("dev_lang_cd", "Device/browser language setting", "device language browser"),
]:
    pii = "Y" if col in ("dev_ip_addr", "dev_id") else "N"
    add(A, col, "string", "token_wallet_device", f"{d}.", terms, pii)

# ---------------------------------------------------------------- risk scores (the second ambiguity trap)
for col, d in [
    ("ntwk_fraud_score", "Network-level real-time fraud score (0-999), all issuers"),
    ("ntwk_fraud_score_v2", "Network fraud score, model version 2 (0-999). Supersedes v1 after 2024-03"),
    ("issr_batch_score", "Issuer nightly batch risk score - NOT available at auth time"),
    ("acqr_risk_score", "Acquirer-side risk score if provided"),
    ("mrch_risk_tier_cd", "Merchant risk tier assigned by acquirer onboarding"),
    ("tokn_prov_risk_score", "Risk score assigned at token provisioning time"),
    ("ato_propensity_score", "Account-takeover propensity score, updated weekly"),
    ("bust_out_score", "Bust-out/credit-abuse propensity score, monthly"),
    ("dev_reput_score", "Device reputation score from device intelligence vendor"),
    ("ip_reput_score", "IP reputation score (CNP only)"),
    ("email_risk_score", "Email address risk score where collected (CNP)"),
    ("phone_risk_score", "Phone number risk score where collected"),
]:
    add(A, col, "float", "risk_scores", f"{d}.", "risk score model")

# ---------------------------------------------------------------- issuer-side precomputed velocity counters
for ent, ed in [("card", "card/PAN"), ("acct", "account"), ("mrch", "merchant"), ("tokn", "token"), ("dev", "device")]:
    for meas, md in [("txn_cnt", "transaction count"), ("apprv_cnt", "approved count"),
                     ("decl_cnt", "declined count"), ("amt_sum", "amount sum"),
                     ("amt_avg", "amount average"), ("amt_max", "amount maximum"),
                     ("dist_mrch_cnt", "distinct merchant count"),
                     ("dist_mcc_cnt", "distinct MCC count"),
                     ("cnp_cnt", "card-not-present transaction count"),
                     ("night_cnt", "night-hours (22:00-04:00) transaction count"),
                     ("xbord_cnt", "cross-border transaction count")]:
        for w in ["1h", "6h", "24h", "3d", "7d", "14d", "30d", "60d", "90d", "180d"]:
            if ent == "mrch" and meas == "dist_mrch_cnt":
                continue
            add(A, f"{ent}_{meas}_{w}_ntwk", "float", "velocity_counters",
                f"Network-precomputed {md} for the {ed} over trailing {w} window, as of auth time (point-in-time safe).",
                "velocity window history frequency aggregate trailing")

# ---------------------------------------------------------------- flags & misc
for col, d, terms in [
    ("recur_pymt_ind", "Recurring payment indicator", "recurring subscription"),
    ("instlmt_pymt_ind", "Installment payment indicator", "installment bnpl"),
    ("xbord_ind", "Cross-border indicator (issuer country != merchant country)", "cross border international"),
    ("dcc_ind", "Dynamic currency conversion applied", "dcc currency conversion"),
    ("standin_pcsg_ind", "Network stand-in processing (issuer unavailable) indicator", "standin stip availability"),
    ("partial_apprv_ind", "Partial approval indicator", "partial approval"),
    ("incrmntl_auth_ind", "Incremental authorization indicator (lodging/rental)", "incremental preauth hotel"),
    ("acct_verif_ind", "Zero-dollar account verification request indicator", "account verification zero dollar probe"),
    ("deferred_auth_ind", "Deferred/delayed authorization indicator", "deferred offline"),
    ("mit_cit_ind", "Merchant-initiated vs cardholder-initiated indicator", "mit cit credential on file"),
]:
    add(A, col, "string", "flags", f"{d}.", terms)

# ATM & cash
for col, d in [
    ("atm_ntwk_cd", "ATM network identifier for cash transactions"),
    ("atm_surchrg_amt", "ATM surcharge amount"),
    ("cash_disb_typ_cd", "Cash disbursement type"),
    ("pin_try_cnt", "PIN retry count on this interaction"),
]:
    add(A, col, "string", "atm_cash", f"{d}.", "atm cash withdrawal")

# network routing & processing metadata
for col, d in [
    ("ntwk_id_cd", "Network identifier the message routed through"),
    ("msg_typ_cd", "ISO 8583 message type (0100/0200/0400...)"),
    ("pcsg_cd", "Processing code (purchase, refund, cash, balance inquiry)"),
    ("stan_no", "System trace audit number"),
    ("rtrvl_ref_no", "Retrieval reference number"),
    ("switch_settle_dt", "Network switch settlement date"),
    ("orig_data_elems", "Original data elements for reversals/adjustments"),
    ("advice_reason_cd", "Advice message reason code"),
    ("txn_lifecycle_id", "Transaction lifecycle identifier linking auth/clearing/reversal chain"),
    ("batch_file_id", "Source batch/file identifier for this record load"),
    ("rec_load_ts", "Warehouse load timestamp (NOT event time - do not window on this)"),
    ("rec_src_sys_cd", "Source system code"),
]:
    add(A, col, "string", "network_processing", f"{d}.", "network routing message iso8583 processing")

# reserved filler (real wide tables always have these)
for i in range(1, 321):
    add(A, f"rsvd_fld_{i:03d}", "string", "reserved",
        "Reserved/legacy field. Not populated in current processing. Do not use.", "reserved legacy unused")

# ---------------------------------------------------------------- other tables (thinner)
CL = "clearing_settlement"
for col, dt, d, terms, avail, demo in [
    ("clr_txn_id", "string", "Clearing record identifier.", "clearing id", "demo", "clearing_id"),
    ("auth_txn_id", "string", "Authorization this clearing record matches (may be null for force-posts).", "auth link match", "demo", "auth_id"),
    ("clr_ts", "timestamp", "Clearing presentment timestamp.", "clearing time", "demo", "clearing_ts"),
    ("settl_amt_final", "decimal", "Final settled amount after completion/tips.", "settled amount final capture", "demo", "settled_amount"),
    ("intrchg_fee_amt", "decimal", "Interchange fee amount.", "interchange fee", "demo", "interchange_fee"),
    ("settl_batch_dt", "date", "Settlement batch date.", "batch settlement date", "demo", "settlement_batch_date"),
    ("settl_stat_cd", "string", "Settlement status (settled, reversed, chargeback pending).", "status reversal chargeback", "demo", "settlement_status"),
]:
    add(CL, col, dt, "clearing", d, terms, avail=avail, demo=demo)
for col, d in [
    ("presentment_no", "First vs second presentment indicator"),
    ("clr_crncy_cd", "Clearing currency code"),
    ("recon_amt_usd", "Reconciliation amount in USD"),
    ("fee_pgm_ind", "Fee program indicator driving interchange rate"),
    ("intrchg_rate_cd", "Interchange rate designator applied"),
    ("chgbk_ref_no", "Chargeback reference number when disputed"),
    ("chgbk_reason_cd", "Chargeback reason code (fraud, processing error, consumer dispute)"),
    ("chgbk_stat_cd", "Chargeback lifecycle status"),
    ("representment_ind", "Merchant representment (second presentment) indicator"),
]:
    add(CL, col, "string", "clearing", f"{d}.", "clearing settlement chargeback dispute")
for i in range(1, 21):
    add(CL, f"rsvd_fld_{i:02d}", "string", "reserved", "Reserved/legacy field. Do not use.", "reserved")

PA = "pre_auth"
for col, dt, d, avail, demo in [
    ("preauth_id", "string", "Pre-authorization hold identifier.", "demo", "preauth_id"),
    ("auth_txn_id", "string", "Final authorization the hold resolved into.", "demo", "auth_id"),
    ("preauth_ts", "timestamp", "Hold placement timestamp.", "demo", "preauth_ts"),
    ("hold_amt", "decimal", "Amount held. Fuel uses flat status-check holds.", "demo", "hold_amount"),
    ("hold_stat_cd", "string", "Hold status: completed, expired, reversed.", "demo", "hold_status"),
]:
    add(PA, col, dt, "pre_auth", d, "preauth hold estimate", avail=avail, demo=demo)
for col, d in [
    ("hold_expry_ts", "Hold expiration timestamp"),
    ("compl_amt", "Completion amount when finalized"),
    ("incrmntl_seq_no", "Incremental authorization sequence number"),
]:
    add(PA, col, "string", "pre_auth", f"{d}.", "preauth hold")

PV = "provisioning"
for col, dt, d, terms, avail, demo in [
    ("tokn_id", "string", "Network token created by this provisioning event.", "token", "demo", "token_id"),
    ("pan_tokn_id", "string", "Underlying card (PAN surrogate).", "card pan", "demo", "pan_token"),
    ("prov_ts", "timestamp", "Provisioning event timestamp.", "provisioning time", "demo", "provisioning_ts"),
    ("prov_evnt_typ_cd", "string", "Initial provision vs re-provision event type.", "provisioning event reprovision", "demo", "event_type"),
    ("wallet_typ_cd", "string", "Wallet the token was provisioned into.", "wallet applepay googlepay", "demo", "wallet_type"),
    ("idv_mthd_cd", "string", "ID&V method used: app-to-app, SMS OTP, call center, none (yellow path).", "idv verification otp stepup yellow path", "demo", "id_verification_method"),
    ("prov_dev_id", "string", "Device the token was provisioned onto.", "device", "demo", "device_id"),
    ("prov_risk_score", "float", "Network risk score at provisioning time.", "risk score provisioning", "demo", "provisioning_risk_score"),
]:
    add(PV, col, dt, "provisioning", d, terms, avail=avail, demo=demo)
for col, d in [
    ("tokn_rqstr_id", "Token requestor identifier"),
    ("idv_attempt_cnt", "Number of ID&V attempts before success"),
    ("prov_chnl_cd", "Provisioning channel (wallet app, issuer push, merchant COF)"),
    ("dev_bind_ind", "Device binding performed indicator"),
    ("prior_tokn_cnt", "Count of tokens previously provisioned for this PAN"),
]:
    add(PV, col, "string", "provisioning", f"{d}.", "provisioning token")

FR = "fraud"
for col, dt, d, terms, avail, demo in [
    ("fraud_case_id", "string", "Confirmed fraud case identifier.", "fraud case", "demo", "fraud_id"),
    ("auth_txn_id", "string", "The fraudulent authorization.", "fraud auth link", "demo", "auth_id"),
    ("fraud_rpt_ts", "timestamp", "When fraud was reported/confirmed (2-45 days after the transaction). Features must window on THIS timestamp.", "report time maturity lag label", "demo", "report_ts"),
    ("fraud_typ_cd", "string", "Fraud type: CNP, counterfeit, lost/stolen, token ATO.", "fraud type category", "demo", "fraud_type"),
    ("chgbk_ind", "string", "Chargeback raised indicator.", "chargeback", "demo", "chargeback_flag"),
    ("cnfrm_fraud_amt", "decimal", "Confirmed fraud loss amount.", "fraud amount loss", "demo", "confirmed_fraud_amount"),
]:
    add(FR, col, dt, "fraud_labels", d, terms, avail=avail, demo=demo)
for col, d in [
    ("fraud_rpt_src_cd", "Report source: cardholder dispute, issuer detection, merchant report"),
    ("first_fraud_ind", "First confirmed fraud on this account indicator"),
    ("recovery_amt", "Amount recovered post-confirmation"),
    ("case_stat_cd", "Fraud case lifecycle status"),
]:
    add(FR, col, "string", "fraud_labels", f"{d}.", "fraud label")

# ref tables (compact)
for col, dt, d, pii, avail, demo in [
    ("pan_tokn_id", "string", "Card identifier (PK).", "N", "demo", "pan_token"),
    ("cardhldr_dob", "date", "Cardholder date of birth.", "Y", "demo", "dob"),
    ("home_pstl_cd", "string", "Cardholder billing postal code.", "Y", "demo", "home_zip"),
    ("home_geo_lat", "float", "Billing address latitude.", "Y", "demo", "home_lat"),
    ("home_geo_long", "float", "Billing address longitude.", "Y", "demo", "home_long"),
    ("card_open_dt", "date", "Account open date - tenure anchor.", "N", "demo", "card_open_date"),
    ("card_prod_cd", "string", "Card product tier.", "N", "demo", "card_product"),
]:
    add("ref_card_account", col, dt, "cardholder_ref", d, "cardholder reference demographics", pii, avail, demo)
for col, dt, d, avail, demo in [
    ("mrch_id", "string", "Merchant identifier (PK).", "demo", "merchant_id"),
    ("mrch_geo_lat", "float", "Merchant latitude (median of observed txns - noisy for online merchants).", "demo", "merchant_lat"),
    ("mrch_geo_long", "float", "Merchant longitude.", "demo", "merchant_long"),
    ("acqr_id", "string", "Acquiring bank identifier.", "demo", "acquirer_id"),
]:
    add("ref_merchant", col, dt, "merchant_ref", d, "merchant reference location", "N", avail, demo)

# ---------------------------------------------------------------- write
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} columns -> {OUT_CSV}")
from collections import Counter
for t, n in Counter(r["table"] for r in rows).most_common():
    print(f"  {t:22s} {n:5d}")

try:
    import openpyxl  # noqa: F401
    import pandas as pd
    pd.DataFrame(rows).to_excel(OUT_CSV.with_suffix(".xlsx"), index=False)
    print("also wrote business_terms.xlsx")
except ImportError:
    print("openpyxl not available - csv only (fine)")
