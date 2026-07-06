# Problem statement (verbatim)

> Friendly fraud, or chargeback abuse, occurs when a customer makes a legitimate
> transaction but later disputes the charge with their bank, claiming it was
> unauthorized or the goods were never received. This practice costs merchants
> billions in revenue, lost inventory, and hefty chargeback fees while straining
> relationships between issuing banks and businesses.
>
> Core components:
> - **The Mechanism:** Customers bypass the merchant's standard return policy and
>   file a formal chargeback dispute to reclaim funds, effectively keeping both the
>   product and the money.
> - **Mixed Motivations:** Often intentional (getting items for free or returning
>   used goods) but can also be accidental — misunderstandings, obscured billing
>   descriptors, forgotten subscriptions.
> - **Root Causes:** The dispute process is heavily streamlined by banks, making it
>   exceptionally easy for consumers to exploit without immediate consequences.
> - **The Impact:** Merchants suffer direct financial hits, higher operational
>   costs, higher processing fees, and the threat of suspended merchant accounts.

- Scientist: (pipeline test)
- Date: 2026-07-06
- Context provided: core + reference tables, business-terms catalog (1,081 cols),
  demo parquet.
