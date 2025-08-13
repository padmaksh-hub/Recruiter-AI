import requests
import time
import random
from typing import List, Dict, Optional
from urllib.parse import quote_plus, urlparse
import re
from bs4 import BeautifulSoup
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GoogleDorker:
    """Class for performing Google dorking searches to find LinkedIn profiles"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = "https://www.google.com/search"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def create_dork_query(self, 
                         keywords: List[str], 
                         location: Optional[str] = None,
                         company: Optional[str] = None,
                         school: Optional[str] = None,
                         skills: Optional[List[str]] = None) -> str:
        """Create a Google dork query for LinkedIn profiles"""
        
        # Base LinkedIn site restriction
        query_parts = ['site:linkedin.com/in/']
        
        # Add keywords
        if keywords:
            query_parts.extend(keywords)
        
        # Add location if specified
        if location:
            query_parts.append(f'"{location}"')
        
        # Add company if specified
        if company:
            query_parts.append(f'"{company}"')
        
        # Add school if specified
        if school:
            query_parts.append(f'"{school}"')
        
        # Add skills if specified
        if skills:
            for skill in skills:
                query_parts.append(f'"{skill}"')
        
        return ' '.join(query_parts)
    
    def search_linkedin_profiles(self, 
                                query: str, 
                                max_results: int = 10) -> List[Dict]:
        """Search for LinkedIn profiles using Google dorking"""
        
        try:
            # Encode the query
            encoded_query = quote_plus(query)
            url = f"{self.base_url}?q={encoded_query}&num={max_results}"
            
            # Make the request
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            # Parse the response
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract LinkedIn profile URLs
            profiles = []
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link['href']
                if 'linkedin.com/in/' in href:
                    # Extract the profile URL
                    profile_url = self._extract_linkedin_url(href)
                    if profile_url:
                        profile_name = link.get_text().strip()
                        profiles.append({
                            'name': profile_name,
                            'url': profile_url,
                            'snippet': self._get_snippet(link)
                        })
            
            # Remove duplicates
            unique_profiles = []
            seen_urls = set()
            for profile in profiles:
                if profile['url'] not in seen_urls:
                    unique_profiles.append(profile)
                    seen_urls.add(profile['url'])
            
            logger.info(f"Found {len(unique_profiles)} unique LinkedIn profiles")
            return unique_profiles[:max_results]
            
        except Exception as e:
            logger.error(f"Error searching LinkedIn profiles: {e}")
            return []
    
    def _extract_linkedin_url(self, href: str) -> Optional[str]:
        """Extract LinkedIn profile URL from Google search result"""
        # Google search results have URLs like: /url?q=https://linkedin.com/in/username&sa=...
        if '/url?q=' in href:
            match = re.search(r'/url\?q=([^&]+)', href)
            if match:
                url = match.group(1)
                if 'linkedin.com/in/' in url:
                    return url
        elif 'linkedin.com/in/' in href:
            return href
        return None
    
    def _get_snippet(self, link_element) -> str:
        """Get the snippet text for a search result"""
        # Find the parent div that contains the snippet
        parent = link_element.find_parent('div')
        if parent:
            # Look for the snippet text
            snippet_div = parent.find('div', {'class': 'VwiC3b'})
            if snippet_div:
                return snippet_div.get_text().strip()
        return ""


class LinkedInScraper:
    """Class for scraping LinkedIn profile information"""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
        self.setup_driver()
    
    def setup_driver(self):
        """Set up the Chrome WebDriver"""
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
            
            self.driver = webdriver.Chrome(options=chrome_options)
            logger.info("Chrome WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Error setting up Chrome WebDriver: {e}")
            self.driver = None
    
    def scrape_profile(self, profile_url: str) -> Optional[Dict]:
        """Scrape a LinkedIn profile for information"""
        
        if not self.driver:
            logger.error("WebDriver not initialized")
            return None
        
        try:
            logger.info(f"Scraping profile: {profile_url}")
            self.driver.get(profile_url)
            
            # Wait for the page to load
            time.sleep(random.uniform(2, 4))
            
            # Extract profile information
            profile_data = {
                'url': profile_url,
                'name': self._extract_name(),
                'headline': self._extract_headline(),
                'location': self._extract_location(),
                'education': self._extract_education(),
                'experience': self._extract_experience(),
                'skills': self._extract_skills(),
                'summary': self._extract_summary()
            }
            
            logger.info(f"Successfully scraped profile for: {profile_data['name']}")
            return profile_data
            
        except Exception as e:
            logger.error(f"Error scraping profile {profile_url}: {e}")
            return None
    
    def _extract_name(self) -> str:
        """Extract the profile name"""
        try:
            name_element = self.driver.find_element(By.CSS_SELECTOR, 'h1.text-heading-xlarge')
            return name_element.text.strip()
        except NoSuchElementException:
            return "N/A"
    
    def _extract_headline(self) -> str:
        """Extract the profile headline"""
        try:
            headline_element = self.driver.find_element(By.CSS_SELECTOR, '.text-body-medium.break-words')
            return headline_element.text.strip()
        except NoSuchElementException:
            return "N/A"
    
    def _extract_location(self) -> str:
        """Extract the profile location"""
        try:
            location_element = self.driver.find_element(By.CSS_SELECTOR, '.text-body-small.inline.t-black--light.break-words')
            return location_element.text.strip()
        except NoSuchElementException:
            return "N/A"
    
    def _extract_education(self) -> List[Dict]:
        """Extract education information"""
        education = []
        try:
            # Navigate to education section
            education_section = self.driver.find_element(By.ID, 'education')
            education_items = education_section.find_elements(By.CSS_SELECTOR, '.pvs-list__item--line-separated')
            
            for item in education_items:
                try:
                    school = item.find_element(By.CSS_SELECTOR, '.pvs-entity__path-node').text.strip()
                    major = item.find_element(By.CSS_SELECTOR, '.pvs-entity__path-node + span').text.strip()
                    education.append({
                        'school': school,
                        'major': major
                    })
                except NoSuchElementException:
                    continue
                    
        except NoSuchElementException:
            pass
        
        return education
    
    def _extract_experience(self) -> List[Dict]:
        """Extract work experience information"""
        experience = []
        try:
            # Navigate to experience section
            experience_section = self.driver.find_element(By.ID, 'experience')
            experience_items = experience_section.find_elements(By.CSS_SELECTOR, '.pvs-list__item--line-separated')
            
            for item in experience_items:
                try:
                    title = item.find_element(By.CSS_SELECTOR, '.pvs-entity__path-node').text.strip()
                    company = item.find_element(By.CSS_SELECTOR, '.pvs-entity__path-node + span').text.strip()
                    duration = item.find_element(By.CSS_SELECTOR, '.pvs-entity__caption-wrapper').text.strip()
                    
                    experience.append({
                        'title': title,
                        'company': company,
                        'duration': duration
                    })
                except NoSuchElementException:
                    continue
                    
        except NoSuchElementException:
            pass
        
        return experience
    
    def _extract_skills(self) -> List[str]:
        """Extract skills information"""
        skills = []
        try:
            # Navigate to skills section
            skills_section = self.driver.find_element(By.ID, 'skills')
            skill_items = skills_section.find_elements(By.CSS_SELECTOR, '.pvs-list__item--line-separated')
            
            for item in skill_items:
                try:
                    skill = item.find_element(By.CSS_SELECTOR, '.pvs-entity__path-node').text.strip()
                    skills.append(skill)
                except NoSuchElementException:
                    continue
                    
        except NoSuchElementException:
            pass
        
        return skills
    
    def _extract_summary(self) -> str:
        """Extract profile summary"""
        try:
            summary_element = self.driver.find_element(By.CSS_SELECTOR, '.pv-shared-text-with-see-more')
            return summary_element.text.strip()
        except NoSuchElementException:
            return "N/A"
    
    def close(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")


class ProfileEnricher:
    """Class for enriching LinkedIn profile data with additional information"""
    
    def __init__(self):
        self.api_keys = {}
    
    def enrich_profile(self, profile_data: Dict) -> Dict:
        """Enrich profile data with additional information"""
        enriched_data = profile_data.copy()
        
        # Add extracted_at timestamp
        enriched_data['extracted_at'] = time.time()
        
        # Clean and standardize data
        enriched_data['name'] = self._clean_name(profile_data.get('name', ''))
        enriched_data['headline'] = self._clean_text(profile_data.get('headline', ''))
        enriched_data['location'] = self._clean_text(profile_data.get('location', ''))
        
        # Clean education data
        if 'education' in enriched_data:
            enriched_data['education'] = [
                self._clean_education_item(edu) for edu in enriched_data['education']
            ]
        
        # Clean experience data
        if 'experience' in enriched_data:
            enriched_data['experience'] = [
                self._clean_experience_item(exp) for exp in enriched_data['experience']
            ]
        
        # Clean skills data
        if 'skills' in enriched_data:
            enriched_data['skills'] = [
                self._clean_text(skill) for skill in enriched_data['skills']
            ]
        
        # Clean summary
        enriched_data['summary'] = self._clean_text(profile_data.get('summary', ''))
        
        return enriched_data
    
    def _clean_name(self, name: str) -> str:
        """Clean and standardize name"""
        return re.sub(r'[^\w\s]', '', name).strip()
    
    def _clean_text(self, text: str) -> str:
        """Clean and standardize text"""
        return re.sub(r'\s+', ' ', text).strip()
    
    def _clean_education_item(self, edu: Dict) -> Dict:
        """Clean education item"""
        cleaned = {}
        if 'school' in edu:
            cleaned['school'] = self._clean_text(edu['school'])
        if 'major' in edu:
            cleaned['major'] = self._clean_text(edu['major'])
        if 'degree' in edu:
            cleaned['degree'] = self._clean_text(edu['degree'])
        if 'year' in edu:
            cleaned['year'] = self._clean_text(edu['year'])
        return cleaned
    
    def _clean_experience_item(self, exp: Dict) -> Dict:
        """Clean experience item"""
        cleaned = {}
        if 'title' in exp:
            cleaned['title'] = self._clean_text(exp['title'])
        if 'company' in exp:
            cleaned['company'] = self._clean_text(exp['company'])
        if 'duration' in exp:
            cleaned['duration'] = self._clean_text(exp['duration'])
        if 'industry' in exp:
            cleaned['industry'] = self._clean_text(exp['industry'])
        return cleaned


# Example usage
if __name__ == "__main__":
    # Initialize tools
    dorker = GoogleDorker()
    scraper = LinkedInScraper(headless=True)
    enricher = ProfileEnricher()
    
    try:
        # Example search
        query = dorker.create_dork_query(
            keywords=["software engineer", "python"],
            location="San Francisco",
            company="Google",
            school="Stanford University"
        )
        
        print(f"Generated dork query: {query}")
        
        # Search for profiles
        profiles = dorker.search_linkedin_profiles(query, max_results=5)
        
        print(f"Found {len(profiles)} profiles")
        
        # Scrape first profile (if any)
        if profiles:
            profile_data = scraper.scrape_profile(profiles[0]['url'])
            if profile_data:
                enriched_data = enricher.enrich_profile(profile_data)
                print("Enriched profile data:")
                print(json.dumps(enriched_data, indent=2))
    
    finally:
        scraper.close()
