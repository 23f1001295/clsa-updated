"""
SEC EDGAR API client for fetching company filings
"""
import requests
import time
from typing import List, Dict, Optional
from datetime import datetime
import xml.etree.ElementTree as ET


class EdgarClient:
    """Client for SEC EDGAR API"""
    
    BASE_URL = "https://www.sec.gov"
    USER_AGENT = "Equity Research Platform research@example.com"  # SEC requires user agent
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": self.USER_AGENT
        })
        self.rate_limit_delay = 0.1  # SEC rate limit: 10 requests/second
    
    def search_company(self, ticker: str) -> Optional[Dict]:
        """Search for company by ticker and get CIK"""
        try:
            # Use company tickers JSON endpoint
            url = f"{self.BASE_URL}/files/company_tickers.json"
            response = self.session.get(url)
            time.sleep(self.rate_limit_delay)
            
            if response.status_code == 200:
                companies = response.json()
                for entry in companies.values():
                    if entry.get("ticker", "").upper() == ticker.upper():
                        return {
                            "cik": str(entry["cik"]).zfill(10),
                            "ticker": entry["ticker"],
                            "title": entry["title"]
                        }
        except Exception as e:
            print(f"Error searching company: {e}")
        
        return None
    
    def get_filings(self, cik: str, form_type: str = "10-K", limit: int = 5) -> List[Dict]:
        """
        Get filings for a company by CIK.
        form_type: 10-K, 10-Q, 8-K, etc.
        """
        try:
            url = f"{self.BASE_URL}/cgi-bin/browse-edgar"
            params = {
                "action": "getcompany",
                "CIK": cik,
                "type": form_type,
                "count": limit
            }
            
            response = self.session.get(url, params=params)
            time.sleep(self.rate_limit_delay)
            
            if response.status_code == 200:
                # Parse HTML to extract filing links
                # In production, use BeautifulSoup for better parsing
                filings = self._parse_filings_html(response.text, form_type)
                return filings
        except Exception as e:
            print(f"Error fetching filings: {e}")
        
        return []
    
    def _parse_filings_html(self, html: str, form_type: str) -> List[Dict]:
        """Parse EDGAR HTML to extract filing information"""
        try:
            from bs4 import BeautifulSoup
        except ImportError:
            # Fallback if BeautifulSoup not available
            return []
        
        filings = []
        soup = BeautifulSoup(html, 'html.parser')
        
        # Find table with filings
        table = soup.find('table', {'class': 'tableFile2'})
        if not table:
            return filings
        
        rows = table.find_all('tr')[1:]  # Skip header
        
        for row in rows:
            cols = row.find_all('td')
            if len(cols) >= 4:
                filing_date = cols[3].text.strip()
                document_link = cols[2].find('a')
                if document_link:
                    href = document_link.get('href')
                    filing_url = f"{self.BASE_URL}{href}" if href.startswith('/') else href
                    
                    filings.append({
                        "form_type": form_type,
                        "filing_date": filing_date,
                        "url": filing_url,
                        "description": cols[1].text.strip() if len(cols) > 1 else ""
                    })
        
        return filings
    
    def get_filing_document_url(self, filing_url: str) -> Optional[str]:
        """
        Get the actual document URL from filing index page.
        Usually the first document link in the filing.
        """
        try:
            response = self.session.get(filing_url)
            time.sleep(self.rate_limit_delay)
            
            if response.status_code == 200:
                try:
                    from bs4 import BeautifulSoup
                except ImportError:
                    return None
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find document table
                table = soup.find('table', {'class': 'tableFile'})
                if table:
                    rows = table.find_all('tr')[1:]  # Skip header
                    for row in rows:
                        cols = row.find_all('td')
                        if len(cols) >= 3:
                            doc_link = cols[2].find('a')
                            if doc_link:
                                href = doc_link.get('href')
                                # Filter for PDF or HTML documents
                                if href and (href.endswith('.pdf') or href.endswith('.htm') or href.endswith('.html')):
                                    doc_url = f"{self.BASE_URL}{href}" if href.startswith('/') else href
                                    return doc_url
        except Exception as e:
            print(f"Error getting document URL: {e}")
        
        return None
    
    def download_filing(self, url: str, save_path: str) -> bool:
        """Download filing document to local path"""
        try:
            response = self.session.get(url, stream=True)
            time.sleep(self.rate_limit_delay)
            
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                return True
        except Exception as e:
            print(f"Error downloading filing: {e}")
        
        return False

