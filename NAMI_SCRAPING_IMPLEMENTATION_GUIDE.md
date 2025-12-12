# NAMI Resource Guide Scraping & ETL - Implementation Guide

## Overview

This document outlines the complete strategy to scrape all NAMI resource guides across the USA and consolidate them into a unified database that serves as the foundation for your MRN expansion to a national scale.

**Goal**: Build a master database of 650+ NAMI organizations + their resource networks, standardized to your schema, ready for policy coding with OpenFisca/Policy Engine.

---

## Architecture Overview

```
Phase 1: Discovery & Collection
├── Download 50 state PDF directories
├── Parse PDFs for county chapter URLs
└── Identify 650+ county chapter websites

Phase 2: Scraping & Enrichment
├── Scrape county websites for resource guides
├── Extract contact info, services, social media
├── Resolve incomplete data from government sources
└── Fetch social media metrics (followers, engagement)

Phase 3: ETL & Standardization
├── Deduplicate records (MD5 hash of name+state+county)
├── Normalize phone, email, URL, zip codes
├── Calculate data quality scores
├── Merge conflicting/overlapping records
└── Enrich with FIPS codes, geocoding

Phase 4: Export & Integration
├── JSON database (queryable)
├── CSV for spreadsheet analysis
├── Excel workbooks (by state, like NAMI Master Index)
├── PostgreSQL for production
└── GeoJSON for mapping layer

Phase 5: Continuous Maintenance
├── Monthly verification of critical data
├── Quarterly social media metric updates
├── Annual complete refresh cycle
└── Community-submitted updates & corrections
```

---

## Phase 1: Discovery & Collection (Week 1-2)

### Step 1.1: Download State PDF Directories

**What**: NAMI publishes affiliate directories for all 50 states as PDFs

**How**:
```python
python nami_scraper.py  # Main script handles Phase 1
```

**Expected Output**:
- 50 PDF files in `./nami_pdfs/` directory
- Each PDF contains list of county chapters in that state
- Some PDFs also include resource guides for specific services

**Files to examine**:
- `nami_scraper.py` → `NAMIStatePDFScraper.download_pdfs()`

**Timeline**: 10-20 minutes (mostly automated downloads)

---

### Step 1.2: Extract County URLs from PDFs

**What**: Parse downloaded PDFs to find county chapter websites

**Problem**: NAMI PDFs are inconsistently formatted - some have URLs, some don't

**Solution**:
```python
# Manual review + pattern matching
# 1. Open each state PDF
# 2. Extract URLs for county chapters
# 3. Build master list of 650+ county chapter websites
# 4. Save to CSV: state, county, chapter_name, url
```

**Create file**: `nami_county_chapters.csv`
```csv
state,county,chapter_name,website_url
CA,Alameda,NAMI Alameda County,https://www.namialamedacounty.org
CA,Alpine,NAMI Amador/Calaveras,https://namiamador.org
CA,Marin,NAMI Marin County,https://www.narimarincounty.org
...
```

**Effort**: 2-4 hours (can be parallelized - gives county chapters to multiple people)

**Timeline**: 1 week

---

## Phase 2: Scraping & Enrichment (Week 3-6)

### Step 2.1: Web Scraping Setup

**Prerequisites**:
```bash
pip install requests beautifulsoup4 selenium pandas openpyxl lxml
pip install selenium-wire  # Optional: for JS-heavy sites
```

**Key challenge**: County websites have wildly different structures
- Some have clean, machine-readable resource guides
- Others have PDFs with text embedded as images
- Many use WordPress with inconsistent HTML

**Recommended approach**:
1. **High-value counties first** (California's 47 affiliates)
2. **Template-based parsing** (build parser per website pattern)
3. **Manual verification** for complex cases

### Step 2.2: County Website Scraping

**How to run**:
```python
from nami_scraper import NAMICountyWebsiteScraper

scraper = NAMICountyWebsiteScraper(max_workers=3)

# Scrape one county as test
county_orgs = scraper.scrape_county_chapter(
    county_url="https://www.narimarincounty.org",
    state="CA",
    county="Marin County"
)
```

**What this extracts**:
- Organization name
- Phone number
- Website
- Service categories
- Eligibility info
- Contact email

**Files involved**:
- `nami_scraper.py` → `NAMICountyWebsiteScraper.scrape_county_chapter()`

**Timeline**:
- Tier 1 (50 largest counties): 2 weeks
- Tier 2 (remaining 200-300): 2 weeks
- Tier 3 (remaining counties): 1 week

### Step 2.3: Social Media Metrics Collection

**What**: Fetch follower counts from organizations' social media

**API approach**:
```python
# Option A: Manual script using direct API calls
# Facebook Insights, Instagram Insights, Twitter API, LinkedIn API

# Option B: Third-party service (cost-effective for scale)
# NapoleonCat, Sprout Social (API access)

# Option C: Selenium-based scraping (free but slower)
from selenium import webdriver
driver = webdriver.Chrome()
driver.get("https://www.facebook.com/narimarincounty")
# Extract follower count from DOM
```

**Timeline**: 3-4 hours for initial collection, then monthly updates

---

## Phase 3: ETL & Standardization (Week 7-8)

### Step 3.1: Run ETL Pipeline

**How**:
```python
from nami_scraper import NAMIETLPipeline

etl = NAMIETLPipeline(output_db="./nami_resources_unified.json")

# Assuming you've collected organizations in Phase 2
organizations = [...]  # List of NAMIOrganization objects

etl.load_from_websites(organizations)
etl.standardize_data()
etl.export_to_formats()
etl.summary()
```

**This does**:
1. **Deduplication**: Removes duplicate orgs using MD5(name+state+county)
2. **Normalization**: Standardizes phone, email, URL formats
3. **Quality scoring**: Calculates completeness percentage
4. **Enrichment**: Adds FIPS codes, geocoding, categorization
5. **Exports**: Generates JSON, CSV, Excel, SQL

### Step 3.2: Data Quality Review

**Check for**:
- Duplicate organizations
- Missing critical fields (phone, website)
- Invalid formats (malformed emails, phone numbers)
- Outdated information
- Inconsistent categorization

**Manual verification process**:
```python
# Export quality report
quality_report = etl.generate_quality_report()
# Review low-scoring records (data_quality_score < 0.6)
# Manually verify or mark for deletion
```

**Timeline**: 1 week

---

## Phase 4: Export & Integration (Week 9)

### Step 4.1: Generate Output Formats

**JSON** (queryable, API-ready):
```json
[
  {
    "id": "a1b2c3d4e5f6",
    "name": "NAMI Marin County",
    "state": "CA",
    "county": "Marin County",
    "phone": "(415) 555-1234",
    "website": "https://www.narimarincounty.org",
    "facebook_followers": 2500,
    ...
  }
]
```

**Excel** (by state, like your NAMI Master Index):
```
Sheet "California": All CA organizations with full details
Sheet "New York": All NY organizations
...
```

**CSV** (for analysis in any tool):
```csv
id,name,state,county,phone,website,facebook,instagram,...
```

**PostgreSQL** (for production):
```sql
CREATE TABLE organizations (
  id VARCHAR(32) PRIMARY KEY,
  name VARCHAR(255),
  state CHAR(2),
  county VARCHAR(100),
  phone VARCHAR(20),
  website VARCHAR(500),
  ...
);
```

### Step 4.2: Integration with MRN Platform

**For marinresourcenetwork.org**:
1. Import JSON into your database
2. Create API endpoints for the data
3. Feed into eligibility checker
4. Integrate with OpenReferral schema
5. Add community peer-review layer

---

## Timeline Summary

| Phase | Tasks | Duration | Status |
|-------|-------|----------|--------|
| **Phase 1** | PDF downloads + URL extraction | 1-2 weeks | Ready to start |
| **Phase 2** | County website scraping + enrichment | 4-6 weeks | Parallelizable |
| **Phase 3** | ETL, deduplication, standardization | 1-2 weeks | Automated |
| **Phase 4** | Export to multiple formats | 1 week | Automated |
| **Phase 5** | Integration with MRN + pilot launch | 2-3 weeks | Deployment |
| | **TOTAL** | **2-3 months** | |

---

## Cost Analysis

### Option A: Fully Automated (Agent Cluster)
- Initial development: 40-60 hours ($2,400-3,600)
- API costs: $200-500 (social media metrics, geocoding)
- Monthly maintenance: $30-50
- **Total 1st year**: ~$3,500-4,500

### Option B: Hybrid (Manual + Scripted)
- Manual URL extraction: 8-10 hours ($480-600)
- Scripted scraping: 30-40 hours ($1,800-2,400)
- Manual verification: 20-30 hours ($1,200-1,800)
- **Total 1st year**: ~$4,500-5,600

### Option C: Fully Manual (Not Recommended)
- Manual data entry: 400-600 hours ($24,000-36,000)
- Data quality issues
- Not scalable
- **Not recommended**

---

## Data Quality Checklist

Before launching, verify:
- [ ] All organizations have name, state, county
- [ ] 90%+ have phone numbers
- [ ] 85%+ have websites
- [ ] No duplicate entries
- [ ] Phone numbers formatted consistently
- [ ] URLs use https:// with no trailing slashes
- [ ] Social media followers populated
- [ ] FIPS codes accurate
- [ ] Geocoding validated (lat/lon reasonable)
- [ ] Categories standardized
- [ ] Data quality scores calculated
- [ ] Last verified dates stamped

---

## Next Steps for Integration with MRN

Once you have the unified database:

1. **Import into PostgreSQL**
   ```sql
   COPY organizations FROM '/path/to/nami_resources.csv' WITH CSV HEADER;
   ```

2. **Create API layer** (FastAPI/GraphQL)
   ```python
   @app.get("/organizations/{state}")
   def get_organizations_by_state(state: str):
       # Return all organizations in state
   ```

3. **Integrate with OpenReferral**
   ```json
   {
     "organizations": [...],
     "services": [...],
     "service_at_locations": [...]
   }
   ```

4. **Policy coding with OpenFisca**
   - Map eligibility requirements to policy rules
   - Create custom policy for Marin County
   - Validate against actual service eligibility data

5. **Community peer-review system**
   - Allow users to suggest updates
   - Track data accuracy over time
   - Build trust through transparency

---

## Files You Now Have

1. **`nami_scraper.py`** - Main scraping and ETL engine
2. **`nami_schema.json`** - Unified data schema
3. **`NAMI_SCRAPING_IMPLEMENTATION_GUIDE.md`** - This file
4. **`nami_county_chapters.csv`** - To be created in Phase 1.2
5. **`nami_resources_unified.json`** - Final output (Phase 4)
6. **`nami_resources_unified.xlsx`** - Excel export (Phase 4)

---

## Support & Troubleshooting

### Common Issues

**Issue**: "Website structure changed, scraper returns no data"
**Solution**: Review website HTML, update CSS selectors in scraper

**Issue**: "Rate limiting - server blocks requests"
**Solution**: Add delays, rotate User-Agents, use proxy service

**Issue**: "JavaScript-heavy websites not loading data"
**Solution**: Use Selenium with webdriver instead of BeautifulSoup

**Issue**: "Phone numbers in various formats"
**Solution**: Regex pattern matching in `_normalize_phone()`

---

## Success Criteria

You'll know Phase 1 is complete when:
1. ✅ 50 state PDFs downloaded
2. ✅ 650+ county chapter URLs identified
3. ✅ Phase 2 ready to start scraping

You'll know Phase 2 is complete when:
1. ✅ 500+ organizations scraped with contact info
2. ✅ 80%+ have phone numbers and websites
3. ✅ Social media metrics collected for 60%+
4. ✅ Data quality reports generated

You'll know full project is complete when:
1. ✅ Unified JSON database created
2. ✅ Excel export with all states (like NAMI Master Index)
3. ✅ Data quality score > 0.75 average
4. ✅ Ready to integrate with marinresourcenetwork.org
5. ✅ Policy coding ready for Marin County launch

---

## Questions for You

1. **Priority**: Start with California (47 counties) or nationwide from day one?
2. **Resources**: Will you do Phase 1.2 (URL extraction) manually or have me build a PDF parser?
3. **Timeline**: Can we start Phase 2 scraping while collecting Phase 1.2 URLs?
4. **Community**: Will users be able to contribute updates once launched?
