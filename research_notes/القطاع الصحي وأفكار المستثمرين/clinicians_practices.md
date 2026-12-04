# Clinician and Healthcare-Practice Pain Points Worldwide (Money-Losing / Time-Wasting Problems They Would Pay to Solve)

> Method note for the report writer: research date 2026-12-04. WebFetch failed for every host in this session (DNS blocked: ama-assn.org, getfreed.ai, news.ycombinator.com all returned ENOTFOUND), so **every finding below comes from WebSearch result summaries and snippets, not from reading full pages**. Figures should be read as "as reported in the search summary of that URL". Reddit was not accessed (per instructions). Vendor-sourced figures are tagged **[VENDOR]**; forum/anecdote items are tagged **[FORUM]**; items older than 2024 are tagged **[OLDER]**.

---

## Q1. Documentation / EHR burden and AI scribes (adoption, prices, complaints, gaps)

### Takeaway
Documentation and inbox work is the most widely felt pain. AI scribes are the fastest-adopted fix (about 29% of US physicians use voice documentation; 40–49% of Australian GPs; health-system-wide NHS rollouts), but rigorous trials show small time savings (minutes per day), and the main benefits are less burnout and lower cognitive load, not clear financial ROI. Clinicians complain about note bloat ("sludge"), editing time, hallucinations, and accent/multi-speaker errors. Gaps remain in nursing, home health, therapy, non-English/code-mixed languages (Arabic, Hindi), and the inbox itself. Epic's native scribe is squeezing standalone vendors in large health systems.

### Cited Findings

**Burden size (US)**
- Portal messages rose 153% from 2020 to 2025 (about 1 to 2.5 messages per patient per year), per a JAMA study cited by KevinMD (2026) — [KevinMD](https://kevinmd.com/2026/08/triaging-patient-portal-messages-is-a-staffing-problem.html)
- Primary care physicians at one academic center handled **14.65 in-basket messages per hour of patient-facing care**; family medicine was highest at 17.2/hr (JGIM 2025, n=295) — [Springer JGIM](https://link.springer.com/article/10.1007/s11606-025-09377-x)
- Pediatric rheumatologists: 30.9 min/week of pajama time vs. a 24-min national benchmark, and 5.1 patient advice messages/day vs. a 2.1 benchmark (small n=13, 2025–26) — [Healio](https://www.healio.com/news/rheumatology/20261124/pediatric-rheumatologists-spend-more-than-5-hours-per-week-on-ehr-outside-clinic-hours)
- University of Michigan "portal practice slots" did NOT reduce measured pajama time across 2,037 provider-months, yet 88% of physicians *believed* it did — [Springer JGIM](https://link.springer.com/article/10.1007/s11606-025-09582-8)
- Team-pool in-basket triage cut in-basket time, but pajama time did not drop significantly (SSRN preprint, n=130) — [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5667930)
- US oncologists' total EHR time rose 16.2% from 2019 to 2022, and after-hours EHR time rose 12.1% **[OLDER data]** — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12145914/)
- An NP writing on KevinMD: ten minutes of "careful clinical work" per message "easily turns into nearly two hours of uncompensated labor per day" (summarized by Digital Health Insights) — [DH Insights](https://dhinsights.org/news/how-organizations-can-help-physicians-spend-less-time-managing-portal-messages)
- Billing for portal messages: a pop-up warning of a $50 fee cut message volume by 8.8% (KevinMD, Feb 2025); at Mayo, 66% of providers did not perceive that billing for messages meaningfully reduced their workload — [KevinMD](https://kevinmd.com/2025/02/communicating-with-your-doctor-online-could-cost-you.html); [Axios](https://www.axios.com/2025/01/06/patient-billing-portal-messages-burnout)
- KevinMD (2026) essay: "Severe note bloat is fueling dangerous physician burnout" — [KevinMD](https://kevinmd.com/2026/04/severe-note-bloat-is-fueling-dangerous-physician-burnout.html)

**AI scribe adoption**
- Doximity survey (3,151 US physicians): more than half use AI in practice; voice documentation (ambient/AI scribe) rose from 20% to **29% of physicians** between the April 2025 and January 2026 cohorts; 71% named accuracy/reliability as their top concern — [Fierce Healthcare](https://www.fiercehealthcare.com/health-tech/fierce-health-tech-weekly-rundown-doximity-survey-examines-how-docs-use-ai-lumeris)
- AI scribes are in more than 60% of major US Epic hospitals (headline) — [Yahoo News](https://www.yahoo.com/news/us/articles/ai-scribes-now-over-60-174640330.html)
- PHTI (March 2025): ambient scribes likely reduce burnout and cognitive load, the evidence on time savings is mixed, and the financial ROI is unclear. Adoption splits into heavy users, partial users, and low/no users — [PHTI](https://www.phti.org/announcement/ai-scribes-reduce-clinician-burnout/); [Fierce Healthcare](https://www.fiercehealthcare.com/ai-and-machine-learning/early-evaluation-ai-scribes-finds-decreased-burnout-limited-financial-roi); [Healthcare Dive](https://www.healthcaredive.com/news/ai-scribes-provider-burnout-financial-impact-peterson-health-technology-institute/743517/)
- Becker's, reporting on PHTI: price is about **$100–$600 per provider per month** depending on the vendor — [Becker's](https://www.beckershospitalreview.com/healthcare-information-technology/ai/ambient-ai-scales-across-health-systems-as-burnout-data-emerges/)

**Rigorous evidence on time savings (small)**
- Lukac et al., NEJM AI 2025 RCT (238 physicians, 14 specialties, DAX Copilot vs. Nabla vs. usual care, Nov 2024–Jan 2025): median documentation time fell 6.89 min/day, after-hours time fell 5.17 min/day, and total EHR time fell 19.95 min/day — [medRxiv preprint](https://www.medrxiv.org/content/10.1101/2025.07.10.25331333.full.pdf); [ResearchGate](https://www.researchgate.net/publication/398009257_Ambient_AI_Scribes_in_Clinical_Practice_A_Randomized_Trial)
- An NEJM AI editorial ("AI Scribes Are Not Productivity Tools (Yet)") described the typical saving as "less than a minute per visit" — [PubMed](https://pubmed.ncbi.nlm.nih.gov/42932521/)
- The tools were used in only about 30–34% of visits, and about 15% of treatment-arm physicians never used their assigned scribe (arXiv analysis) — [arXiv](https://arxiv.org/pdf/2602.20292)
- JMIR Med Inform 2026: high users saw note time fall 21% (−13.6 min/day) and pajama time fall 13% (−3.6 min) — [JMIR](https://medinform.jmir.org/2026/1/e84104/PDF)

**Prices (mostly third-party/reseller estimates; opaque)**
- Abridge: no public price; third-party estimates run from about $208 to $600 per clinician per month plus implementation. DAX Copilot resellers list $369/user/month plus a $700 implementation fee (12-month term), and a $159.99 "Physician Practice" tier with a $350 setup fee. Ambience ties fees to outcomes and gives no public price. Enterprise scribes cost $250–$900+, and self-serve tools (Freed, Heidi, Nabla) cost about $50–150 — [MedAIVerdict DAX](https://medaiverdict.com/tools/dax-copilot); [MedAIVerdict Abridge](https://medaiverdict.com/tools/abridge); [Keragon](https://www.keragon.com/blog/best-ai-medical-scribe)
- Heidi raised its Clinician/Pro plan to **$150/user/month ($1,800/yr) in Feb 2026, from about $99**. Another listing shows $110 Clinician / $180 Practice. The free tier gives unlimited basic notes plus 10 "Pro Actions" — [SOAPNoteBuddy](https://soapnotebuddy.com/reviews/heidi-ai/); [Vero](https://www.veroscribe.com/blog/heidi-health-review-2026); [UsagePricing](https://www.usagepricing.com/blueprint/heidi-health); [DeepCura](https://www.deepcura.com/resources/heidi-health-review)
- Freed: $99/month subscription, about $1K ACV per clinician after discounts (Sacra estimate) — [Sacra](https://sacra.com/c/freed/)

**Clinician complaints (forums and press)**
- [FORUM][OLDER, 2023-era] SDN user: "I found mentally filtering out the AI fluff took longer than it did to dictate my notes so I unsubscribed"; another said it was "longer to explain to the patient, log in, and make the necessary edits". Others report spending under a minute per note with Heidi — [SDN Heidi thread](https://forums.studentdoctor.net/threads/heidi-ai-clinical-scribe-dictation-the-future-of-notes-and-scribing.1494619/); [SDN "AI scribe?"](https://forums.studentdoctor.net/threads/ai-scribe.1510114/)
- UNC Health DAX rollout (press): "Too many details and the note becomes bogged down in 'sludge'"; the tool "routinely skimps on details in diagnosis sections" — [AOL/News & Observer](https://www.aol.com/doctor-notes-write-themselves-unc-103000117.html)
- Accuracy concerns: hallucinated clinical details, missed content when speakers overlap, accent errors — [Keragon](https://www.keragon.com/blog/best-ai-medical-scribe)
- [FORUM] HN thread "Error by AI scribe during medical appointment leaves patient devastated": a medication was wrongly recorded. Commenters stress that the clinician must review the draft, and one asks "what stops a clinician from simply blindly copy-pasting" — [HN](https://news.ycombinator.com/item?id=49294441)
- [FORUM][OLDER, 2024] HN: "Ontario family doctor says new AI notetaking saved her job" — [HN](https://news.ycombinator.com/item?id=40244165)
- [FORUM] HN healthcare CIO "of 12 years" says they evaluated 4 and deployed 2 scribe tools — [HN](https://news.ycombinator.com/item?id=47892220)
- Heidi reviews: 3.7/5 from 40 users, 18% negative; complaints include ignored cancellation requests and billing after the trial — [SoftwareFinder](https://softwarefinder.com/artificial-intelligence/heidi-health-ai)

**Market structure**
- Epic's native "AI Charting" tool (dates conflict: Aug 2025 vs. Feb 2026) is described as an "existential threat" to point solutions like Abridge, Ambience, and Nabla — [HIT Consultant](https://hitconsultant.net/2026/02/05/epic-releases-ai-charting-ambient-ai-market-implications/); [Healthie](https://healthie.fyi/blog/health/epic-launches-native-ai-scribe/)
- Menlo Ventures (Oct 2025): Microsoft/Nuance 33% vs. Abridge 30% of a ~$600M ambient scribe market. Abridge ranked Best in KLAS 2025 — [NewMarketPitch](https://newmarketpitch.com/blogs/news/digital-health-abridge-vs-microsoft)
- Sacra estimates: Abridge ~$100M ARR (May 2025, up from ~$60M at end-2024), 60,000+ clinicians at 100+ health systems; Ambience ~$30M ARR, ~$1B valuation after a $243M Series C (Jul 2025); Freed ~$20M ARR with 17,000 clinicians (Apr 2025), then ~$33M ARR (Aug 2026) — [Sacra Abridge vs Ambience vs Freed](https://sacra.com/research/abridge-vs-ambience-vs-freed/); [Sacra Ambience](https://sacra.com/c/ambience/); [Sacra Freed](https://sacra.com/c/freed/)
- Freed says it has 20,000 paying clinicians [VENDOR claim on HN] — [HN](https://news.ycombinator.com/item?id=44447602); Freed raised a $30M Series A led by Sequoia (Mar 2025) and claims about 2 hours/day saved [VENDOR] — [BusinessWire](https://www.businesswire.com/news/home/20250305397400/en/Freed-Secures-30M-Series-A-Led-by-Sequoia-Capital-to-Free-Clinicians-from-Administrative-Burdens-with-AI-Assistant)
- OpenEvidence (clinical Q&A, adjacent): reported 65%+ monthly active use among US physicians (Sacra), about $300M annualized revenue by Jul 2026, and a $12B valuation (Jan 2026) — [Wikipedia](https://en.wikipedia.org/wiki/OpenEvidence); [Sacra](https://sacra.com/research/openevidence-vs-chatgpt-for-clinicians/)

### Inferences
- Scribes are now table stakes in big systems, and Epic's bundling pushes standalone value toward (a) small/independent practices on non-Epic EHRs, (b) specialties and settings poorly served (nursing, home health, therapy, vet, dental), (c) non-English and code-mixed languages, and (d) the *downstream* work scribes do not touch: inbox replies, orders, coding, prior auth packets, referral letters.
- Price compression is underway at the low end (Heidi's free tier, $99–150 self-serve), while enterprise deals run $200–600/month. Willingness to pay is proven, but buyers increasingly demand ROI beyond burnout.
- The inbox is a bigger unsolved pain than the note: message volume has more than doubled, it is largely unpaid, and workflow fixes have not moved pajama time.

### Gaps
- No primary AMA 2025 AI-use survey was retrieved; "66% of physicians used AI in 2024" is cited only secondhand.
- No G2/Capterra pages for Freed, Abridge, or Nabla were retrieved. Nabla pricing is not confirmed.
- Reddit r/medicine and r/Residency quotes were not accessible (blocked), and full HN comment text could not be fetched.

---

## Q2. Prior authorization, denials, coding, credentialing, no-shows, phones, faxes, referrals (revenue-cycle and front-office pains)

### Takeaway
Prior authorization (39 requests and 13 hours per physician per week; 93% report care delays) and claim denials (41% of providers report denial rates of 10% or more) are the most money-linked pains. Credentialing delays cost $1,000–5,000 per provider per day (vendor survey). Faxes still carry about 35% of inbound documents. No-shows cost about $200 per visit. Practice managers and revenue-cycle leaders hold these budgets and already buy outsourced billing, clearinghouses, and AI phone agents.

### Cited Findings

**Prior authorization**
- AMA survey (Dec 2024, 1,000 physicians via a Medscape panel): an average of **39 PAs per physician per week**, taking **13 hours** of physician and staff time; 93% say PA delays care; 82% say it sometimes leads patients to abandon treatment; 89% say it increases burnout — [AJMC](https://www.ajmc.com/view/ama-survey-highlights-growing-burden-of-prior-authorization-on-physicians-patients); [AMA "Fixing prior auth"](https://www.ama-assn.org/practice-management/prior-authorization/fixing-prior-auth-nearly-40-prior-authorizations-week-way); [TexMed](https://www.texmed.org/Template.aspx?id=65544)
- [OLDER] 2021 AMA survey: 16.4 hours/week, 37 PAs/week — [KY legislature PDF](https://apps.legislature.ky.gov/CommitteeDocuments/7/20788/10%2026%202022%20Tailor%20-%202021%20AMA%20Physician%20Prior%20Auth%20Survey.pdf)
- AMA 2025 survey: only 16% of physicians doing peer-to-peers say the insurer's reviewer often or always has the right qualifications. AMA President Mukkamala: "Physicians are especially frustrated when so-called peer-to-peer reviews are conducted by individuals who lack the appropriate clinical expertise" — [AMA press release](https://www.ama-assn.org/press-center/ama-press-releases/ama-survey-prior-authorization-reform-pledge-falls-short-physicians)
- May 2026: only 33% of physicians believe health plans' prior-auth reform pledge will make a difference — [MedCity News](https://medcitynews.com/2026/05/physicians-prior-authorization/)
- [FORUM] SDN (Feb 2025): "All sorts of things that used to be automatically approved for me are all of a sudden requiring prior auths and peer to peers" — [SDN "Has insurance auth gone insane lately?"](https://forums.studentdoctor.net/threads/has-insurance-auth-gone-insane-lately.1505192/); [SDN "Doing too much (prior authorizations)"](https://forums.studentdoctor.net/threads/doing-too-much-prior-authorizations.1505213/)
- Columbia (Mo.) Orthopaedic Group CEO describes a "cyclical" pattern of repeated denials and peer-to-peer frustration — [Becker's ASC](https://www.beckersasc.com/asc-coding-billing-and-collections/where-prior-authorization-stands-in-2025/)
- Texas doctors say the 2021 gold-card law has not delivered — [Medical Daily](https://www.medicaldaily.com/texas-gold-card-prior-authorization-law-2027-session-482034)
- Only 40% of medical prior authorizations were fully electronic in 2025 — [Hawaii Tribune-Herald (syndicated)](https://www.hawaiitribune-herald.com/syndicated/the-new-digital-frontier-for-healthcares-most-resilient-communication-tool-the-fax)

**Claim denials and coding**
- Experian State of Claims: the share of providers with denial rates of 10% or more rose from 30% (2022) to 38% (2024) and 41% (2025), then 40% (2026). Top causes: missing or inaccurate data 50%, authorizations 35%, registration 32% — [Experian 2025 blog](https://www.experian.com/blogs/healthcare/state-of-claims-2025/); [Experian 2026 PDF](https://www.experian.com/content/dam/noindex/na/us/healthcare/state-of-claims-2026.pdf)
- Rework costs about $25.20 per claim (MGMA citing Change Healthcare); Premier puts it at $43.84 (2022) and $57.23 (2024); appeals cost up to $118 — [WeBill Health](https://webillhealth.com/2026-denial-benchmarks/); [Merits](https://meritsappeals.com/research/the-25-billion-rework)
- PT private practice improper-payment rate is 15.8% ($659.2M), 88.6% of it from insufficient documentation (CMS data per a billing vendor; verify) — [WeBill Health PT](https://webillhealth.com/physical-therapy-billing-denials/)

**Credentialing and payer enrollment**
- Medallion survey (580+ leaders) [VENDOR]: more than half report revenue losses from credentialing bottlenecks; 69% report losses of **$1,000–$5,000 per provider per day**; only 12% have invested in AI for this — [TechTarget](https://www.techtarget.com/revcyclemanagement/news/366637591/Half-of-providers-report-revenue-losses-from-credentialing-delays)
- Typical delay is 90–120 days. Sutherland estimates up to ~$122K lost per physician over 120 days (salary-based proxy) [VENDOR] — [TechTarget](https://www.techtarget.com/RevCycleManagement/news/366620979/Physicians-lose-the-most-from-provider-credentialing-delays); [Sutherland](https://www.sutherlandglobal.com/insights/blog/cost-of-provider-credentialing-delays-and-revenue-loss)
- MGMA Stat (Nov 2025): backlogs trace mostly to payer enrollment and slow references or board verifications. California's 90-day credentialing law takes effect in 2026 — [MGMA](https://www.mgma.com/mgma-stat/confronting-credentialing-reappointment-crunch-time); [Medical Economics](https://www.medicaleconomics.com/view/new-state-laws-aim-to-reduce-credentialing-delays); [KevinMD](https://kevinmd.com/2026/05/3-reasons-credentialing-delays-push-past-90-days.html)

**No-shows**
- MGMA DataDive: single-specialty no-show rate 6.81% (2023). MGMA Stat (Jan 2025, n=622): 42% charge no-show fees. Aug 2026 poll: 32% saw higher no-shows than in 2025 — [MGMA](https://www.mgma.com/articles/beyond-reminders-segment-for-no-shows-you-cant-fix); [Curogram](https://curogram.com/blog/average-patient-no-show-rate)
- About $200 per missed visit; up to ~$150K/year for an independent practice [VENDOR estimates] — [Curogram](https://curogram.com/blog/how-much-each-year-do-no-shows-cost-the-u.s.-healthcare-system); [Ethereal Minds](https://etherealmindsdigital.com/blog/how-much-does-a-no-show-cost-a-medical-practice/)

**Phones and front desk**
- AI receptionist pricing: about $200–600/month for a single-location practice; $500–2,000/month with EHR integration. A modeled build for 1,500 calls/month costs ~$743–954 (self-built) or ~$2,471–2,719 (hosted with HIPAA), vs. **$5,468/month loaded cost of one front-desk employee**. The math works above about 30 calls/day [VENDOR guides] — [InsightHealth](https://www.insighthealth.ai/blog/conversational-agents-pricing-what-clinics-actually-pay); [Groovyweb](https://www.groovyweb.co/blog/ai-voice-agent-medical-practice-cost); [CloudTalk](https://www.cloudtalk.io/blog/talkie-ai-pricing/)

**Fax and referrals**
- Documo 2025 [VENDOR survey]: about 35% of inbound documents to healthcare facilities are still fax (over 45% at high-volume organizations); half need manual handling; 88% of practitioners say fax delays harm care — [BusinessWire](https://www.businesswire.com/news/home/20251015114710/en/88-of-Healthcare-Practitioners-Say-Fax-Related-Delays-Impact-Patient-Care-New-Survey-Finds)
- MGMA: the fax burden clusters in prior auths, denials and appeals, and referrals — [MGMA Stat](https://www.mgma.com/mgma-stat/fax-isnt-dead-in-healthcare-but-it-can-be-replaced); 88% of Ontario physicians still use fax — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12234396/); Medical Economics, "Health care's fax problem is still hurting patients" (Oct 2025) — [Medical Economics](https://www.medicaleconomics.com/view/health-care-s-fax-problem-is-still-hurting-patients)

### Inferences
- Prior auth and denials are where pain converts most directly to dollars and to a clear budget owner (practice administrator, revenue-cycle director). Both are documentation-to-payer translation problems, a natural extension for products that already hold the note.
- Credentialing has a quantifiable per-day cost, low AI penetration (12%), and new state deadlines: an under-served, immediately monetizable workflow.
- Fax-to-structured-data intake (referrals, PA responses, records) is a durable "boring" pain that persists across the US, Canada, and Germany.

### Gaps
- No independent statistic on the share of practice calls missed was found.
- No 2025 referral-leakage percentage was found; the "56% of referrals are faxed" figure is unsourced.
- The AMA 2025 PA survey figures beyond the peer-to-peer items were not retrieved.

---

## Q3. Staffing shortages and burnout (all roles)

### Takeaway
Physician burnout is easing (43.2% in 2024, about 41.9% in 2025) but is still high in EM and family medicine. Nurses spend about 22–41% of a shift documenting, often unpaid after hours. Support-staff shortages (dental hygienists and assistants, vet techs, pharmacy techs, front desk) are acute and push owners toward automation.

### Cited Findings
- AMA: 43.2% of physicians reported at least one burnout symptom in 2024 (48.2% in 2023, 53% in 2022, 62.8% peak in 2021). Women 47.2% vs. men 38.9%; EM 52.2%; FM 46.4%. Sample is organizations that surveyed with the AMA, not random — [AMA](https://www.ama-assn.org/practice-management/physician-health/physician-burnout-rate-drops-below-50-first-time-4-years); [AMA lowest since COVID](https://ama-assn.org/practice-management/physician-health/us-physician-burnout-hits-lowest-rate-covid-19)
- 2025 AMA burnout reportedly 41.9% (secondary blog; unverified) — [OmniMD](https://omnimd.com/blog/future-of-ai-in-ambulatory-practice-roadmap/)
- Nurses: KLAS 2025 (80,000+ acute nurses) found 79% lose time to unproductive charting; Black Book 2025 (9,000+ nurses) found 69% say documentation burden or EHR usability drives dissatisfaction or intent to leave (secondary). A 2024 ED time-motion study found 27% of shift on EHR vs. 25% on direct care. Estimates range from 25% to 41% of shift — [Sermo](https://www.sermo.com/resources/technology-in-nursing/); [Tandem Health](https://tandemhealth.ai/resources/knowledge/where-nursing-documentation-time-goes-and-why-it-matters-for-ai)
- Nurses averaged 157 min (22%) of a 12-hour shift documenting; 45% of documentation judged duplicative. UCHealth "Project Joy" cut flowsheet time by 18 min per shift (21%) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9300261); [Columbia DBMI PDF](https://www.dbmi.columbia.edu/wp-content/uploads/2021/01/25x5Symposium-Adrian-Joy-final.pdf) [OLDER]
- [FORUM] allnurses: "staying an hour or two after the shift ends, just to complete all the documentation is not appreciated by the administration"; threads titled "Documentation has ruined nursing" and "Do you get paid to stay late and chart?" — [allnurses](https://allnurses.com/documentation-ruined-nursing-t751013/); [allnurses](https://allnurses.com/do-get-paid-stay-late-t622492/); [allnurses](https://allnurses.com/non-productive-overtime-t691977/) (thread dates not confirmed; likely older)
- A nursing ambient-AI trial at UW–Madison (NCT07456241) is registered; no results yet — [ClinicalTrials.gov](https://clinicaltrials.gov/study/NCT07456241)

### Inferences
- Nursing documentation is a large, under-served AI-documentation market. Hospital CNO/CNIO budgets, overtime cost, and turnover cost make the ROI case easier than for physicians (hourly wages mean after-shift charting shows up as paid overtime).

### Gaps
- Primary HIMSS/Black Book nursing reports were not retrieved; figures are secondhand.

---

## Q4. Segment-specific pains: pharmacy, dentistry, veterinary, therapy/mental health, physical therapy, home health

### Takeaway
Each segment has one dominant, money-linked pain. Independent pharmacy faces PBM below-cost reimbursement and clawbacks, an existential issue only partly solvable by software (reimbursement auditing, DIR/fee reconciliation, inventory). Dentistry faces staffing shortages and insurance verification taking 10–20 minutes per patient. Vet clinics face staff burnout and shortage, with AI scribe use rising fast (3.5% to 17.5% in about a year). Therapists face insurance hassles (49%) and documentation (45%). PT faces documentation-driven denials and flat Medicare rates. Home health faces OASIS charting of about 148 minutes per start-of-care, with 39% RN turnover.

### Cited Findings

**Pharmacy (independent and chain)**
- South Carolina lost 155 pharmacies from Jan 2023 to May 2026 (nearly half independents). One former owner lost $5,000–10,000/month and exhausted her retirement savings — [News USA Today](https://news-usa.today/south-carolina-lost-155-pharmacies-since-2023-lawmakers-plan-pbm-reform-bill-for-january/)
- Mississippi pharmacist: about 20% of scripts are reimbursed below cost; "claw backs that have been rebranded as transaction fees and effective rate reimbursement have been a major problem this year" — [WLBT](https://www.wlbt.com/2025/11/08/independent-pharmacies-renew-plea-pbm-reform-amid-more-closures/)
- Wisconsin owner: some drugs cost $100 to fill but are reimbursed as little as $4 (anecdote). 30.3% of independent owners were considering closing in 2025 (IPC) — [RescueMeds](https://rescuemeds.com/independent-pharmacies-closing-pbm-reform/); [NCPA flyer](https://ncpa.org/sites/default/files/2026-01/IndependentsClosing_2025FlyerEdit.pdf)
- Michigan House hearing: owners at a "breaking point"; the PBM trade group disputes this — [Citizen Portal](https://citizenportal.ai/articles/7994128/Michigan/2025-2026-House-Legislature-MI/Independent-pharmacists-tell-Michigan-lawmakers-PBM-practices-fuel-closures-PBM-trade-group-defends-savings)
- Chain pharmacists [OLDER, 2020–2023 state surveys]: 91% of retail chain pharmacists rate workload "high" or "excessively high"; top reasons for feeling unsafe are inadequate staff and prescription-count metrics. Walgreens walkouts in Oct 2023 — [NBC News](https://www.nbcnews.com/health/health-care/survey-ohio-regulator-shows-stress-fatigue-among-pharmacists-chain-stores-n1264713); [Maryland testimony 2024](https://mgaleg.maryland.gov/cmte_testimony/2024/fin/1jt4i557EiiloYMuTGPg7M2YMN3lyxgS9.pdf)

**Dentistry**
- ADA HPI: about 62% of dentists named staffing shortages the biggest 2025 challenge. In Q1 2025, 87.9% rated recruiting hygienists "extremely/very challenging" and 72% said the same for assistants — [ADA News](https://adanews.ada.org/new-dentist/2025/march/staffing-shortages-top-expected-challenges-this-year); [Becker's Dental](https://www.beckersdental.com/staffing-issues/how-dentists-are-faring-against-workforce-shortages/); [ADA HPI](https://www.ada.org/resources/research/health-policy-institute/dentist-workforce/dental-hygienist-shortage)
- HPI notes a "fiscal squeeze": wages have not risen in step with the hygienist shortage because of margin pressure — [ADA HPI](https://www.ada.org/resources/research/health-policy-institute/dentist-workforce/dental-hygienist-shortage); [ADA News Jul 2025](https://adanews.ada.org/ada-news/2025/july/hpi-dental-economy-in-holding-pattern/)
- Insurance verification takes about 10–20 minutes per patient by portal or phone; 30–40% of front-desk hours go to insurance tasks; 18.4-minute average hold time [ALL VENDOR estimates] — [Curve Dental](https://www.curvedental.com/blog/whats-really-slowing-down-your-dental-office-hint-its-insurance-verification); [FrontDesk.care](https://frontdesk.care/resources/guides/dental-insurance-verification); [Intake.dental](https://intake.dental/blog/how-long-does-dental-insurance-verification-take)

**Veterinary**
- VIN polling: AI scribe use among vets went from 3.5% (Jul 2024) to 17.5% (Sep 2025); CoVet estimates about 20% — [VIN News](https://news.vin.com/doc/?id=12903793)
- Instinct Science (late 2025): 21% of specialty and emergency clinics use AI scribes. A Software in Practice survey says 47% of clinical staff personally use one (higher; methodology differs) — [Today's Veterinary Business](https://todaysveterinarybusiness.com/surveys-reveal-shifts-in-veterinary-practices/); [Exponential Vet](https://trends.exponentialvet.com/veterinary-ai/)
- Clinic-level AI adoption rose from 39% to 84% in two years (trade outlet) — [VeterinaryPracticeNow](https://veterinarypracticenow.com/article/ai-adoption-in-veterinary-clinics-rose-from-39-percent-to-84-percent-in-two-year)
- AVMA 2025 Economic State report includes a ProQOL burnout measure; the secondary summary gives 26.4/50 (moderate), with early-career vets at 28.1 — [AVMA PDF](https://ebusiness.avma.org/files/productdownloads/002_AVMA_SotPReport25_NoPasswordPRO.pdf); [Digitail](https://digitail.com/blog/10-veterinary-stats-and-findings-2026/)
- JAVMA 2025: nearly half of vet techs have considered leaving; moral distress from futile treatments is a factor — [AVMA Journals](https://avmajournals.avma.org/view/journals/javma/263/4/javma.24.10.0659.xml)
- ScribbleVet (vet AI scribe) exists — [HN](https://news.ycombinator.com/item?id=41144489); price not found

**Therapy / mental health**
- PsiAN spring 2025: 49% of therapists name working with insurance their biggest challenge; 45% name documentation — [PsiAN](https://www.psian.org/practice-management-companies)
- APA 2025 Practitioner Pulse: 75% cite insufficient reimbursement as the top barrier to taking insurance — [APA PDF](https://www.apa.org/pubs/reports/practitioner/2025/full-report.pdf)
- SimplePractice 2025: insurance sessions were 58.8% of sessions (up from 55.8%), per Coral. Tebra 2025: documentation is the top burnout driver for mental health clinicians (23%) (secondary) — [Coral EHR](https://www.coralehr.com/blog/therapists-leaving-insurance-2026/); [Reframe](https://reframepractice.com/guides/therapist-documentation-time)
- Twofold survey (446 clinicians, Oct 2025) [VENDOR]: 36% name progress tracking and documentation as their main pain — [Blueprint](https://www.blueprint.ai/blog/private-practice-costs)

**Physical therapy**
- APTA Private Practice Section: 2026 PFS RVU cuts to PM&R codes "effectively nullify" the 3.3% conversion-factor increase; documentation mandates go "well beyond clinical necessity"; pre- and post-payment review burden is acute — [APTA PPS](https://ppsapta.org/blog/payment-resources/2026-draft-medicare-physician-fee-schedule-comment)
- An eval note satisfying Medicare takes 15–20 minutes [VENDOR]; clinics respond to margin squeeze with higher visit quotas — [Physitrack](https://www.physitrack.com/insights/documentation-burden-pt-ot-burnout); [Physitrack reimbursement](https://www.physitrack.com/insights/physical-therapy-reimbursement-burnout)

**Home health**
- Black Book 2025: 39% of RNs left home health positions in the last 12 months; documentation friction is a driver (press release) — [FinancialContent](https://markets.financialcontent.com/stocks/article/accwirecq-2025-9-16-medicare-cuts-and-tech-gaps-drive-home-health-nurse-exodus)
- HCHB data: about 148 minutes of start-of-care documentation per patient and 52 minutes per follow-up visit. Roger Healthcare raised $30M and claims documentation fell from 2+ hours to 15 minutes and turnover fell 40% [VENDOR] — [Roger Healthcare article](https://lifestyle.middletownlifemagazine.com/story/873279/roger-healthcare-raises-30m-for-ai-to-give-home-health-clinicians-their-evenings-back)
- Lime and Enzo OASIS scribes claim 2–3 hours/day saved and a 75% documentation reduction [VENDOR] — [Lime](https://getlimeai.com/ambient-ai-scribe-home-health/); [Enzo](https://www.enzo.health/blog/enzo-scribe-the-home-health-focus-ai-transforming-oasis-charting)

### Inferences
- Pharmacy's core pain is payer economics, and software can only help at the margins (underpayment detection and appeals, clawback reconciliation, inventory and buying optimization). Willingness to pay is constrained by collapsing margins.
- Dental and vet are owner-operated businesses with clear buyers (the owner dentist or vet) and severe staff shortages. Front-office automation (verification, phones, client communication) has fast payback there.
- Home health has the strongest per-visit documentation time and turnover numbers, plus purpose-built funded entrants. Agencies (not clinicians) pay.

### Gaps
- No ScribbleVet, CoVet, or Upheal pricing was found. No independent data on vet client-communication workload was found.
- Home health and dental figures are largely vendor-sourced.
- WebPT survey data was not retrieved.

---

## Q5. International: UK/NHS, Canada, Australia, EU (Germany), India, Gulf

### Takeaway
Outside the US, the documentation pain is similar but buyers differ. NHS buying is centralized (regional Heidi procurement for about 70,000 clinicians; a supplier registry). Canadian provinces fund pilots. Australian GPs self-adopt (22% to about 40–49%). Germany's pain is form bureaucracy (about 60 practice-days/year). India needs high-volume, code-mixed, low-EHR solutions. The Gulf needs Arabic/code-switching scribes tied to insurance claims (15–25% initial rejection in KSA) with in-country data hosting.

### Cited Findings
- **UK:** NHS England published ambient scribe guidance on 27 Apr 2025; liability for non-compliant tools sits with the deploying practice or trust; summarization tools must be at least MHRA Class I. A self-certified supplier registry opened with 19 suppliers and now has 30–31. NHS England Midlands procured Heidi for all 1,239 GP practices and 15 trusts (about 70,000 clinicians). Accurx Scribe is powered by Tandem. NHS England reportedly estimates 2–3 minutes saved per consultation — [HTN](https://htn.co.uk/2025/11/03/nhs-england-plans-self-certified-supplier-registry-for-ambient-voice-technology-solutions/); [iatroX](https://www.iatrox.com/blog/nhs-ai-scribes-2025-buyers-guide-heidi-tortus-accurx-tandem); [Nelson Advisors](https://www.healthcare.digital/single-post/the-accelerating-uk-nhs-ambient-voice-technology-market-dynamics-key-players-and-strategic-impera)
- UK GP survey of AI scribe use (npj Digital Medicine 2026) — [Nature](https://www.nature.com/articles/s41746-026-02762-8)
- UK workload: 74% of English practices saw higher workload from the 2025 online-access changes (BMA, n>1,300). GPs spend about 53 min/week implementing them. GPs work about 25% above contracted hours. Yet 15% of GPs could not find any GP work (2025) — [Pulse](https://www.pulsetoday.co.uk/news/workload/practices-losing-200k-appointments-each-week-due-to-gp-online-access-changes/); [BMA](https://www.bma.org.uk/advice-and-support/nhs-delivery-and-workforce/pressures/pressures-in-general-practice)
- The "8am rush" is an access, queueing, and staffing problem that scribes do not address — [iatroX 2026](https://www.iatrox.com/blog/best-ai-tools-uk-gp-practices-2026-triage-reception-documentation-admin)
- **Canada:** CFIB estimated 18.5M hours/year of unnecessary physician paperwork, equal to 55.6M patient visits [OLDER, Jan 2023]. Nova Scotia cut about 250,000 hours. CMA and CFIB published "Losing Doctors to Desk Work" (Jan 2026, n=1,924; unverified) — [CBC](https://www.cbc.ca/news/canada/nova-scotia/canadian-doctors-millions-hours-paperwork-1.6728529?cmp=rss); [CMA](https://www.cma.ca/about-us/what-we-do/press-room/commentary-governments-can-improve-patient-physician-health-reducing-red-tape); [getemerge](https://getemerge.ca/2026/09/19/the-18-minute-problem/)
- Ontario-funded AI scribe study for 150 primary care providers, overseen by Ontario Health — [HN thread](https://news.ycombinator.com/item?id=40244165); [Ontario AI scribe results PDF](https://s24.q4cdn.com/622300748/files/doc_news/AI-scribes-show-promising-results-in-helping-family-doctors-and-nurse-practitioners-spend-more-time-with-patients-and-less-time-on-pa-Y0EJD.pdf)
- **Australia:** RACGP polls show GP AI scribe use at 22% (Aug 2024), about 40% (Nov 2025), and 49% (latest newsGP poll, n=1,114). Lyrebird and Heidi are most used. The federal health department cites 40% — [newsGP](https://www1.racgp.org.au/newsgp/clinical/almost-half-of-gps-now-using-ai-scribes-as-adoptio); [newsGP doubling](https://www1.racgp.org.au/newsgp/professional/gps-ai-scribe-use-doubles-in-one-year-poll); [Health.gov.au FOI](https://www.health.gov.au/sites/default/files/2026-06/foi-26-3154-departmental-ai-scribe-use.pdf); consent and privacy concerns — [SBS](https://www.sbs.com.au/news/article/ai-scribes-gps-patient-consent-privacy-australia/kumxpyo4n)
- **Germany (EU):** the KBV Bürokratieindex gives about 60 working days per practice per year on bureaucracy (2018: 54.5M net hours) [OLDER]. eAU sick notes added 1.25M hours/year (BIX 2022). KBV Ärztemonitor: 7.4 hours/week on forms and inquiries. KBV (2026) says its 23 proposals would save about €400M and 8 ten-hour days per practice per year — [Ärzteblatt](https://www.aerzteblatt.de/nachrichten/83024/Der-Buerokratieaufwand-in-Arztpraxen-steigt-weiter); [KBV 2026](https://www.kbv.de/praxis/tools-und-services/praxisnachrichten/2026/08-20/kbv-unterstuetzt-massnahmen-des-bmg-zum-buerokratieabbau-und-fordert-weitere-entlastungen); [Ärzte Zeitung](https://www.aerztezeitung.de/Wirtschaft/Formularwut-der-Kassen-kostet-Aerzte-Millionen-Stunden-297172.html)
- **India:** Indian doctors see "up to 10X more patients" than US physicians; most hospitals lack EHRs; doctors adopt transcription to see more patients per OPD session; data security is a concern (The Ken). EkaScribe is used by 3,000+ doctors; the Parrotlet model handles Hindi/English code-mixing; Eka partners with NVIDIA for low-connectivity use [VENDOR]. "40% of hours on paperwork" is an unverified Eka claim — [The Ken](https://the-ken.com/story/ai-walks-into-a-crowded-clinic-can-it-keep-up-with-indias-doctors/); [Digital Health News](https://www.digitalhealthnews.com/eka-care-launches-india-s-first-ai-medical-scribe-powered-by-its-own-purpose-built-llm-parrotlet-); [Indian Retailer](https://www.indianretailer.com/news/retail-india-news-eka-care-and-nvidia-join-hands-ai-medical-scribe)
- **Gulf:** KPMG (Jun 2026, via Maaal) puts Saudi initial claim rejection at **15–25%**. A study of two Eastern Province hospitals found 47.3% of denials were documentation-related. DHA, DoH, and NPHIES use different rejection-code taxonomies. UAE Law 2/2019 requires in-country health data storage. KSA scribes with a medical purpose may need SFDA authorization. TadweenMed markets an Arabic-first scribe (Saudi dialects, code-switching) tied to NPHIES [VENDOR] — [Surgy](https://surgy.health/blog/ai-in-healthcare-uae-saudi-arabia); [AnswerForMe](https://answerforme.io/en/blog/ai-healthcare-manager-nphies-ksa-guide); [TadweenMed](https://www.tadweenmed.com/en); [MedCodex](https://medcodexhealth.com/middle-east)

### Inferences
- In the Gulf, the strongest wedge is documentation-to-claim (scribe plus coding plus payer-specific rule checks for NPHIES, DHA eClaimLink, and DoH Shafafiya), where denial rates are high and losses are measurable. Arabic dialect handling and in-country hosting are moats against US vendors.
- In the UK, the buyer shifts to ICBs/regions; the registry and MHRA class create a compliance barrier, and consolidation is already being discussed.
- In India, price points must be very low, so the value case is throughput (more patients per OPD session) rather than burnout.

### Gaps
- No UAE-specific rejection rate from an independent source was found (a vendor claims up to 30%).
- No EU-wide (France, Nordics) data was retrieved; Germany only. 2024–25 BIX figures were not retrieved.
- No Indian survey quantifying AI scribe adoption was found.

---

## Q6. Willingness-to-pay signals, budget holders, and ranking (urgency × WTP × frequency)

### Takeaway
Proven spend exists for AI scribes ($99–600/clinician/month; Abridge ~$100M ARR, Freed ~$20–33M ARR from individual clinicians), outsourced billing and RCM, credentialing services, and AI phone agents ($200–2,000/month vs. a $5.5K/month front-desk hire). The top immediately payable pains are revenue-cycle problems (prior auth, denials, credentialing) because they convert directly to cash, followed by documentation and inbox (burnout and retention value) and front-office automation (labor substitution).

### Cited Findings
- Individual clinicians pay out of pocket: Freed's $99/month plan and its ~17,000–20,000 clinicians (Sacra and vendor claim) — [Sacra](https://sacra.com/c/freed/); [HN](https://news.ycombinator.com/item?id=44447602)
- Health systems pay enterprise rates: about $100–600 per provider per month (PHTI via Becker's) — [Becker's](https://www.beckershospitalreview.com/healthcare-information-technology/ai/ambient-ai-scales-across-health-systems-as-burnout-data-emerges/)
- Price increases are tolerated: Heidi raised from ~$99 to $150/month in Feb 2026 — [SOAPNoteBuddy](https://soapnotebuddy.com/reviews/heidi-ai/)
- Government and regional payers buy at scale: NHS Midlands bought Heidi for ~70,000 clinicians; Ontario funded scribe pilots — [iatroX](https://www.iatrox.com/blog/nhs-ai-scribes-2025-buyers-guide-heidi-tortus-accurx-tandem)
- Credentialing losses of $1K–5K per provider per day, with only 12% having invested in AI — [TechTarget](https://www.techtarget.com/revcyclemanagement/news/366637591/Half-of-providers-report-revenue-losses-from-credentialing-delays)
- AI phone agents vs. a front-desk hire: ~$750–2,700/month vs. $5,468/month [VENDOR model] — [InsightHealth](https://www.insighthealth.ai/blog/conversational-agents-pricing-what-clinics-actually-pay)
- Practices accept patient-facing fees too: 42% charge no-show fees (MGMA) — [Curogram/MGMA](https://curogram.com/blog/average-patient-no-show-rate)
- [FORUM][OLDER] HN: "dedicated scribes aren't cheap, which is why most doctors don't get them". A competitor says the big scribe companies charge $200/month — [HN](https://news.ycombinator.com/item?id=35151881)
- ROI skepticism is the main brake: PHTI found unclear financial ROI, and the NEJM AI editorial says scribes are "not productivity tools (yet)" — [PHTI](https://www.phti.org/announcement/ai-scribes-reduce-clinician-burnout/); [PubMed](https://pubmed.ncbi.nlm.nih.gov/42932521/)

### Inferences
**Ranking by urgency × WTP × frequency (analyst judgment from the evidence above):**

| Rank | Pain | Urgency | WTP | Frequency | Budget holder |
|---|---|---|---|---|---|
| 1 | Prior authorization packaging, submission, follow-up, peer-to-peer prep (US) | Very high (care delays, 13 hr/wk) | High (staff FTE replacement; RCM budget) | Daily, 39/wk/physician | Practice administrator / RCM director; specialty groups (ortho, onc, cardiology, imaging) |
| 2 | Claim denials, rework, appeals, coding accuracy (US, KSA/UAE) | Very high (cash) | Very high (contingency or %-of-collections models accepted) | Continuous; 40% of providers ≥10% denial; KSA 15–25% | CFO / RCM director; owner in small practices; billing company |
| 3 | Inbox and portal-message triage and draft replies | High (unpaid, about 2 h/day per one NP estimate) | Medium-high (health systems; bundled by Epic risk) | Hourly | CMIO / CMO; physician-owners |
| 4 | Clinical documentation for under-served settings: nursing, home health OASIS, PT, therapy, vet, dental, non-English (Arabic, Hindi) | High | Medium-high (agency or owner pays; $99–600/mo benchmarks) | Every visit | CNO (hospital), agency owner (home health), clinic owner (PT, vet, dental), individual therapist |
| 5 | Credentialing and payer enrollment | High when hiring | High ($1–5K/provider/day lost) | Episodic but high value | Medical staff office / practice manager |
| 6 | Front-desk phones, scheduling, no-shows, insurance verification (medical, dental, vet) | High in owner-run practices | High where it replaces staff (~$5.5K/month hire) | Daily | Practice owner / office manager |
| 7 | Fax, referral, and records intake digitization | Medium | Medium | Daily | Practice manager / HIM |
| 8 | Physician ambient scribe (generic primary care, US enterprise) | Medium (being solved) | High, but commoditizing (Epic native; free tiers) | Every visit | CMIO; individual clinicians in small practices |
| 9 | Independent pharmacy PBM underpayment, clawbacks, inventory | Existential | Low-medium (margins collapsing) | Every claim | Pharmacy owner |

- Clinicians themselves hold budgets mainly in solo and small practices (Freed/Heidi-style self-serve). Everywhere else the buyer is an administrator (RCM, CMIO, CNO, agency owner, NHS ICB/region). Pitches must speak in revenue recovered or FTEs avoided, not minutes saved.
- Openings: (a) "scribe-to-cash" products that turn the note into codes, PA packets, and appeal letters; (b) inbox agents; (c) vertical scribes for nursing, home health, therapy, vet, and dental; (d) Arabic and Hindi code-mixed scribes with payer-rule engines for NPHIES, DHA, and DoH; (e) credentialing automation; (f) AI front desk for owner-run clinics.

### Gaps
- Direct first-person "I would pay $X" statements from Reddit, SDN, or allnurses could not be retrieved (Reddit blocked; WebFetch failed for all hosts). The willingness-to-pay evidence is behavioral (purchases, ARR, prices), not stated.
- No KLAS 2025/2026 ambient report contents were retrieved directly.
- The ranking is analyst inference, not a survey result.
