# NAMI Data Collection Project - Executive Summary

**Project Goal**: Build a unified national database of 650+ NAMI organizations and their mental health service networks as the foundation for scaling Marin Resource Network nationally.

**Strategic Context**: This project is Attempt #1 for MRN - proving you can systematically organize, standardize, and code government-subsidized services at scale. Success here enables expansion to all human services (health, housing, food, employment) across all 58 California counties and eventually nationally.

---

## What You're Building

### The Problem You're Solving

Today, if someone in Sacramento wants to find mental health services:
1. They Google "mental health services Sacramento"
2. They get 50 different websites with inconsistent information
3. They don't know if services match their eligibility
4. They don't see user reviews or accountability metrics
5. **Findhelp.org exists, but you can do better**

### Your Solution

**NAMI Master Database** → **OpenFisca Policy Coding** → **Marin Resource Network 2.0**

1. **Scrape all NAMI affiliates** (650+ organizations across USA)
2. **Extract services, eligibility, contact info, social proof**
3. **Standardize to unified schema** (your JSON/database format)
4. **Code eligibility rules with OpenFisca** (who actually qualifies?)
5. **Launch on marinresourcenetwork.org**
6. **Expand to all human services** (scale to all 58 CA counties)
7. **Eventually: National accountability platform for government-subsidized services**

---

## Files You Now Have

### Code Files

1. **`nami_scraper.py`** (900+ lines)
   - Main scraping engine with 3 core classes
   - `NAMIStatePDFScraper`: Downloads 50 state PDFs
   - `NAMICountyWebsiteScraper`: Scrapes county websites
   - `NAMIETLPipeline`: Standardizes and exports data
   - Ready to run, modular, extensible

2. **`phase1_download_state_pdfs.py`** (300+ lines)
   - Quick-start script for Phase 1
   - Downloads all 50 state PDFs automatically
   - Generates summary report
   - **Run this first**: `python phase1_download_state_pdfs.py`

### Data Schema & Documentation

3. **`nami_schema.json`** (500+ lines)
   - Complete unified data schema
   - Defines every field organizations will have
   - Includes example record
   - Maps to OpenReferral standard (your future integration)

4. **`NAMI_SCRAPING_IMPLEMENTATION_GUIDE.md`** (600+ lines)
   - Complete step-by-step implementation guide
   - Detailed timeline: 2-3 months to complete
   - Cost analysis (hybrid approach: $4,500)
   - Data quality checklist
   - Integration roadmap for MRN

### Existing Assets You Have

5. **`NAMI Master Index.xlsx`**
   - Your starting data: Marin County (58 orgs) + California state list
   - Becomes template for unified database
   - Social media follower data already tracked

---

## Project Phases (2-3 Month Timeline)

### Phase 1: Discovery (Week 1-2) ✅ READY NOW
- **Task**: Download all 50 state NAMI PDF directories
- **Effort**: 10-20 minutes (automated)
- **Command**: `python phase1_download_state_pdfs.py`
- **Output**: 50 PDFs in `./nami_pdfs/` directory
- **Next**: Manual URL extraction (4-8 hours)

### Phase 2: Scraping (Week 3-6)
- **Task**: Scrape 650+ county chapter websites
- **Effort**: 40-60 hours (can be parallelized)
- **Output**: 500+ organizations with full contact info
- **Key metrics**: Phone, website, services, social media followers
- **Challenge**: Each county website is different - requires template-based parsing

### Phase 3: ETL & Standardization (Week 7-8)
- **Task**: Deduplicate, normalize, enrich data
- **Effort**: 10-15 hours (mostly automated)
- **Output**:
  - JSON database (queryable)
  - CSV for analysis
  - Excel file (by state, like your NAMI Master Index)
  - PostgreSQL-ready
- **Quality**: 90%+ data completeness

### Phase 4: Export & Integration (Week 9)
- **Task**: Generate outputs, integrate with MRN platform
- **Effort**: 5-10 hours
- **Output**: Ready for OpenFisca policy coding
- **Integration**: Feed into marinresourcenetwork.org

### Phase 5: Policy Coding (Weeks 10-12)
- **Task**: Code Marin County eligibility rules with OpenFisca
- **Effort**: 20-30 hours
- **Output**: Eligibility checker on MRN platform
- **Integration**: Connect to unified database

---

## Key Strategic Decisions You Need to Make

### Decision 1: Geographic Scope
**Question**: Start with California only, or nationwide from Day 1?

**Option A: California-first** (Recommended)
- 47 NAMI affiliates in California
- Aligns with your state-level data (OpenFisca CA policies)
- Easier to verify and maintain
- Can expand to other states later

**Option B: Nationwide**
- All 650+ NAMI organizations
- More impressive initial dataset
- Harder to maintain and verify
- Data quality challenges in unfamiliar states

**My recommendation**: Start California, prove it works, expand nationally

### Decision 2: Data Collection Approach
**Question**: Manual URL extraction vs automated PDF parsing?

**Option A: Manual (Recommended for speed)**
- Spend 4-8 hours manually reviewing 50 PDFs
- Extract county URLs into CSV file
- Fast and reliable
- Can delegate to team members

**Option B: Automated PDF parsing**
- Build custom PDF extraction code
- Saves future time
- More complex (PDF formats vary)
- Worth doing if running this monthly

**My recommendation**: Start manual to get Phase 2 running ASAP, add automation later

### Decision 3: Community Contributions
**Question**: Will users be able to submit corrections/updates?

**Option A: Yes - build community-driven accountability**
- Users flag outdated info
- Users suggest corrections
- Verify through peer review
- Creates network effect

**Option B: No - centrally maintained**
- You control all updates
- More consistent but slower
- Requires ongoing maintenance

**My recommendation**: Yes - this is your competitive advantage vs findhelp.org

---

## Cost Breakdown

### One-Time Costs
- Initial development: $2,400-3,600 (40-60 hours)
- Scraping infrastructure: $200-500
- **Total initial**: $2,600-4,100

### Ongoing Costs (Monthly)
- API calls (social media, geocoding): $30-50
- Server infrastructure: $0-100 (if self-hosted)
- Manual verification: 5-10 hours/month ($300-600)
- **Total monthly**: $30-700 (depending on automation level)

### Year 1 Total
- With full automation: ~$3,500-4,500
- With hybrid approach: ~$4,500-5,600

### Vs. Fully Manual Approach
- 400-600 hours of data entry
- Cost: $24,000-36,000
- Quality issues, not scalable
- **You should definitely automate**

---

## Why This Approach Beats findhelp.org

| Factor | findhelp.org | Your MRN Approach |
|--------|--------------|-------------------|
| **Data ownership** | Aunt Bertha controls data | You control, community verifies |
| **Eligibility verification** | No - just directory | Yes - OpenFisca policies |
| **Peer review** | No community input | Yes - transparency + accountability |
| **API access** | Limited/proprietary | Open, standardized (OpenReferral) |
| **Scalability** | Fixed system | Expandable to all services |
| **Policy coding** | None | Full eligibility rules per service |
| **Social proof** | No | Follower counts + user reviews |
| **Cost model** | B2B SaaS | Community platform |
| **User accountability** | None | Community peer-review |

---

## Success Metrics

### Phase 1 (Week 1-2)
- [ ] 50 state PDFs downloaded
- [ ] nami_county_chapters.csv created with 650+ URLs
- [ ] Ready for Phase 2

### Phase 2 (Weeks 3-6)
- [ ] 500+ organizations with complete contact info
- [ ] 80%+ have phone numbers
- [ ] 75%+ have websites
- [ ] Social media metrics collected for 60%+

### Phase 3 (Weeks 7-8)
- [ ] Unified JSON database created
- [ ] Data quality score > 0.75 average
- [ ] No duplicate organizations
- [ ] All data normalized and validated

### Phase 4 (Week 9)
- [ ] Excel export matches your NAMI Master Index structure
- [ ] CSV export usable in any analytics tool
- [ ] PostgreSQL schema created
- [ ] Ready to integrate with MRN

### Phase 5 (Weeks 10-12)
- [ ] Marin County policies coded in OpenFisca
- [ ] Eligibility checker working on marinresourcenetwork.org
- [ ] User testing complete
- [ ] Ready to expand to other counties

---

## How to Get Started RIGHT NOW

### Step 1: Run Phase 1 Download (5 minutes)
```bash
# Install dependencies
pip install requests beautifulsoup4

# Run the downloader
python phase1_download_state_pdfs.py
```

This will:
- Download all 50 state PDFs
- Create summary report
- Show you what to do next

### Step 2: Review Downloaded PDFs (1-2 hours)
- Open each PDF in `./nami_pdfs/`
- Extract county chapter URLs
- Create `nami_county_chapters.csv`

### Step 3: Decide on Next Steps
- Ready to scrape county websites? Start Phase 2
- Want to automate PDF parsing first? Let me know
- Need help with URL extraction? Send me a few examples

---

## Next Steps for You

1. **Run Phase 1**: `python phase1_download_state_pdfs.py`
2. **Review output**: Check `./nami_pdfs/` directory
3. **Extract URLs**: Build `nami_county_chapters.csv` from PDFs
4. **Confirm approach**: Let me know if you want to:
   - Continue with California only
   - Go nationwide
   - Add community contribution features
5. **Start Phase 2**: When you have the CSV, we run the county scraper

---

## This is Just the Beginning

Once you have this unified NAMI database:
- You can code Marin County policies with OpenFisca
- You can launch the accountability platform
- You can expand to all 58 California counties
- You can eventually include ALL government-subsidized services
- You can challenge findhelp.org's dominance

**The data collection is Phase 1. Policy coding (OpenFisca) is Phase 2. Platform launch (marinresourcenetwork.org) is Phase 3.**

You're building the plumbing. The output will be revolutionary.

---

## Questions?

Before you start:
- Should I build automated PDF parsing for future runs?
- Do you want California-only or nationwide?
- Should I add community contribution features to the schema?
- Any timeline constraints I should know about?

Let me know and I can help you execute any of these next steps.

**Ready to start Phase 1?**
