"""
TP2 - Web Scraping with BeautifulSoup
Scrape job postings from Hacker News "Who is hiring?" thread
Analyze which technologies are most in demand
"""

import requests
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt
from collections import Counter

def main():
    print("=" * 60)
    print("🕷️  WEB SCRAPING - Hacker News Job Postings")
    print("=" * 60)
    
    # ============ 1. MAKE HTTP REQUEST ============
    # URL for "Ask HN: Who is hiring? (February 2025)"
    url = "https://news.ycombinator.com/item?id=42919502"
    
    print(f"\n📡 Fetching: {url}")
    
    # Make GET request
    response = requests.get(url)
    
    # Check if request was successful (status code 200)
    if response.status_code != 200:
        print(f"❌ Error: Failed to fetch page. Status code: {response.status_code}")
        return
    
    print(f"✅ Success! Status code: {response.status_code}")
    
    # ============ 2. PARSE WITH BEAUTIFULSOUP ============
    soup = BeautifulSoup(response.content, "html.parser")
    
    # ============ 3. EXTRACT INDIVIDUAL COMMENTS ============
    # Find all elements with class="ind" and indent level = 0 (top-level comments)
    elements = soup.find_all(class_="ind", indent=0)
    
    # For each ind element, find the next element with class="comment"
    comments = [e.find_next(class_="comment") for e in elements]
    
    print(f"📝 Found {len(comments)} job postings")
    
    # ============ 4. TECHNOLOGIES TO TRACK ============
    # Map of technologies to count (each counted once per posting)
    technologies = {
        "python": 0,
        "javascript": 0,
        "typescript": 0,
        "java": 0,
        "go": 0,
        "rust": 0,
        "c#": 0,
        "c++": 0,
        "ruby": 0,
        "php": 0,
        "swift": 0,
        "kotlin": 0,
        "react": 0,
        "angular": 0,
        "vue": 0,
        "node": 0,
        "django": 0,
        "flask": 0,
        "spring": 0,
        "aws": 0,
        "docker": 0,
        "kubernetes": 0,
        "sql": 0,
        "postgresql": 0,
        "mongodb": 0
    }
    
    # ============ 5. PROCESS EACH COMMENT ============
    print("\n🔍 Analyzing job postings...")
    
    for i, comment in enumerate(comments):
        # Get text content and convert to lowercase
        comment_text = comment.get_text().lower()
        
        # Split into words
        words = comment_text.split()
        
        # Clean each word: remove punctuation
        # Convert list to set to count each technology only once per posting
        cleaned_words = set()
        for word in words:
            # Remove punctuation characters
            cleaned_word = word.strip(".,!?;:()[]{}'\"<>/\\|@#$%^&*=-_+")
            if cleaned_word:
                cleaned_words.add(cleaned_word)
        
        # Check each technology
        for tech in technologies:
            # Check if technology appears in cleaned words
            # Also check variations (e.g., "python3", "python 3")
            if tech in cleaned_words:
                technologies[tech] += 1
            elif tech == "c#":
                # Handle C# special case (might appear as "c#", "csharp", "c #")
                if "c#" in cleaned_words or "csharp" in cleaned_words:
                    technologies[tech] += 1
            elif tech == "c++":
                # Handle C++ special case
                if "c++" in cleaned_words or "cpp" in cleaned_words:
                    technologies[tech] += 1
    
    # ============ 6. DISPLAY RESULTS ============
    print("\n" + "=" * 60)
    print("📊 TECHNOLOGY DEMAND ANALYSIS")
    print("=" * 60)
    
    # Filter out technologies with 0 mentions
    results = {tech: count for tech, count in technologies.items() if count > 0}
    
    # Sort by count (highest first)
    sorted_results = dict(sorted(results.items(), key=lambda x: x[1], reverse=True))
    
    for tech, count in sorted_results.items():
        # Create bar visual
        bar = "█" * min(count, 30)
        print(f"{tech:15} | {bar:30} {count}")
    
    print("\n" + "=" * 60)
    
    # ============ 7. VISUALIZE WITH MATPLOTLIB ============
    if len(sorted_results) > 0:
        print("\n📈 Generating visualization...")
        
        # Prepare data for plotting
        tech_names = list(sorted_results.keys())
        tech_counts = list(sorted_results.values())
        
        # Create bar chart
        plt.figure(figsize=(12, 8))
        bars = plt.bar(tech_names, tech_counts, color='skyblue', edgecolor='navy')
        
        # Customize the chart
        plt.xlabel("Technology", fontsize=12)
        plt.ylabel("Number of Job Postings", fontsize=12)
        plt.title("Technology Demand in Job Postings (Hacker News - Who is hiring?)", 
                  fontsize=14, fontweight='bold')
        
        # Rotate x-axis labels for better readability
        plt.xticks(rotation=45, ha='right')
        
        # Add value labels on top of bars
        for bar, count in zip(bars, tech_counts):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                     str(count), ha='center', va='bottom', fontsize=10)
        
        # Adjust layout and show
        plt.tight_layout()
        plt.show()
        
        print("✅ Graph displayed!")
    else:
        print("❌ No technology mentions found!")
    
    # ============ 8. SAVE RESULTS TO CSV ============
    import csv
    
    csv_filename = "job_technologies.csv"
    with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Technology", "Number of Mentions"])
        for tech, count in sorted_results.items():
            writer.writerow([tech, count])
    
    print(f"\n💾 Results saved to {csv_filename}")
    
    # ============ 9. SAMPLE OF JOB POSTINGS ============
    print("\n" + "=" * 60)
    print("📋 SAMPLE JOB POSTINGS (First 3)")
    print("=" * 60)
    
    for i, comment in enumerate(comments[:3]):
        comment_text = comment.get_text().strip()
        # Truncate long comments
        if len(comment_text) > 300:
            comment_text = comment_text[:300] + "..."
        print(f"\n{i+1}. {comment_text}")
    
    print("\n" + "=" * 60)
    print("✅ WEB SCRAPING COMPLETED SUCCESSFULLY!")
    print(f"📊 Analyzed {len(comments)} job postings")
    print(f"🔍 Tracked {len([t for t in technologies if technologies[t] > 0])} technologies")
    print("=" * 60)


if __name__ == "__main__":
    main()