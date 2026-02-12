#!/usr/bin/env python3
"""
Website Auto-Updater with Change Detection
Automatically updates website content and highlights changes
"""

import requests
import hashlib
import json
import os
import logging
import time
from datetime import datetime
from difflib import HtmlDiff
from typing import Dict, List, Optional, Tuple
import argparse
import re


class WebsiteUpdater:
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.setup_logging()
        self.config = self.load_config()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('site_updater.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def reload_config(self):
        """Reload configuration from file"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"Config file {self.config_file} not found. Using defaults.")
            self.config = {
                "websites": [],
                "output_dir": "reports",
                "backup_dir": "backups",
                "check_interval": 30
            }
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in config file: {e}")
            raise
        
    def load_config(self) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"Config file {self.config_file} not found. Using defaults.")
            return {
                "websites": [],
                "output_dir": "reports",
                "backup_dir": "backups",
                "check_interval": 3600
            }
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in config file: {e}")
            raise
            
    def get_content_hash(self, content: str) -> str:
        """Generate SHA-256 hash of content"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
        
    def fetch_website_content(self, url: str, headers: Optional[Dict] = None) -> Optional[str]:
        """Fetch content from website URL"""
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch {url}: {e}")
            return None
            
    def load_previous_hash(self, url: str) -> Optional[str]:
        """Load previously stored hash for URL"""
        hash_file = f"hashes/{hashlib.md5(url.encode()).hexdigest()}.hash"
        try:
            with open(hash_file, 'r') as f:
                return f.read().strip()
        except FileNotFoundError:
            return None
            
    def save_current_hash(self, url: str, content_hash: str):
        """Save current hash for URL"""
        os.makedirs("hashes", exist_ok=True)
        hash_file = f"hashes/{hashlib.md5(url.encode()).hexdigest()}.hash"
        with open(hash_file, 'w') as f:
            f.write(content_hash)
            
    def load_previous_content(self, url: str) -> Optional[str]:
        """Load previously stored content for URL"""
        content_file = f"backups/{hashlib.md5(url.encode()).hexdigest()}.html"
        try:
            with open(content_file, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return None
            
    def save_current_content(self, url: str, content: str):
        """Save current content for URL"""
        os.makedirs("backups", exist_ok=True)
        content_file = f"backups/{hashlib.md5(url.encode()).hexdigest()}.html"
        with open(content_file, 'w', encoding='utf-8') as f:
            f.write(content)
            
    def generate_diff_report(self, old_content: str, new_content: str, url: str) -> str:
        """Generate HTML diff report"""
        html_diff = HtmlDiff()
        diff_table = html_diff.make_table(
            old_content.splitlines(),
            new_content.splitlines(),
            fromdesc=f'Previous {url}',
            todesc=f'Current {url}',
            context=True,
            numlines=3
        )
        
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Website Changes Report - {url}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .diff-table {{ border-collapse: collapse; width: 100%; }}
                .diff_table td {{ border: 1px solid #ccc; padding: 5px; font-family: monospace; }}
                .diff_add {{ background-color: #d4edda; }}
                .diff_chg {{ background-color: #fff3cd; }}
                .diff_sub {{ background-color: #f8d7da; }}
                .header {{ background-color: #f8f9fa; padding: 10px; margin-bottom: 20px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Website Changes Report</h1>
                <p><strong>URL:</strong> {url}</p>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            {diff_table}
        </body>
        </html>
        """
        
        return html_template
        
    def save_diff_report(self, url: str, diff_html: str):
        """Save diff report to file"""
        os.makedirs(self.config.get("output_dir", "reports"), exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{self.config.get('output_dir', 'reports')}/changes_{hashlib.md5(url.encode()).hexdigest()}_{timestamp}.html"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(diff_html)
            
        self.logger.info(f"Diff report saved: {filename}")
        return filename
        
    def check_website(self, website_config: Dict) -> Tuple[bool, Optional[str]]:
        """Check a single website for changes"""
        url = website_config["url"]
        headers = website_config.get("headers", {})
        
        self.logger.info(f"Checking website: {url}")
        
        # Fetch current content
        current_content = self.fetch_website_content(url, headers)
        if current_content is None:
            return False, None
            
        # Generate current hash
        current_hash = self.get_content_hash(current_content)
        
        # Load previous hash
        previous_hash = self.load_previous_hash(url)
        
        if previous_hash is None:
            # First time checking this website
            self.logger.info(f"First time checking {url}")
            self.save_current_hash(url, current_hash)
            self.save_current_content(url, current_content)
            return True, None
            
        if current_hash == previous_hash:
            # No changes detected
            self.logger.info(f"No changes detected for {url}")
            return True, None
            
        # Changes detected
        self.logger.info(f"Changes detected for {url}")
        
        # Get if a CA exists on the html
        solana_pattern = r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b"
        solana_addresses = re.findall(solana_pattern, current_content)
        if solana_addresses:
            self.logger.info(f"Solana addresses found in {url}: {solana_addresses}")
        else:
            self.logger.info(f"No Solana addresses found in {url}")
        
        # Load previous content for diff
        previous_content = self.load_previous_content(url)
        if previous_content:
            # Generate diff report
            diff_html = self.generate_diff_report(previous_content, current_content, url)
            diff_file = self.save_diff_report(url, diff_html)
        else:
            diff_file = None
            
        # Update stored hash and content
        self.save_current_hash(url, current_hash)
        self.save_current_content(url, current_content)
        
        return True, diff_file
        
    def check_all_websites(self) -> Dict[str, Tuple[bool, Optional[str]]]:
        """Check all configured websites"""
        results = {}
        
        for website in self.config.get("websites", []):
            if "url" not in website:
                self.logger.warning("Website config missing 'url' field, skipping")
                continue
                
            success, diff_file = self.check_website(website)
            results[website["url"]] = (success, diff_file)
            
        return results
        
    def run_continuous(self):
        """Run continuous monitoring"""
        # Reload config to get latest values
        self.reload_config()
        interval = self.config.get('check_interval', 2)
        
        self.logger.info("Starting continuous website monitoring")
        self.logger.info(f"Checking every {interval} seconds")
        self.logger.info("Press Ctrl+C to stop")
        
        try:
            while True:
                self.logger.info("=" * 50)
                self.logger.info(f"Starting check cycle at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                results = self.check_all_websites()
                
                # Print summary of changes
                changes_found = False
                for url, (success, diff_file) in results.items():
                    if success:
                        if diff_file:
                            self.logger.info(f"[CHANGES DETECTED] {url}")
                            self.logger.info(f"   Report saved: {diff_file}")
                            changes_found = True
                        else:
                            self.logger.info(f"[No changes] {url}")
                    else:
                        self.logger.error(f"[Failed] {url}")
                
                if not changes_found:
                    self.logger.info("No changes detected on any website")
                
                # Wait for next check
                self.reload_config()  # Reload config each cycle
                interval = self.config.get('check_interval', 2)
                self.logger.info(f"Next check in {interval} seconds...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.logger.info("\nMonitoring stopped by user")
        except Exception as e:
            self.logger.error(f"Monitoring error: {e}")
            raise

    def run(self):
        """Main execution method"""
        if not self.config.get("websites"):
            self.logger.warning("No websites configured")
            return
            
        # Check if continuous mode is enabled
        if self.config.get("continuous", True):
            self.run_continuous()
        else:
            # Single run mode
            self.logger.info("Starting single website check")
            results = self.check_all_websites()
            
            # Print summary
            self.logger.info("Update check completed")
            for url, (success, diff_file) in results.items():
                if success:
                    if diff_file:
                        self.logger.info(f"🔄 Changes detected for {url} (Report: {diff_file})")
                    else:
                        self.logger.info(f"✓ No changes for {url}")
                else:
                    self.logger.error(f"✗ Failed to check {url}")


def main():
    parser = argparse.ArgumentParser(description="Website Auto-Updater with Change Detection")
    parser.add_argument("--config", "-c", default="config.json", help="Configuration file path")
    parser.add_argument("--init", action="store_true", help="Create sample configuration file")
    
    args = parser.parse_args()
    
    if args.init:
        create_sample_config()
        return
        
    updater = WebsiteUpdater(args.config)
    updater.run()


def create_sample_config():
    """Create a sample configuration file"""
    sample_config = {
        "websites": [
            {
                "url": "https://example.com",
                "headers": {
                    "User-Agent": "Website-Updater/1.0"
                }
            },
            {
                "url": "https://httpbin.org/html",
                "headers": {}
            }
        ],
        "output_dir": "reports",
        "backup_dir": "backups",
        "check_interval": 5,
        "continuous": True
    }
    
    with open("config.json", "w") as f:
        json.dump(sample_config, f, indent=2)
        
    print("Sample configuration file created: config.json")
    print("Please edit the file to add your websites and settings.")


if __name__ == "__main__":
    main()
