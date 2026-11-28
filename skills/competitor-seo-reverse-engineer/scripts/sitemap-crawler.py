#!/usr/bin/env python3
"""
Competitor Sitemap Crawler
Implements the viral SEO reverse-engineering strategy:
1. Parse competitor sitemap.xml
2. Extract all URLs with lastmod dates  
3. Output to CSV for content calendar planning

Usage: sitemap-crawler.py <sitemap_url> > output.csv
"""

import csv
import re
import sys
from datetime import datetime
from urllib.parse import urlparse

def parse_sitemap(xml_content, base_url):
    """Extract URLs and lastmod dates from sitemap.xml"""
    urls = []
    loc_pattern = r'<loc>(.*?)</loc>'
    lastmod_pattern = r'<lastmod>(.*?)</lastmod>'
    
    locs = re.findall(loc_pattern, xml_content)
    lastmods = re.findall(lastmod_pattern, xml_content)
    
    for i, loc in enumerate(locs):
        url_data = {
            'url': loc,
            'lastmod': lastmods[i] if i < len(lastmods) else '',
            'path': urlparse(loc).path,
            'type': 'general',
            'suggestion': f"Analyze: {urlparse(loc).path}"
        }
        urls.append(url_data)
    
    return urls

def analyze_content_gaps(urls):
    """Identify potential content gaps based on URL patterns"""
    gap_opportunities = []
    
    for url in urls:
        path = url['path'].lower()
        
        if '/signup/' in path or '/register' in path:
            gap_opportunities.append({
                'path_pattern': '/signup',
                'type': 'conversion',
                'suggestion': f"Create comparison page for {url['path'].split('/')[-2]}"
            })
        elif '/blog/' in path or '/posts/' in path:
            gap_opportunities.append({
                'path_pattern': '/blog',
                'type': 'content',
                'suggestion': f"Research: {url['path']}"
            })
        elif '/products/' in path or '/services/' in path:
            gap_opportunities.append({
                'path_pattern': '/products',
                'type': 'product',
                'suggestion': f"Keyword research for: {url['path']}"
            })
    
    return gap_opportunities

def main():
    import urllib.request
    
    if len(sys.argv) < 2:
        print("Usage: python sitemap-crawler.py <sitemap_url>", file=sys.stderr)
        sys.exit(1)
    
    sitemap_url = sys.argv[1]
    
    try:
        with urllib.request.urlopen(sitemap_url, timeout=10) as response:
            xml_content = response.read().decode('utf-8')
    except Exception as e:
        print(f"Error fetching sitemap: {e}", file=sys.stderr)
        sys.exit(1)
    
    urls = parse_sitemap(xml_content, sitemap_url)
    gaps = analyze_content_gaps(urls)
    
    fieldnames = ['url', 'lastmod', 'path', 'type', 'suggestion']
    writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames, extrasaction='ignore')
    writer.writeheader()
    
    for url in urls:
        # Match gaps to URLs
        matched = False
        for gap in gaps:
            if gap['path_pattern'] in url['path']:
                url['type'] = gap['type']
                url['suggestion'] = gap['suggestion']
                matched = True
                break
        
        if not matched:
            url['type'] = 'general'
            url['suggestion'] = f"Analyze: {url['path']}"
        
        writer.writerow(url)

if __name__ == '__main__':
    main()