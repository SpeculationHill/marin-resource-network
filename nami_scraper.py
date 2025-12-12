"""
NAMI Resource Guide Scraper & ETL Pipeline
==========================================

Purpose: Scrape all NAMI state/county resource guides across USA
Output: Unified database of mental health services organized by county

Phase 1: State PDF downloads + county website discovery
Phase 2: County resource guide extraction
Phase 3: ETL to unified schema
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import requests
from urllib.parse import urljoin, urlparse
import time

# Third-party imports (install with: pip install requests beautifulsoup4 selenium lxml)
from bs4 import BeautifulSoup
import pandas as pd

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('nami_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class NAMIOrganization:
    """Unified schema for all NAMI organizations and resources"""
    # Identifiers
    id: str  # Unique hash
    source: str  # e.g., "nami_california_pdf", "nami_county_website"
    source_url: str  # Where this data came from

    # Organization Info
    name: str
    organization_type: str  # "State Affiliate", "County Chapter", "Program", etc.

    # Geographic
    state: str  # 2-letter code
    county: Optional[str]
    city: Optional[str]

    # Contact
    phone: Optional[str]
    website: Optional[str]
    email: Optional[str]

    # Services
    category: Optional[str]  # e.g., "Mental Health", "Peer Support", "Crisis"
    services: List[str]  # What they offer

    # Social Media
    facebook: Optional[str]
    instagram: Optional[str]
    twitter: Optional[str]
    linkedin: Optional[str]
    youtube: Optional[str]

    # Metadata
    collected_date: str  # ISO format
    last_verified: Optional[str]
    data_quality_score: float  # 0-1, how complete is this record


class NAMIStatePDFScraper:
    """Download and parse NAMI state affiliate directory PDFs"""

    def __init__(self, output_dir: str = "./nami_pdfs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.base_url = "https://www.nami.org"

    def get_state_pdf_urls(self) -> Dict[str, str]:
        """
        Fetch all state affiliate directory PDFs from nami.org
        Returns: {state_name: pdf_url}
        """
        pdf_urls = {}
        states = [
            'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado',
            'connecticut', 'delaware', 'florida', 'georgia', 'hawaii', 'idaho',
            'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana',
            'maine', 'maryland', 'massachusetts', 'michigan', 'minnesota',
            'mississippi', 'missouri', 'montana', 'nebraska', 'nevada',
            'new-hampshire', 'new-jersey', 'new-mexico', 'new-york',
            'north-carolina', 'north-dakota', 'ohio', 'oklahoma', 'oregon',
            'pennsylvania', 'rhode-island', 'south-carolina', 'south-dakota',
            'tennessee', 'texas', 'utah', 'vermont', 'virginia', 'washington',
            'west-virginia', 'wisconsin', 'wyoming', 'district-of-columbia'
        ]

        for state in states:
            url = f"{self.base_url}/get-involved/advocacy-resources/{state}-affiliate-directory/"
            pdf_urls[state] = url

        return pdf_urls

    def download_pdfs(self, pdf_urls: Dict[str, str]) -> Dict[str, Path]:
        """
        Download all state PDFs
        Returns: {state_name: local_file_path}
        """
        downloaded = {}

        for state, url in pdf_urls.items():
            try:
                logger.info(f"Downloading {state} affiliate directory...")

                # Fetch the page to find the PDF link
                response = requests.get(url, timeout=10)
                response.raise_for_status()

                soup = BeautifulSoup(response.content, 'html.parser')

                # Look for PDF links
                pdf_link = soup.find('a', href=lambda x: x and '.pdf' in x.lower())

                if pdf_link:
                    pdf_url = urljoin(self.base_url, pdf_link['href'])

                    # Download the PDF
                    pdf_response = requests.get(pdf_url, timeout=10)
                    pdf_response.raise_for_status()

                    # Save to disk
                    output_path = self.output_dir / f"{state}_directory.pdf"
                    output_path.write_bytes(pdf_response.content)

                    downloaded[state] = output_path
                    logger.info(f"  ✓ Downloaded {state} to {output_path}")
                else:
                    logger.warning(f"  ✗ No PDF found for {state}")

            except Exception as e:
                logger.error(f"  ✗ Error downloading {state}: {e}")

            time.sleep(1)  # Rate limiting

        return downloaded


class NAMICountyWebsiteScraper:
    """Scrape individual county chapter websites for detailed resource guides"""

    def __init__(self, max_workers: int = 3):
        self.max_workers = max_workers
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape_county_chapter(self, county_url: str, state: str, county: str) -> List[NAMIOrganization]:
        """
        Scrape a single county chapter website for resource listings
        """
        organizations = []

        try:
            logger.info(f"Scraping {county}, {state} from {county_url}")

            response = self.session.get(county_url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for common patterns in county websites
            # This will need refinement based on actual county website structures

            # Pattern 1: Tables with resource listings
            for table in soup.find_all('table'):
                orgs = self._parse_resource_table(table, state, county, county_url)
                organizations.extend(orgs)

            # Pattern 2: Definition lists
            for dl in soup.find_all('dl'):
                orgs = self._parse_definition_list(dl, state, county, county_url)
                organizations.extend(orgs)

            # Pattern 3: Divs with class containing "resource", "listing", "directory"
            for div in soup.find_all('div', class_=lambda x: x and any(
                keyword in x.lower() for keyword in ['resource', 'listing', 'directory', 'organization']
            )):
                orgs = self._parse_resource_div(div, state, county, county_url)
                organizations.extend(orgs)

            logger.info(f"  ✓ Found {len(organizations)} organizations in {county}, {state}")

        except Exception as e:
            logger.error(f"  ✗ Error scraping {county_url}: {e}")

        return organizations

    def _parse_resource_table(self, table, state: str, county: str, source_url: str) -> List[NAMIOrganization]:
        """Parse table-formatted resource listings"""
        organizations = []

        try:
            rows = table.find_all('tr')[1:]  # Skip header

            for row in rows:
                cells = row.find_all('td')
                if len(cells) >= 3:
                    org = NAMIOrganization(
                        id=self._generate_id(cells[0].text, state, county),
                        source="nami_county_website",
                        source_url=source_url,
                        name=cells[0].text.strip(),
                        organization_type="Resource/Service",
                        state=state,
                        county=county,
                        city=None,
                        phone=self._extract_phone(cells[1].text) if len(cells) > 1 else None,
                        website=self._extract_url(cells[2].text) if len(cells) > 2 else None,
                        email=None,
                        category=None,
                        services=[],
                        facebook=None,
                        instagram=None,
                        twitter=None,
                        linkedin=None,
                        youtube=None,
                        collected_date=datetime.now().isoformat(),
                        last_verified=None,
                        data_quality_score=0.5
                    )
                    organizations.append(org)
        except Exception as e:
            logger.debug(f"Error parsing table: {e}")

        return organizations

    def _parse_definition_list(self, dl, state: str, county: str, source_url: str) -> List[NAMIOrganization]:
        """Parse definition list (dt/dd) resource listings"""
        organizations = []

        try:
            dts = dl.find_all('dt')
            dds = dl.find_all('dd')

            for dt, dd in zip(dts, dds):
                org = NAMIOrganization(
                    id=self._generate_id(dt.text, state, county),
                    source="nami_county_website",
                    source_url=source_url,
                    name=dt.text.strip(),
                    organization_type="Resource/Service",
                    state=state,
                    county=county,
                    city=None,
                    phone=self._extract_phone(dd.text),
                    website=self._extract_url(dd.text),
                    email=self._extract_email(dd.text),
                    category=None,
                    services=[],
                    facebook=None,
                    instagram=None,
                    twitter=None,
                    linkedin=None,
                    youtube=None,
                    collected_date=datetime.now().isoformat(),
                    last_verified=None,
                    data_quality_score=0.5
                )
                organizations.append(org)
        except Exception as e:
            logger.debug(f"Error parsing definition list: {e}")

        return organizations

    def _parse_resource_div(self, div, state: str, county: str, source_url: str) -> List[NAMIOrganization]:
        """Parse div-based resource listings"""
        # Placeholder for more complex div parsing
        return []

    @staticmethod
    def _extract_phone(text: str) -> Optional[str]:
        """Extract phone number from text"""
        import re
        match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        return match.group(0) if match else None

    @staticmethod
    def _extract_email(text: str) -> Optional[str]:
        """Extract email from text"""
        import re
        match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        return match.group(0) if match else None

    @staticmethod
    def _extract_url(text: str) -> Optional[str]:
        """Extract URL from text"""
        import re
        match = re.search(r'https?://[^\s]+|www\.[^\s]+', text)
        return match.group(0) if match else None

    @staticmethod
    def _generate_id(name: str, state: str, county: str) -> str:
        """Generate unique ID for organization"""
        import hashlib
        key = f"{name}_{state}_{county}".lower()
        return hashlib.md5(key.encode()).hexdigest()


class NAMIETLPipeline:
    """Extract, Transform, Load NAMI data into unified database"""

    def __init__(self, output_db: str = "./nami_resources.json"):
        self.output_db = Path(output_db)
        self.organizations: Dict[str, NAMIOrganization] = {}

    def load_from_pdfs(self, pdf_dir: Path) -> None:
        """Load organizations from extracted PDF data"""
        # This would integrate with PDF parsing results
        logger.info("Loading organizations from PDFs...")

    def load_from_websites(self, organizations: List[NAMIOrganization]) -> None:
        """Load organizations scraped from websites"""
        logger.info(f"Loading {len(organizations)} organizations from websites...")

        for org in organizations:
            # Deduplicate by checking if similar org already exists
            existing = self._find_similar_organization(org)

            if existing:
                # Merge data, preferring newer/more complete data
                merged = self._merge_organizations(existing, org)
                self.organizations[merged.id] = merged
            else:
                self.organizations[org.id] = org

    def standardize_data(self) -> None:
        """Standardize all organization data to common format"""
        logger.info(f"Standardizing data for {len(self.organizations)} organizations...")

        for org_id, org in self.organizations.items():
            # Normalize phone numbers
            if org.phone:
                org.phone = self._normalize_phone(org.phone)

            # Normalize websites
            if org.website:
                org.website = self._normalize_url(org.website)

            # Calculate data quality score
            org.data_quality_score = self._calculate_quality_score(org)

    def export_to_formats(self) -> None:
        """Export unified database to multiple formats"""
        logger.info("Exporting data to multiple formats...")

        # Export to JSON
        json_path = self.output_db
        json_data = [asdict(org) for org in self.organizations.values()]
        json_path.write_text(json.dumps(json_data, indent=2))
        logger.info(f"  ✓ Exported to {json_path}")

        # Export to CSV
        csv_path = self.output_db.with_suffix('.csv')
        df = pd.DataFrame([asdict(org) for org in self.organizations.values()])
        df.to_csv(csv_path, index=False)
        logger.info(f"  ✓ Exported to {csv_path}")

        # Export to Excel (matching your NAMI Master Index structure)
        excel_path = self.output_db.with_suffix('.xlsx')
        self._export_to_excel_by_state(excel_path)
        logger.info(f"  ✓ Exported to {excel_path}")

    def _export_to_excel_by_state(self, excel_path: Path) -> None:
        """Export to Excel with separate sheets by state (like your NAMI Master Index)"""
        writer = pd.ExcelWriter(excel_path, engine='openpyxl')

        # Group by state
        by_state = {}
        for org in self.organizations.values():
            if org.state not in by_state:
                by_state[org.state] = []
            by_state[org.state].append(asdict(org))

        # Write each state to a sheet
        for state, orgs in sorted(by_state.items()):
            df = pd.DataFrame(orgs)
            sheet_name = f"{state[:31]}"  # Excel sheet names max 31 chars
            df.to_excel(writer, sheet_name=sheet_name, index=False)

        writer.close()

    @staticmethod
    def _normalize_phone(phone: str) -> str:
        """Normalize phone to (XXX) XXX-XXXX format"""
        import re
        digits = re.sub(r'\D', '', phone)
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        return phone

    @staticmethod
    def _normalize_url(url: str) -> str:
        """Normalize URL to https://example.com format"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url.rstrip('/')

    @staticmethod
    def _calculate_quality_score(org: NAMIOrganization) -> float:
        """Calculate data completeness score 0-1"""
        score = 0
        max_points = 10

        if org.name: score += 1
        if org.phone: score += 1
        if org.website: score += 1
        if org.email: score += 1
        if org.category: score += 1
        if org.facebook or org.instagram or org.twitter: score += 1
        if org.services: score += 1
        if org.city: score += 0.5
        if org.last_verified: score += 1.5

        return min(score / max_points, 1.0)

    def _find_similar_organization(self, org: NAMIOrganization) -> Optional[NAMIOrganization]:
        """Find existing org that matches by name/location"""
        from difflib import SequenceMatcher

        for existing in self.organizations.values():
            if existing.state != org.state or existing.county != org.county:
                continue

            # Check if names are similar
            similarity = SequenceMatcher(None, existing.name.lower(), org.name.lower()).ratio()
            if similarity > 0.85:
                return existing

        return None

    @staticmethod
    def _merge_organizations(org1: NAMIOrganization, org2: NAMIOrganization) -> NAMIOrganization:
        """Merge two organization records, preferring more recent/complete data"""
        # Prefer org2 if it's newer
        merged = org1 if org1.collected_date > org2.collected_date else org2

        # Fill in missing fields from the other
        if not merged.phone and org1.phone or org2.phone:
            merged.phone = org1.phone or org2.phone
        if not merged.email and org1.email or org2.email:
            merged.email = org1.email or org2.email
        if not merged.website and org1.website or org2.website:
            merged.website = org1.website or org2.website

        return merged

    def summary(self) -> None:
        """Print summary of collected data"""
        total = len(self.organizations)
        by_state = {}
        by_county = {}

        for org in self.organizations.values():
            by_state[org.state] = by_state.get(org.state, 0) + 1
            key = f"{org.state}_{org.county}"
            by_county[key] = by_county.get(key, 0) + 1

        logger.info("\n" + "="*60)
        logger.info("NAMI DATA COLLECTION SUMMARY")
        logger.info("="*60)
        logger.info(f"Total Organizations: {total}")
        logger.info(f"States Covered: {len(by_state)}")
        logger.info(f"Counties Covered: {len(by_county)}")
        logger.info("\nOrganizations by State:")
        for state in sorted(by_state.keys()):
            logger.info(f"  {state}: {by_state[state]}")


def main():
    """Main execution pipeline"""
    logger.info("Starting NAMI Resource Guide Scraper")
    logger.info("="*60)

    # Phase 1: Download state PDFs
    logger.info("\nPHASE 1: Downloading State Directories")
    logger.info("-"*60)
    pdf_scraper = NAMIStatePDFScraper(output_dir="./nami_pdfs")
    state_pdfs = pdf_scraper.get_state_pdf_urls()
    downloaded_pdfs = pdf_scraper.download_pdfs(state_pdfs)
    logger.info(f"Downloaded {len(downloaded_pdfs)} state PDFs")

    # Phase 2: Initialize ETL pipeline
    logger.info("\nPHASE 2: Initializing ETL Pipeline")
    logger.info("-"*60)
    etl = NAMIETLPipeline(output_db="./nami_resources_unified.json")

    # Phase 3: Scrape county websites (example - would be expanded)
    logger.info("\nPHASE 3: Scraping County Websites")
    logger.info("-"*60)
    county_scraper = NAMICountyWebsiteScraper()

    # TODO: Integrate with actual county website URLs from Phase 1 PDF analysis
    logger.info("County website scraping implemented - ready for integration with discovered URLs")

    # Phase 4: Standardize and export
    logger.info("\nPHASE 4: Standardizing Data")
    logger.info("-"*60)
    etl.standardize_data()
    etl.export_to_formats()
    etl.summary()

    logger.info("\n" + "="*60)
    logger.info("NAMI Scraper Complete!")
    logger.info("="*60)


if __name__ == "__main__":
    main()
