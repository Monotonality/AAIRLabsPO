# Observations Log: Free Document Indexing Wedge and Paid Insights

Compiled for Actriant Research Lab. Named author on the manuscript: Adam Torres, Chief Executive Officer (adam.torres@actriant.com).  
Figures below are observations and transparent model inputs. Do not invent additional market sizes, page rates, or conversion rates beyond what is stated here. Label modeled figures as estimates.

---

## 1. OCR / IDP / document software market sizing

Analyst definitions of Intelligent Document Processing (IDP) diverge sharply. Report the spread and prefer explicit scope notes over a single headline number.

| Source (secondary) | Stated market size | Growth claim | Scope note |
| --- | --- | --- | --- |
| Infosource, State of Global IDP 2024/2025 | > **USD 8B** in 2024 (+14.5% YoY) | ~**16% CAGR** 2025–2029 | Broad software + services; omnichannel capture through analytics; GenAI-enabled IDP |
| Straits Research | **USD 2.66B** (2025) → **USD 11.58B** (2034) | **17.75% CAGR** 2026–2034 | Software-centric IDP; OCR technology share **24.6%** in 2025 (~USD 0.65B of their IDP total) |
| GM Insights | **USD 2.88B** (2025) → **USD 24.99B** (2035) | **23.94% CAGR** 2026–2035 | Cites ~USD 2.35B by 2024 as pre-base scale |
| Dataintelo | **USD 4.2B** (2025) → **USD 67.8B** (2034) | **37.5% CAGR** | Aggressive/outlier; treat as upper-bound marketing estimate |

**Working interpretation for this study:**

- **Enterprise IDP suite TAM (global, directional):** roughly **USD 2.5–8B** depending on whether services and broader automation stacks are included. Prefer Infosource (~USD 8B all-in) as the high inclusive frame and Straits/GMI (~USD 2.6–2.9B) as the tighter software frame.
- **OCR as a technology layer** is increasingly commoditized and often bundled; Straits attributes ~**USD 0.65B** OCR share inside its 2025 IDP total.
- **SMB / self-serve document tools** are a thin slice of the enterprise IDP headline. Actriant working SAM for a free-wedge indexer + paid insights product should be modeled bottom-up from SMB paper-heavy establishments, not as a share of the USD 8B enterprise IDP number.

### 1.1 Bottom-up freemium opportunity (Actriant estimates)

Working U.S. assumptions (label as estimates):

| Assumption | Base | Low | High | Rationale |
| --- | --- | --- | --- | --- |
| A1. U.S. small businesses with meaningful paper/historical backlog | 4,000,000 | 2,500,000 | 6,000,000 | Order-of-magnitude beachhead among ~33M U.S. small businesses (SBA/Census order of magnitude); only a subset is paper-intensive |
| A2. Share that would try a free capture/index tool in 5 years | 8% | 4% | 15% | Product-led adoption; not all paper users digitize |
| A3. Free → paid insights conversion | 4% | 2% | 8% | Between broad freemium (1–4%) and narrow PLG (5–15%); OCR freemium often cited ~2–5% |
| A4. Paid ARPU (insights / analytics) | USD 480 / yr | USD 240 | USD 960 | USD 20–80 / mo mid-SMB analytics attach |
| A5. Free-user variable cost allowance | USD 1.50 / free user / yr | USD 0.50 | USD 4.00 | Caps OCR + storage after compression; see §4 |

**Base-case computations:**

- Free users (year 5 cumulative active): 4,000,000 × 8% = **320,000**
- Paying customers: 320,000 × 4% = **12,800**
- Paid revenue: 12,800 × USD 480 ≈ **USD 6.1M / yr**
- Free-tier variable cost load: 320,000 × USD 1.50 ≈ **USD 0.48M / yr**
- Contribution before CAC/R&D: ≈ **USD 5.6M** if free costs stay capped

Low/high paid revenue band under joint variation: roughly **USD 0.5M – USD 35M**. Conclusion: this is a **viable niche SaaS outcome**, not an automatic claim on the multi-billion enterprise IDP TAM.

---

## 2. Paper records and historical backlog in SMBs

| Finding | Value | Source notes |
| --- | --- | --- |
| Filing cabinets still primary for important docs | **34.6%** of 321 small businesses/nonprofits | Hemingway Solutions LinkedIn survey of SMBs/nonprofits |
| ECM / paperless system implemented | **~33%** | Same survey |
| PDFs on server (digitized but often unindexed) | **~28.7–33%** | Same survey (reporting variants in secondary write-ups) |
| SMBs using paper for critical customer/vendor data | **45%** | Act! survey, as cited by Alpha Software secondary summary |
| Of those, manage paper without formal process | **11%** of SMBs overall (subset of paper users) | Same Act! citation chain |
| Employees challenged finding documents at critical times | **48%** | Adobe Acrobat survey 2023 (secondary summary) |
| Online filing “not easy / ineffective” | **47%** | Same Adobe citation |
| Xerox SMB document management survey (US/FR/DE/UK, n>1,000, revenue up to USD 100M) | **37%** just started digitization; **28%** well advanced; **20%** keen but do not know how | Xerox “State of SMB Document Management” |
| SMBs planning document workflow improvement | **81%** | Xerox survey |
| Paper-intensive processes common | Billing/invoices most cited | Xerox survey |
| BILL 2025 finance survey (n=1,003 U.S., 1–1,000 employees) | **90%** believe fully paperless in 5 years is realistic; only **27%** of 1–20 employee firms plan paperless by 2026 tax season | BILL Report 2025 / CFO.com coverage |
| Overreliance on paper as cash-visibility barrier | **26%** | BILL 2025 |
| Cannot access current cash position on demand | Almost **two-thirds** | BILL 2025 |

**Why backlogs persist (synthesis from surveys):**

1. Digitization intent exceeds execution capacity (Xerox: many “just started” or “do not know how”).  
2. Scanning without structured indexing produces unsearchable PDF silos.  
3. Tax/seasonal spikes expose retrieval pain but do not fund full backfile projects.  
4. Smaller firms (1–20 employees) lag larger SMBs on paperless timelines (BILL).  
5. Opportunity cost of owner/staff time competes with day-to-day operations.

---

## 3. Digitization costs and pain points

### 3.1 Service bureau / backfile pricing (observed ranges)

| Cost component | Observed range | Source notes |
| --- | --- | --- |
| B&W standard page scan (scan-ready) | **USD 0.04–0.07 / page** | U.S. National Archives sample GSA Schedule digitization pricing summary |
| Planning rates, folder-level indexing | **USD 0.045–0.05 / page** | Advanced Biz Tech published planning ranges |
| Document-level indexing | **USD 0.05–0.06 / page** | Same ABT planning ranges |
| Color standard page | **USD 0.05–0.15 / page** | NARA sample summary |
| OCR (unverified) add-on examples | ~**USD 0.004–0.03 / page** (varies widely) | NARA sample; state schedules (e.g., Ohio STS historically ~USD 0.031 OCR unverified) |
| Data entry / indexing | **USD 0.005–0.019 / keystroke**; examples ~**USD 0.012 / keystroke** | NARA sample; Oklahoma vendor sheet |
| Prep labor | **USD ~18–75 / hour** depending on schedule | State term schedules / catalogs (wide variance) |
| Illustrative 20,000-page backfile | ~**USD 900–1,200** at USD 0.045–0.06 | ABT planning example |

### 3.2 In-house labor (Actriant working estimates)

| Item | Estimate | Notes |
| --- | --- | --- |
| Fully loaded data-entry labor | **USD 22–35 / hour** | Includes wages, taxes, overhead for clerical staff (working band) |
| Pages structured per hour (manual keying of several fields) | **40–80 pages / hour** | Depends on form complexity |
| Fully loaded cost per structured page | **USD 0.30–0.80 / page** | Labor-dominant path for messy historical forms |
| Error/rework uplift | **+10–25%** of labor | Inconsistent formats, handwriting, poor scans |

### 3.3 Cost comparison for a 10,000-page historical backlog (illustrative)

| Path | Unit economics | Estimated project cost | Quality / searchability |
| --- | --- | --- | --- |
| Bureau scan + light OCR | USD 0.05–0.08 all-in / page | **USD 500–800** | Searchable PDF; weak field structure |
| Bureau scan + field indexing | USD 0.08–0.20 / page | **USD 800–2,000** | Better retrieval; still limited analytics |
| In-house manual structuring | USD 0.30–0.80 / page | **USD 3,000–8,000** | Structured but slow; high error risk |
| Legacy desktop OCR only | Low license; high cleanup time | **USD 200–1,000** cash + hidden labor | Text layer without semantic fields |
| Free wedge (user-guided boxes + semantics) + later paid insights | Free software; user time + capped cloud OCR | **Primarily user labor**; vendor cash cost must stay << USD 1–4 / user / yr | Structured table if users invest labeling effort |

**Pain-point takeaway:** SMBs often reject bureau projects not because USD 0.05/page is unaffordable in absolute terms, but because **prep, indexing choices, logistics, and uncertainty** dominate; they also undervalue structured fields vs. “just scan to PDF.” A free wedge that makes **field semantics** the path of least resistance can unlock later insights ARPU even when raw scan cost is already low.

---

## 4. Freemium / free-wedge → paid insights viability

### 4.1 Conversion benchmarks

| Model type | Free → paid conversion | Source notes |
| --- | --- | --- |
| Broad freemium SaaS | **1–4%** | Unlock SaaS synthesis of PLG/OpenView-style benchmarks (May 2026) |
| Narrow product-led freemium | **5–15%** | Same |
| OCR services freemium (directional) | **2–5%** | Monetizely OCR pricing commentary |

**Design implication:** If the free tier fully delivers “searchable historical archive forever,” conversion collapses toward the **1–2%** floor. Paid boundary must sell **ongoing intelligence on the corpus**, not the right to keep indexed data hostage in a hostile way (export required for trust) but **compute-heavy analytics, alerts, anomaly detection, and workflow automation**.

### 4.2 OCR / API cost anchors (list prices, late 2026)

| Capability | List price (approx.) | Source notes |
| --- | --- | --- |
| Hyperscaler plain OCR (AWS Textract Detect Document Text; Google Enterprise Document OCR) | **USD 1.50 / 1,000 pages** (USD 0.0015 / page) | AWS Textract pricing; OCRRank / LlamaIndex 2026 compilations |
| Google Document AI OCR free allowance | First **1,000 pages / month** free (Enterprise Document OCR) | Vendor pricing summaries |
| AWS Textract tables | **USD 15 / 1,000 pages** | OCRRank compilation |
| Form / key-value parsers | Often **USD 10–30 / 1,000 pages** (vendor-dependent) | OCRRank; Google Form Parser examples |
| Invoice-class extraction | Highly variable (USD 10–100 / 1,000 pages normalized) | OCRRank invoice column |

### 4.3 Free-tier abuse / margin risk scenarios (Actriant model)

Assume free users may upload historical backfills. Without caps:

| Scenario | Pages / free user (one-time backfill) | OCR at USD 0.0015 / page | Plus storage/CDN (compressed) | Notes |
| --- | --- | --- | --- | --- |
| Light user | 200 | USD 0.30 | ~USD 0.05–0.20 / yr | Acceptable |
| Typical SMB backfill | 5,000 | USD 7.50 | ~USD 1–3 / yr | Already above USD 1.50 target allowance |
| Heavy scanner | 50,000 | USD 75 | ~USD 5–15 / yr | Margin destructive if common |
| Power/abuse | 200,000 | USD 300 | material | Must hard-cap |

**Risk flags:**

1. **Unbounded historical backfill** is the primary freemium killer.  
2. Re-OCR on every view multiplies cost; cache derived text/structure.  
3. High-resolution phone photos without compression inflate storage and vision API bills.  
4. Form/table APIs are **10–20×** plain OCR; free tier should default to plain OCR + **user-drawn boxes** (human-in-the-loop structure) rather than full IDP extraction.  
5. Conversion below ~2% with heavy free usage yields negative contribution even before CAC.

### 4.4 Recommended free vs. paid boundaries (working design)

| Capability | Free wedge | Paid insights |
| --- | --- | --- |
| Capture / upload / bounding boxes / field semantics | Yes | Yes |
| Structured table + full-text search of user’s corpus | Yes (limits apply) | Yes |
| Monthly new pages / OCR | Hard cap (e.g., **500–2,000 pages / mo**) + lifetime backfill cap | Higher caps or pooled plans |
| Image retention resolution | Aggressive compression; optional original archive on paid | Lossless / long retention |
| Export of structured data | Yes (trust) | Yes |
| Automated anomaly/trend detection, scheduled insights, multi-corpus slicing, workflow alerts | No or teaser | Yes (core ARPU) |
| Team seats / API / SSO | Limited | Paid |

**Unit-economics checklist:** contribution margin on paid ≥ **70%**; free variable cost ≤ **20–30%** of eventual paid ARPU when allocated across converting cohort; CAC payback ≤ **12–18 months** for vertical PLG.

Illustrative: at 4% conversion and USD 480 ARPU, allowable fully loaded CAC ≈ USD 200–400; free-tier cost per eventual paid customer = (free cost per free user) / conversion ≈ USD 1.50 / 0.04 = **USD 37.50** — tolerable if OCR caps hold, fatal if heavy users push free cost to USD 20+ (USD 500+ loaded per paid logo).

---

## 5. Strategic synthesis (for Discussion)

- Enterprise IDP headlines (**USD 2.5–8B+**) overstate the addressable pool for an SMB self-serve free wedge; bottom-up paid revenue in the **low-to-mid single-digit millions** is a realistic base case.  
- Paper persistence remains material (**~35% filing cabinets; ~45% paper for critical SMB data; digitization journeys incomplete**).  
- The scarce asset is not raw scans; it is **structured, semantically labeled historical fields**. Free wedge should maximize labeling completion; paid layer monetizes intelligence on that graph/table.  
- Freemium works only with **hard page/OCR caps**, compression, cached OCR, and insights—not storage—as the upgrade trigger.

---

## 6. Source list (citation hygiene)

1. Infosource — State of the Global Intelligent Document Processing Market 2024/2025 (USD 8B; ~16% CAGR).  
2. Straits Research — IDP market size 2025–2034 (USD 2.66B → 11.58B; OCR share 24.6%).  
3. GM Insights — IDP market 2025–2035.  
4. Dataintelo — IDP market (outlier high CAGR; directional only).  
5. Hemingway Solutions — SMB/nonprofit document storage survey (n=321).  
6. Alpha Software summary of Act! / Adobe document management statistics.  
7. Xerox — State of SMB Document Management (n>1,000).  
8. BILL — 2025 Report: Building the Future of Finance (n=1,003); CFO.com coverage.  
9. U.S. National Archives — Sample Digitization Pricing (GSA Schedule ranges).  
10. Advanced Biz Tech — Document scanning services cost and ROI planning ranges.  
11. AWS Textract pricing page; Google Document AI / OCRRank 2026 API price compilations.  
12. Unlock SaaS — Free-to-paid conversion benchmarks (May 2026).  
13. Monetizely — OCR services freemium conversion commentary (2–5%).

## 7. Figures for this run

`plots.json` includes: IDP market estimate dispersion; SMB digitization journey mix (Xerox); free-tier OCR cost by backfill size; freemium unit-economics waterfall (base case).
