# Observations Log: Jewelry Custom-Order Operations Software Market Study

Compiled for Actriant Research Lab by Andrew Sanders (Director of Research).  
Figures below are observations and transparent model inputs. Do not invent additional establishment counts, prices, or dollar sizes beyond what is stated here. Label modeled figures as estimates and state assumptions when reporting them.

---

## 1. Retailer base — federal statistics

### 1.1 Employer establishments (primary official frame)

| Metric | Value | Period / source notes |
| --- | --- | --- |
| Employer establishments, jewelry stores | 19,897 | U.S. Census Bureau, County Business Patterns (CBP) 2023; industry profile for jewelry stores (NAICS 44831 / 448310 legacy coding still used in some CBP releases) |
| Employer establishments | 19,348 | CBP 2022 (same industry series) |
| Paid employees | 106,903 | CBP 2023 |
| Annual payroll | $5.479 billion | CBP 2023 |
| Average employees per establishment | ≈5.4 | Derived: 106,903 / 19,897 |

NAICS note: the 2022 NAICS revision renumbered Jewelry Stores (448310) to Jewelry Retailers (458310). Federal tables may still publish under the 2017-code series; treat 19,897 (2023 CBP) as the primary employer-establishment anchor for specialty jewelry retail with paid employees.

### 1.2 Firms and receipts

| Metric | Value | Source notes |
| --- | --- | --- |
| Firms (companies) | 15,556 | Economic Census 2022 (as compiled in Histometrics industry primer for NAICS 458310) |
| Specialty jewelry retailer receipts | $48.306 billion | Economic Census 2022 |
| Top-4 firm revenue concentration (CR4) | 26.0% | Economic Census 2022 |
| Top-50 share (CR50) | 45.9% | Economic Census 2022 |
| SBA small-business size standard | $20.5 million average annual receipts | SBA 2023 |

Implication: roughly **15.6k firms** operate about **19.9k employer establishments**, so multi-unit ownership exists but the industry remains fragmented. Average establishment is very small (~5 employees).

### 1.3 Broader jewelry spend (context only — not SAM base)

Private estimates of all-channel U.S. jewelry/watch spend are roughly **$63–78 billion**; Signet has cited ~**$63 billion** for the broader U.S. jewelry-and-watch market (2025). These figures include mass merchants and other NAICS codes and must **not** be used as the specialty-retailer software SAM denominator.

### 1.4 Trade / directory counts (secondary frame)

| Metric | Value | Source notes |
| --- | --- | --- |
| U.S. retail jewelry businesses | 16,667 | Jewelers Board of Trade (JBT) Vital Statistics, end of Q1 2026; reported via trade press (e.g., INSTORE / BLA Journal summaries) |
| YoY change | −2.4% (from 17,084 in Q1 2025) | Same JBT series |
| Net exits pace | ~400–500 retailers/year since ~2022 | Same series / secondary reporting |
| Q1 2026 activity | 107 cessations; 17 consolidations; 4 bankruptcies; 71 new openings | JBT Q1 2026 |
| IBISWorld-style tax-classification business count | ~73,980 businesses; ~$60.3B revenue (2026 release cited in secondary commentary) | Broader definition (includes sole props / tax-class filers); **not** interchangeable with CBP employer establishments |
| Jewelers of America retail membership (older public figures) | ~3,000 members in one partnership release; “more than 8,000 retail storefronts” in membership marketing copy | Association figures — useful for association GTM reach, not universe size |

**Modeling choice:** Use **19,897 CBP 2023 employer establishments** as the primary universe for software seat/location pricing. Use **~16.7k JBT retail businesses** as a sensitivity check for “operating storefront” commercial targeting. Flag that JBT and CBP are different methodologies.

---

## 2. Ownership / buyer segments (working segmentation)

| Segment | Working definition | Approximate scale (working) | Software buying pattern |
| --- | --- | --- | --- |
| Single-store independents | 1 location; owner-operator; often family | Majority of firms; JA has said ~92% of its retail members are single-store (historical association statement) | Price-sensitive; mixed one-time license legacy + emerging SaaS; heavy reliance on trade shows, peers, consultants |
| Small multi-store (2–10) | Regional operators | Minority of firms but above-average software ACV | Need multi-location inventory, centralized CRM, consistent job status |
| National specialty chains / luxury maisons | Signet (~2,238 U.S. locations cited in primer for Jan 2026), Berkshire jewelry group, maison boutiques | Small firm count; large share of specialty receipts | Custom enterprise stacks; rarely buy SMB vertical SaaS as core POS |
| Digital-first / hybrid | e.g., Brilliant Earth (~42 U.S. showrooms end-2025 per primer) | Niche | Omnichannel custom-order tooling; different procurement |

**SAM filter for an end-to-end custom-order ops platform:** exclude national enterprise stacks and pure repair-only shops without retail; focus on independents and small multi-store specialty retailers that sell custom/bridal work. Working SAM population: **12,000–15,000 locations** (≈60–75% of 19,897), with primary beachhead **8,000–10,000** independents that actively sell custom or high-touch special orders.

---

## 3. Published jewelry software pricing (observed, Nov 2026 compilation)

Source: published vendor pages aggregated by Best Jewelry Store POS (checked 15 Nov 2026) plus vendor sites / secondary TCO articles. Currency USD unless noted.

### 3.1 Specialty jewelry SaaS / monthly (published list prices)

| Vendor | Published starting price | Notes |
| --- | --- | --- |
| WJewel | $159/mo (annual) or $179/mo | Setup/migration/training included per site; hardware separate |
| PIRO Retail | $169/mo | Extra users $30–$100/mo; implementation quoted separately |
| Jewel360 | $199/mo billed annually (Startup) | $750 setup, rebated with payments |
| ClarityPOS | $249/mo per location (Standard, 2 users) | Premium $399; texting add-on $100/mo on Standard |
| Pavilion | $299–$999/mo | Plans by user count; SMS $99/mo; multi-store on Enterprise |
| CaratIQ | $300–$800/mo | User/storage tiers |
| BusinessMind | $349–$649/mo retail tracks | Combined retail+wholesale $749–$849 |
| Flawless POS | $500/mo per store | Unlimited users; SMS/calling extras |

### 3.2 One-time / hybrid incumbents

| Vendor | Published price | Notes |
| --- | --- | --- |
| Jewelry Shopkeeper | $1,195–$3,995 one-time | Core Features $1,995; Complete $3,195 single / $3,995 3-PC network |
| DiamondCounter | From ~$3,500 one-time | Support after year 1 ~$800/yr (CAD company; currency stated as dollars) |
| The Edge (Abbott & Shapiro) | $4,600 single workstation; $5,700 three workstations | G2/provider materials; data conversion deposit $500; secondary TCO article cites ~$2,250 conversion, ~$1,000 training, ~$920+/yr maintenance |

### 3.3 Horizontal retail POS (floor / competitive substitutes)

| Vendor | Published starting price |
| --- | --- |
| Shopify POS | From $39/mo plan + POS Pro $89/location |
| Square for Retail | Free / Plus $49 / Premium $149 per location |
| Lightspeed Retail | Basic $89 / Core $149 / Plus $289 (annual billing) |

### 3.4 Stack TCO observation (secondary)

A vendor-authored TCO comparison (JewelOps, May 2026) estimates many independent stores’ **all-in year-1 software stack at roughly $15,000–$26,000**, including POS + SMS (e.g., Podium ~$399–$599/mo) + clienteling (e.g., Clientbook ~$300–$700/mo). Treat as directional competitor/vendor research, not a Census statistic.

**Working budget bands for modeling (Actriant assumptions):**

| Band | Monthly software ARPU (ops platform + related modules) | Annual |
| --- | --- | --- |
| Lean SaaS custom-order module | $149–$249 | ≈$1.8k–$3.0k |
| Full specialty jewelry ops / POS suite | $250–$500 | ≈$3.0k–$6.0k |
| Full stack with SMS + clienteling bolt-ons | $700–$1,500+ | ≈$8k–$18k+ |
| Legacy one-time year-1 cash outlay | n/a | ≈$5k–$10k before bolt-ons |

Independents remain **sensitive to large upfront cash** but often accept **$150–$400/mo** for a system that replaces multiple tools; they resist opaque multi-year contracts and payments lock-in.

---

## 4. Bottom-up TAM / SAM / SOM model (transparent Actriant estimates)

All dollar figures in this section are **model outputs**. State them as estimates.

### 4.1 Definitions

- **TAM (software spend opportunity):** U.S. specialty jewelry employer establishments × blended annual spend on jewelry-relevant ops/POS/CRM/order software (excluding card interchange).
- **SAM:** Subset that is a realistic buyer of a **custom-order + store operations** platform (independents and small multi-store with custom/bridal workflows), at a target ARPU for that category.
- **SOM (5-year reachable):** Share of SAM obtainable by a focused entrant under stated GTM capacity.

### 4.2 Core assumptions

| Assumption | Base case | Low | High | Rationale |
| --- | --- | --- | --- | --- |
| A1. Employer establishments | 19,897 | 19,348 | 21,000 | CBP 2023 / 2022; high allows mild universe expansion |
| A2. Blended annual software spend / establishment (ops+POS+CRM relevant) | $2,800 | $1,800 | $4,500 | Between lean SaaS and mid specialty suite; below full SMS+clienteling stack |
| A3. SAM locations (addressable for custom-order ops) | 13,000 | 10,000 | 15,000 | ~50–75% of CBP base |
| A4. Target platform ARPU (subscription only) | $3,000 / yr ($250/mo) | $2,000 | $4,800 | Mid specialty jewelry SaaS list-price band |
| A5. Implementation / onboarding attach (one-time, amortized annualized in year-1 view) | $1,500 one-time → $300 / yr if amortized 5 yrs | $500 | $3,000 one-time | Migration + training; Edge/Jewel360 analogs |
| A6. Managed / analytics add-on attach rate × ARPU | 25% of customers × $1,200 / yr | 15% × $600 | 40% × $2,400 | Optional BI, SLA, render ops support |
| A7. 5-year SOM penetration of SAM | 3.0% | 1.5% | 5.0% | Specialty vertical; association + trade-show GTM; lean studio capacity |
| A8. Gross churn (monthly) | 2.0% | 1.5% | 3.0% | Vertical SaaS SMB band from strategy literature |

### 4.3 Computed base case

**TAM (subscription-relevant software):**  
19,897 × $2,800 ≈ **$55.7 million / year**.

**SAM (subscription):**  
13,000 × $3,000 ≈ **$39.0 million / year**.

**SAM (implementation annualized):**  
13,000 × ($1,500 / 5) ≈ **$3.9 million / year** equivalent.

**SAM (analytics/managed):**  
13,000 × 0.25 × $1,200 ≈ **$3.9 million / year**.

**SAM total (all three revenue lines):** ≈ **$46.8 million / year**.

**SOM (year-5 customers):**  
13,000 × 3.0% = **390 locations**.

**SOM ARR mix (year 5, base):**

| Revenue line | Calculation | Estimate |
| --- | --- | --- |
| Subscriptions | 390 × $3,000 | $1.17M |
| Implementation (run-rate of new logos; assume 80 new / yr steady state × $1,500) | 80 × $1,500 | $0.12M |
| Analytics / managed | 390 × 0.25 × $1,200 | $0.12M |
| **Total SOM year-5 revenue** | | **≈ $1.4M** |

Low / high SOM year-5 revenue (varying A3, A4, A7 jointly): roughly **$0.5M – $3.0M**.

### 4.4 Cross-checks vs. market research blurbs

| Claim (secondary) | Value | Use |
| --- | --- | --- |
| “U.S. jewelry store software” (unverified aggregator page) | $0.55B (2024) | Treat as **upper-bound / poorly defined**; likely includes payments, hardware, horizontal retail tech. Prefer bottom-up ≈$56M relevant ops software. |
| Global jewelry store POS software | $285M (2024, DataHorizzon) | Global POS only; not U.S. TAM for custom-order ops. |
| Global jewelry store management software | $212M (2024) → $346M (2030), CAGR 8.5% (Valuates) | Directional category growth only. |

**Takeaway:** Credible U.S. **software** opportunity for specialty jewelry ops is measured in **tens of millions**, not hundreds of millions, once payments/hardware are stripped out. That favors a **high-ARPU niche** or **workflow module with expansion**, not a venture-scale horizontal thesis unless payments/fintech attach is intentional.

---

## 5. Adjacent markets — comparative observations

| Adjacent category | Analog workflow | Typical published price anchors | Transferable GTM / pricing lesson |
| --- | --- | --- | --- |
| Job-shop / custom fabrication quoting & scheduling | Quote → approve → build → ship | Quoting tools modeled ~$220–$280/mo; small-shop schedulers ~$99–$149/mo; ERP floors often $250–$715+/mo + $10k–$50k implementation | Sell **time-to-quote** and margin protection; fear of ERP failure; need fast onboarding |
| Auto / specialty service | Intake → estimate → approve → WIP → pickup | Vertical shop management + CRM; strong SMS attach | Status transparency to consumer reduces inbound calls; payments and memberships expand LTV |
| Vertical POS + ERP + CRM suites (dental, salon, vet, etc.) | Full practice OS | Vertical SaaS CAC often $500–$3,000; payback 12–18 months operator-grade; channel partners take 20–40% of year-1 | Association and distributor channels beat cold LinkedIn; workflow ownership lowers churn |
| Field / order-lifecycle platforms | Mobile job status, approvals, photos | Mid-market ACV; photo/evidence trails | Render/photo approval trails create auditability and fewer disputes |

**Jewelry-specific twist:** high average ticket + emotional bridal purchases + CAD/render approval loops + bench/production handoffs. Closest process cousins are **custom job shops** (quoting/WIP) and **high-consideration specialty retail** (clienteling), not grocery POS.

---

## 6. Buyer economics, CAC, ROI — working model

### 6.1 CAC and channel assumptions (Actriant)

| Channel | Role in specialty jewelry | Fully loaded CAC assumption | Notes |
| --- | --- | --- | --- |
| Trade shows (JIS, SJTA, MAGIC Expo, etc.) | Primary discovery | $1,500–$3,500 per closed logo when allocated | High trust; seasonal |
| Association / buying-group partnerships | Credibility + pipeline | $800–$2,500 + 20–40% year-1 rev share if reseller | JA-scale lists are leverage, not the whole universe |
| Peer referral / Edge Retail Academy–style coaches | Highest close rate | $500–$1,500 | Tight social graph |
| Content / SEO / webinars | Slow nurture | $1,000–$2,500 | Long cycle (60–120 days typical in analogous SMB verticals) |
| Cold outbound | Weak alone | Often uneconomic | Owner-operators ignore generic SaaS SDR motion |

**Base CAC assumption for unit economics:** **$2,000** fully loaded.  
At $250/mo × ~78% gross margin ≈ $195 contribution / mo → **~10 month payback** before partner take-rate; **12–18 months** with channel economics — within vertical SaaS norms.

### 6.2 ROI drivers (qualitative with illustrative quantification)

Use these as **illustrative** ROI math, clearly labeled:

| Driver | Mechanism | Illustrative annual value at one store |
| --- | --- | --- |
| Quote / render cycle compression | Fewer days from intake → approved design | 2–4 hrs/week staff time × $35 fully loaded ≈ **$3.6k–$7.3k** |
| Fewer dropped custom quotes | Automated follow-ups + status visibility | Recover 2–4 custom jobs / yr × $800 contribution ≈ **$1.6k–$3.2k** |
| Less rework after verbal approvals | Signed render / revision log | Avoid 1–2 remakes / yr × $400–$1,200 ≈ **$0.4k–$2.4k** |
| Faster pickup → cash | Notifications + clear ready status | Working-capital and labor; modest **$0.5k–$1.5k** |
| Multi-location consistency | Shared job schema, centralized CRM | Enables 2nd store without proportional office labor |

**Combined illustrative ROI:** often **$6k–$14k / year** vs. **$3k subscription**, supporting payback inside one year **if** the store actually runs custom volume. Stores that are pure take-from-case retail see weaker ROI → SAM must filter for custom-active jewelers.

### 6.3 Pricing packaging implication

- Offer **monthly SaaS** as default ($199–$299 landing) with optional annual prepay discount.  
- Keep **implementation** explicit ($750–$2,500) rather than burying it — buyers compare to Edge-style conversion fees.  
- Avoid forcing payments as the only path to a “free” setup rebate unless fintech is a deliberate strategy.  
- Bundle **render approval + job tracking + CRM** first; treat full POS/hardware as phase-two or partner.

---

## 7. Competitive / category structure (qualitative)

- **Incumbent desktop:** The Edge, Jewelry Shopkeeper — strong repair/inventory habits; weaker modern customer approval UX.  
- **Specialty cloud:** WJewel, PIRO, Jewel360, Clarity, Pavilion, BusinessMind, Flawless, etc. — overlapping POS + inventory; custom-order depth varies.  
- **Horizontal:** Shopify, Square, Lightspeed — cheaper entry; weak jewelry-specific job/CAD/approval semantics.  
- **Bolt-ons:** Podium, Clientbook — raise TCO and create integration gap a unified ops platform can close.

Whitespace signal: **lifecycle custom-order OS** (quote → render approve → build → sale → CRM) marketed as the system of record for bridal/custom, rather than another inventory POS.

---

## 8. Strategic implications for a lean product studio (observations)

**High stickiness if:**

- System becomes source of truth for open jobs, approved renders, vendor/bench handoffs, and customer history.  
- Switching costs include migrating open WIP, media, and approval audit trails.  
- Multi-user permissions span sales → CAD → bench → pickup.

**Friction / risk if:**

- Roadmap expands into full PCI hardware, inventory barcoding parity with Edge, and accounting depth before workflow excellence.  
- SAM is too narrow (~tens of millions TAM) for a capital-intensive horizontal play without payments attach or adjacent vertical reuse (job-shop DNA).  
- Onboarding exceeds a few days — analog to job-shop ERP trauma; early churn breaks CAC math.  
- Trade channel capture requires revenue share that stretches payback beyond 18 months.

**Lean-studio fit (base judgment for Discussion):** prioritize a **custom-order lifecycle module** with clean integrations to POS/accounting; expand to fuller store OS only after retention proves out. Reuse job-shop quoting/WIP patterns in GTM language. Treat jewelry as a **deep vertical beachhead**, not the only eventual industry, if platform abstractions stay general (jobs, approvals, assets, statuses).

---

## 9. Source list (for citation hygiene)

1. U.S. Census Bureau — County Business Patterns 2023 (jewelry stores / NAICS 44831 profile: 19,897 employer establishments; employment and payroll).  
2. U.S. Census Bureau — Economic Census 2022 figures as compiled for NAICS 458310 (firms 15,556; receipts $48.306B; concentration ratios) via Histometrics primer.  
3. Jewelers Board of Trade Vital Statistics Q1 2026 — 16,667 U.S. retail jewelry businesses (−2.4% YoY), reported in trade press.  
4. Best Jewelry Store POS — “Jewelry POS Pricing” compilation (15 Nov 2026) of published vendor list prices.  
5. Jewelry Shopkeeper — published one-time module/package pricing.  
6. G2 / Abbott & Shapiro materials — The Edge workstation package prices ($4,600 / $5,700).  
7. JewelOps — “Real Cost of Jewelry Software” (May 2026) stack TCO ranges (vendor research; directional).  
8. DataHorizzon / Valuates — global jewelry POS / management software category sizes (directional only).  
9. Vertical SaaS CAC / payback commentary (MRR Canvas and related operator notes): CAC ~$500–$3,000; payback 12–18 months; channel take-rates 20–40% year-1.  
10. Job-shop software pricing surveys (e.g., Traveler ERP 2026 cost guide; quoting-tool financial models) for adjacency benchmarks.

---

## 10. Figures prepared for this run

- `plots.json` defines grayscale charts for: establishment time series (CBP), SAM waterfall components, and published specialty SaaS price bands.  
- Prefer tables in the manuscript for TAM/SAM/SOM assumptions; use figures to illustrate scale and pricing dispersion.
