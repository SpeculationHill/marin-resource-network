#!/usr/bin/env python
"""
PHASE 1 QUICK START: Download All NAMI State PDF Directories

Run this to begin collecting NAMI affiliate data:
    python phase1_download_state_pdfs.py

This will:
1. Download all 50 state PDF directories from nami.org
2. Save to ./nami_pdfs/ directory
3. Create a summary report of what was downloaded
4. Identify which states have complete data vs need manual review
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime
import requests
from urllib.parse import urljoin, urlparse
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('phase1_download.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Phase1StatePDFDownloader:
    """Download all NAMI state affiliate directory PDFs"""

    def __init__(self, output_dir: str = "./nami_pdfs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.base_url = "https://www.nami.org"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.download_summary = {
            'successful': [],
            'failed': [],
            'not_found': [],
            'download_count': 0,
            'total_size_mb': 0
        }

    def get_state_directory_urls(self) -> Dict[str, str]:
        """
        Map all 50 states + DC to NAMI affiliate directory page URLs

        Returns: {state_abbreviation: directory_url}
        """
        states = {
            'AL': 'alabama',
            'AK': 'alaska',
            'AZ': 'arizona',
            'AR': 'arkansas',
            'CA': 'california',
            'CO': 'colorado',
            'CT': 'connecticut',
            'DE': 'delaware',
            'FL': 'florida',
            'GA': 'georgia',
            'HI': 'hawaii',
            'ID': 'idaho',
            'IL': 'illinois',
            'IN': 'indiana',
            'IA': 'iowa',
            'KS': 'kansas',
            'KY': 'kentucky',
            'LA': 'louisiana',
            'ME': 'maine',
            'MD': 'maryland',
            'MA': 'massachusetts',
            'MI': 'michigan',
            'MN': 'minnesota',
            'MS': 'mississippi',
            'MO': 'missouri',
            'MT': 'montana',
            'NE': 'nebraska',
            'NV': 'nevada',
            'NH': 'new-hampshire',
            'NJ': 'new-jersey',
            'NM': 'new-mexico',
            'NY': 'new-york',
            'NC': 'north-carolina',
            'ND': 'north-dakota',
            'OH': 'ohio',
            'OK': 'oklahoma',
            'OR': 'oregon',
            'PA': 'pennsylvania',
            'RI': 'rhode-island',
            'SC': 'south-carolina',
            'SD': 'south-dakota',
            'TN': 'tennessee',
            'TX': 'texas',
            'UT': 'utah',
            'VT': 'vermont',
            'VA': 'virginia',
            'WA': 'washington',
            'WV': 'west-virginia',
            'WI': 'wisconsin',
            'WY': 'wyoming',
            'DC': 'district-of-columbia'
        }

        urls = {}
        for state_code, state_name in states.items():
            url = f"{self.base_url}/get-involved/advocacy-resources/{state_name}-affiliate-directory/"
            urls[state_code] = url

        return urls

    def download_all_pdfs(self) -> None:
        """Download all 50 state PDFs with progress tracking"""
        urls = self.get_state_directory_urls()

        logger.info(f"\n{'='*60}")
        logger.info(f"PHASE 1: Downloading NAMI State PDF Directories")
        logger.info(f"{'='*60}")
        logger.info(f"Total states to process: {len(urls)}\n")

        for i, (state_code, directory_url) in enumerate(urls.items(), 1):
            logger.info(f"[{i}/{len(urls)}] Processing {state_code}...")
            self._download_state_pdf(state_code, directory_url)
            time.sleep(0.5)  # Rate limiting

        self._print_summary()

    def _download_state_pdf(self, state_code: str, directory_url: str) -> None:
        """Download PDF for a single state"""
        try:
            # Fetch the directory page
            response = self.session.get(directory_url, timeout=10)
            response.raise_for_status()

            # Parse to find PDF link
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for PDF links
            pdf_link = soup.find('a', href=lambda x: x and '.pdf' in x.lower())

            if pdf_link:
                pdf_url = urljoin(self.base_url, pdf_link['href'])
                self._download_pdf_file(state_code, pdf_url)
            else:
                logger.warning(f"  ⚠ No PDF link found on directory page")
                self.download_summary['not_found'].append(state_code)

        except Exception as e:
            logger.error(f"  ✗ Error accessing directory: {e}")
            self.download_summary['failed'].append((state_code, str(e)))

    def _download_pdf_file(self, state_code: str, pdf_url: str) -> None:
        """Download the actual PDF file"""
        try:
            logger.info(f"  → Downloading PDF from {urlparse(pdf_url).netloc}")

            response = self.session.get(pdf_url, timeout=15)
            response.raise_for_status()

            # Save to disk
            filename = f"{state_code}_NAMI_Affiliate_Directory.pdf"
            filepath = self.output_dir / filename

            filepath.write_bytes(response.content)

            file_size_mb = filepath.stat().st_size / (1024 * 1024)
            self.download_summary['successful'].append((state_code, file_size_mb))
            self.download_summary['download_count'] += 1
            self.download_summary['total_size_mb'] += file_size_mb

            logger.info(f"  ✓ Downloaded {state_code}: {file_size_mb:.1f} MB → {filepath.name}")

        except Exception as e:
            logger.error(f"  ✗ Failed to download PDF: {e}")
            self.download_summary['failed'].append((state_code, str(e)))

    def _print_summary(self) -> None:
        """Print download summary and next steps"""
        logger.info(f"\n{'='*60}")
        logger.info(f"PHASE 1 SUMMARY")
        logger.info(f"{'='*60}")

        logger.info(f"\n✓ Successfully downloaded: {len(self.download_summary['successful'])} states")
        logger.info(f"✗ Failed downloads: {len(self.download_summary['failed'])} states")
        logger.info(f"⚠ Not found (need review): {len(self.download_summary['not_found'])} states")
        logger.info(f"\nTotal data collected: {self.download_summary['total_size_mb']:.1f} MB")
        logger.info(f"Output directory: {self.output_dir.absolute()}\n")

        if self.download_summary['successful']:
            logger.info("Successfully downloaded states:")
            for state, size in sorted(self.download_summary['successful']):
                logger.info(f"  ✓ {state}: {size:.1f} MB")

        if self.download_summary['failed']:
            logger.info("\nFailed downloads (may need manual intervention):")
            for state, error in self.download_summary['failed']:
                logger.info(f"  ✗ {state}: {error}")

        if self.download_summary['not_found']:
            logger.info("\nNo PDF found (check if directory structure changed):")
            for state in self.download_summary['not_found']:
                logger.info(f"  ⚠ {state}")

        # Save summary to JSON
        self._save_summary_json()

        logger.info(f"\n{'='*60}")
        logger.info("NEXT STEPS FOR PHASE 1.2:")
        logger.info(f"{'='*60}")
        logger.info("""
1. Review downloaded PDFs in ./nami_pdfs/ directory
2. For each state PDF, extract:
   - County chapter names
   - County chapter websites
   - County chapter phone numbers

3. Create nami_county_chapters.csv with:
   state | county | chapter_name | website_url

   Example:
   CA | Alameda County | NAMI Alameda County | https://www.namialamedacounty.org
   CA | Alpine County | NAMI Amador/Calaveras | https://namiamador.org

4. Once you have nami_county_chapters.csv:
   - Move to Phase 2: County website scraping
   - Run: python phase2_scrape_county_websites.py
        """)

    def _save_summary_json(self) -> None:
        """Save download summary to JSON file"""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'successful_downloads': len(self.download_summary['successful']),
            'failed_downloads': len(self.download_summary['failed']),
            'not_found': len(self.download_summary['not_found']),
            'total_size_mb': round(self.download_summary['total_size_mb'], 2),
            'states_downloaded': [state for state, _ in self.download_summary['successful']],
            'states_failed': [state for state, _ in self.download_summary['failed']],
            'states_not_found': self.download_summary['not_found'],
            'output_directory': str(self.output_dir.absolute()),
        }

        json_file = self.output_dir / "download_summary.json"
        json_file.write_text(json.dumps(summary, indent=2))
        logger.info(f"\nSummary saved to: {json_file}")


def main():
    """Main entry point"""
    downloader = Phase1StatePDFDownloader(output_dir="./nami_pdfs")
    downloader.download_all_pdfs()


if __name__ == "__main__":
    # Ensure BeautifulSoup is available
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        print("Installing required packages...")
        os.system("pip install beautifulsoup4")

    main()
