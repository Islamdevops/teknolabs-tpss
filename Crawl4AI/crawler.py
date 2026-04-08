"""
TP4 - Web Crawling for LLMs (Complete version without crawl4ai)
Using requests + BeautifulSoup instead
"""

import requests
from bs4 import BeautifulSoup
from xml.etree import ElementTree
from typing import List, Dict
import time
import os
from datetime import datetime

# Create output directory
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 70)
print("🕷️  TP4: WEB CRAWLING FOR LLMs")
print("=" * 70)

# ============ 1. SINGLE PAGE CRAWL ============
print("\n" + "=" * 70)
print("📄 PART 1: SINGLE PAGE CRAWL")
print("=" * 70)

def crawl_single_page(url: str) -> Dict:
    """Crawl a single page and extract content"""
    print(f"\n🌐 Crawling: {url}")
    
    try:
        # Add headers to look like a real browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title = soup.find('title')
        title_text = title.get_text().strip() if title else "No title"
        
        # Extract all text
        text = soup.get_text()
        
        # Clean text (remove empty lines, extra spaces)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        clean_text = '\n'.join(lines)
        
        # Convert to markdown-like format
        markdown = f"# {title_text}\n\n"
        markdown += clean_text[:5000]  # Limit to 5000 chars for demo
        
        result = {
            'url': url,
            'title': title_text,
            'content_length': len(clean_text),
            'markdown': markdown,
            'success': True
        }
        
        print(f"   ✅ Title: {title_text[:50]}")
        print(f"   📊 Content length: {len(clean_text)} characters")
        
        # Save to file
        filename = url.replace('https://', '').replace('http://', '').replace('/', '_')[:50]
        with open(os.path.join(OUTPUT_DIR, f"{filename}.md"), 'w', encoding='utf-8') as f:
            f.write(markdown)
        print(f"   💾 Saved to: {OUTPUT_DIR}/{filename}.md")
        
        return result
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {'url': url, 'success': False, 'error': str(e)}

# Test single page
single_result = crawl_single_page("https://ai.pydantic.dev/")

# ============ 2. ETHICS OF WEB SCRAPING ============
print("\n" + "=" * 70)
print("⚖️  PART 2: ETHICS OF WEB SCRAPING")
print("=" * 70)

def check_robots_txt(site_url: str):
    """Check robots.txt for scraping rules"""
    robots_url = site_url.rstrip('/') + "/robots.txt"
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(robots_url, headers=headers, timeout=10)
        if response.status_code == 200:
            print(f"\n✅ robots.txt found for {site_url}")
            print(f"   Content preview:")
            lines = response.text.split('\n')[:10]
            for line in lines:
                if line.strip():
                    print(f"   {line[:80]}")
            return True
        else:
            print(f"\n⚠️ No robots.txt found for {site_url}")
            return False
    except Exception as e:
        print(f"\n❌ Error fetching robots.txt: {e}")
        return False

print("\nChecking robots.txt for example sites:")
check_robots_txt("https://ai.pydantic.dev")
check_robots_txt("https://github.com")

print("\n" + "=" * 50)
print("📌 WEB SCRAPING BEST PRACTICES:")
print("=" * 50)
print("1. ✅ Always check robots.txt before scraping")
print("2. ✅ Add delays between requests (be respectful)")
print("3. ✅ Identify your bot with User-Agent header")
print("4. ✅ Don't overload servers (limit concurrent requests)")
print("5. ✅ Cache responses to avoid repeated requests")

# ============ 3. SITEMAP CRAWLING (Multiple Pages) ============
print("\n" + "=" * 70)
print("🗺️  PART 3: SITEMAP CRAWLING (Multiple Pages)")
print("=" * 70)

def get_sitemap_urls(sitemap_url: str, max_urls: int = 15) -> List[str]:
    """Fetch all URLs from sitemap.xml"""
    print(f"\n📡 Fetching sitemap: {sitemap_url}")
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(sitemap_url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parse XML
        root = ElementTree.fromstring(response.content)
        
        # Handle namespace
        namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = [loc.text for loc in root.findall('.//ns:loc', namespace)]
        
        print(f"✅ Found {len(urls)} URLs in sitemap")
        return urls[:max_urls]
        
    except Exception as e:
        print(f"❌ Error fetching sitemap: {e}")
        return []

def crawl_multiple_pages(urls: List[str], delay: float = 0.5) -> List[Dict]:
    """Crawl multiple pages with delay between requests"""
    print(f"\n📚 Crawling {len(urls)} pages with {delay}s delay...")
    print("-" * 50)
    
    results = []
    
    for i, url in enumerate(urls):
        print(f"\n[{i+1}/{len(urls)}] Crawling...")
        result = crawl_single_page(url)
        results.append(result)
        
        # Be respectful - add delay
        if i < len(urls) - 1:
            time.sleep(delay)
    
    return results

# Get URLs from sitemap
sitemap_url = "https://ai.pydantic.dev/sitemap.xml"
sitemap_urls = get_sitemap_urls(sitemap_url)

if sitemap_urls:
    print(f"\n📋 First 5 URLs from sitemap:")
    for url in sitemap_urls[:5]:
        print(f"   - {url}")
    
    # Crawl multiple pages
    multi_results = crawl_multiple_pages(sitemap_urls[:5], delay=0.5)
    
    # Summary
    success_count = sum(1 for r in multi_results if r.get('success'))
    print(f"\n" + "=" * 50)
    print(f"📊 CRAWLING SUMMARY:")
    print(f"   ✅ Success: {success_count}/{len(multi_results)}")
    print(f"   📁 Output directory: {OUTPUT_DIR}/")
    
    # Save combined markdown for LLM
    combined_markdown = "# Crawled Documentation\n\n"
    for r in multi_results:
        if r.get('success'):
            combined_markdown += f"\n## {r.get('title', 'No title')}\n"
            combined_markdown += f"**URL:** {r.get('url')}\n\n"
            combined_markdown += r.get('markdown', '')[:1000]
            combined_markdown += "\n\n---\n\n"
    
    with open(os.path.join(OUTPUT_DIR, "combined_for_llm.md"), 'w', encoding='utf-8') as f:
        f.write(combined_markdown)
    print(f"   💾 Combined LLM output: {OUTPUT_DIR}/combined_for_llm.md")

# ============ 4. WHY CRAWL4AI? ============
print("\n" + "=" * 70)
print("📊 PART 4: WHY CRAWL4AI? (Comparison)")
print("=" * 70)

print("""
╔══════════════════════╦══════════════════════════════════════╦══════════════════════════╗
║ Feature              ║ Crawl4AI                             ║ Requests + BeautifulSoup ║
╠══════════════════════╬══════════════════════════════════════╬══════════════════════════╣
║ Built for LLMs       ║ ✅ Yes (Markdown output)             ║ ❌ No (Raw HTML/Text)     ║
║ Speed                ║ ⚡ 6x faster                        ║ 🐢 Standard              ║
║ JavaScript Support   ║ ✅ Yes (renders dynamic content)    ║ ❌ No (static only)      ║
║ Parallel Crawling    ║ ✅ Built-in                         ║ 🟡 Manual implementation ║
║ Markdown Output      ║ ✅ Native                           ║ 🟡 Manual conversion     ║
║ Session Management   ║ ✅ Built-in                         ║ 🟡 Manual                ║
║ Easy to Use          ║ ✅ Very easy                        ║ ✅ Easy                  ║
║ Installation         ║ ⚠️ Requires Playwright + browsers   ║ ✅ Simple (pip install)   ║
║ Python 3.14 Support  ║ ⚠️ Partial                          ║ ✅ Full                  ║
╚══════════════════════╩══════════════════════════════════════╩══════════════════════════╝

💡 Conclusion: 
   - Crawl4AI is specifically designed for LLM applications (RAG, fine-tuning)
   - It outputs clean Markdown ready for LLMs
   - It handles JavaScript-rendered content
   - For static sites, requests + BeautifulSoup works well
""")

# ============ 5. CONVERT TO MARKDOWN (LLM Ready) ============
print("\n" + "=" * 70)
print("📝 PART 5: CONVERT TO MARKDOWN (LLM Ready)")
print("=" * 70)

def html_to_markdown_simple(html_content: str) -> str:
    """Simple HTML to Markdown converter"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove script and style tags
    for script in soup(["script", "style", "nav", "footer", "header"]):
        script.decompose()
    
    # Get text
    text = soup.get_text()
    
    # Clean up
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    clean_text = '\n\n'.join(lines)
    
    return clean_text

# Test conversion
test_html = """
<html>
<head><title>Test Page</title></head>
<body>
<h1>Welcome to LLM Scraping</h1>
<p>This content is ready for <strong>LLM processing</strong>.</p>
<ul>
<li>Item 1: RAG</li>
<li>Item 2: Fine-tuning</li>
</ul>
</body>
</html>
"""

markdown_output = html_to_markdown_simple(test_html)
print("\n📄 Example HTML to Markdown conversion:")
print("-" * 40)
print("Original HTML:")
print(test_html[:100] + "...")
print("\nConverted Markdown:")
print(markdown_output)

# ============ 6. SUMMARY ============
print("\n" + "=" * 70)
print("✅ TP4 COMPLETED SUCCESSFULLY!")
print("=" * 70)
print(f"\n📁 All outputs saved to: {OUTPUT_DIR}/")
print("\n📚 WHAT WE LEARNED IN TP4:")
print("   ✅ 1. Single page crawling with requests + BeautifulSoup")
print("   ✅ 2. Web scraping ethics (robots.txt, delays, User-Agent)")
print("   ✅ 3. Sitemap crawling (extract all URLs from sitemap.xml)")
print("   ✅ 4. Multiple pages crawling with rate limiting")
print("   ✅ 5. Why Crawl4AI is better for LLM applications")
print("   ✅ 6. Converting HTML to Markdown for LLM consumption")
print("\n🎓 TP4 COMPLETE! Your web crawling for LLMs skills are ready!")
print("=" * 70)