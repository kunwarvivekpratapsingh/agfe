# Business mapping sheet

How the tables relate, what each is FOR, and the rules that keep features honest.
This is the sheet the agent must load before reasoning about any problem statement.

## Entity-relationship (join graph)

```
                       ref_mcc
                          │ mcc
ref_card_account          │            ref_merchant
      │ pan_token         │              │ merchant_id
      ▼                   ▼              ▼
provisioning ──token_id──► AUTHORIZATION ◄──auth_id── pre_auth
      │ pan_token          │ (spine, event grain)
      └────────────────────┤
                           │ auth_id            │ auth_id
                           ▼                    ▼
                    clearing_settlement       fraud (labels)
```

| join | keys | cardinality | note |
|---|---|---|---|
| authorization → fraud | auth_id | 1 → 0..1 | label join; absence = legit |
| authorization → clearing_settlement | auth_id | 1 → 0..1 | approved only; clears 0.5–3d later |
| authorization → pre_auth | auth_id | 1 → 0..1 | fuel/travel/dining mostly |
| authorization → provisioning | token_id | n → 1 | only token-riding auths |
| authorization → ref_card_account | pan_token | n → 1 | cardholder context |
| authorization → ref_merchant | merchant_id | n → 1 | merchant context |
| provisioning → ref_card_account | pan_token | n → 1 | a card can have many tokens |

## Timeline of one transaction's life

```
provisioning_ts ──► preauth_ts ──► txn_ts (AUTH) ──► clearing_ts ──► report_ts (fraud)
 (days-months        (minutes        │ scoring          (+0.5-3d)       (+2-45d)
  before)             before)        ▼ happens HERE
                              everything to the LEFT is usable;
                              everything to the RIGHT is THE FUTURE (leakage)
```

## Non-negotiable feature rules
1. **Point-in-time:** every feature for a txn at `txn_ts` uses only data with
   timestamp < `txn_ts`. For fraud history, the usable timestamp is `report_ts`.
2. **Label maturity:** hold out ≥45 days at the end of the training window.
3. **Declines are signal, not label:** velocity of `DECLINED` auths is a feature;
   only the `fraud` table defines the target.
4. **Entity anchors for aggregation:** card (`pan_token`), account, merchant, mcc,
   token, device, zip. Cross-entity features (card×merchant novelty) are often the
   strongest.

## Business context (Visa-style)
- **CNP fraud** — stolen credentials used online. Highest avg ticket. Watch: cvv/avs
  mismatch, new merchant for card, night hours, high amount vs card history.
- **Counterfeit** — cloned magstripe at CP. Watch: `90_MAGSTRIPE` entry on a
  chip-capable card, geo impossibility (two far-apart CP txns close in time).
- **Lost/stolen** — physical card. Watch: sudden category/geo shift, ATM-like bursts.
- **Token/wallet ATO** — card provisioned onto fraudster device. Watch:
  `RE_PROVISION` + weak `id_verification_method` + young token age at spend.
- **Card testing** — $1-style pre-auth probes then a big purchase. Watch: pre_auth
  hold patterns, decline bursts, tiny-then-large sequences.
