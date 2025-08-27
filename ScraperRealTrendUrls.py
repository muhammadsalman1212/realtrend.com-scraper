from playwright.sync_api import sync_playwright
import time


def scrape_profile_links():
    base_url = "https://www.realtrends.com/ranking/best-real-estate-agents-united-states/large-teams-volume/"
    profile_links = []

    with sync_playwright() as p:
        # Launch the browser (change headless=False to see the browser)
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Loop through all pages (currently 12)
        for page_num in range(1, 23):
            url = f"{base_url}?sort_direction=asc&page={page_num}"
            print(f"Scraping page {page_num}...")

            page.goto(url)
            # Wait for the page to load
            time.sleep(2)  # Adjust as needed

            # Scrape all profile links
            links = page.query_selector_all('a.hover\\:underline.text-primary')
            for link in links:
                href = link.get_attribute('href')
                if href and '/team-profile/' in href:
                    full_url = f"https://www.realtrends.com{href}"
                    profile_links.append(full_url)
                    print(f"Found profile: {full_url}")

        browser.close()

    # Save results to a file
    with open('realtrendbestrealestate.txt', 'w') as f:
        for link in profile_links:
            f.write(f"{link}\n")

    print(f"Scraping complete. Found {len(profile_links)} profiles.")
    return profile_links


if __name__ == "__main__":
    profiles = scrape_profile_links()


