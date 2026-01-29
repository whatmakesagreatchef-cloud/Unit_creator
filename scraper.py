"""
Web scraper for training.gov.au
Fetches Unit of Competency (UOC) data
"""

import requests
from bs4 import BeautifulSoup
import re
from database import Database

class TrainingGovScraper:
    def __init__(self):
        self.base_url = "https://training.gov.au"
        self.db = Database()
    
    def fetch_uoc(self, unit_code, force_refresh=False):
        """
        Fetch UOC data for a unit code
        Returns cached data if available and fresh, otherwise scrapes
        """
        # Check cache first
        if not force_refresh:
            cached = self.db.get_cached_uoc(unit_code)
            if cached and self.db.is_cache_fresh(unit_code):
                print(f"Using cached data for {unit_code}")
                return cached
        
        # Scrape fresh data
        print(f"Fetching fresh data for {unit_code} from training.gov.au")
        uoc_data = self._scrape_unit(unit_code)
        
        if uoc_data:
            # Cache the data
            self.db.cache_uoc(uoc_data)
            return uoc_data
        
        return None
    
    def _scrape_unit(self, unit_code):
        """Scrape unit data from training.gov.au"""
        try:
            # Construct URL - training.gov uses format like /Training/Details/SITHCCC036
            url = f"{self.base_url}/Training/Details/{unit_code}"
            
            # Fetch page
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract unit information
            uoc_data = {
                'unit_code': unit_code,
                'unit_title': self._extract_title(soup),
                'release': self._extract_release(soup),
                'application': self._extract_application(soup),
                'elements': self._extract_elements(soup),
                'performance_criteria': self._extract_performance_criteria(soup),
                'foundation_skills': self._extract_foundation_skills(soup),
                'knowledge_evidence': self._extract_knowledge_evidence(soup),
                'assessment_requirements': self._extract_assessment_requirements(soup),
                'raw_data': {
                    'url': url,
                    'status': 'Current'  # Could extract this from page
                }
            }
            
            return uoc_data
            
        except requests.RequestException as e:
            print(f"Error fetching {unit_code}: {e}")
            return None
        except Exception as e:
            print(f"Error parsing {unit_code}: {e}")
            return None
    
    def _extract_title(self, soup):
        """Extract unit title"""
        # Title is usually in h1 or specific div
        title_elem = soup.find('h1')
        if title_elem:
            # Remove unit code from title if present
            title = title_elem.get_text(strip=True)
            title = re.sub(r'^[A-Z]+\d+\s*-?\s*', '', title)
            return title
        return "Unknown Title"
    
    def _extract_release(self, soup):
        """Extract release number"""
        # Look for release information
        release_elem = soup.find(string=re.compile(r'Release:', re.IGNORECASE))
        if release_elem:
            match = re.search(r'Release:\s*(\d+)', release_elem.parent.get_text())
            if match:
                return int(match.group(1))
        return 1
    
    def _extract_application(self, soup):
        """Extract application statement"""
        # Find section with "Application" heading
        application_heading = soup.find(string=re.compile(r'Application', re.IGNORECASE))
        if application_heading:
            # Get parent and next siblings for content
            parent = application_heading.find_parent(['h2', 'h3', 'div'])
            if parent:
                content = []
                for sibling in parent.find_next_siblings():
                    if sibling.name in ['h2', 'h3']:
                        break
                    content.append(sibling.get_text(strip=True))
                return ' '.join(content)
        return ""
    
    def _extract_elements(self, soup):
        """Extract elements and performance criteria structure"""
        elements = []
        
        # Find elements section
        elements_heading = soup.find(string=re.compile(r'Elements.*Performance Criteria', re.IGNORECASE))
        if not elements_heading:
            elements_heading = soup.find(string=re.compile(r'Elements', re.IGNORECASE))
        
        if elements_heading:
            # Find table or structured content
            table = elements_heading.find_parent(['table', 'div']).find('table')
            
            if table:
                rows = table.find_all('tr')[1:]  # Skip header
                
                current_element = None
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        element_text = cells[0].get_text(strip=True)
                        criteria_text = cells[1].get_text(strip=True)
                        
                        # Check if this is a new element (usually numbered)
                        if re.match(r'^\d+\.', element_text):
                            current_element = {
                                'number': element_text.split('.')[0],
                                'description': element_text.split('.', 1)[1].strip() if '.' in element_text else element_text,
                                'performance_criteria': []
                            }
                            elements.append(current_element)
                        
                        # Add performance criteria
                        if current_element and criteria_text:
                            # Split multiple criteria if they're on separate lines
                            criteria_list = criteria_text.split('\n')
                            for criteria in criteria_list:
                                if criteria.strip():
                                    current_element['performance_criteria'].append(criteria.strip())
        
        return elements
    
    def _extract_performance_criteria(self, soup):
        """Extract performance criteria as flat list"""
        pc_list = []
        elements = self._extract_elements(soup)
        
        for element in elements:
            for pc in element.get('performance_criteria', []):
                pc_list.append({
                    'element': element['number'],
                    'criteria': pc
                })
        
        return pc_list
    
    def _extract_foundation_skills(self, soup):
        """Extract foundation skills"""
        skills = []
        
        # Find foundation skills section
        skills_heading = soup.find(string=re.compile(r'Foundation Skills', re.IGNORECASE))
        if skills_heading:
            parent = skills_heading.find_parent(['h2', 'h3', 'div'])
            if parent:
                # Get list items or paragraphs
                items = parent.find_next_siblings(['ul', 'ol', 'p'])
                for item in items:
                    if item.name in ['h2', 'h3']:
                        break
                    if item.name in ['ul', 'ol']:
                        for li in item.find_all('li'):
                            skills.append(li.get_text(strip=True))
                    else:
                        skills.append(item.get_text(strip=True))
        
        return skills
    
    def _extract_knowledge_evidence(self, soup):
        """Extract knowledge evidence requirements"""
        knowledge = []
        
        # Find knowledge evidence section
        knowledge_heading = soup.find(string=re.compile(r'Knowledge Evidence', re.IGNORECASE))
        if knowledge_heading:
            parent = knowledge_heading.find_parent(['h2', 'h3', 'div'])
            if parent:
                # Get list items
                items = parent.find_next_siblings(['ul', 'ol'])
                for item in items:
                    if item.name in ['h2', 'h3']:
                        break
                    for li in item.find_all('li'):
                        knowledge.append(li.get_text(strip=True))
        
        return knowledge
    
    def _extract_assessment_requirements(self, soup):
        """Extract assessment conditions and requirements"""
        assessment = []
        
        # Find assessment conditions section
        assessment_heading = soup.find(string=re.compile(r'Assessment Conditions', re.IGNORECASE))
        if assessment_heading:
            parent = assessment_heading.find_parent(['h2', 'h3', 'div'])
            if parent:
                # Get content
                items = parent.find_next_siblings(['ul', 'ol', 'p'])
                for item in items:
                    if item.name in ['h2', 'h3']:
                        break
                    if item.name in ['ul', 'ol']:
                        for li in item.find_all('li'):
                            assessment.append(li.get_text(strip=True))
                    else:
                        assessment.append(item.get_text(strip=True))
        
        return assessment
    
    def validate_unit_code(self, unit_code):
        """Check if unit code format is valid"""
        # Training package unit codes are typically like SITHCCC036
        pattern = r'^[A-Z]{3,10}\d{3,4}[A-Z]?$'
        return re.match(pattern, unit_code.upper()) is not None


# Test function
if __name__ == "__main__":
    scraper = TrainingGovScraper()
    
    # Test with a known unit
    test_unit = "SITHCCC036"
    print(f"Testing scraper with {test_unit}...")
    
    if scraper.validate_unit_code(test_unit):
        data = scraper.fetch_uoc(test_unit)
        if data:
            print(f"\nSuccessfully fetched: {data['unit_title']}")
            print(f"Elements: {len(data['elements'])}")
            print(f"Performance Criteria: {len(data['performance_criteria'])}")
            print(f"Knowledge Evidence items: {len(data['knowledge_evidence'])}")
        else:
            print("Failed to fetch data")
    else:
        print("Invalid unit code format")
