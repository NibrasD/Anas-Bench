# What Top VCs (non-YC) Publicly Ask Founders to Build, 2025–2026: Theses, RFS Lists, Big Ideas, Market Data

Research date: 2026-12-04.

**How these notes were sourced.**
- **[VERIFIED: read in full] — the a16z primary pages.** WebFetch could not resolve any host (`ENOTFOUND`). I then fetched with `curl` and stripped the HTML, which worked for a16z.com. The following were read in full: Big Ideas 2026 Parts 1, 2 and 3; Big Ideas in Tech 2025; "Unbundling the BPO"; "AI Voice Agents: 2025 Update"; and AD50 2026. Items tagged [VERIFIED] come from reading those pages directly.
- **Sequoia could not be read.** www.sequoiacap.com returns a 308 redirect to sequoiacap.com, and the proxy refuses that host (HTTP 403). So every Sequoia item is still from search snippets.
- **Everything else is search snippets.** That covers Menlo, Bessemer, GC and the other firms. The URL given is the page the snippet came from. Items tagged [secondary] came from a third-party write-up rather than the firm's own page.
- **a16z "Big Ideas 2027" does not exist yet.** As of 2026-12-04, the URLs a16z.com/newsletter/big-ideas-2027-part-1/, /big-ideas-2027/ and /newsletter/big-ideas-2027/ all return HTTP 404. The 2026 edition was posted 2025-12-09 to 2025-12-11, so the 2027 edition is likely in mid-December 2026.

---

## Q1. What concrete problems and markets do top firms say are underserved now? (Catalog by firm)

### Takeaway
The dominant 2025–2026 thesis across firms is to **sell the work, not the tool**. That means AI "autopilots" or AI-native services that take over outsourced services and labor budgets in accounting, tax, insurance brokerage and claims, legal, IT managed services, payroll, compliance, BPO and customer support, and healthcare administration. Around that core sit voice agents (especially healthcare front and back office and SMB phones), vertical AI for "technophobic" industries, SMB "business that runs itself" software, AI rollups of services firms, and an American-industrial and defense track.

### Cited Findings

#### a16z (Andreessen Horowitz)

**Big Ideas in Tech for 2025** (published 2024-12-04/05; about 50 partners) [VERIFIED; [a16z](https://a16z.com/big-ideas-in-tech-2025/)]
- Section list: American Dynamism, Bio + Health, Consumer, Crypto, Enterprise + Fintech, Games, Growth, Infrastructure. Entries most relevant to services, SMB and professional work:
  - **"Super Staffing for Healthcare"**, Julie Yoo. Healthcare faces "the mother of all clinical staffing crises" (short hundreds of thousands of doctors and nurses). On the admin side, "we use too many humans to perform basic, rote work". Specialist AI models will act as "super staffing" platforms, tapping "labor budgets vs. IT budgets to unlock an order of magnitude more scale of opportunity than the last era of traditional healthcare IT."
  - **"Democratizing Health Through Tech"**, Vijay Pande. AI blood-biomarker analysis, wearables and full-body screening let patients monitor their own health in a "sick care" system.
  - **"When Regulation Becomes Code"**, Angela Strange. Banking, insurance and healthcare spend "countless hours and millions of dollars staying in compliance". SBA lending documentation alone exceeds 1,000 pages. Regulation-specific LLMs would make compliance as simple as asking "Is [X] compliant? What modifications need to be made?"
  - **"Ripping Out Legacy Systems of Record"**, Marc Andrusko. Klarna replacing Salesforce and Workday shows systems of record are "vulnerable for the first time in over a decade".
  - **"Romanticizing Inorganic Growth"**, Joe Schmidt. AI is automating jobs in insurance, law, real estate and IT services, especially roles involving voice, email or messaging. He sees "greater potential in AI-powered, vertical-specific service startups" than in classic PE. The playbook: prove better earnings by partnering with a small existing company, then "leverage superior economics and cash flows to acquire smaller players."
  - **"Every White-Collar Worker Will Have an AI Copilot"**, James da Costa. Agents insert upstream of incumbent systems of record (for example, virtual SDRs like 11x). This is a "ripe opportunity for startups to tackle tedious, vertical-specific workflows."
  - **"AI Advances From Data Collection to Data-in-Action"**, Seema Amble. Example: AI guides finance analysts on forecasts from bank statements and invoices; humans review now, AI-led later.
  - **"Differentiation vs. Lasting Defensibility"**, David Haber.
  - **"The Jobs of the Future: Crossing the Hardware-Software Chasm"**, Erin Price-Wright. Reshoring plus mass retirement of skilled workers in "water treatment, commercial HVAC, and oil and gas".
  - Other titles: "The Resurgence of Nuclear", "The Future of Defense Is Decentralized", "The Year of the 'AI Brain'", "Knowledge Work Gets Personalized", "Analyzing Qualitative Data with AI", "AI-Native UI and UX" (Kimberly Tan), "Small, But Mighty: On-Device AI", "A Golden Era of Sales", "Beyond GPT Wrappers", "Enterprises Will Increasingly Accept Stablecoins for Payments", "An AI Needs a Wallet of One's Own to Act Agentically".
- a16z crypto also published "7 Big Ideas for 2025". — [a16z crypto](https://a16zcrypto.com/posts/article/big-ideas-trends-2025/)

**Big Ideas 2026** [VERIFIED; Part 1 posted 2025-12-09, Part 2 posted 2025-12-10, Part 3 (Crypto) the following day]
- **Part 1 — Infrastructure, Growth, Bio + Health, speedrun** — [a16z Part 1](https://a16z.com/newsletter/big-ideas-2026-part-1/)
  - **"Startups tame the chaos of multimodal data"**, Jennifer Li (GP, Infra). 80% of corporate knowledge sits in unstructured PDFs, screenshots, video, logs and email. "Data entropy" makes RAG hallucinate and agents break. Opportunity: platforms that extract structure, reconcile conflicts, repair pipelines and keep data fresh, across use cases such as contract analysis, onboarding, claims handling, compliance, support and procurement.
  - **"AI revives cybersecurity hiring"**, Joel de la Garza. Unfilled cybersecurity jobs grew from under 1M (2013) to 3M (2021). Teams drown in level-1 log review; AI-native tools that automate it close the gap.
  - **"Agent-native infrastructure becomes table stakes"**, Malika Aubakirova. Backends were built for a 1:1 human-action-to-response ratio. One agent goal can fan out to "5,000 sub-tasks" that "looks like a DDoS attack". Systems must treat "thundering herd" traffic as the default; the bottleneck becomes routing, locking, state and policy enforcement.
  - **"Creative tools go multimodal"**, Justine Moore. Reference-driven video, voice and music editing (Kling O1, Runway Aleph), "from meme makers to Hollywood directors".
  - **"The AI-native data stack continues to evolve"**, Jason Cui. Vector and structured data together; agents solving "the context problem" (semantic layers across systems of record); BI and spreadsheets becoming agentic.
  - **"The year we step inside video"**, Yoko Li. Interactive, persistent video worlds.
  - **"Systems of record lose ground"**, Sarah Wang (GP, Growth). ITSM and CRM become autonomous workflow engines; the system of record becomes "a commodity persistence tier".
  - **"Vertical AI evolves from information retrieval and reasoning to multiplayer"**, Alex Immerman (Growth). "Healthcare, legal, and housing companies reached $100M+ ARR within a few years; finance and accounting are close behind." Examples: Hebbia (financial models), Basis (reconciling trial balances), EliseAI (maintenance dispatch). 2026 brings multi-party agent coordination among buyers, sellers, tenants, advisors and vendors: "the collaboration layer becomes the moat."
  - **"Creating for agents, not humans"**, Stephenie Zhang. Optimize for machine legibility rather than visual hierarchy (for example, AI SREs posting insights to Slack).
  - **"The end of the screen time KPI in AI applications"**, Santiago Rodriguez. Moves toward outcome-based pricing. "The companies that tell the simplest sales pitch on ROI will continue to outpace their competitors" (examples: Abridge, Cursor, Hebbia).
  - **"Healthy MAUs"**, Julie Yoo (GP, Bio + Health). A new segment of consumers "who aren't actively sick but want to monitor and understand their health on a recurring basis", possibly the largest part of the population. Reimbursement rewards treatment over prevention, so expect AI-native recurring and subscription services, enabled by lower care-delivery costs, prevention-focused insurance products and consumers willing to pay out of pocket.
  - **"World models take the spotlight in storytelling"**, Jonathan Lai (GP, speedrun). Marble and Genie 3 point toward a "generative Minecraft" with creator economies.
  - **"'The year of me'"**, Joshua Lu (speedrun). Personalization in education (Alphaschool AI tutors), health (supplements, workouts, meals) and media.
  - **"The first AI-native university"**, Emily Bennett (speedrun). An institution built around intelligent systems. Precursors: ASU's campus-wide OpenAI partnership and SUNY's AI-literacy requirement. Professors become "architects of learning", and assessment grades how students use AI.
- **Part 2 — American Dynamism and Apps** — [a16z Part 2](https://a16z.com/newsletter/big-ideas-2026-part-2/)
  - **"Building the AI-native industrial base"**, David Ulevitch (GP, AD). Companies that "start with simulation, automated design, and AI-driven operations". Areas: advanced energy, robotics heavy manufacturing, next-gen mining, enzymatic chemical precursors, and drone and sensor monitoring of ports, rail, power lines, pipelines and data centers. "If that's you, let's talk."
  - **"The renaissance of the American factory"**, Erin Price-Wright (GP). A factory mindset for energy, mining, construction and manufacturing: navigate regulation and permitting quickly and repeatedly, design-for-manufacture, coordinate large projects, and deploy autonomy for dangerous tasks. "The factory is the product."
  - **"The next wave of observability will be physical, not digital"**, Zabie Elmgren. More than a billion cameras and sensors in US cities; privacy-preserving, interoperable, AI-native physical observability.
  - **"The electro-industrial stack will move the world"**, Ryan McEntush. Covers minerals, batteries, power electronics, motors and software.
  - **"Autonomous labs accelerate scientific discovery"**, Oliver Hsu.
  - **"Data crusade in our critical industries"**, Will Bitsky. Every truck roll, meter read and maintenance job is training data. Startups can build the "coordination stack" of collection, annotation and consent tools, sensors and SDKs, RL environments and training pipelines.
  - **"AI reinforces business models"**, David Haber (GP). AI should amplify customers' economics. Example: Eve uses outcomes data so contingency-fee law firms pick better cases. "It drives more revenue, not just lower costs."
  - **"ChatGPT becomes the AI app store"**, Anish Acharya (GP). The OpenAI Apps SDK, Apple mini-apps and ChatGPT group messaging give consumer developers access to ChatGPT's 900M users: "a once-in-a-decade gold rush in consumer tech in 2026."
  - **"Voice agents take up space"**, Olivia Moore. "Thousands of companies, from SMBs to enterprises" use voice AI to schedule appointments, complete bookings, run surveys and do intakes. Many are still in the "voice-as-a-wedge" point-solution phase. She wants voice agents that handle whole workflows and "full customer relationship cycles", integrated into business systems.
  - **"Prompt-free and proactive applications arrive"**, Marc Andrusko. "2026 marks the death of the prompt box for mainstream users"; apps "observe what you're doing and intervene proactively".
  - **"AI will finally upgrade banking and insurance infrastructure"**, Angela Strange (GP). Institutions let legacy vendor contracts lapse for AI-native platforms that unify data. Examples: agents completing mundane tasks in a mortgage LOS; KYC plus transaction monitoring merged into one risk platform. "The software market is eating labor"; new winners could be "10x the size of the older incumbents".
  - **"Forward-deployed motions take AI to the 99%"**, Joe Schmidt. "The vast majority of the AI opportunity lives outside of Silicon Valley." Forward-deployed founders find opportunities "hiding inside big, legacy verticals", especially "traditional consulting and services industries, like system integrators and implementation firms" and manufacturing.
  - **"AI creates a new orchestration layer—and new roles—in the Fortune 500"**, Seema Amble. Multi-agent "systems of coordination" (examples: AskLio, HappyRobot), plus new roles such as agent supervisors and AI workflow designers.
  - **"Consumer AI shifts from 'help me' to 'see me'"**, Bryan Kim. "See me" products retain better; "help me" products earn more per user.
  - **"New model primitives unlock previously impossible companies"**, Kimberly Tan. Reasoning (for example, "adjudicating billing disputes", evaluating complex financial claims), multimodal (video from manufacturing sites) and computer use (automating "massive industries where value was historically trapped behind desktop software, poor APIs, and fragmented workflows").
  - **"AI startups selling to other AI startups reach scale"**, James da Costa. A greenfield strategy: win companies at formation, as Stripe, Deel, Mercury and Ramp did.
- **Part 3 — Crypto** (17 ideas) — [a16z Part 3](https://a16z.com/newsletter/big-ideas-2026-part-3/); [a16z crypto](https://a16zcrypto.com/posts/article/big-ideas-things-excited-about-crypto-2026/). Selected titles:
  - "Privacy will be the most important moat in crypto" (Ali Yahya)
  - "Prediction markets go bigger, broader, and smarter" (Andrew Hall)
  - "From know your customer (KYC) to 'know your agent' (KYA)" (Sean Neville)
  - "Better, more clever onramps/offramps for stablecoins" (Jeremy Zhang)
  - "Stablecoins unlock the bank ledger upgrade cycle — and new payment scenarios" (Sam Broner)
  - "Wealth management for all" (Maggie Hsu)
  - "The internet becomes the bank" (Christian Crowley)
  - "'Secrets-as-a-service'" (Adeniyi Abiodun)
  - "We'll use AI for substantive research tasks" (Scott Duke Kominers)
  - "The invisible tax on the open web" (Elizabeth Harkavy)
- **speedrun "14 Big Ideas for 2026"** (separate Substack, Dec 2025). Confirmed: #1 world models in storytelling; #5 "The Personalization Economy"; #12 (Marcus Segal) AI as a "civilization-level" technology; #14 "The coming consumer AI renaissance" (AI travel agents, assistants, matchmakers, therapists, tutors). — [speedrun Substack](https://speedrun.substack.com/p/14-big-ideas-for-2026) [search snippet]

**Other a16z theses (2025–2026)**
- **"Unbundling the BPO: How AI Will Disrupt Outsourced Work"**, Kimberly Tan, 2025-02-13 [VERIFIED]
  - BPO market cap was over $300B in 2024, forecast at over $525B by 2030.
  - BPOs handle "customer support, outsourced IT, and financial claims processing". Vertical BPOs include freight audit/pay, insurance TPAs and healthcare RCM firms.
  - Why now: models are good at data extraction, research and reasoning; voice agents are production-ready; browser and computer-use agents are emerging.
  - Why BPOs are targets: they are "older incumbents that lack cutting-edge tech" with "clear, existing budgets".
  - Customer support and CX is the largest subsegment at over $100B. Decagon shows resolution above 80%. Vertical voice examples: Salient (auto-lending intake and collections), Avoca (home-services overflow and off-hours calls). Vertical use cases have "a more enduring moat" because of integrations and regulation.
  - Back-office work is unstructured-data ingestion and reconciliation (for example, transportation bills), replacing RPA and BPO.
  - Annual turnover in some BPO functions runs 30–40%.
  - A podcast revisiting the piece aired 2026-03-20.
  — [a16z](https://a16z.com/unbundling-the-bpo-how-ai-will-disrupt-outsourced-work/); [podcast](https://a16z.com/podcast/how-ai-is-unbundling-the-300-billion-bpo-industry/)
- **"AI Voice Agents: 2025 Update"**, Olivia Moore, 2025-01-29 [VERIFIED]
  - "As models improve, voice will become the wedge, not the product."
  - The voice agent market "exploded in H2 2024". Voice companies were 22% of the most recent YC class (per Cartesia). In Dec 2024, GPT-4o realtime input pricing fell 60% and output fell 87.5%.
  - The best early verticals have high existing call-center or BPO spend. a16z expects "significant founder activity" in:
    - financial services (for example, debt collection)
    - insurance, both customer-facing and back office
    - government
    - complex support such as IT help
  - Voice "simulators" for coaching and training in high-salary jobs.
  - YC data: 90 voice-agent companies since 2020; ~69% B2B, ~18% healthcare, ~13% consumer. Within healthcare, front office or back office (pharmacy, insurance): general medicine 11.2%, dental 3.4%, veterinary 2.2%, PT 1.1%.
  - Staffing is a strong use case for AI interviewers: 43 public agencies with $650B annual revenue.
  — [a16z](https://a16z.com/ai-voice-agents-2025-update/)
- **Original voice thesis ("Hi, AI").** Voice is a wedge into core customer actions such as bookings, renewals and quotes, and from there into a broader vertical SaaS platform, "especially if the customer set still largely operates offline". SMBs are "desperate for solutions here". — [a16z "Hi, AI: Our Thesis on AI Voice Agents"](https://a16z.com/ai-voice-agents/)
- **"Small Businesses are the Next Frontier for AI"**, 2026-06-03. The central question is whether software can let a small business run itself. Example: Lassie runs in more than 700 small businesses across 49 states and saves the average owner about 30 hours of labor a month. a16z's SMB investments are all vertical (Lassie in dental, Nory in restaurants, Avoca in home services). — [a16z news](https://www.a16z.news/p/small-businesses-are-the-next-frontier); [thedeepfeed analysis 2026-06-07](https://www.thedeepfeed.ai/posts/2026-06-07-agents-run-main-street-a16z-smb-bet/) [secondary]
- **Healthcare phone-system thesis**, June 2026 (Prosper AI investment note): "Healthcare runs on the office landline." — [a16z "Investing in Prosper AI"](https://a16z.com/announcement/investing-in-prosper-ai/)
- **"The Rise of Vertical AI in Accounting"**, Angela Strange newsletter, January 2025. — [Angela Strange author page](https://a16z.com/author/angela-strange/) (title from listing only)
- **"In Defense of Vertical Software"**, guest essay by Hebbia CEO George Sivulka on the a16z newsletter. Vertical software survives AI through process engineering, not switching costs. — via [search summary](https://luminarylane.app/blog/a16z-vertical-software-ai-marketing-agents/) [secondary]
- **"AI Inside" vertical SaaS.** AI lets vertical software take over tasks once too complex to automate, reaching the labor line of the P&L rather than the IT line. The "~10x revenue per customer" figure appeared only in secondary summaries and is unverified. — [Medium/NOX](https://medium.com/@NOX_Ventures/a16z-and-the-architecture-of-ai-capital-a-2026-edition-9d7e0dac22c9) [secondary]
- **Healthcare.** Julie Yoo's portfolio includes AKASA (generative AI for revenue-cycle automation), Turquoise Health (price transparency and contracts), Ambience, Hippocratic AI and Counsel. A 2025-01-15 podcast with Marc Andreessen, Julie Yoo and Vijay Pande asked whether incumbents, big tech or AI-native startups will "crack the code". — [Healthcare Brew 2025-03-05](https://www.healthcare-brew.com/stories/2025/03/05/a16z-healthcare-investor-decides-which-companies); [a16z podcast](https://a16z.com/podcast/marc-andreessen-can-tech-finally-fix-healthcare/)
- **American Dynamism 50 (2026): "Production is Deterrence"**, posted 2026-10-29 [VERIFIED]. Three pillars: Systems (drones, ships, missiles, aircraft, spacecraft), Factories (plants, tools and software to build at volume), Inputs (materials and power). The context it cites: Ukraine, US munitions gaps exposed by the conflict with Iran, and China's rare-earth export restrictions. "Founders must design for mass production from day one." "There is no scaled defense industrial base without a strong industrial base." — [a16z AD50 2026](https://a16z.com/american-dynamism-50-2026/). Related: "Why America Needs Dynamic Defense Reform" (Katherine Boyle, David Ulevitch, Matt Cronin, Sept 2025) — [a16z](https://a16z.com/why-america-needs-dynamic-defense-reform/)

#### Sequoia Capital
(All Sequoia items are from search snippets. www.sequoiacap.com redirects with a 308 to sequoiacap.com, which the session proxy blocks with a 403, so I could not read the primary pages.)
- **"AI's $600B Question"**, David Cahn, 2024-06-20. It follows his Sept 2023 "AI's $200B Question" and asks where the revenue is to justify AI capex (Nvidia run-rate × 2 for total cost of ownership). Secondary reports say Cahn has since cited $1.5T in 2026 AI infrastructure spend. — [Sequoia](https://www.sequoiacap.com/article/ais-600b-question/); [TechCrunch 2026-07-09](https://techcrunch.com/2026/07/09/can-ai-answer-the-3-trillion-question/)
- **"Services: The New Software"**, Julien Bek, March 2026. "Copilots sell the tool, autopilots sell the work." For every $1 spent on software, about $6 is spent on services. Named targets, all functions customers already outsource: insurance brokerages, insurance claims adjustment, IT managed services, tax advisory, accounting and audit, simple legal services, payroll and certain compliance services. Bek invites pure-play autopilot founders to email him. — [Fortune 2026-04-21](https://fortune.com/2026/04/21/services-are-the-new-software-sequoia-venture-capital-julien-bek-ai-native-eye-on-ai/); [Artificial Lawyer 2026-03-30: autopilots can absorb about $60B of legal work](https://www.artificiallawyer.com/2026/03/30/autopilots-can-absorb-60bn-of-legal-work-sequoia/)
- **Critique of Bek's thesis.** In regulated professions a human still has to stand behind the work, and the thesis skips the question of who builds the autopilots. — [yellow3 "The autopilots will not build themselves"](https://www.yellow3.io/insights/the-autopilots-will-not-build-themselves) [secondary]
- **AI Ascent 2025** (May 2025; Pat Grady, Sonya Huang, Konstantine Buhler). Companies move from software to copilots to autopilots, selling outcomes into labor budgets rather than tools into software budgets. The application layer historically captures the most value. Buhler's "agent economy" needs protocols ("TCP/IP for AI"), identity and security. — [Sequoia AI Ascent 2025](https://sequoiacap.com/article/ai-ascent-2025); [Forbes 2025-05-16](https://www.forbes.com/sites/josipamajic/2025/05/16/ais-trillion-dollar-race-and-how-seqoia-sees-the-market/); [Inference by Sequoia](https://inferencebysequoia.substack.com/p/ais-trillion-dollar-opportunity-sequoia)
- **Buhler's five investment themes for the next 12–18 months:** persistent memory, AI-to-AI communication protocols, AI voice (companions, therapists), AI security and open-source AI. — [longbridge summary](https://longbridge.com/news/255117366) [secondary, unverified]
- **AI Ascent 2026** (about May 2026). Keynote "This is AGI". Sonya Huang called 2026 the year of agents (models + tools + harnesses). Grady's "Get MAD" (Moats, Affordance, Diffusion) points to the gap between lab capability and enterprise diffusion as the opportunity. Grady set the roughly $650B software market against a roughly $10T services market reachable by autopilots. — [Sequoia AI Ascent 2026](https://sequoiacap.com/article/ai-ascent-2026); [pactech MAD summary](https://www.pactech.ca/blog/sequoia-ai-ascent-2026-mad-framework) [secondary]; [littlex overview](https://littlex.org/en/research/sequoia-ai-ascent-overview-20260502/) [secondary]
- **Sequoia Arc themes.** Not found. Only the 2025 seed-fund page "Building Tomorrow's Transformational Companies" surfaced. — [Sequoia](https://www.sequoiacap.com/article/seed-venture-funds-2025)

#### General Catalyst
- **"Creation Strategy" / AI rollups of services businesses** (Marc Bhargava). GC builds or backs an AI-native software company in a vertical, then uses it to buy cash-flowing services firms and applies AI to them. GC mapped 70 service categories and found 10 where current AI can automate 30–70% of the work. About $1.5B of Fund XII is dedicated to this (up from $800M in Fund XI). Examples: Long Lake, Crescendo (CX), Eudia (legal), Titan MSP (IT managed services), Dwelly (property management). — [GC "The Future of Services"](https://www.generalcatalyst.com/stories/the-future-of-services); [Cognitive Revolution podcast with Bhargava](https://www.cognitiverevolution.ai/the-revolution-in-services-general-catalysts-ai-rollup-strategy-with-marc-bhargava/); [TechCrunch 2025-09-28 (skeptical)](https://techcrunch.com/2025/09/28/the-ai-services-transformation-may-be-harder-than-vcs-think/)
- Khosla and GC are reported to pursue AI-led CPA and accounting-firm rollups. — [The Finance Story](https://thefinancestory.com/vc-backing-ai-led-accounting-firm-rollups) [secondary]
- GC "health assurance" (2025–26 update): no result found; see Gaps.

#### Foundation Capital
- **"Service-as-Software" ($4.6T opportunity)**, Joanne Chen and Jaya Gupta, April 2024, follow-up October 2024. AI companies sell the work itself. Sized from outsourced services plus salaries; IT and business-process services alone are $2.3T per Gartner. — [Foundation Capital "AI leads a service as software paradigm shift"](https://foundationcapital.com/ai-service-as-software/); ["$600B question or $4.6T+ opportunity?"](https://foundationcapital.com/the-ai-hype-600b-question-or-4-6t-opportunity/)
- **One-year review**, Ashu Garg and Jaya Gupta, July 2025. "Success in services-as-software is fundamentally different from success in the SaaS era." — [Foundation Capital](https://foundationcapital.com/the-4-6t-service-as-software-opportunity-lessons-from-year-one/)

#### Bessemer Venture Partners
- **Vertical AI Roadmap** (Part I "The future of AI is vertical", Part III "Business model invention", Part IV "Ten principles"). Vertical AI unlocks markets out of reach for legacy SaaS, can exceed the legacy vertical SaaS opportunity, and can penetrate low-tech-adoption industries such as healthcare and law. Principles include "determine which workflows your target customers want to automate" and "prioritize data quality over quantity". — [BVP Part I](https://www.bvp.com/atlas/part-i-the-future-of-ai-is-vertical); [BVP Part IV](https://www.bvp.com/atlas/part-iv-ten-principles-for-building-strong-vertical-ai-businesses); [Building Vertical AI book, Jan 2026 (PDF)](https://www.bvp.com/assets/uploads/2026/01/BUILDING-VERTICAL-AI_PDF_BESSEMER_VENTURE_PARTNERS_BOOK_JANUARY_2026.pdf)
- **State of AI 2025** (Aug 2025). Innovation clusters in five "galaxies": AI infrastructure, developer platforms, enterprise AI, vertical AI and consumer AI. Headline: "technophobic" industries such as healthcare are adopting vertical AI fast (Abridge, SmarterDx, OpenEvidence). Open question: lineage and interpretability in regulated verticals (healthcare, finance, insurance). — [BVP State of AI 2025](https://www.bvp.com/atlas/the-state-of-ai-2025); [BVP on X](https://x.com/BessemerVP/status/1957541449345732883)
- **State of the Cloud 2026.** Per secondary coverage, AI is now a baseline expectation, cloud waste is an opportunity, and vertical AI competes for labor budgets (about 10x software in professional services and healthcare). — [Capitaly decode](https://www.capitaly.vc/blog/bessemer-2026-state-of-cloud-report-decoded) [secondary]; [AI Format](https://www.ainformat.com/solution/2063) [secondary]
- **State of Health AI 2026.** Administrative AI outpaces clinical AI in revenue and growth; one blog says about 3x the revenue rate and first ARR 6–8 months sooner [unverified multiple]. 2026 is framed as the year payers adopt AI for payment integrity, prior auth and member engagement. Regulatory, liability and reimbursement limits push founders to front-office and admin entry points. Bessemer counts 527 health venture deals in 2025 (about $14B), with average round size up 42% to $29M. — [BVP State of Health AI 2026](https://www.bvp.com/atlas/state-of-health-ai-2026); [Digital Health Wire](https://digitalhealthwire.com/bessemer-venture-partners-state-of-health-ai/) [secondary]; [onhealthcare.tech](https://www.onhealthcare.tech/p/bessemers-health-ai-report-what-actually) [secondary]
- **2026 Healthcare AI ROI Scorecard** (Bessemer with Bain, 226 executives). Average ROI 3.5x in about 12 months; revenue cycle management (RCM) leads at 4.0x. — [BVP](https://www.bvp.com/atlas/the-2026-healthcare-ai-roi-scorecard); [RevCycleAI](https://revcycleai.com/blog/bessemer-2026-healthcare-ai-roi-scorecard-rcm-4x/) [secondary]

#### Greylock
- **"Call for Startups"** (date unclear; one source says about 2 years old). Items:
  - full-stack services firms with software-like margins thanks to AI
  - vertical AI agents automating professional-services work in legal, financial services, accounting and tax
  - voice agents for front desks and call centers in offline industries
  - AI creative tools, AI-native data platforms, modern marketing and sales automation
  - security testing of AI apps

  — [Greylock Call for Startups](https://greylock.com/firm-news/call-for-startups/)
- **Netic** (June 2025): "AI revenue engine for America's essential services". It had autonomously booked more than 50,000 home-services jobs. — [Greylock](https://greylock.com/blog/introducing-netic-the-ai-revenue-engine-for-americas-essential-services/)
- Jerry Chen (Feb 2025): go deep on niche problems rather than general-purpose AI, and reset how apps are built, sold and monetized. — [Greylock on X](https://x.com/GreylockVC/status/1894507335051350049)
- Older "Vertical AI" essay: agents are more greenfield than copilots, which incumbents may dominate. — [Greylock](https://greylock.com/greymatter/vertical-ai/)

#### Elad Gil
- **"AI Market Clarity"**, 2025-07-22. Some AI markets have settled leaders (for example, legal with Harvey). He is "highly interested" in the still-open markets. Later coverage (2025-11-03) names fintech, accounting and AI security as open, and calls accounting and back-office automation "very interesting" but largely unsolved. — [Elad Blog](https://blog.eladgil.com/p/ai-market-clarity); [TechCrunch 2025-11-03](https://techcrunch.com/2025/11/03/elad-gil-on-which-ai-markets-have-winners-and-which-are-still-wide-open); [IMP.NEWS](https://imp.news/artificial-intelligence/false-signals-in-ai-elad-gil-warns-founders-what-not-to-trust-74027/) [secondary]
- A summary says the next breakouts depend on GTM, agentic workflows and roll-up strategies. — [TLDR 2025-07-23](https://tldr.tech/founders/2025-07-23) [secondary]

#### Conviction (Sarah Guo)
- **2025 wish list** (per VCCafe, 2025-01-08): AI for Sarbanes-Oxley compliance (controls testing, financial process analysis, risk assessment); modernizing legacy systems; 3D asset generation for non-toy uses; SRE agents that analyze logs and metrics, find root causes and write post-mortems; AI games with persistent-memory characters. — [VCCafe](https://vccafe.com/2025/01/08/requests-for-startups-in-2025) [secondary]
- **Feb 2026.** Guo pointed to a current ideas list at conviction.com/startups alongside the Conviction Embed program ($250K grant, compute and tools credits, 10 startups). Contents not retrieved. — [Sarah Guo on X](https://x.com/saranormous/status/2024656052277628928?lang=en)

#### NFX
- **"AI Wrapper Startups Are Dead: 3 Ways to Verticalize".** One route is making the AI itself the service. AI-native services may be more nimble than vertical incumbents powered by frontier labs. — [NFX](https://www.nfx.com/post/ai-wrapper-dead-verticalization-startups)
- **"Voice AI is Working. Here's Where It Wins First"** (May 2025). The sweet spot is high-volume, repetitive tasks where 80% accuracy is acceptable. — [NFX](https://www.nfx.com/post/voice-ai-is-working)
- **"The 5 Ideas That Defined 2025".** AI agents as employees; low-headcount "rocket" companies. — [NFX](https://www.nfx.com/post/five-ideas-defining-2025)
- **"The AI-First Marketplace".** — [NFX](https://www.nfx.com/post/ai-first-marketplace) (title only)

#### Khosla Ventures / Vinod Khosla
- **KV Summit 2025 deck "AI: Dystopia or Utopia?"** (May 2025). Goal of "AI tutors for every child, 24x7". Before 2030 a large share of non-labor work, including doctors and therapists, could be done by AI. — [KV deck PDF](https://www.khoslaventures.com/wp-content/uploads/KV-Summit-2025_AI-Dystopia-or-Utopia_FINAL-2.pdf)
- **India AI Summit** (2026-02-19). Khosla proposed AI personal tutors, 24/7 AI doctors and AI agronomy assistants for the "bottom half". — [Business Today](https://www.businesstoday.in/technology/news/story/ai-tutors-24x7-doctors-farm-advisors-vinod-khosla-pitches-ai-social-reset-at-india-ai-summit-2026-517071-2026-02-19)
- **Aug 2025.** Khosla said "college degrees are dead" because AI tutors outperform human tutors. — [Business Today 2025-08-02](https://www.businesstoday.in/latest/trends/story/college-degrees-are-dead-vinod-khosla-tells-nikhil-kamath-ai-tutors-will-crush-elite-schools-487536-2025-08-02)

#### Lightspeed
- **Feb 2025 (Bridgetown Research):** "At Lightspeed, we believe that AI will dramatically change services." Bridgetown builds research agents for PE and consulting; its $19M Series A was co-led with Accel. — [Lightspeed](https://lsvp.com/stories/our-investment-in-bridgetown-research/)
- **Healthtech newsletter, Jan 2026.** The 2026 thesis is AI filling gaps (labor shortages, burnout, latent demand) rather than replacing doctors. The most valuable spot is the patient-facing "front door". — [Lightspeed newsletter](https://newsletter.lsvp.com/p/lightspeed-healthtech-january-newsletter); ["When AI stops taking notes and starts seeing patients"](https://lsvp.com/stories/when-ai-stops-taking-notes-and-starts-seeing-patients/)
- **Legal.** EvenUp (Oct 2025): vertical AI + proprietary data + domain expertise. Harvey Series H (Sept 2026): legal is the first step to a professional-services platform. — [Lightspeed EvenUp](https://lsvp.com/stories/our-investment-in-evenup-the-ai-platform-shaping-the-future-of-legal-services/)
- **Agent-first thesis.** Agents make mistakes, but production workflows must finish correctly. — [Capitaly](https://www.capitaly.vc/blog/lightspeed-shift-agent-first-investing-thesis) [secondary]

#### Emergence Capital
- **Current conviction areas:** "AI-Native Services" (companies that sell outcomes rather than software), "AI Coaching Networks" (AI pools expert actions to give on-demand guidance), AI infrastructure and physical-world AI. Fund VII closed at $1B in March 2025. — [Emergence AI Coaching Networks](https://www.emcap.com/conviction-areas/ai-coaching-networks); [Gordon Ritter, "The Thesis That Waited A Decade"](https://www.emcap.com/thoughts/the-thesis-that-waited-a-decade); [Sacra interview with Zak Kukoff](https://sacra.com/p/tct-exclusive-zak-kukoff-emergence/) [secondary]

#### Insight Partners
- **2025 investor predictions.** Vertical SaaS will expand into "untapped markets… especially laggards — including education, healthcare, legal". GenAI and agentic AI bring a second wave in which "disruptors risk being disrupted". — [Insight 2025 predictions](https://www.insightpartners.com/ideas/2025-investor-predictions/)
- June 2025: AI may consume "the labor pool, the services layer". — [Insight "AI's second act… synthetic labor"](https://www.insightpartners.com/ideas/ais-second-act-how-enterprise-infrastructure-and-synthetic-labor-are-reshaping-the-future/)
- 2026 predictions page exists, not read: [Insight 2026](https://www.insightpartners.com/ideas/2026-investor-predictions/)

#### Founders Fund
- No written thesis found. Revealed preference: led Anduril's $2.5B round (June 2025, $30.5B valuation) and co-led Hadrian's $260M Series C (July 2025; automated "factories-as-a-service" for space and defense parts). — [SiliconANGLE 2025-06-05](https://siliconangle.com/2025/06/05/anduril-raises-2-5b-funding-finance-manufacturing-initiatives/); [TechCrunch 2025-07-17](https://techcrunch.com/2025/07/17/hadrian-raises-260m-to-build-out-automated-factories-for-space-and-defense-parts)

#### Kleiner Perkins, Accel, Index
- **Kleiner Perkins** raised $3.5B (KP22 at $1B early-stage plus KP Select IV at $2.5B growth) on the bet that AI transforms every industry it backs. Portfolio includes Harvey (co-led Series E) and OpenEvidence. No thesis essay found. — [fundmomentum](https://fundmomentum.vc/blog/kleiner-perkins-3-5b-ai-funds-kp22-kp-select-iv-2026) [secondary]; [TechCrunch $100M+ rounds 2025](https://techcrunch.com/2026/01/19/here-are-the-49-us-ai-startups-that-have-raised-100m-or-more-in-2025/)
- **Accel** had about 15 agentic-AI deals in 2025 (Cursor, Cognition, Lovable, Legora). **Index** had about 7 (Decagon in support, LiveKit in voice infrastructure). These figures are from a tracker; no written thesis found. — [newmarketpitch](https://newmarketpitch.com/blogs/news/agentic-ai-top-investors) [secondary]

#### Point Nine (SaaS/SMB, Europe)
- **Christoph Janz, "Will AI Accelerate Vertical SaaS Adoption?"** (2023). SMBs still on pen and paper or spreadsheets may skip "pre-AI SaaS" and adopt AI-enhanced vertical software directly. — [Point Nine on Medium](https://medium.com/point-nine-news/will-ai-accelerate-vertical-saas-adoption-2889de09f936)
- **Janz, "AI Killed My SaaS"**, 2026-02-27. The firm now positions itself as investing in AI "for the digital, physical, and biological world". — [Point Nine site](https://www.pointnine.com/); [startuprad interview](https://www.startuprad.io/post/christoph-janz-germany-point-nine-saas-to-ai-shift) [secondary]

#### Atomico, State of European Tech 2025 (Nov 2025)
- AI, defence and climate tech will define Europe's future. 31% of European funding in 2025 went to AI/ML (about €14B). Defence tech funding rose 55% YoY to $1.6B, a record. — [Euronews 2025-11-19](https://www.euronews.com/business/2025/11/19/europes-tech-at-crossroads-ai-defence-and-climate-tech-will-define-blocs-future-report); [Sifted](https://sifted.eu/articles/state-european-tech-report-2025). Note: some defence figures in search results came from Tech.eu's separate State of Defence Tech report — [Tech.eu](https://tech.eu/2025/09/29/europes-defencetech-investment-hits-new-highs-yet-lags-in-critical-technologies/)

#### Other European and accounting signals
- byFounders: European accounting is "a house of cards about to fall". The wedge is low-friction AI layers on top of existing ledgers, plus modules for national accounting regimes. — [byFounders](https://www.byfounders.vc/insights/european-accounting)
- Basis became the first AI-native accounting unicorn ($1.15B). First Round led 9 vertical deals in the $5–15M band in 2025. — [Euclid Vertical Report 2026](https://insights.euclid.vc/p/the-vertical-report-2026-full-version) [secondary]

#### MENA VCs and programs (brief)
- **MAGNiTT FY2025.** MENA funding was $3.8B across 688 deals (+74% funding). Saudi Arabia raised $1.72B (+145%, 257 deals) and ranked #1 in deal count for the first time; UAE raised $1.58B. Fintech was 26% of deals, a record. AI was 22% of funding and 29% of deals. FinTech, Enterprise Software and AI are "the region's most investable sectors". Healthtech figures were not visible (paywall). — [MAGNiTT FY2025](https://www.magnitt.com/research/FY-2025-MENA-VC-Report-51018); [MAGNiTT AI in MENA FY2025](https://www.magnitt.com/research/FY-2025-State-of-Venture-Capital-of-AI-in-MENA-51029); [Arab News](https://www.arabnews.com/node/2629071)
- **STV:** fintech, payments, e-commerce, enterprise SaaS; Series A and growth; 6 investments in 2025. — [Tracxn](https://tracxn.com/d/venture-capital/stv/__vBTXPrY1m1pAh4ShgCfLyvWwoHGZu7fxkjAnE-ymiTI) [secondary]
- **Sanabil (PIF):** fintech, AI, enterprise, payments. The 2025 Sanabil Accelerator by Orbit targets fintech, healthcare, e-commerce, mobility and logistics. — [ellty Riyadh healthtech investors](https://www.ellty.com/investors/riyadh-healthtech-investors) [secondary]
- **BECO Capital:** closed $370M across two funds in Sept 2025, focused on the UAE and KSA. Pillars: construction tech, fintech, proptech, consumer/retail tech, application software/AI. — [Wamda 2025-09](https://www.wamda.com/2025/09/beco-capital-closes-370-million-dual-fund-raise-gulf-founders)
- **Hub71:** 2025 launch of Hub71+ Life Sciences (biotech, medtech, digital health; 12 partners for regulatory support, pilots and funding). Cohort 17 was its most AI-heavy (26 startups). Hub71+ AI track offers AED 250K in-kind plus AED 250K cash via SAFE. — [Arabian Business](https://www.arabianbusiness.com/business/abu-dhabi-startups-hub71-launches-life-sciences-hub-and-ai-partnerships-impact-event-2025); [TechAfrica 2025-09-02](https://techafricanews.com/2025/09/02/hub71-welcomes-record-ai-driven-startup-cohort-in-abu-dhabi/); [Hub71+ AI](https://www.hub71.com/program/hub71-plus-ai)
- **Shorooq:** healthcare, fintech, SaaS, AI (seed to growth). **Global Ventures:** healthtech/digital health and fintech, $1–10M checks. — [ellty Dubai healthtech investors](https://www.ellty.com/investors/dubai-healthtech-investors) [secondary]
- **Flat6Labs KSA and Misk:** one source lists the Flat6Labs Riyadh Seed, Fintech Accelerator and Misk Startup Bootcamps as NOT ACTIVE; the Riyadh Seed 6th cycle was described as the final one. Its last cohort spanned AI/data, fintech and healthtech. — [GulfPitch](https://gulfpitch.com/programs/flat6labs-riyadh/) [secondary]

### Inferences
- "Services as software" has spread from Foundation Capital (Apr 2024) to Sequoia (Ascent 2025, Bek Mar 2026), a16z (BPO, Feb 2025), GC (rollups), Emergence (AI-native services), Greylock (full-stack services), Lightspeed ("AI will dramatically change services"), Bessemer (labor budgets) and Insight (synthetic labor). It is the most consensus thesis of 2025–2026, which also means it is crowded at the top end.
- In healthcare, the investor-validated wedge is **administrative, not clinical**: RCM, prior auth, phones and front desk, payer operations. Bessemer, Menlo, a16z and Lightspeed all point there.

### Gaps
- a16z "Big Ideas 2027" has not been published as of 2026-12-04. The likely URLs (a16z.com/newsletter/big-ideas-2027-part-1/, /big-ideas-2027/, /newsletter/big-ideas-2027/) return HTTP 404, checked by curl. The 2026 edition ran 2025-12-09 to 2025-12-11.
- Sequoia primary pages could not be read because of the proxy block. The "Services: The New Software" and AI Ascent 2025/2026 details rest on Fortune, Forbes and other secondary coverage.
- No primary 2025–26 thesis page found for Index, Accel, Kleiner Perkins, Founders Fund, Initialized, First Round or Speedinvest. Coverage for these rests on deal activity only.
- General Catalyst "health assurance" 2025–26 updates were not found.
- Contents of Sequoia Arc themes and the conviction.com/startups list were not retrieved.
- Whether the Flat6Labs and Misk programs are inactive needs checking on their official sites.

---

## Q2. Where do 3+ firms converge, and which theses fit a small, capital-light team selling to SMBs or professionals?

### Takeaway
Seven themes are independently backed by at least three firms. The best fits for a small, capital-light team are voice and phone agents for SMBs and healthcare front offices, AI autopilots for narrow outsourced professional services (bookkeeping, tax prep, insurance brokerage ops, compliance), and healthcare admin automation (RCM, prior auth). These sell outcomes to SMBs and professional firms without heavy capex. Rollups, defense and manufacturing, and agent infrastructure are capital-heavy or need deep technical teams.

### Cited Findings (convergence matrix)

| # | Converging theme | Firms (with source) | Fit for a small team selling to SMBs or professionals |
|---|---|---|---|
| 1 | **Services-as-software / autopilots that sell the work** (accounting, tax, insurance brokerage and claims, legal, IT MSP, payroll, compliance, BPO) | Sequoia ([Fortune](https://fortune.com/2026/04/21/services-are-the-new-software-sequoia-venture-capital-julien-bek-ai-native-eye-on-ai/)); Foundation ([FC](https://foundationcapital.com/ai-service-as-software/)); a16z ([BPO](https://a16z.com/unbundling-the-bpo-how-ai-will-disrupt-outsourced-work/)); GC ([GC](https://www.generalcatalyst.com/stories/the-future-of-services)); Emergence ([emcap](https://www.emcap.com/conviction-areas/ai-coaching-networks)); Greylock ([Call](https://greylock.com/firm-news/call-for-startups/)); Lightspeed ([lsvp](https://lsvp.com/stories/our-investment-in-bridgetown-research/)); Insight ([Insight](https://www.insightpartners.com/ideas/ais-second-act-how-enterprise-infrastructure-and-synthetic-labor-are-reshaping-the-future/)) | **High**, if narrow (one service for one vertical) |
| 2 | **Voice agents** (phones, front desk, call centers; healthcare front and back office) | a16z ([2025 update](https://a16z.com/ai-voice-agents-2025-update/), [Big Ideas 2026](https://a16z.com/podcast/big-ideas-2026-voice-agents-and-high-stakes-trust/), [Prosper](https://a16z.com/announcement/investing-in-prosper-ai/)); Greylock ([Call](https://greylock.com/firm-news/call-for-startups/)); NFX ([NFX](https://www.nfx.com/post/voice-ai-is-working)); Sequoia/Buhler ([longbridge](https://longbridge.com/news/255117366), secondary) | **High**; per a16z, SMBs are "desperate" for this |
| 3 | **Healthcare administrative AI** (RCM, prior auth, payer ops, scribes, patient access) | Bessemer ([Health AI 2026](https://www.bvp.com/atlas/state-of-health-ai-2026), [ROI](https://www.bvp.com/atlas/the-2026-healthcare-ai-roi-scorecard)); Menlo ([Healthcare 2025](https://menlovc.com/perspective/2025-the-state-of-ai-in-healthcare/)); a16z ([Healthcare Brew](https://www.healthcare-brew.com/stories/2025/03/05/a16z-healthcare-investor-decides-which-companies)); Lightspeed ([newsletter](https://newsletter.lsvp.com/p/lightspeed-healthtech-january-newsletter)); Khosla ([KV deck](https://www.khoslaventures.com/wp-content/uploads/KV-Summit-2025_AI-Dystopia-or-Utopia_FINAL-2.pdf)) | **Medium–High**; admin wedges avoid clinical regulation but need integrations |
| 4 | **Vertical AI for low-tech, "technophobic" industries and SMBs** ("business that runs itself") | Bessemer ([Part I](https://www.bvp.com/atlas/part-i-the-future-of-ai-is-vertical)); a16z ([SMB frontier](https://www.a16z.news/p/small-businesses-are-the-next-frontier)); Point Nine ([Janz](https://medium.com/point-nine-news/will-ai-accelerate-vertical-saas-adoption-2889de09f936)); Insight ([2025](https://www.insightpartners.com/ideas/2025-investor-predictions/)); NFX ([verticalize](https://www.nfx.com/post/ai-wrapper-dead-verticalization-startups)); Greylock ([Netic](https://greylock.com/blog/introducing-netic-the-ai-revenue-engine-for-americas-essential-services/)) | **High** |
| 5 | **Accounting, finance back-office and compliance automation** (SOX, audit, bookkeeping) | Elad Gil ([TechCrunch](https://techcrunch.com/2025/11/03/elad-gil-on-which-ai-markets-have-winners-and-which-are-still-wide-open)); Conviction ([VCCafe](https://vccafe.com/2025/01/08/requests-for-startups-in-2025)); a16z ([Strange](https://a16z.com/author/angela-strange/)); Sequoia ([Bek](https://fortune.com/2026/04/21/services-are-the-new-software-sequoia-venture-capital-julien-bek-ai-native-eye-on-ai/)); Greylock ([Call](https://greylock.com/firm-news/call-for-startups/)); GC/Khosla rollups ([Finance Story](https://thefinancestory.com/vc-backing-ai-led-accounting-firm-rollups)) | **High** for SMB bookkeeping and compliance niches |
| 6 | **AI-native education and tutoring** | a16z ([AI-native university](https://eu.36kr.com/de/p/3660338588050310), [speedrun #14](https://speedrun.substack.com/p/14-big-ideas-for-2026)); Khosla ([Business Today](https://www.businesstoday.in/technology/news/story/ai-tutors-24x7-doctors-farm-advisors-vinod-khosla-pitches-ai-social-reset-at-india-ai-summit-2026-517071-2026-02-19)); Menlo (education vertical spend about $300M, [thekb.eu](https://www.thekb.eu/en/fiches/menlovc-state-generative-ai-enterprise-2025-12-09/), secondary) | **Medium**; consumer and school sales are harder |
| 7 | **Defense and industrial-base manufacturing** | a16z AD ([AD50](https://a16z.com/american-dynamism-50-2026/)); Founders Fund ([Anduril](https://siliconangle.com/2025/06/05/anduril-raises-2-5b-funding-finance-manufacturing-initiatives/), [Hadrian](https://techcrunch.com/2025/07/17/hadrian-raises-260m-to-build-out-automated-factories-for-space-and-defense-parts)); Atomico ([Euronews](https://www.euronews.com/business/2025/11/19/europes-tech-at-crossroads-ai-defence-and-climate-tech-will-define-blocs-future-report)) | **Low**; capital-heavy |
| 8 | **AI rollups of services firms** (buy and transform) | GC ([TechCrunch](https://techcrunch.com/2025/09/28/the-ai-services-transformation-may-be-harder-than-vcs-think/)); Khosla (reported, [Finance Story](https://thefinancestory.com/vc-backing-ai-led-accounting-firm-rollups)); Elad Gil ("roll-up strategies", [TLDR](https://tldr.tech/founders/2025-07-23)); Thrive (reported, [Clearly Acquired](https://www.clearlyacquired.com/blog/thrive-capital-and-general-catalyst-roll-up-ai-platforms)) | **Low**; needs acquisition capital |
| 9 | **Agent infrastructure** (agent-native backends, agent payments, protocols, AI security) | a16z ([Part 1](https://a16z.com/newsletter/big-ideas-2026-part-1/), [crypto](https://a16zcrypto.com/posts/article/big-ideas-things-excited-about-crypto-2026/)); Sequoia (Buhler: protocols, identity, security, [Inference](https://inferencebysequoia.substack.com/p/ais-trillion-dollar-opportunity-sequoia)); Elad Gil (AI security); Greylock (AI app security) | **Medium**; developer-led, technical |

**More a16z evidence for the matrix, from pages read in full [VERIFIED]**
- Theme 1 (services as software) and theme 8 (rollups):
  - Joe Schmidt, "Romanticizing Inorganic Growth" (Big Ideas 2025): AI-powered, vertical-specific service startups in insurance, law, real estate and IT that partner with a small existing firm, then use better cash flows to acquire smaller players. — [a16z](https://a16z.com/big-ideas-in-tech-2025/)
  - Joe Schmidt, "Forward-deployed motions take AI to the 99%" (2026): system integrators, implementation firms and manufacturing. — [a16z Part 2](https://a16z.com/newsletter/big-ideas-2026-part-2/)
  - Angela Strange (2026): "the software market is eating labor". — [a16z Part 2](https://a16z.com/newsletter/big-ideas-2026-part-2/)
- Theme 3 (healthcare admin):
  - Julie Yoo, "Super Staffing for Healthcare" (2025): AI taps "labor budgets vs. IT budgets". — [a16z](https://a16z.com/big-ideas-in-tech-2025/)
  - BPO piece: healthcare RCM firms and insurance TPAs are named as vertical BPOs to unbundle. — [a16z](https://a16z.com/unbundling-the-bpo-how-ai-will-disrupt-outsourced-work/)
- Theme 5 (compliance and accounting):
  - Angela Strange, "When Regulation Becomes Code" (2025): compliance in banking, insurance and healthcare. — [a16z](https://a16z.com/big-ideas-in-tech-2025/)
  - Alex Immerman (2026): "finance and accounting are close behind" healthcare, legal and housing in reaching $100M+ ARR; Basis reconciles trial balances. — [a16z Part 1](https://a16z.com/newsletter/big-ideas-2026-part-1/)
- Theme 2 (voice):
  - Olivia Moore (2026): voice agents are past the "voice-as-a-wedge" point-solution stage. The next step is "entire workflows" and "full customer relationship cycles" for "SMBs to enterprises". — [a16z Part 2](https://a16z.com/newsletter/big-ideas-2026-part-2/)
  - The 2025 update names debt collection, insurance (front and back office), government and IT-help support as target categories. — [a16z](https://a16z.com/ai-voice-agents-2025-update/)
- Theme 6 (education):
  - Emily Bennett, AI-native university, and Joshua Lu, "The year of me" (AI tutors such as Alphaschool), both 2026. — [a16z Part 1](https://a16z.com/newsletter/big-ideas-2026-part-1/)
- New angle (selling business outcomes):
  - David Haber, "AI reinforces business models": AI that raises customers' revenue, e.g. case selection for contingency-fee law (Eve), not just cutting costs.
  - Santiago Rodriguez: outcome-based pricing; "the simplest sales pitch on ROI" wins.
  - Both point small teams toward outcome-priced products. — [a16z Part 2](https://a16z.com/newsletter/big-ideas-2026-part-2/); [a16z Part 1](https://a16z.com/newsletter/big-ideas-2026-part-1/)

**Caveats investors themselves raise on these theses**
- TechCrunch's report on AI services transformation: "may be harder than VCs think". — [TechCrunch 2025-09-28](https://techcrunch.com/2025/09/28/the-ai-services-transformation-may-be-harder-than-vcs-think/)
- In regulated professions a human must stand behind the autopilot's output. — [yellow3](https://www.yellow3.io/insights/the-autopilots-will-not-build-themselves) [secondary]
- 67% of outpatient providers using ambient scribes expect to switch vendors within 3 years, so incumbent lock-in is low in commoditized categories. — [Menlo Healthcare 2025](https://menlovc.com/perspective/2025-the-state-of-ai-in-healthcare/)
- Some legal AI markets already have leaders (Harvey). Fintech, accounting and AI security remain open. — [TechCrunch on Elad Gil](https://techcrunch.com/2025/11/03/elad-gil-on-which-ai-markets-have-winners-and-which-are-still-wide-open)
- NFX: voice AI wins first where volume is high and about 80% accuracy is acceptable. — [NFX](https://www.nfx.com/post/voice-ai-is-working)
- Example SMB service niches cited: AI bookkeeping for dentists, AI procurement for care homes. — [VCCafe 2026-05-06](https://vccafe.com/2026/05/06/ai-native-services-the-new-startup-playbook) [secondary]

### Inferences
- **Best fits for a small team selling to SMBs or professionals,** each combining several converging theses:
  - a vertical voice and phone agent for one offline SMB vertical (dental, veterinary, home services, clinics) that expands into booking and billing (themes 2+4);
  - an outcome-priced AI autopilot for one narrow outsourced service, such as bookkeeping and reconciliation for a single vertical, or insurance-brokerage back office (themes 1+5);
  - healthcare admin automation for small practices: phones, eligibility, prior auth, claims follow-up (themes 2+3).
- **Avoid as a small team:** frontier legal (has a leader), ambient scribes (crowded, high switching), rollups, defense and hardware.
- **MENA overlay:** regional investors publicly prioritize fintech, enterprise SaaS and AI, with healthtech at Sanabil, STV, Shorooq, Global Ventures and Hub71. A services-autopilot or vertical-AI company for Gulf SMBs (Arabic-language voice, VAT/ZATCA compliance, clinic admin) would sit at the overlap of the global consensus and regional mandates. This is my inference; it is not stated by any firm.

### Gaps
- None of the firms publishes quantitative SMB-specific willingness-to-pay data. The SMB-fit judgments above are inferences.
- No MENA firm publishes an explicit "request for startups" list. Their themes are inferred from sector tags and program descriptions.

---

## Q3. Data on which AI application categories have the fastest revenue growth

### Takeaway
Coding is by far the largest and fastest-scaling application category (Menlo: about $4B in 2025 rising to about $34B in 2026). Healthcare is the largest vertical, with about $1.4–1.5B in 2025 per Menlo, and ambient scribes are its breakout category. Within healthcare, admin and RCM beats clinical on revenue and ROI (Bessemer). Across categories, AI startups reach revenue milestones about 1.5x faster than SaaS (Stripe).

### Cited Findings

**Menlo Ventures, "2025: The State of Generative AI in the Enterprise"** (2025-12-09)
- Enterprise gen-AI spend was $37B in 2025, up from $11.5B in 2024 (about 3x): $19B to applications, $18B to infrastructure. 76% of solutions are bought rather than built (53% the prior year). — [Menlo](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/); [press release via Yahoo](https://finance.yahoo.com/news/menlo-ventures-2025-state-generative-123000623.html); [Menlo on X](https://x.com/MenloVentures/status/1999187235460252094)
- Departmental AI was $7.3B (4.1x YoY). Breakdown: coding about $4B (55%), IT $700M, marketing $660M, customer success $630M, design $490M, HR $370M. — [thekb.eu summary](https://www.thekb.eu/en/fiches/menlovc-state-generative-ai-enterprise-2025-12-09/) [secondary; check against the PDF](https://menlovc.com/wp-content/uploads/2025/12/menlo_ventures_enterprise_ai_report-2025-123125.pdf)
- Vertical AI was $3.5B (2.9x YoY). Breakdown: healthcare $1.5B (43%, tripled), legal $400M, finance $350M, education $300M. — [thekb.eu](https://www.thekb.eu/en/fiches/menlovc-state-generative-ai-enterprise-2025-12-09/) [secondary]
- Anthropic holds about 40% of the enterprise LLM API market against OpenAI's 27%. — [Menlo](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/)

**Menlo Ventures, "2026: The State of Enterprise AI"** (about 2026-11-04)
- Enterprise AI spend was $176.8B by Sept 2026, up 5.4x from a restated $33B for 2025. Applications rose from $19B to about $77B. Coding (about $34B) plus assistants and productivity (about $25B) make up 76% of app spend. Agents produce about 80% of OpenRouter tokens. Heavy users drove spend to 4.7x 2025 levels against a planned 1.9x. The share of enterprises paying for AI rose only from 55% to 65%. — [Menlo 2026](https://menlovc.com/perspective/2026-the-state-of-enterprise-ai/); [Yahoo press release](https://finance.yahoo.com/technology/ai/articles/menlo-ventures-2026-state-enterprise-140000395.html); [AI Bacon](https://aibacon.net/posts/menlo-ventures-2026-state-of-enterprise-ai-176-8b-spend-up-5-4x-agents-80-percent-of-openrouter-tokens-69-percent-to-three-labs-avg-enterprise-2-5x-plan-open-source-19-percent-tokens-4-percent-spend.html) [secondary]
- Note: the 2025 total is $37B in the 2025 report and $33B in the 2026 report (reclassified). — [FourWeekMBA](https://fourweekmba.com/ai-enterprise-ai-spend-hit-177b-up-5-4x-in-a-year-menlo-says/) [secondary]

**Menlo Ventures, "2025: The State of AI in Healthcare"** (2025-10-21)
- Healthcare AI spend was $1.4B in 2025, nearly triple the prior year. Healthcare adopts AI 2.2x faster than other industries. Startups capture 85% of that spend. Ambient scribes were $600M (+2.4x), healthcare AI's "first breakout category". 67% of scribe users expect to switch vendors within 3 years. A later Menlo chart reportedly shows scribes at $950M and total healthcare AI spend of $3.7B in 2026; this conflicts with the figures above. — [GlobeNewswire 2025-10-21](https://www.globenewswire.com/news-release/2025/10/21/3170253/0/en/Healthcare-Adopts-AI-2-2x-Faster-than-Other-Industries-Driving-Record-1-4B-in-AI-Spending.html); [Menlo](https://menlovc.com/perspective/2025-the-state-of-ai-in-healthcare/); [FourWeekMBA](https://fourweekmba.com/ai-healthcare-ai-spend-hits-3-7b-drug-discovery-up-28-6x/) [secondary]

**Bessemer (health)**
- Administrative AI beats clinical AI on revenue and growth. — [BVP State of Health AI 2026](https://www.bvp.com/atlas/state-of-health-ai-2026)
- RCM leads healthcare AI ROI at 4.0x (average 3.5x within about 12 months). — [BVP ROI Scorecard 2026](https://www.bvp.com/atlas/the-2026-healthcare-ai-roi-scorecard)

**Stripe**
- In the Feb 2025 annual letter (2024 data), the top 100 AI companies reached $5M annualized revenue in 24 months, against 37 months for top SaaS companies in 2018 (about 1.5x faster). Later Stripe research: median 11.5 months to $1M ARR, 4 months ahead of the fastest SaaS. — [Stripe "Indexing the AI economy" PDF](https://go.stripe.global/rs/072-MDK-283/images/Indexing_the_AI_economy_EN-GB.pdf); [Yahoo Finance](https://au.finance.yahoo.com/news/stripe-ceo-says-ai-startups-181500029.html)

**ICONIQ**
- "The Builder's Playbook" (2025, survey of 300 executives, April 2025): 47% of AI-native companies have reached critical scale and proven fit, against 13% of AI-enabled ones. About 80% of AI-native builders invest in agentic workflows. — [ICONIQ 2025](https://www.iconiq.com/growth/reports/2025-state-of-ai)
- "State of Software 2025": AI-native companies scale 2–3x faster. — [ICONIQ PDF](https://cdn.prod.website-files.com/65d0d38fc4ec8ce8a8921654/68f2b54dbc22502304ab812d_ICONIQ%20Analytics%20-%20State%20of%20Software%202025.pdf)
- 2026 "Builder's Economy": AI products went from 32% of revenue (2025) to a projected 42% (2026), heading to about 53% by 2027. — [ICONIQ 2026](https://www.iconiq.com/growth/reports/state-of-ai-2026); [SaaStr](https://www.saastr.com/the-builders-economy-10-metrics-from-iconiqs-newest-2026-state-of-ai-report/)

**a16z Top 100 Gen AI Consumer Apps**
- 5th edition (about Aug/Sep 2025): ChatGPT and Gemini lead. Web newcomers fell to 11 from 17. 22 of the top 50 mobile apps are Chinese. — [a16z](https://a16z.com/100-gen-ai-apps/); [Tech Brew 2025-09-11](https://www.techbrew.com/stories/2025/09/11/a16z-consumer-ai-list)
- 7th edition (2026): only 11 first-time entries, the fewest across seven lists. It adds paying-consumer data: few consumers pay, and spend is concentrated among power users. — [a16z news](https://www.a16z.news/p/top-100-consumer-ai-apps-seventh)

**Other**
- a16z (Alex Immerman, 2025-12-09): AI-native vertical companies in "healthcare, legal, and housing" reached $100M+ ARR "within a few years; finance and accounting are close behind." This is a qualitative ranking of vertical revenue momentum [VERIFIED]. — [a16z Big Ideas 2026 Part 1](https://a16z.com/newsletter/big-ideas-2026-part-1/)
- OECD: AI firms took 61% (USD 258.7B) of all VC (USD 427.1B) in 2025. — [OECD PDF](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/02/venture-capital-investments-in-artificial-intelligence-through-2025_3bcb227f/a13752f5-en.pdf)

### Inferences
- Coding has the highest growth in absolute dollars. Among verticals, healthcare is the largest and fastest-tripling, and within healthcare, admin/RCM and documentation are where revenue shows up first.
- Customer support and success (about $630M departmental) and the over-$100B CX BPO pool (a16z) suggest a large budget not yet converted to AI spend. This is consistent with the services-as-software convergence.
- Consumer AI is consolidating: new entrants keep shrinking and few consumers pay. That is a weaker signal for capital-light consumer plays than for B2B or SMB services.

### Gaps
- No public source in this session breaks out revenue growth for voice-agent, accounting-AI or insurance-AI categories specifically.
- The 6th edition of a16z's consumer list was not found.
- Exact figures in Menlo's departmental and vertical breakdowns come from a secondary summary because the Menlo PDF could not be fetched.
- Bessemer's "3x admin vs clinical" multiple is unverified (blog-sourced).
