#!/usr/bin/env python3
"""
Continuous UPS + FedEx Website Finder - Searches for websites selling both UPS and FedEx services
Prioritizes combined UPS+FedEx services, then individual services
Outputs results to text file in real-time
"""

import requests
import time
import re
import yaml
import json
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from typing import List, Dict, Set
import argparse
from ddgs import DDGS
import signal
import sys
from datetime import datetime


class ContinuousUPSFinder:
    def __init__(
        self, config_file: str = "config.yaml", output_file: str = "ups_results.txt"
    ):
        self.config = self.load_config(config_file)
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        )
        self.found_websites = set()
        self.excluded_domains = {
            # UPS official domains
            "ups.com",
            "www.ups.com",
            "ups.net",
            "www.ups.net",
            "ups.org",
            "www.ups.org",
            "ups.info",
            "www.ups.info",
            # FedEx official domains
            "fedex.com",
            "www.fedex.com",
            "fedex.net",
            "www.fedex.net",
            "fedex.org",
            "www.fedex.org",
            "fedex.info",
            "www.fedex.info",
        }
        self.output_file = output_file
        self.results_count = 0
        self.start_time = datetime.now()

        # Setup signal handler for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)

        # Initialize output file
        self.init_output_file()

    def signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        print(f"\n\n⏹️  Search interrupted by user (Signal: {signum})")
        self.print_final_summary()
        sys.exit(0)

    def init_output_file(self):
        """Initialize the output file with header"""
        with open(self.output_file, "w") as f:
            f.write("=" * 80 + "\n")
            f.write("UPS + FEDEX WEBSITE FINDER - CONTINUOUS SEARCH RESULTS\n")
            f.write("=" * 80 + "\n")
            f.write(f"Started: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Output File: {self.output_file}\n")
            f.write("=" * 80 + "\n\n")

    def load_config(self, config_file: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_file, "r") as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            print(f"⚠️  Config file {config_file} not found. Using default settings.")
            return {
                "google": {"api_key": "", "search_engine_id": ""},
                "duckduckgo": {"enabled": True, "max_results_per_query": 10},
                "search": {"delay_between_requests": 1, "timeout": 10},
            }

    def is_excluded_domain(self, url: str) -> bool:
        """Check if domain should be excluded"""
        try:
            domain = urlparse(url).netloc.lower()
            return any(excluded in domain for excluded in self.excluded_domains)
        except:
            return True

    def get_search_queries(self) -> List[str]:
        """Generate comprehensive search queries prioritizing UPS+FedEx combined services"""
        queries = [
            # Priority 1: Combined UPS + FedEx services (most important)
            "ups fedex accounts labels for sale",
            "ups fedex shipping accounts marketplace",
            "ups fedex labels wholesale reseller",
            "ups fedex accounts buy purchase",
            "ups fedex shipping services provider",
            "ups fedex labels discount bulk",
            "ups fedex accounts reseller program",
            "ups fedex shipping marketplace",
            "ups fedex labels ecommerce",
            "ups fedex accounts management",
            # Priority 2: UPS + FedEx individual services
            "ups account fedex account for sale",
            "ups labels fedex labels wholesale",
            "ups shipping fedex shipping reseller",
            "ups account fedex account marketplace",
            "ups labels fedex labels discount",
            "ups shipping fedex shipping provider",
            "ups account fedex account buy",
            "ups labels fedex labels bulk",
            "ups shipping fedex shipping services",
            "ups account fedex account reseller",
            # Priority 3: FedEx specific services
            "fedex account for sale",
            "buy fedex shipping labels",
            "fedex labels wholesale",
            "fedex shipping account reseller",
            "fedex labels discount",
            "fedex account marketplace",
            "fedex shipping service provider",
            "fedex account rental",
            "fedex labels bulk purchase",
            "fedex shipping reseller",
            "fedex account prepaid",
            "fedex labels ecommerce",
            "fedex shipping account buy",
            "fedex labels marketplace",
            "fedex account reseller program",
            "fedex shipping discounts",
            "fedex labels for sale",
            "fedex account management",
            "fedex shipping services",
            "fedex labels provider",
            # Priority 4: UPS specific services (existing)
            "ups account for sale",
            "buy ups shipping labels",
            "ups labels wholesale",
            "ups shipping account reseller",
            "ups labels discount",
            "ups account marketplace",
            "ups shipping service provider",
            "ups account rental",
            "ups labels bulk purchase",
            "ups shipping reseller",
            "ups account prepaid",
            "ups labels ecommerce",
            "ups shipping account buy",
            "ups labels marketplace",
            "ups account reseller program",
            "ups shipping discounts",
            "ups labels for sale",
            "ups account management",
            "ups shipping services",
            "ups labels provider",
        ]
        return queries

    def search_google_custom(self, query: str, num_results: int = 10) -> List[str]:
        """Search using Google Custom Search API"""
        api_key = self.config.get("google", {}).get("api_key")
        search_engine_id = self.config.get("google", {}).get("search_engine_id")

        if not api_key or not search_engine_id:
            return []

        try:
            enhanced_query = f"{query} -site:ups.com -site:ups.net -site:ups.org -site:fedex.com -site:fedex.net -site:fedex.org"
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": api_key,
                "cx": search_engine_id,
                "q": enhanced_query,
                "num": min(num_results, 10),
            }

            response = self.session.get(
                url, params=params, timeout=self.config["search"]["timeout"]
            )
            response.raise_for_status()

            data = response.json()
            urls = []

            if "items" in data:
                for item in data["items"]:
                    url = item.get("link", "")
                    if url and not self.is_excluded_domain(url):
                        urls.append(url)

            return urls

        except Exception as e:
            return []

    def search_duckduckgo(self, query: str, num_results: int = 10) -> List[str]:
        """Search using DuckDuckGo"""
        if not self.config.get("duckduckgo", {}).get("enabled", True):
            return []

        try:
            enhanced_query = f"{query} -site:ups.com -site:ups.net -site:ups.org -site:fedex.com -site:fedex.net -site:fedex.org"

            with DDGS() as ddgs:
                results = list(
                    ddgs.text(
                        enhanced_query, max_results=num_results, safesearch="moderate"
                    )
                )
                urls = []

                for result in results:
                    url = result.get("href", "")
                    if url and not self.is_excluded_domain(url):
                        urls.append(url)

                return urls

        except Exception as e:
            return []

    def analyze_website(self, url: str) -> Dict:
        """Analyze website content for UPS-related selling indicators"""
        try:
            response = self.session.get(url, timeout=self.config["search"]["timeout"])
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")
            text_content = soup.get_text().lower()

            # Selling indicators
            selling_keywords = [
                "buy",
                "purchase",
                "sell",
                "sale",
                "price",
                "cost",
                "order",
                "add to cart",
                "checkout",
                "payment",
                "shipping",
                "delivery",
                "shop",
                "store",
                "marketplace",
                "wholesale",
                "discount",
            ]

            # UPS-related keywords
            ups_keywords = [
                "ups account",
                "ups labels",
                "ups shipping",
                "ups tracking",
                "ups service",
                "ups delivery",
                "ups package",
                "ups rates",
                "ups discount",
                "ups prepaid",
                "ups reseller",
            ]

            # FedEx-related keywords
            fedex_keywords = [
                "fedex account",
                "fedex labels",
                "fedex shipping",
                "fedex tracking",
                "fedex service",
                "fedex delivery",
                "fedex package",
                "fedex rates",
                "fedex discount",
                "fedex prepaid",
                "fedex reseller",
            ]

            # Combined service keywords (bonus points)
            combined_keywords = [
                "ups fedex",
                "ups and fedex",
                "ups fedex accounts",
                "ups fedex labels",
                "ups fedex shipping",
                "ups fedex services",
                "ups fedex reseller",
                "ups fedex marketplace",
            ]

            selling_score = sum(
                1 for keyword in selling_keywords if keyword in text_content
            )
            ups_score = sum(1 for keyword in ups_keywords if keyword in text_content)
            fedex_score = sum(
                1 for keyword in fedex_keywords if keyword in text_content
            )
            combined_score = sum(
                2 for keyword in combined_keywords if keyword in text_content
            )  # Double points for combined services

            # Extract prices
            price_pattern = r"\$[\d,]+\.?\d*"
            prices = list(set(re.findall(price_pattern, text_content)))[:5]

            # Extract emails
            email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
            emails = list(set(re.findall(email_pattern, text_content)))[:3]

            # Extract phone numbers
            phone_pattern = r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}"
            phones = list(set(re.findall(phone_pattern, text_content)))[:3]

            return {
                "url": url,
                "title": soup.title.string if soup.title else "No title",
                "selling_score": selling_score,
                "ups_score": ups_score,
                "fedex_score": fedex_score,
                "combined_score": combined_score,
                "total_score": selling_score + ups_score + fedex_score + combined_score,
                "prices_found": prices,
                "emails_found": emails,
                "phones_found": phones,
                "status": "success",
                "content_length": len(text_content),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

        except Exception as e:
            return {
                "url": url,
                "status": "error",
                "error": str(e),
                "total_score": 0,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

    def write_result_to_file(self, result: Dict):
        """Write individual result to output file"""
        with open(self.output_file, "a") as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"Result #{self.results_count + 1} - {result['timestamp']}\n")
            f.write(f"{'='*60}\n")

            if result["status"] == "success":
                f.write(f"URL: {result['url']}\n")
                f.write(f"Title: {result['title']}\n")
                f.write(
                    f"Relevance Score: {result['total_score']} (Selling: {result['selling_score']}, UPS: {result['ups_score']}, FedEx: {result['fedex_score']}, Combined: {result['combined_score']})\n"
                )

                if result["prices_found"]:
                    f.write(f"Prices Found: {', '.join(result['prices_found'])}\n")
                if result["emails_found"]:
                    f.write(f"Contact Emails: {', '.join(result['emails_found'])}\n")
                if result["phones_found"]:
                    f.write(f"Phone Numbers: {', '.join(result['phones_found'])}\n")

                f.write(f"Content Length: {result['content_length']} characters\n")
            else:
                f.write(f"URL: {result['url']}\n")
                f.write(f"Status: ERROR\n")
                f.write(f"Error: {result['error']}\n")

            f.write(f"{'='*60}\n")
            f.flush()  # Ensure data is written immediately

    def print_progress(
        self, query_num: int, total_queries: int, query: str, results_found: int
    ):
        """Print progress information"""
        elapsed = datetime.now() - self.start_time
        print(f"\n📋 Query {query_num}/{total_queries}: {query}")
        print(f"   ⏱️  Elapsed: {elapsed}")
        print(f"   📊 Total Results Found: {self.results_count}")
        print(f"   📄 Output File: {self.output_file}")

    def find_ups_websites_continuous(self):
        """Main method to find UPS-related selling websites continuously"""
        print("🔍 Starting CONTINUOUS UPS + FedEx website discovery...")
        print(f"📄 Results will be saved to: {self.output_file}")
        print("⏹️  Press Ctrl+C to stop and save results")
        print("=" * 80)

        queries = self.get_search_queries()
        all_results = []

        for i, query in enumerate(queries):
            self.print_progress(i + 1, len(queries), query, self.results_count)

            # Search both Google and DuckDuckGo
            google_urls = self.search_google_custom(query, 10)
            duckduckgo_urls = self.search_duckduckgo(query, 10)

            # Combine and deduplicate URLs
            all_urls = list(set(google_urls + duckduckgo_urls))
            print(f"   🔍 Found {len(all_urls)} unique URLs")

            for url in all_urls:
                if url in self.found_websites:
                    continue

                self.found_websites.add(url)
                result = self.analyze_website(url)
                all_results.append(result)
                self.results_count += 1

                # Write result to file immediately
                self.write_result_to_file(result)

                # Print to console
                if result["status"] == "success":
                    score_breakdown = f"Total: {result['total_score']}"
                    if result["combined_score"] > 0:
                        score_breakdown += f" (UPS+FedEx: {result['combined_score']})"
                    if result["ups_score"] > 0:
                        score_breakdown += f" (UPS: {result['ups_score']})"
                    if result["fedex_score"] > 0:
                        score_breakdown += f" (FedEx: {result['fedex_score']})"
                    print(
                        f"   ✅ #{self.results_count}: {result['url']} ({score_breakdown})"
                    )
                else:
                    print(f"   ❌ #{self.results_count}: {result['url']} (Error)")

                # Rate limiting
                time.sleep(self.config["search"]["delay_between_requests"])

        return all_results

    def print_final_summary(self):
        """Print final summary"""
        elapsed = datetime.now() - self.start_time
        print(f"\n\n{'='*80}")
        print("🏁 SEARCH COMPLETED")
        print(f"{'='*80}")
        print(f"⏱️  Total Time: {elapsed}")
        print(f"📊 Total Results: {self.results_count}")
        print(f"📄 Results saved to: {self.output_file}")
        print(f"🌐 Unique websites analyzed: {len(self.found_websites)}")
        print("=" * 80)

        # Write final summary to file
        with open(self.output_file, "a") as f:
            f.write(f"\n\n{'='*80}\n")
            f.write("SEARCH COMPLETED\n")
            f.write(f"{'='*80}\n")
            f.write(f"Ended: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Time: {elapsed}\n")
            f.write(f"Total Results: {self.results_count}\n")
            f.write(f"Unique Websites: {len(self.found_websites)}\n")
            f.write(f"{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Continuous UPS + FedEx Website Finder"
    )
    parser.add_argument(
        "--output", type=str, default="ups_results.txt", help="Output text file"
    )
    parser.add_argument(
        "--config", type=str, default="config.yaml", help="Configuration file"
    )

    args = parser.parse_args()

    finder = ContinuousUPSFinder(args.config, args.output)

    try:
        results = finder.find_ups_websites_continuous()
        finder.print_final_summary()

    except KeyboardInterrupt:
        print("\n⏹️  Search interrupted by user")
        finder.print_final_summary()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        finder.print_final_summary()


if __name__ == "__main__":
    main()
