# NAMI Data Collection - Quick Start Checklist

## Before You Start

- [ ] Python 3.8+ installed
- [ ] Internet connection stable
- [ ] Disk space: ~2-5 GB free (for PDFs + data)
- [ ] Time available: 30 minutes for Phase 1

---

## Phase 1: Download State PDFs (30 minutes)

### Setup
```bash
# Navigate to your project directory
cd "C:\Users\Taylor Hill\Documents\Obsidian Vaults\GPT Data - Copy"

# Install required packages (one time)
pip install requests beautifulsoup4
```

### Execute
```bash
# Run the Phase 1 downloader
python phase1_download_state_pdfs.py
```

### Monitor
- Script will show progress: `[1/51] Processing AL...`
- Watch for success (✓), failures (✗), and warnings (⚠)
- Total runtime: ~5-10 minutes

### Verify Success
```bash
# Check downloads
dir nami_pdfs\
# Should show 50+ PDF files

# Check summary
type nami_pdfs\download_summary.json
```

---

## Phase 1.5: Extract County URLs (1-4 hours, manual)

### What to do
1. Open each PDF in `./nami_pdfs/` directory
2. Look for list of county chapters
3. Find website URLs for each county chapter
4. Create CSV file: `nami_county_chapters.csv`

### CSV Format
```
state,county,chapter_name,website_url
CA,Alameda County,NAMI Alameda County,https://www.namialamedacounty.org
CA,Alpine County,NAMI Amador/Calaveras,https://namiamador.org
...
```

### Tools
- Adobe Reader or similar for PDF viewing
- Excel or Google Sheets for CSV creation
- Find & Replace for URL standardization

### Effort
- California (47 counties): 2-3 hours
- All USA (650+ counties): 6-8 hours
- **Recommendation**: Start with California

### Where to Save
```
C:\Users\Taylor Hill\Documents\Obsidian Vaults\GPT Data - Copy\nami_county_chapters.csv
```

---

## Phase 2: Scrape County Websites (4-6 weeks, automated)

### When Ready
Once you have `nami_county_chapters.csv`

### Command
```bash
python nami_scraper.py
# or specific script (to be created)
python phase2_scrape_county_websites.py
```

### What Happens
- Reads county URLs from CSV
- Scrapes each website for organizations
- Extracts contact info, services, social media
- Saves results to database

### Timeline
- First 10 counties: 1-2 hours (to verify accuracy)
- All California: 1-2 weeks
- All USA: 4-6 weeks

### Expected Output
- Organizations with:
  - Name, phone, website
  - Services offered
  - Eligibility info
  - Social media profiles
  - Follower counts

---

## Phase 3: ETL & Standardization (1 week, automated)

### When Ready
After Phase 2 scraping complete

### Command
```bash
python nami_scraper.py --etl
```

### What Happens
- Deduplicates organizations
- Normalizes phone/email/URLs
- Calculates data quality scores
- Enriches with geocoding
- Generates reports

### Expected Output Files
- `nami_resources_unified.json` - Queryable database
- `nami_resources_unified.csv` - For Excel/analysis
- `nami_resources_unified.xlsx` - By state (like your NAMI Master Index)
- `nami_resources_unified.sql` - For PostgreSQL import

---

## Phase 4: Integration (1 week)

### Import to Your System
```bash
# For Excel
# Open: nami_resources_unified.xlsx

# For PostgreSQL
psql -U username -d database_name < nami_resources_unified.sql

# For JSON
# Use in your API/application
```

### Quality Check
- [ ] 90%+ have phone numbers
- [ ] 85%+ have websites
- [ ] No obvious duplicates
- [ ] Data looks reasonable

### Ready for Next Phase
- [ ] Upload to marinresourcenetwork.org
- [ ] Prepare for policy coding (OpenFisca)
- [ ] Plan county expansion

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'requests'"
```bash
pip install requests beautifulsoup4
```

### "Connection timeout"
- Check internet connection
- Try again later (might be server issue)
- Run with longer timeout: `python phase1_download_state_pdfs.py --timeout 30`

### "PDF not found for state X"
- Normal - some states may not have PDFs hosted
- Check state NAMI website manually
- Add to `states_need_manual_review.txt`

### "Scraper returns no data"
- County website might have changed
- Website might block automated requests
- May need to adjust CSS selectors
- Check log file: `scraper.log`

### "Data quality score too low"
- Organizations might have incomplete info online
- Plan manual verification for low-quality records
- Flag for community contribution feature

---

## File Reference

| File | Purpose | Status |
|------|---------|--------|
| `phase1_download_state_pdfs.py` | Download 50 state PDFs | ✅ Ready |
| `nami_scraper.py` | Main scraping engine | ✅ Ready |
| `nami_schema.json` | Data schema definition | ✅ Ready |
| `NAMI_SCRAPING_IMPLEMENTATION_GUIDE.md` | Detailed guide | ✅ Ready |
| `NAMI_PROJECT_SUMMARY.md` | Executive summary | ✅ Ready |
| `nami_county_chapters.csv` | County URLs (you create) | 📝 To create |
| `nami_pdfs/` | Downloaded state PDFs | 📂 Phase 1 output |
| `nami_resources_unified.json` | Final database | 💾 Phase 3 output |
| `nami_resources_unified.xlsx` | Excel export | 💾 Phase 3 output |

---

## Key Metrics to Track

### Phase 1 Success
- ✅ All 50 state PDFs downloaded
- ✅ Summary report generated

### Phase 1.5 Success
- ✅ 650+ county URLs extracted
- ✅ CSV file created and validated

### Phase 2 Success
- ✅ 500+ organizations scraped
- ✅ 80%+ have phone numbers
- ✅ 75%+ have websites
- ✅ Scraper logs show no major errors

### Phase 3 Success
- ✅ Zero duplicate organizations
- ✅ Data quality score > 0.75
- ✅ All formats exported
- ✅ Ready for integration

### Phase 4 Success
- ✅ Data imported to marinresourcenetwork.org
- ✅ API endpoints working
- ✅ Quality verified by spot-check
- ✅ Ready for policy coding

---

## Next Steps After Success

1. **Policy Coding (OpenFisca)**
   - Code Marin County service eligibility rules
   - Test against real data
   - Document policy logic

2. **Platform Launch**
   - Integrate with marinresourcenetwork.org
   - Add eligibility checker
   - Launch public beta

3. **County Expansion**
   - Repeat process for next county
   - Build on lessons learned
   - Accelerate timeline

4. **Community Features**
   - Allow user submissions
   - Peer review system
   - Accountability metrics

5. **National Scale**
   - Expand to all 58 CA counties
   - Then to other states
   - Eventually: all government services

---

## Questions to Answer Before Starting Phase 2

- [ ] California only or nationwide?
- [ ] Will users contribute updates?
- [ ] Hosting location (marinresourcenetwork.org)?
- [ ] Timeline for policy coding (OpenFisca)?
- [ ] Resources available (budget, team, time)?

---

## Contact & Support

If you hit issues:
1. Check `scraper.log` for error messages
2. Review `NAMI_SCRAPING_IMPLEMENTATION_GUIDE.md` for detailed steps
3. Verify prerequisites are installed
4. Try specific phase in isolation

---

## You're Ready to Start! 🚀

```bash
python phase1_download_state_pdfs.py
```

That's it. Everything else flows from there.

Good luck! You're about to build the largest accountability platform for government-subsidized services. This is just the beginning.
