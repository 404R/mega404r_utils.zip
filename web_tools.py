# === utils/web_tools.py ===
"""
Complete Web Utilities Suite for Mega404r
Everything needed for comprehensive web automation and interaction
"""

import asyncio
import aiohttp
import logging
import time
import os
import json
import re
import hashlib
import base64
import mimetypes
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Union, Any, Tuple
from urllib.parse import urljoin, urlparse, quote_plus, parse_qs
from dataclasses import dataclass
import csv
import io

# Web scraping and parsing
from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Selenium for browser automation
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException, WebDriverException,
    ElementClickInterceptedException, StaleElementReferenceException
)

# HTTP and API tools
import httpx
from fake_useragent import UserAgent

# Data processing
import pandas as pd
from lxml import html, etree

# Image processing
from PIL import Image
import pytesseract

# PDF processing
import PyPDF2
import pdfplumber

# Email and social media
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Web monitoring
import schedule
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Set up logging
logger = logging.getLogger(__name__)


@dataclass
class WebConfig:
    """Comprehensive web configuration"""
    # Timeouts
    DEFAULT_TIMEOUT = 30
    PAGE_LOAD_TIMEOUT = 60
    ELEMENT_TIMEOUT = 10

    # User agents
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    ]

    # Chrome options for different use cases
    STEALTH_OPTIONS = [
        "--disable-blink-features=AutomationControlled",
        "--disable-web-security",
        "--disable-features=VizDisplayCompositor",
        "--disable-extensions",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--remote-debugging-port=9222",
    ]

    FAST_OPTIONS = [
        "--no-images",
        "--disable-javascript",
        "--disable-plugins",
        "--disable-css",
    ]

    # File paths
    DOWNLOADS_DIR = Path("downloads")
    SCREENSHOTS_DIR = Path("screenshots")
    TEMP_DIR = Path("temp_web")

    # Search engines
    SEARCH_ENGINES = {
        "google": "https://www.google.com/search?q=",
        "bing": "https://www.bing.com/search?q=",
        "duckduckgo": "https://html.duckduckgo.com/html/?q=",
        "yahoo": "https://search.yahoo.com/search?p=",
        "yandex": "https://yandex.com/search/?text=",
    }


class WebSession:
    """Enhanced web session manager with advanced features"""

    def __init__(self, use_proxy: bool = False, proxy_list: List[str] = None):
        self.session = None
        self.async_session = None
        self.use_proxy = use_proxy
        self.proxy_list = proxy_list or []
        self.current_proxy = None
        self.user_agent = UserAgent()
        self.cookies = {}
        self.headers = {}
        self.setup_session()

    def setup_session(self):
        """Setup requests session with retry strategy"""
        self.session = requests.Session()

        # Retry strategy
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 500, 502, 503, 504],
            method_whitelist=["HEAD", "GET", "OPTIONS"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        # Set headers
        self.update_headers({
            'User-Agent': self.user_agent.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

    async def setup_async_session(self):
        """Setup async session"""
        if not self.async_session:
            timeout = httpx.Timeout(WebConfig.DEFAULT_TIMEOUT)
            self.async_session = httpx.AsyncClient(timeout=timeout)

    def update_headers(self, headers: Dict[str, str]):
        """Update session headers"""
        self.headers.update(headers)
        self.session.headers.update(headers)

    def rotate_proxy(self):
        """Rotate to next proxy"""
        if self.proxy_list:
            self.current_proxy = self.proxy_list[
                (self.proxy_list.index(self.current_proxy) + 1) % len(self.proxy_list)
                ] if self.current_proxy else self.proxy_list[0]

            self.session.proxies = {
                'http': self.current_proxy,
                'https': self.current_proxy
            }

    def get(self, url: str, **kwargs) -> requests.Response:
        """Enhanced GET request with error handling"""
        try:
            return self.session.get(url, timeout=WebConfig.DEFAULT_TIMEOUT, **kwargs)
        except Exception as e:
            if self.use_proxy and self.proxy_list:
                self.rotate_proxy()
                return self.session.get(url, timeout=WebConfig.DEFAULT_TIMEOUT, **kwargs)
            raise e

    async def async_get(self, url: str, **kwargs) -> httpx.Response:
        """Async GET request"""
        await self.setup_async_session()
        return await self.async_session.get(url, **kwargs)

    def close(self):
        """Close sessions"""
        if self.session:
            self.session.close()
        if self.async_session:
            asyncio.create_task(self.async_session.aclose())


class AdvancedWebScraper:
    """Advanced web scraping with multiple engines and techniques"""

    def __init__(self, session: WebSession = None):
        self.session = session or WebSession()
        self.scraped_data = {}
        self.failed_urls = []

    async def scrape_multiple_urls(self, urls: List[str], max_concurrent: int = 5) -> Dict[str, Any]:
        """Scrape multiple URLs concurrently"""
        semaphore = asyncio.Semaphore(max_concurrent)

        async def scrape_single(url: str):
            async with semaphore:
                try:
                    response = await self.session.async_get(url)
                    soup = BeautifulSoup(response.text, 'html.parser')
                    return {
                        'url': url,
                        'title': soup.title.string if soup.title else '',
                        'content': soup.get_text(),
                        'links': [a.get('href') for a in soup.find_all('a', href=True)],
                        'images': [img.get('src') for img in soup.find_all('img', src=True)],
                        'meta': self.extract_meta_data(soup),
                        'status_code': response.status_code
                    }
                except Exception as e:
                    self.failed_urls.append(url)
                    return {'url': url, 'error': str(e)}

        tasks = [scrape_single(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        return {
            'results': results,
            'failed_urls': self.failed_urls,
            'success_rate': (len(urls) - len(self.failed_urls)) / len(urls) * 100
        }

    def extract_meta_data(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract meta data from HTML"""
        meta_data = {}

        # Basic meta tags
        for meta in soup.find_all('meta'):
            if meta.get('name'):
                meta_data[meta.get('name')] = meta.get('content', '')
            elif meta.get('property'):
                meta_data[meta.get('property')] = meta.get('content', '')

        # Specific extractions
        meta_data.update({
            'canonical': soup.find('link', {'rel': 'canonical'}).get('href') if soup.find('link',
                                                                                          {'rel': 'canonical'}) else '',
            'lang': soup.find('html').get('lang') if soup.find('html') else '',
            'charset': soup.find('meta', {'charset': True}).get('charset') if soup.find('meta',
                                                                                        {'charset': True}) else '',
        })

        return meta_data

    def extract_structured_data(self, html_content: str) -> Dict[str, Any]:
        """Extract structured data (JSON-LD, microdata, etc.)"""
        soup = BeautifulSoup(html_content, 'html.parser')
        structured_data = {}

        # JSON-LD
        json_ld_scripts = soup.find_all('script', {'type': 'application/ld+json'})
        structured_data['json_ld'] = []

        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                structured_data['json_ld'].append(data)
            except:
                pass

        # Microdata
        structured_data['microdata'] = self.extract_microdata(soup)

        return structured_data

    def extract_microdata(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract microdata from HTML"""
        items = []
        for item in soup.find_all(attrs={'itemscope': True}):
            item_data = {'type': item.get('itemtype', '')}
            properties = {}

            for prop in item.find_all(attrs={'itemprop': True}):
                prop_name = prop.get('itemprop')
                prop_value = prop.get('content') or prop.get_text(strip=True)
                properties[prop_name] = prop_value

            item_data['properties'] = properties
            items.append(item_data)

        return items


class SmartWebSearcher:
    """Intelligent web search across multiple engines"""

    def __init__(self, session: WebSession = None):
        self.session = session or WebSession()
        self.search_history = []
        self.cached_results = {}

    async def smart_search(self, query: str, engines: List[str] = None, max_results: int = 10) -> Dict[str, Any]:
        """Intelligent search across multiple engines with result aggregation"""
        engines = engines or ['google', 'bing', 'duckduckgo']

        # Check cache first
        cache_key = hashlib.md5(f"{query}:{':'.join(engines)}".encode()).hexdigest()
        if cache_key in self.cached_results:
            cached_result = self.cached_results[cache_key]
            if datetime.now() - cached_result['timestamp'] < timedelta(hours=1):
                return cached_result['data']

        tasks = []
        for engine in engines:
            if engine in WebConfig.SEARCH_ENGINES:
                tasks.append(self.search_engine(engine, query, max_results))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Aggregate and rank results
        aggregated = self.aggregate_search_results(results, query)

        # Cache results
        self.cached_results[cache_key] = {
            'data': aggregated,
            'timestamp': datetime.now()
        }

        # Update search history
        self.search_history.append({
            'query': query,
            'engines': engines,
            'timestamp': datetime.now(),
            'results_count': len(aggregated.get('results', []))
        })

        return aggregated

    async def search_engine(self, engine: str, query: str, max_results: int) -> Dict[str, Any]:
        """Search a specific engine"""
        if engine == 'google':
            return await self.search_google(query, max_results)
        elif engine == 'bing':
            return await self.search_bing(query, max_results)
        elif engine == 'duckduckgo':
            return await self.search_duckduckgo(query, max_results)
        elif engine == 'yahoo':
            return await self.search_yahoo(query, max_results)
        else:
            return {'engine': engine, 'results': [], 'error': 'Unsupported engine'}

    async def search_google(self, query: str, max_results: int) -> Dict[str, Any]:
        """Search Google with advanced parsing"""
        try:
            url = f"{WebConfig.SEARCH_ENGINES['google']}{quote_plus(query)}"
            response = await self.session.async_get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            search_results = soup.find_all('div', class_='g')[:max_results]

            for result in search_results:
                title_elem = result.find('h3')
                link_elem = result.find('a')
                snippet_elem = result.find('span', class_='aCOpRe') or result.find('div', class_='VwiC3b')

                if title_elem and link_elem:
                    results.append({
                        'title': title_elem.get_text(strip=True),
                        'url': link_elem.get('href', ''),
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'engine': 'google'
                    })

            # Extract additional Google features
            knowledge_panel = self.extract_google_knowledge_panel(soup)
            featured_snippet = self.extract_google_featured_snippet(soup)

            return {
                'engine': 'google',
                'results': results,
                'knowledge_panel': knowledge_panel,
                'featured_snippet': featured_snippet,
                'total_results': len(results)
            }

        except Exception as e:
            return {'engine': 'google', 'results': [], 'error': str(e)}

    async def search_bing(self, query: str, max_results: int) -> Dict[str, Any]:
        """Search Bing with enhanced parsing"""
        try:
            url = f"{WebConfig.SEARCH_ENGINES['bing']}{quote_plus(query)}"
            response = await self.session.async_get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            search_results = soup.find_all('li', class_='b_algo')[:max_results]

            for result in search_results:
                title_elem = result.find('h2')
                link_elem = title_elem.find('a') if title_elem else None
                snippet_elem = result.find('div', class_='b_caption')

                if link_elem:
                    results.append({
                        'title': link_elem.get_text(strip=True),
                        'url': link_elem.get('href', ''),
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'engine': 'bing'
                    })

            return {
                'engine': 'bing',
                'results': results,
                'total_results': len(results)
            }

        except Exception as e:
            return {'engine': 'bing', 'results': [], 'error': str(e)}

    async def search_duckduckgo(self, query: str, max_results: int) -> Dict[str, Any]:
        """Search DuckDuckGo"""
        try:
            url = f"{WebConfig.SEARCH_ENGINES['duckduckgo']}{quote_plus(query)}"
            response = await self.session.async_get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            search_results = soup.find_all('div', class_='result')[:max_results]

            for result in search_results:
                title_elem = result.find('a', class_='result__a')
                snippet_elem = result.find('a', class_='result__snippet')

                if title_elem:
                    results.append({
                        'title': title_elem.get_text(strip=True),
                        'url': title_elem.get('href', ''),
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'engine': 'duckduckgo'
                    })

            return {
                'engine': 'duckduckgo',
                'results': results,
                'total_results': len(results)
            }

        except Exception as e:
            return {'engine': 'duckduckgo', 'results': [], 'error': str(e)}

    async def search_yahoo(self, query: str, max_results: int) -> Dict[str, Any]:
        """Search Yahoo"""
        try:
            url = f"{WebConfig.SEARCH_ENGINES['yahoo']}{quote_plus(query)}"
            response = await self.session.async_get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            search_results = soup.find_all('div', class_='dd algo')[:max_results]

            for result in search_results:
                title_elem = result.find('h3')
                link_elem = title_elem.find('a') if title_elem else None
                snippet_elem = result.find('div', class_='compText')

                if link_elem:
                    results.append({
                        'title': link_elem.get_text(strip=True),
                        'url': link_elem.get('href', ''),
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else '',
                        'engine': 'yahoo'
                    })

            return {
                'engine': 'yahoo',
                'results': results,
                'total_results': len(results)
            }

        except Exception as e:
            return {'engine': 'yahoo', 'results': [], 'error': str(e)}

    def extract_google_knowledge_panel(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract Google Knowledge Panel information"""
        knowledge_panel = {}

        # Look for knowledge panel
        panel = soup.find('div', class_='kp-wholepage') or soup.find('div', class_='knowledge-panel')

        if panel:
            # Extract title
            title_elem = panel.find('h2') or panel.find('h3')
            if title_elem:
                knowledge_panel['title'] = title_elem.get_text(strip=True)

            # Extract description
            desc_elem = panel.find('div', class_='kno-rdesc')
            if desc_elem:
                knowledge_panel['description'] = desc_elem.get_text(strip=True)

            # Extract facts
            facts = {}
            fact_rows = panel.find_all('div', class_='wp-ms')
            for row in fact_rows:
                label_elem = row.find('span', class_='w8qArf')
                value_elem = row.find('span', class_='LrzXr')
                if label_elem and value_elem:
                    facts[label_elem.get_text(strip=True)] = value_elem.get_text(strip=True)

            knowledge_panel['facts'] = facts

        return knowledge_panel

    def extract_google_featured_snippet(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract Google Featured Snippet"""
        featured_snippet = {}

        snippet = soup.find('div', class_='IZ6rdc')
        if snippet:
            text_elem = snippet.find('span', class_='hgKElc')
            if text_elem:
                featured_snippet['text'] = text_elem.get_text(strip=True)

            # Source info
            source_elem = snippet.find('a')
            if source_elem:
                featured_snippet['source_url'] = source_elem.get('href', '')
                featured_snippet['source_title'] = source_elem.get_text(strip=True)

        return featured_snippet

    def aggregate_search_results(self, results: List[Dict], query: str) -> Dict[str, Any]:
        """Aggregate and rank results from multiple engines"""
        all_results = []

        for result in results:
            if isinstance(result, dict) and 'results' in result:
                all_results.extend(result['results'])

        # Remove duplicates based on URL
        seen_urls = set()
        unique_results = []

        for result in all_results:
            url = result.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                # Add relevance score
                result['relevance_score'] = self.calculate_relevance_score(result, query)
                unique_results.append(result)

        # Sort by relevance
        unique_results.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)

        return {
            'query': query,
            'results': unique_results,
            'total_results': len(unique_results),
            'engines_used': [r.get('engine') for r in results if isinstance(r, dict)],
            'timestamp': datetime.now().isoformat()
        }

    def calculate_relevance_score(self, result: Dict, query: str) -> float:
        """Calculate relevance score for a search result"""
        score = 0.0
        query_terms = query.lower().split()

        title = result.get('title', '').lower()
        snippet = result.get('snippet', '').lower()

        # Title matches
        for term in query_terms:
            if term in title:
                score += 2.0
            if term in snippet:
                score += 1.0

        # Exact phrase matches
        if query.lower() in title:
            score += 3.0
        if query.lower() in snippet:
            score += 1.5

        # Engine preference (Google typically has better results)
        engine_weights = {'google': 1.2, 'bing': 1.1, 'duckduckgo': 1.0, 'yahoo': 0.9}
        engine = result.get('engine', '')
        score *= engine_weights.get(engine, 1.0)

        return score


class SuperFormAutomator:
    """Advanced form automation with AI-powered field detection"""

    def __init__(self, headless: bool = True, stealth_mode: bool = False):
        self.headless = headless
        self.stealth_mode = stealth_mode
        self.driver = None
        self.wait = None
        self.actions = None
        self.form_data_cache = {}

    # === utils/web_tools.py ===
    # ONLY REPLACE THE SuperFormAutomator.setup_driver METHOD (around line 620)

    def setup_driver(self, chromedriver_path: Optional[str] = None) -> webdriver.Chrome:
        """Setup Chrome WebDriver with advanced options"""
        options = Options()

        if self.headless:
            options.add_argument("--headless")

        # Stealth options
        if self.stealth_mode:
            for option in WebConfig.STEALTH_OPTIONS:
                options.add_argument(option)

            # Additional stealth measures
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument("--disable-blink-features=AutomationControlled")

        # Performance options
        prefs = {
            "profile.default_content_setting_values": {
                "notifications": 2,
                "media_stream": 2,
            },
            "profile.managed_default_content_settings": {
                "images": 2  # Block images for faster loading
            }
        }
        options.add_experimental_option("prefs", prefs)

        try:
            if chromedriver_path and os.path.exists(chromedriver_path):
                service = Service(chromedriver_path)
                self.driver = webdriver.Chrome(service=service, options=options)
            else:
                self.driver = webdriver.Chrome(options=options)

            # Execute stealth script
            if self.stealth_mode:
                stealth_script = """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                """
                self.driver.execute_script(stealth_script)

            self.driver.set_page_load_timeout(WebConfig.PAGE_LOAD_TIMEOUT)
            self.wait = WebDriverWait(self.driver, WebConfig.ELEMENT_TIMEOUT)
            self.actions = ActionChains(self.driver)

            logger.info("Chrome WebDriver initialized successfully")
            return self.driver

        except Exception as e:
            logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            raise

    def intelligent_form_detection(self, url: str) -> Dict[str, Any]:
        """Detect forms with AI-powered analysis"""
        if not self.driver:
            self.setup_driver()

        try:
            logger.info(f"Analyzing forms on: {url}")
            self.driver.get(url)

            # Wait for page to load completely
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

            # Additional wait for dynamic content
            time.sleep(2)

            forms = self.driver.find_elements(By.TAG_NAME, "form")
            page_analysis = {
                "url": url,
                "title": self.driver.title,
                "forms": [],
                "total_fields": 0,
                "interactive_elements": self.analyze_interactive_elements(),
                "page_type": self.classify_page_type(),
                "timestamp": datetime.now().isoformat()
            }

            for i, form in enumerate(forms):
                form_analysis = self.analyze_single_form(form, i)
                if form_analysis["fields"]:
                    page_analysis["forms"].append(form_analysis)
                    page_analysis["total_fields"] += len(form_analysis["fields"])

            # Cache the analysis
            self.form_data_cache[url] = page_analysis

            logger.info(f"Found {len(page_analysis['forms'])} forms with {page_analysis['total_fields']} total fields")
            return page_analysis

        except Exception as e:
            logger.error(f"Form detection failed: {e}")
            return {"error": f"Form detection failed: {str(e)}"}

    def analyze_single_form(self, form_element, form_index: int) -> Dict[str, Any]:
        """Analyze a single form element"""
        form_info = {
            "form_index": form_index,
            "action": form_element.get_attribute("action") or "",
            "method": (form_element.get_attribute("method") or "GET").upper(),
            "name": form_element.get_attribute("name") or f"form_{form_index}",
            "id": form_element.get_attribute("id") or "",
            "class": form_element.get_attribute("class") or "",
            "fields": [],
            "buttons": [],
            "validation_rules": {}
        }

        # Find all form controls
        controls = form_element.find_elements(By.CSS_SELECTOR,
                                              "input, textarea, select, button")

        for control in controls:
            if control.tag_name.lower() == "button" or control.get_attribute("type") == "submit":
                form_info["buttons"].append(self.analyze_button(control))
            else:
                field_analysis = self.analyze_form_field(control)
                if field_analysis.get("name"):
                    form_info["fields"].append(field_analysis)

        # Detect validation rules
        form_info["validation_rules"] = self.detect_validation_rules(form_element)

        return form_info

    def analyze_form_field(self, element) -> Dict[str, Any]:
        """Comprehensive form field analysis"""
        field_info = {
            "name": element.get_attribute("name") or "",
            "id": element.get_attribute("id") or "",
            "type": element.get_attribute("type") or element.tag_name.lower(),
            "label": self.find_field_label(element),
            "placeholder": element.get_attribute("placeholder") or "",
            "value": element.get_attribute("value") or "",
            "required": element.get_attribute("required") is not None,
            "disabled": not element.is_enabled(),
            "readonly": element.get_attribute("readonly") is not None,
            "class": element.get_attribute("class") or "",
            "validation": self.analyze_field_validation(element),
            "context": self.analyze_field_context(element),
            "smart_type": self.classify_field_type(element)
        }

        # Type-specific analysis
        if element.tag_name.lower() == "select":
            field_info["options"] = self.analyze_select_options(element)
        elif field_info["type"] in ["checkbox", "radio"]:
            field_info["group_options"] = self.analyze_option_group(element)

        return field_info

    def analyze_button(self, element) -> Dict[str, Any]:
        """Analyze button elements"""
        return {
            "type": element.get_attribute("type") or "button",
            "text": element.text or element.get_attribute("value") or "",
            "name": element.get_attribute("name") or "",
            "id": element.get_attribute("id") or "",
            "class": element.get_attribute("class") or "",
            "onclick": element.get_attribute("onclick") or "",
            "enabled": element.is_enabled()
        }

    def analyze_select_options(self, select_element) -> List[Dict[str, Any]]:
        """Analyze select dropdown options"""
        options = []
        option_elements = select_element.find_elements(By.TAG_NAME, "option")

        for option in option_elements:
            options.append({
                "value": option.get_attribute("value") or "",
                "text": option.text or "",
                "selected": option.is_selected(),
                "disabled": not option.is_enabled()
            })

        return options

    def analyze_option_group(self, element) -> List[Dict[str, Any]]:
        """Analyze radio/checkbox groups"""
        group_name = element.get_attribute("name")
        if not group_name:
            return []

        # Find all elements with the same name
        group_elements = self.driver.find_elements(By.NAME, group_name)
        options = []

        for elem in group_elements:
            options.append({
                "value": elem.get_attribute("value") or "",
                "label": self.find_field_label(elem),
                "checked": elem.is_selected(),
                "id": elem.get_attribute("id") or ""
            })

        return options

    def find_field_label(self, element) -> str:
        """Advanced label detection using multiple strategies"""
        strategies = [
            self._find_label_by_for_attribute,
            self._find_label_by_parent,
            self._find_label_by_sibling,
            self._find_label_by_aria,
            self._find_label_by_placeholder,
            self._find_label_by_nearby_text
        ]

        for strategy in strategies:
            try:
                label = strategy(element)
                if label:
                    return label.strip()
            except Exception:
                continue

        return ""

    def _find_label_by_for_attribute(self, element) -> str:
        """Find label using 'for' attribute"""
        field_id = element.get_attribute("id")
        if field_id:
            label = self.driver.find_element(By.CSS_SELECTOR, f"label[for='{field_id}']")
            return label.text
        return ""

    def _find_label_by_parent(self, element) -> str:
        """Find label as parent element"""
        parent = element.find_element(By.XPATH, "..")
        if parent.tag_name.lower() == "label":
            return parent.text
        return ""

    def _find_label_by_sibling(self, element) -> str:
        """Find label as sibling element"""
        try:
            preceding_label = element.find_element(By.XPATH, "preceding-sibling::label[1]")
            return preceding_label.text
        except:
            try:
                following_label = element.find_element(By.XPATH, "following-sibling::label[1]")
                return following_label.text
            except:
                return ""

    def _find_label_by_aria(self, element) -> str:
        """Find label using ARIA attributes"""
        return element.get_attribute("aria-label") or element.get_attribute("aria-labelledby") or ""

    def _find_label_by_placeholder(self, element) -> str:
        """Use placeholder as label"""
        return element.get_attribute("placeholder") or ""

    def _find_label_by_nearby_text(self, element) -> str:
        """Find label by analyzing nearby text"""
        try:
            # Look for text nodes near the element
            parent = element.find_element(By.XPATH, "..")
            parent_text = parent.text.strip()

            # Remove the element's own text if it's an input with value
            element_text = element.get_attribute("value") or ""
            if element_text and element_text in parent_text:
                parent_text = parent_text.replace(element_text, "").strip()

            # Extract meaningful label text (heuristic)
            if len(parent_text) < 100 and len(parent_text) > 0:
                return parent_text
        except:
            pass

        return ""

    def analyze_field_validation(self, element) -> Dict[str, Any]:
        """Analyze field validation rules"""
        validation = {}

        # HTML5 validation attributes
        validation["required"] = element.get_attribute("required") is not None
        validation["pattern"] = element.get_attribute("pattern") or ""
        validation["min_length"] = element.get_attribute("minlength") or ""
        validation["max_length"] = element.get_attribute("maxlength") or ""
        validation["min"] = element.get_attribute("min") or ""
        validation["max"] = element.get_attribute("max") or ""
        validation["step"] = element.get_attribute("step") or ""

        # Custom validation attributes
        validation["data_validate"] = element.get_attribute("data-validate") or ""
        validation["data_validation"] = element.get_attribute("data-validation") or ""

        return validation

    def analyze_field_context(self, element) -> Dict[str, Any]:
        """Analyze field context and purpose"""
        context = {}

        # Analyze field name and ID for context
        name = element.get_attribute("name") or ""
        field_id = element.get_attribute("id") or ""

        # Common field patterns
        field_patterns = {
            "email": ["email", "e-mail", "mail"],
            "password": ["password", "pass", "pwd"],
            "name": ["name", "firstname", "lastname", "fullname"],
            "phone": ["phone", "tel", "mobile", "cell"],
            "address": ["address", "street", "city", "zip", "postal"],
            "date": ["date", "birth", "dob"],
            "credit_card": ["card", "credit", "ccn", "cardnumber"],
            "cvv": ["cvv", "cvc", "security"],
            "username": ["user", "login", "username"],
        }

        detected_types = []
        for field_type, patterns in field_patterns.items():
            if any(pattern in name.lower() or pattern in field_id.lower() for pattern in patterns):
                detected_types.append(field_type)

        context["detected_types"] = detected_types
        context["autocomplete"] = element.get_attribute("autocomplete") or ""

        return context

    def classify_field_type(self, element) -> str:
        """Intelligently classify field type"""
        field_type = element.get_attribute("type") or element.tag_name.lower()
        name = (element.get_attribute("name") or "").lower()
        label = self.find_field_label(element).lower()
        placeholder = (element.get_attribute("placeholder") or "").lower()

        # Combine all text for analysis
        all_text = f"{name} {label} {placeholder}".lower()

        # Smart classification
        if "email" in all_text:
            return "email"
        elif "password" in all_text:
            return "password"
        elif any(word in all_text for word in ["phone", "tel", "mobile"]):
            return "phone"
        elif any(word in all_text for word in ["name", "first", "last"]):
            return "name"
        elif any(word in all_text for word in ["address", "street"]):
            return "address"
        elif any(word in all_text for word in ["date", "birth"]):
            return "date"
        elif any(word in all_text for word in ["search", "query"]):
            return "search"
        else:
            return field_type

    def analyze_interactive_elements(self) -> Dict[str, Any]:
        """Analyze all interactive elements on the page"""
        interactive = {
            "links": len(self.driver.find_elements(By.TAG_NAME, "a")),
            "buttons": len(self.driver.find_elements(By.TAG_NAME, "button")),
            "inputs": len(self.driver.find_elements(By.TAG_NAME, "input")),
            "selects": len(self.driver.find_elements(By.TAG_NAME, "select")),
            "textareas": len(self.driver.find_elements(By.TAG_NAME, "textarea")),
            "clickable_elements": len(self.driver.find_elements(By.CSS_SELECTOR, "[onclick], .clickable, .btn"))
        }

        return interactive

    def classify_page_type(self) -> str:
        """Classify the type of page"""
        title = self.driver.title.lower()
        url = self.driver.current_url.lower()

        # Common page types
        if any(word in title or word in url for word in ["login", "signin", "sign-in"]):
            return "login"
        elif any(word in title or word in url for word in ["register", "signup", "sign-up"]):
            return "registration"
        elif any(word in title or word in url for word in ["contact", "feedback"]):
            return "contact"
        elif any(word in title or word in url for word in ["checkout", "payment", "order"]):
            return "checkout"
        elif any(word in title or word in url for word in ["search", "results"]):
            return "search"
        elif any(word in title or word in url for word in ["profile", "account", "settings"]):
            return "profile"
        else:
            return "general"

    def detect_validation_rules(self, form_element) -> Dict[str, Any]:
        """Detect form-level validation rules"""
        validation_rules = {}

        # Look for validation scripts
        scripts = self.driver.find_elements(By.TAG_NAME, "script")
        for script in scripts:
            script_text = script.get_attribute("innerHTML") or ""
            if any(keyword in script_text.lower() for keyword in ["validate", "validator", "jquery.validate"]):
                validation_rules["has_javascript_validation"] = True
                break

        # Look for validation CSS classes
        validation_classes = form_element.find_elements(By.CSS_SELECTOR,
                                                        ".required, .validate, .error, .invalid, .valid")
        validation_rules["has_css_validation"] = len(validation_classes) > 0

        return validation_rules

    def smart_form_filling(self, url: str, data: Dict[str, Any], submit: bool = False,
                           screenshot: bool = True) -> Dict[str, Any]:
        """Advanced form filling with smart field mapping"""
        if not self.driver:
            self.setup_driver()

        try:
            # Get or create form analysis
            if url not in self.form_data_cache:
                self.intelligent_form_detection(url)

            form_analysis = self.form_data_cache.get(url, {})

            self.driver.get(url)
            time.sleep(2)  # Wait for page load

            results = {
                "url": url,
                "success": False,
                "filled_fields": [],
                "failed_fields": [],
                "skipped_fields": [],
                "errors": [],
                "form_analysis": form_analysis,
                "screenshots": []
            }

            # Process each form
            for form_info in form_analysis.get("forms", []):
                form_result = self.fill_single_form(form_info, data, submit)
                results["filled_fields"].extend(form_result.get("filled_fields", []))
                results["failed_fields"].extend(form_result.get("failed_fields", []))
                results["errors"].extend(form_result.get("errors", []))

            results["success"] = len(results["filled_fields"]) > 0

            # Take screenshots if requested
            if screenshot:
                screenshot_path = self.capture_screenshot("form_filled")
                results["screenshots"].append(screenshot_path)

            # Submit if requested and successful
            if submit and results["success"]:
                submit_result = self.smart_form_submission()
                results["submit_result"] = submit_result

                if screenshot and submit_result.get("success"):
                    screenshot_path = self.capture_screenshot("form_submitted")
                    results["screenshots"].append(screenshot_path)

            return results

        except Exception as e:
            logger.error(f"Smart form filling failed: {e}")
            return {"success": False, "error": str(e)}

    def fill_single_form(self, form_info: Dict, data: Dict, submit: bool = False) -> Dict[str, Any]:
        """Fill a single form intelligently"""
        filled_fields = []
        failed_fields = []
        errors = []

        for field_info in form_info.get("fields", []):
            field_name = field_info.get("name")
            if not field_name:
                continue

            # Smart field mapping
            value = self.smart_field_mapping(field_info, data)

            if value is not None:
                try:
                    success = self.fill_single_field(field_info, value)
                    if success:
                        filled_fields.append(field_name)
                    else:
                        failed_fields.append(field_name)
                except Exception as e:
                    failed_fields.append(field_name)
                    errors.append(f"Error filling {field_name}: {str(e)}")

        return {
            "filled_fields": filled_fields,
            "failed_fields": failed_fields,
            "errors": errors
        }

    def smart_field_mapping(self, field_info: Dict, data: Dict) -> Any:
        """Intelligently map data to form fields"""
        field_name = field_info.get("name", "").lower()
        field_type = field_info.get("smart_type", "")
        label = field_info.get("label", "").lower()

        # Direct name match
        if field_name in data:
            return data[field_name]

        # Smart mapping based on field type and context
        mapping_rules = {
            "email": ["email", "e_mail", "user_email", "contact_email"],
            "password": ["password", "pass", "pwd", "user_password"],
            "name": ["name", "full_name", "fullname", "user_name"],
            "first_name": ["first_name", "firstname", "fname"],
            "last_name": ["last_name", "lastname", "lname"],
            "phone": ["phone", "telephone", "mobile", "cell_phone"],
            "address": ["address", "street_address", "street"],
            "city": ["city", "town"],
            "zip": ["zip", "zipcode", "postal_code", "postcode"],
            "country": ["country", "nation"],
            "state": ["state", "province", "region"],
            "company": ["company", "organization", "employer"],
            "title": ["title", "job_title", "position"],
            "message": ["message", "comment", "description", "notes"],
            "subject": ["subject", "topic", "title"],
        }

        # Try smart mapping
        for data_key, field_variations in mapping_rules.items():
            if data_key in data:
                if any(variation in field_name or variation in label for variation in field_variations):
                    return data[data_key]

        # Fallback: fuzzy matching
        for data_key, data_value in data.items():
            if data_key.lower() in field_name or data_key.lower() in label:
                return data_value

        return None

    def fill_single_field(self, field_info: Dict, value: Any) -> bool:
        """Fill a single form field"""
        try:
            field_name = field_info.get("name")
            field_type = field_info.get("type", "text")

            # Find element
            element = self.wait.until(EC.presence_of_element_located((By.NAME, field_name)))

            if not element.is_enabled():
                return False

            # Scroll to element
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)

            # Fill based on type
            if field_type in ["text", "email", "password", "tel", "url", "search", "number"]:
                element.clear()
                element.send_keys(str(value))
                return True

            elif field_type == "textarea":
                element.clear()
                element.send_keys(str(value))
                return True

            elif field_type == "checkbox":
                if bool(value) != element.is_selected():
                    element.click()
                return True

            elif field_type == "radio":
                # Find radio with matching value
                radios = self.driver.find_elements(By.NAME, field_name)
                for radio in radios:
                    if radio.get_attribute("value") == str(value):
                        radio.click()
                        return True
                return False

            elif field_type == "select":
                select = Select(element)
                try:
                    select.select_by_visible_text(str(value))
                    return True
                except:
                    try:
                        select.select_by_value(str(value))
                        return True
                    except:
                        return False

            elif field_type == "file":
                if os.path.exists(str(value)):
                    element.send_keys(str(value))
                    return True
                return False

            return False

        except Exception as e:
            logger.error(f"Error filling field {field_info.get('name')}: {e}")
            return False

    def smart_form_submission(self) -> Dict[str, Any]:
        """Intelligently submit forms"""
        try:
            # Try different submission strategies
            strategies = [
                self._submit_by_submit_button,
                self._submit_by_enter_key,
                self._submit_by_form_submit,
                self._submit_by_javascript
            ]

            for strategy in strategies:
                try:
                    result = strategy()
                    if result.get("success"):
                        return result
                except Exception as e:
                    logger.warning(f"Submission strategy failed: {e}")
                    continue

            return {"success": False, "error": "All submission strategies failed"}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _submit_by_submit_button(self) -> Dict[str, Any]:
        """Submit by clicking submit button"""
        submit_selectors = [
            "input[type='submit']",
            "button[type='submit']",
            "button:contains('Submit')",
            "input[value*='Submit']",
            ".submit-btn",
            "#submit",
            ".btn-submit"
        ]

        for selector in submit_selectors:
            try:
                button = self.driver.find_element(By.CSS_SELECTOR, selector)
                if button.is_enabled() and button.is_displayed():
                    self.actions.move_to_element(button).click().perform()
                    time.sleep(2)
                    return {"success": True, "method": f"clicked {selector}"}
            except:
                continue

        return {"success": False, "error": "No submit button found"}

    def _submit_by_enter_key(self) -> Dict[str, Any]:
        """Submit by pressing Enter key"""
        try:
            # Find any text input and press Enter
            text_inputs = self.driver.find_elements(By.CSS_SELECTOR,
                                                    "input[type='text'], input[type='email'], input[type='password']")
            if text_inputs:
                text_inputs[0].send_keys(Keys.RETURN)
                time.sleep(2)
                return {"success": True, "method": "enter key"}
        except:
            pass

        return {"success": False, "error": "Enter key submission failed"}

    def _submit_by_form_submit(self) -> Dict[str, Any]:
        """Submit using form.submit()"""
        try:
            forms = self.driver.find_elements(By.TAG_NAME, "form")
            if forms:
                self.driver.execute_script("arguments[0].submit();", forms[0])
                time.sleep(2)
                return {"success": True, "method": "form.submit()"}
        except:
            pass

        return {"success": False, "error": "Form submit failed"}

    def _submit_by_javascript(self) -> Dict[str, Any]:
        """Submit using JavaScript"""
        try:
            # Try common JavaScript submission patterns
            js_patterns = [
                "document.forms[0].submit();",
                "$('form').submit();",
                "document.getElementById('submitForm').click();",
                "submitForm();"
            ]

            for pattern in js_patterns:
                try:
                    self.driver.execute_script(pattern)
                    time.sleep(2)
                    return {"success": True, "method": f"javascript: {pattern}"}
                except:
                    continue
        except:
            pass

        return {"success": False, "error": "JavaScript submission failed"}

    def capture_screenshot(self, prefix: str = "screenshot") -> str:
        """Capture screenshot with timestamp"""
        WebConfig.SCREENSHOTS_DIR.mkdir(exist_ok=True)
        timestamp = int(time.time())
        filename = f"{prefix}_{timestamp}.png"
        filepath = WebConfig.SCREENSHOTS_DIR / filename

        try:
            self.driver.save_screenshot(str(filepath))
            return str(filepath)
        except Exception as e:
            logger.error(f"Screenshot capture failed: {e}")
            return ""

    def close(self):
        """Close WebDriver and cleanup"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            finally:
                self.driver = None
                self.wait = None
                self.actions = None


class WebContentAnalyzer:
    """Advanced web content analysis and extraction"""

    def __init__(self, session: WebSession = None):
        self.session = session or WebSession()

    def analyze_page_content(self, url: str) -> Dict[str, Any]:
        """Comprehensive page content analysis"""
        try:
            response = self.session.get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            analysis = {
                "url": url,
                "title": soup.title.string if soup.title else "",
                "meta_data": self.extract_meta_data(soup),
                "headings": self.extract_headings(soup),
                "content_stats": self.analyze_content_stats(soup),
                "links": self.analyze_links(soup, url),
                "images": self.analyze_images(soup, url),
                "forms": self.analyze_forms_basic(soup),
                "scripts": self.analyze_scripts(soup),
                "social_media": self.extract_social_media_links(soup),
                "contact_info": self.extract_contact_info(soup),
                "seo_analysis": self.analyze_seo(soup),
                "accessibility": self.analyze_accessibility(soup),
                "performance_hints": self.analyze_performance(soup),
                "timestamp": datetime.now().isoformat()
            }

            return analysis

        except Exception as e:
            return {"error": f"Content analysis failed: {str(e)}"}

    def extract_meta_data(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract comprehensive meta data"""
        meta_data = {}

        # Standard meta tags
        for meta in soup.find_all('meta'):
            if meta.get('name'):
                meta_data[meta.get('name')] = meta.get('content', '')
            elif meta.get('property'):
                meta_data[meta.get('property')] = meta.get('content', '')
            elif meta.get('http-equiv'):
                meta_data[f"http-equiv-{meta.get('http-equiv')}"] = meta.get('content', '')

        # Link tags
        links = {}
        for link in soup.find_all('link'):
            rel = link.get('rel', [''])[0] if isinstance(link.get('rel'), list) else link.get('rel', '')
            if rel:
                links[rel] = link.get('href', '')

        meta_data['links'] = links

        return meta_data

    def extract_headings(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract all headings with hierarchy"""
        headings = {}

        for i in range(1, 7):
            tag = f"h{i}"
            headings[tag] = [h.get_text(strip=True) for h in soup.find_all(tag)]

        return headings

    def analyze_content_stats(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze content statistics"""
        text_content = soup.get_text()

        return {
            "total_characters": len(text_content),
            "total_words": len(text_content.split()),
            "paragraphs": len(soup.find_all('p')),
            "lists": len(soup.find_all(['ul', 'ol'])),
            "tables": len(soup.find_all('table')),
            "divs": len(soup.find_all('div')),
            "spans": len(soup.find_all('span'))
        }

    def analyze_links(self, soup: BeautifulSoup, base_url: str) -> Dict[str, Any]:
        """Analyze all links on the page"""
        links = soup.find_all('a', href=True)

        internal_links = []
        external_links = []
        broken_links = []

        parsed_base = urlparse(base_url)

        for link in links:
            href = link.get('href')
            full_url = urljoin(base_url, href)

            # Categorize links
            parsed_link = urlparse(full_url)

            if parsed_link.netloc == parsed_base.netloc:
                internal_links.append({
                    "text": link.get_text(strip=True),
                    "url": full_url,
                    "title": link.get('title', '')
                })
            else:
                external_links.append({
                    "text": link.get_text(strip=True),
                    "url": full_url,
                    "title": link.get('title', '')
                })

        return {
            "total_links": len(links),
            "internal_links": internal_links,
            "external_links": external_links,
            "internal_count": len(internal_links),
            "external_count": len(external_links)
        }

    def analyze_images(self, soup: BeautifulSoup, base_url: str) -> Dict[str, Any]:
        """Analyze all images on the page"""
        images = soup.find_all('img')

        image_analysis = []
        for img in images:
            src = img.get('src', '')
            if src:
                image_analysis.append({
                    "src": urljoin(base_url, src),
                    "alt": img.get('alt', ''),
                    "title": img.get('title', ''),
                    "width": img.get('width', ''),
                    "height": img.get('height', ''),
                    "loading": img.get('loading', ''),
                    "has_alt": bool(img.get('alt'))
                })

        return {
            "total_images": len(images),
            "images_with_alt": sum(1 for img in image_analysis if img['has_alt']),
            "images": image_analysis
        }

    def analyze_forms_basic(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Basic form analysis for content analyzer"""
        forms = soup.find_all('form')

        form_analysis = []
        for form in forms:
            inputs = form.find_all(['input', 'textarea', 'select'])
            form_analysis.append({
                "action": form.get('action', ''),
                "method": form.get('method', 'GET'),
                "input_count": len(inputs),
                "has_file_upload": any(inp.get('type') == 'file' for inp in inputs)
            })

        return {
            "total_forms": len(forms),
            "forms": form_analysis
        }

    def analyze_scripts(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze JavaScript on the page"""
        scripts = soup.find_all('script')

        external_scripts = []
        inline_scripts_count = 0

        for script in scripts:
            if script.get('src'):
                external_scripts.append(script.get('src'))
            elif script.string and script.string.strip():
                inline_scripts_count += 1

        return {
            "total_scripts": len(scripts),
            "external_scripts": external_scripts,
            "external_scripts_count": len(external_scripts),
            "inline_scripts_count": inline_scripts_count
        }

    def extract_social_media_links(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract social media links"""
        social_media = {}

        social_patterns = {
            'facebook': ['facebook.com', 'fb.com'],
            'twitter': ['twitter.com', 't.co'],
            'instagram': ['instagram.com'],
            'linkedin': ['linkedin.com'],
            'youtube': ['youtube.com', 'youtu.be'],
            'pinterest': ['pinterest.com'],
            'tiktok': ['tiktok.com'],
            'snapchat': ['snapchat.com']
        }

        links = soup.find_all('a', href=True)

        for link in links:
            href = link.get('href', '').lower()
            for platform, patterns in social_patterns.items():
                if any(pattern in href for pattern in patterns):
                    social_media[platform] = link.get('href')
                    break

        return social_media

    def extract_contact_info(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract contact information"""
        text_content = soup.get_text()

        # Regex patterns for common contact info
        patterns = {
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phones': r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}',
            'urls': r'https?://[^\s<>"]+|www\.[^\s<>"]+',
        }

        contact_info = {}
        for info_type, pattern in patterns.items():
            matches = re.findall(pattern, text_content)
            contact_info[info_type] = list(set(matches))  # Remove duplicates

        return contact_info

    def analyze_seo(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze SEO elements"""
        seo_analysis = {}

        # Title analysis
        title = soup.find('title')
        seo_analysis['title'] = {
            'exists': title is not None,
            'text': title.string if title else '',
            'length': len(title.string) if title else 0,
            'optimal_length': 30 <= len(title.string) <= 60 if title else False
        }

        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        desc_content = meta_desc.get('content', '') if meta_desc else ''
        seo_analysis['meta_description'] = {
            'exists': meta_desc is not None,
            'content': desc_content,
            'length': len(desc_content),
            'optimal_length': 120 <= len(desc_content) <= 160
        }

        # Headings structure
        headings = {}
        for i in range(1, 7):
            headings[f'h{i}'] = len(soup.find_all(f'h{i}'))

        seo_analysis['headings'] = headings
        seo_analysis['has_h1'] = headings['h1'] > 0
        seo_analysis['multiple_h1'] = headings['h1'] > 1

        # Images without alt text
        images = soup.find_all('img')
        images_without_alt = [img for img in images if not img.get('alt')]
        seo_analysis['images_without_alt'] = len(images_without_alt)

        # Internal linking
        internal_links = soup.find_all('a', href=lambda x: x and not x.startswith('http'))
        seo_analysis['internal_links_count'] = len(internal_links)

        return seo_analysis

    def analyze_accessibility(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze accessibility features"""
        accessibility = {}

        # Alt text for images
        images = soup.find_all('img')
        images_with_alt = [img for img in images if img.get('alt')]
        accessibility['images_alt_ratio'] = len(images_with_alt) / len(images) if images else 0

        # Form labels
        inputs = soup.find_all('input')
        labels = soup.find_all('label')
        accessibility['form_labels_count'] = len(labels)
        accessibility['form_inputs_count'] = len(inputs)

        # ARIA attributes
        aria_elements = soup.find_all(attrs={'aria-label': True})
        accessibility['aria_labels_count'] = len(aria_elements)

        # Heading hierarchy
        headings = []
        for i in range(1, 7):
            headings.extend([(f'h{i}', i)] * len(soup.find_all(f'h{i}')))

        accessibility['proper_heading_hierarchy'] = self.check_heading_hierarchy(headings)

        return accessibility

    def check_heading_hierarchy(self, headings: List[Tuple[str, int]]) -> bool:
        """Check if heading hierarchy is proper"""
        if not headings:
            return True

        # Sort by appearance order (simplified check)
        levels = [level for _, level in headings]

        # Check if starts with h1
        if levels[0] != 1:
            return False

        # Check for proper progression (no skipping levels)
        for i in range(1, len(levels)):
            if levels[i] > levels[i - 1] + 1:
                return False

        return True

    def analyze_performance(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze performance-related elements"""
        performance = {}

        # Scripts
        scripts = soup.find_all('script')
        external_scripts = [s for s in scripts if s.get('src')]
        performance['external_scripts_count'] = len(external_scripts)

        # Stylesheets
        stylesheets = soup.find_all('link', rel='stylesheet')
        performance['external_stylesheets_count'] = len(stylesheets)

        # Images
        images = soup.find_all('img')
        lazy_images = [img for img in images if img.get('loading') == 'lazy']
        performance['lazy_loading_images'] = len(lazy_images)
        performance['total_images'] = len(images)

        # Large elements
        performance['large_elements'] = len(soup.find_all(['video', 'iframe', 'embed']))

        return performance


class WebMonitor:
    """Web monitoring and change detection"""

    def __init__(self):
        self.monitored_sites = {}
        self.change_callbacks = []

    def add_site_monitor(self, url: str, check_interval: int = 300,
                         elements_to_watch: List[str] = None) -> str:
        """Add a site to monitoring"""
        monitor_id = hashlib.md5(f"{url}_{time.time()}".encode()).hexdigest()

        self.monitored_sites[monitor_id] = {
            'url': url,
            'check_interval': check_interval,
            'elements_to_watch': elements_to_watch or ['body'],
            'last_content': None,
            'last_check': None,
            'change_count': 0,
            'created_at': datetime.now()
        }

        # Schedule monitoring
        schedule.every(check_interval).seconds.do(self.check_site_changes, monitor_id)

        return monitor_id

    def check_site_changes(self, monitor_id: str) -> Dict[str, Any]:
        """Check for changes in a monitored site"""
        if monitor_id not in self.monitored_sites:
            return {"error": "Monitor ID not found"}

        monitor_info = self.monitored_sites[monitor_id]

        try:
            session = WebSession()
            response = session.get(monitor_info['url'])
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract content to watch
            current_content = {}
            for selector in monitor_info['elements_to_watch']:
                elements = soup.select(selector)
                current_content[selector] = [elem.get_text(strip=True) for elem in elements]

            # Compare with last content
            changes_detected = False
            if monitor_info['last_content']:
                if current_content != monitor_info['last_content']:
                    changes_detected = True
                    monitor_info['change_count'] += 1

                    # Trigger callbacks
                    for callback in self.change_callbacks:
                        try:
                            callback(monitor_id, monitor_info, current_content)
                        except Exception as e:
                            logger.error(f"Change callback failed: {e}")

            # Update monitoring info
            monitor_info['last_content'] = current_content
            monitor_info['last_check'] = datetime.now()

            return {
                "monitor_id": monitor_id,
                "url": monitor_info['url'],
                "changes_detected": changes_detected,
                "total_changes": monitor_info['change_count'],
                "last_check": monitor_info['last_check'].isoformat()
            }

        except Exception as e:
            logger.error(f"Site monitoring failed for {monitor_id}: {e}")
            return {"error": str(e)}

    def add_change_callback(self, callback_func):
        """Add callback function for change notifications"""
        self.change_callbacks.append(callback_func)

    def get_monitor_status(self, monitor_id: str = None) -> Dict[str, Any]:
        """Get status of monitors"""
        if monitor_id:
            return self.monitored_sites.get(monitor_id, {"error": "Monitor not found"})
        else:
            return {
                "total_monitors": len(self.monitored_sites),
                "monitors": self.monitored_sites
            }

    def remove_monitor(self, monitor_id: str) -> bool:
        """Remove a site monitor"""
        if monitor_id in self.monitored_sites:
            del self.monitored_sites[monitor_id]
            return True
        return False

class WebSearchEngine:
    def search(self, query):
        return f"Mock search results for: {query}"

class FormAutomator:
    def fill_form(self, url, data):
        return f"Mock form fill on: {url} with {data}"

class WebAutomationWorkflow:
    """Advanced web automation workflows"""

    def __init__(self):
        self.workflows = {}
        self.session = WebSession()
        self.form_automator = SuperFormAutomator()
        self.content_analyzer = WebContentAnalyzer()

    def create_workflow(self, name: str, steps: List[Dict[str, Any]]) -> str:
        """Create a new automation workflow"""
        workflow_id = hashlib.md5(f"{name}_{time.time()}".encode()).hexdigest()

        self.workflows[workflow_id] = {
            'name': name,
            'steps': steps,
            'created_at': datetime.now(),
            'execution_count': 0,
            'last_execution': None,
            'success_rate': 0.0
        }

        return workflow_id

    async def execute_workflow(self, workflow_id: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a workflow"""
        if workflow_id not in self.workflows:
            return {"error": "Workflow not found"}

        workflow = self.workflows[workflow_id]
        variables = variables or {}

        execution_log = {
            'workflow_id': workflow_id,
            'workflow_name': workflow['name'],
            'start_time': datetime.now(),
            'steps_executed': [],
            'success': False,
            'error': None
        }

        try:
            for i, step in enumerate(workflow['steps']):
                step_result = await self.execute_workflow_step(step, variables)

                execution_log['steps_executed'].append({
                    'step_index': i,
                    'step_type': step.get('type'),
                    'success': step_result.get('success', False),
                    'result': step_result
                })

                if not step_result.get('success', False):
                    execution_log['error'] = step_result.get('error', 'Step failed')
                    break

                # Update variables with step results
                if step_result.get('variables'):
                    variables.update(step_result['variables'])

            execution_log['success'] = all(step['success'] for step in execution_log['steps_executed'])
            execution_log['end_time'] = datetime.now()
            execution_log['duration'] = (execution_log['end_time'] - execution_log['start_time']).total_seconds()

            # Update workflow statistics
            workflow['execution_count'] += 1
            workflow['last_execution'] = execution_log['end_time']

            return execution_log

        except Exception as e:
            execution_log['error'] = str(e)
            execution_log['end_time'] = datetime.now()
            return execution_log

    async def execute_workflow_step(self, step: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single workflow step"""
        step_type = step.get('type', '')

        try:
            if step_type == 'navigate':
                return await self.step_navigate(step, variables)
            elif step_type == 'fill_form':
                return await self.step_fill_form(step, variables)
            elif step_type == 'click':
                return await self.step_click(step, variables)
            elif step_type == 'extract_data':
                return await self.step_extract_data(step, variables)
            elif step_type == 'wait':
                return await self.step_wait(step, variables)
            elif step_type == 'search':
                return await self.step_search(step, variables)
            elif step_type == 'screenshot':
                return await self.step_screenshot(step, variables)
            elif step_type == 'condition':
                return await self.step_condition(step, variables)
            else:
                return {"success": False, "error": f"Unknown step type: {step_type}"}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def step_navigate(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Navigate to URL"""
        url = self.substitute_variables(step.get('url', ''), variables)

        if not self.form_automator.driver:
            self.form_automator.setup_driver()

        self.form_automator.driver.get(url)

        return {
            "success": True,
            "result": f"Navigated to {url}",
            "variables": {"current_url": self.form_automator.driver.current_url}
        }

    async def step_fill_form(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Fill form step"""
        form_data = step.get('data', {})

        # Substitute variables in form data
        for key, value in form_data.items():
            form_data[key] = self.substitute_variables(str(value), variables)

        current_url = self.form_automator.driver.current_url if self.form_automator.driver else step.get('url', '')

        result = self.form_automator.smart_form_filling(
            current_url,
            form_data,
            submit=step.get('submit', False)
        )

        return {
            "success": result.get('success', False),
            "result": result,
            "variables": {"form_result": result}
        }

    async def step_click(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Click element step"""
        selector = step.get('selector', '')

        if not self.form_automator.driver:
            return {"success": False, "error": "Driver not initialized"}

        try:
            element = self.form_automator.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )
            element.click()

            return {
                "success": True,
                "result": f"Clicked element: {selector}"
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def step_extract_data(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Extract data step"""
        selectors = step.get('selectors', {})
        extracted_data = {}

        if not self.form_automator.driver:
            return {"success": False, "error": "Driver not initialized"}

        try:
            for data_name, selector in selectors.items():
                elements = self.form_automator.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    extracted_data[data_name] = [elem.text for elem in elements]
                else:
                    extracted_data[data_name] = []

            return {
                "success": True,
                "result": extracted_data,
                "variables": {"extracted_data": extracted_data}
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def step_wait(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Wait step"""
        wait_time = step.get('seconds', 1)
        await asyncio.sleep(wait_time)

        return {
            "success": True,
            "result": f"Waited {wait_time} seconds"
        }

    async def step_search(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Search step"""
        query = self.substitute_variables(step.get('query', ''), variables)
        engines = step.get('engines', ['google'])

        searcher = SmartWebSearcher()
        results = await searcher.smart_search(query, engines)

        return {
            "success": True,
            "result": results,
            "variables": {"search_results": results}
        }

    async def step_screenshot(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Screenshot step"""
        if not self.form_automator.driver:
            return {"success": False, "error": "Driver not initialized"}

        filename = step.get('filename', f"screenshot_{int(time.time())}")
        filepath = self.form_automator.capture_screenshot(filename)

        return {
            "success": bool(filepath),
            "result": f"Screenshot saved: {filepath}",
            "variables": {"screenshot_path": filepath}
        }

    async def step_condition(self, step: Dict, variables: Dict) -> Dict[str, Any]:
        """Conditional step"""
        condition = step.get('condition', '')

        # Simple condition evaluation (can be enhanced)
        try:
            # Replace variables in condition
            condition = self.substitute_variables(condition, variables)

            # Evaluate condition (basic implementation)
            result = eval(condition)  # Note: In production, use a safer evaluation method

            return {
                "success": True,
                "result": f"Condition '{condition}' evaluated to {result}",
                "variables": {"condition_result": result}
            }

        except Exception as e:
            return {"success": False, "error": f"Condition evaluation failed: {str(e)}"}

    def substitute_variables(self, text: str, variables: Dict[str, Any]) -> str:
        """Substitute variables in text"""
        for var_name, var_value in variables.items():
            placeholder = f"{{{var_name}}}"
            text = text.replace(placeholder, str(var_value))

        return text

    def get_workflow_info(self, workflow_id: str = None) -> Dict[str, Any]:
        """Get workflow information"""
        if workflow_id:
            return self.workflows.get(workflow_id, {"error": "Workflow not found"})
        else:
            return {
                "total_workflows": len(self.workflows),
                "workflows": self.workflows
            }

    def delete_workflow(self, workflow_id: str) -> bool:
        """Delete a workflow"""
        if workflow_id in self.workflows:
            del self.workflows[workflow_id]
            return True
        return False


# Utility classes and functions

class WebDataExtractor:
    """Advanced data extraction from web pages"""

    def __init__(self):
        self.session = WebSession()

    def extract_tables(self, url: str) -> List[Dict[str, Any]]:
        """Extract all tables from a webpage"""
        try:
            response = self.session.get(url)
            tables = pd.read_html(response.text)

            extracted_tables = []
            for i, table in enumerate(tables):
                extracted_tables.append({
                    "table_index": i,
                    "columns": table.columns.tolist(),
                    "rows": len(table),
                    "data": table.to_dict('records')
                })

            return extracted_tables

        except Exception as e:
            logger.error(f"Table extraction failed: {e}")
            return []

    def extract_structured_data(self, url: str) -> Dict[str, Any]:
        """Extract structured data (JSON-LD, microdata, etc.)"""
        try:
            response = self.session.get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            structured_data = {
                "json_ld": [],
                "microdata": [],
                "rdfa": [],
                "open_graph": {},
                "twitter_cards": {}
            }

            # JSON-LD
            json_scripts = soup.find_all('script', {'type': 'application/ld+json'})
            for script in json_scripts:
                try:
                    data = json.loads(script.string)
                    structured_data["json_ld"].append(data)
                except:
                    pass

            # Open Graph
            og_tags = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))
            for tag in og_tags:
                prop = tag.get('property', '').replace('og:', '')
                structured_data["open_graph"][prop] = tag.get('content', '')

            # Twitter Cards
            twitter_tags = soup.find_all('meta', attrs={'name': lambda x: x and x.startswith('twitter:')})
            for tag in twitter_tags:
                name = tag.get('name', '').replace('twitter:', '')
                structured_data["twitter_cards"][name] = tag.get('content', '')

            return structured_data

        except Exception as e:
            logger.error(f"Structured data extraction failed: {e}")
            return {}


class WebPerformanceTester:
    """Web performance testing and analysis"""

    def __init__(self):
        self.session = WebSession()

    def measure_page_speed(self, url: str) -> Dict[str, Any]:
        """Measure basic page loading performance"""
        try:
            start_time = time.time()

            response = self.session.get(url)

            end_time = time.time()
            total_time = end_time - start_time

            # Parse response
            soup = BeautifulSoup(response.text, 'html.parser')

            # Count resources
            images = len(soup.find_all('img'))
            scripts = len(soup.find_all('script'))
            stylesheets = len(soup.find_all('link', rel='stylesheet'))

            return {
                "url": url,
                "response_time": total_time,
                "status_code": response.status_code,
                "content_size": len(response.content),
                "html_size": len(response.text),
                "resource_counts": {
                    "images": images,
                    "scripts": scripts,
                    "stylesheets": stylesheets
                },
                "headers": dict(response.headers),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            return {"error": str(e)}

    def analyze_core_web_vitals(self, url: str) -> Dict[str, Any]:
        """Analyze Core Web Vitals using Selenium"""
        try:
            # This would require a more sophisticated implementation
            # using Chrome DevTools or other performance APIs
            return {
                "url": url,
                "note": "Core Web Vitals analysis requires advanced browser automation",
                "suggestion": "Use Google PageSpeed Insights API for accurate measurements"
            }

        except Exception as e:
            return {"error": str(e)}


# Main utility functions

async def quick_web_search(query: str, engines: List[str] = None, max_results: int = 5) -> Dict[str, Any]:
    """Quick web search across multiple engines"""
    searcher = SmartWebSearcher()
    try:
        return await searcher.smart_search(query, engines or ['google', 'bing'], max_results)
    finally:
        await searcher.session.close()


async def quick_form_fill(url: str, data: Dict[str, Any], submit: bool = False) -> Dict[str, Any]:
    """Quick form filling"""
    automator = SuperFormAutomator()
    try:
        return automator.smart_form_filling(url, data, submit)
    finally:
        automator.close()


def quick_page_analysis(url: str) -> Dict[str, Any]:
    """Quick page content analysis"""
    analyzer = WebContentAnalyzer()
    return analyzer.analyze_page_content(url)


def extract_page_data(url: str, data_type: str = 'all') -> Dict[str, Any]:
    """Extract specific data from a webpage"""
    extractor = WebDataExtractor()

    if data_type == 'tables':
        return {"tables": extractor.extract_tables(url)}
    elif data_type == 'structured':
        return extractor.extract_structured_data(url)
    else:
        return {
            "tables": extractor.extract_tables(url),
            "structured_data": extractor.extract_structured_data(url)
        }


# Initialize directories
def setup_web_directories():
    """Setup required directories"""
    for directory in [WebConfig.DOWNLOADS_DIR, WebConfig.SCREENSHOTS_DIR, WebConfig.TEMP_DIR]:
        directory.mkdir(exist_ok=True)


# Main execution
if __name__ == "__main__":
    # Setup directories
    setup_web_directories()


    # Example usage
    async def demo():
        """Demo the web tools"""
        print("🌐 Mega404r Web Tools Demo")

        # Search demo
        print("\n🔍 Search Demo:")
        search_results = await quick_web_search("Python web scraping", max_results=3)
        print(f"Found {len(search_results.get('results', []))} results")

        # Page analysis demo
        print("\n📊 Page Analysis Demo:")
        analysis = quick_page_analysis("https://httpbin.org/forms/post")
        print(f"Page title: {analysis.get('title', 'N/A')}")
        print(f"Forms found: {analysis.get('forms', {}).get('total_forms', 0)}")

        print("\n✅ Demo completed!")


    # Run demo
    asyncio.run(demo())
