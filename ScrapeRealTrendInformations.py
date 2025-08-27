import csv
from playwright.sync_api import sync_playwright
import time



def scrape_profile_details():
    # Read profile links from text file
    with open('realtrendbestrealestate.txt', 'r') as f:
        profile_urls = [line.strip() for line in f.readlines() if line.strip()]

    # Prepare CSV file
    with open('2ndlinkRealTrendBestRealtors.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'Profile URL', 'Title', 'Website', 'Phone', 'Company',
            'Network', 'Location', 'Country', 'Zip Code',
            'Average Home Price', 'Latest Volume', 'Latest Transactions', 'About'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            for url in profile_urls:
                print(f"Scraping: {url}")
                try:
                    page.goto(url, timeout=60000)
                    time.sleep(3)

                    # Initialize all fields with default value
                    data = {
                        'Profile URL': url,
                        'Title': "N/A",
                        'Website': "N/A",
                        'Phone': "N/A",
                        'Company': "N/A",
                        'Network': "N/A",
                        'Location': "N/A",
                        'Country': "N/A",
                        'Zip Code': "N/A",
                        'Average Home Price': "N/A",
                        'Latest Volume': "N/A",
                        'Latest Transactions': "N/A",
                        'About': "N/A"
                    }

                    try:
                        # Scrape title
                        data['Title'] = page.locator("h1 div.text-3xl.font-bold").inner_text().strip()
                    except:
                        pass

                    try:
                        # Scrape website using the specific selector
                        website_element = page.locator(
                            "body > div:nth-child(3) > div:nth-child(1) > div:nth-child(2) > div:nth-child(2) > div:nth-child(1) > a[href^='http']").first
                        if website_element.count():
                            data['Website'] = website_element.get_attribute('href')
                    except:
                        pass

                    try:
                        # Scrape phone
                        phone_element = page.locator("a.hover\\:underline.text-primary[href^='tel:']").first
                        if phone_element.count():
                            data['Phone'] = phone_element.inner_text().strip()
                    except:
                        pass

                    # Helper function to safely get detail values
                    def get_detail(label_text):
                        try:
                            label = page.locator(f"div.font-medium.uppercase:text('{label_text}')")
                            if label.count():
                                value = label.locator(
                                    "xpath=following-sibling::div[contains(@class, 'text-lg')]").first.inner_text().strip()
                                return value if value != '-' else "N/A"
                            return "N/A"
                        except:
                            return "N/A"

                    # Scrape all details
                    data['Company'] = get_detail("Company")
                    data['Network'] = get_detail("Network")
                    data['Location'] = get_detail("Location")
                    data['Country'] = get_detail("Country")
                    data['Zip Code'] = get_detail("Zip Code")
                    data['Average Home Price'] = get_detail("Average Home Price")
                    data['Latest Volume'] = get_detail("Latest Volume")
                    data['Latest Transactions'] = get_detail("Latest Transactions")

                    # Scrape About section
                    try:
                        about_element = page.locator(".w-full.whitespace-pre-wrap.text-sm")
                        if about_element.count():
                            data['About'] = about_element.inner_text().strip()
                    except:
                        pass

                    # Write to CSV
                    writer.writerow(data)
                    print(f"Successfully scraped: {data['Title']}")

                except Exception as e:
                    print(f"Error with page {url}: {str(e)}")
                    writer.writerow({'Profile URL': url})
                    continue

            browser.close()


if __name__ == "__main__":
    scrape_profile_details()
    print("Scraping completed. Data saved to realtrends_profiles_details.csv")