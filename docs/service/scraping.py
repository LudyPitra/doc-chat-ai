import os
from firecrawl import FirecrawlApp


class ScrapingService:
    def __init__(self):
        self.api_url = os.getenv("FIRECRAWL_API_URL")

        self.app = FirecrawlApp(api_url=self.api_url)

    def scrap_website(self, url, collectio_name):
        try:
            map_result = self.app.map_url(url)

            if hasattr(map_result, "links"):
                links = map_result.links
            elif hasattr(map_result, "data") and hasattr(map_result, "links"):
                links = map_result.data.links
            else:
                links = getattr(map_result, "links", [])

            if not links:
                raise Exception("Links were not found")
            
            print(f"Found {len(links)} links")
        
            scrape_result = self.app.batch_scrape_urls(links)

            if hasattr(scrape_result, "data"):
                scrape_data = scrape_result.data
            else:
                scrape_data = scrape_result.get("data", []) if hasattr(scrape_result, "get") else []

            collectio_path = f"data/collections/{collectio_name}"
            os.makedirs(collectio_path, exist_ok=True)

            saved_count = 0
            for i, page in enumerate(scrape_data, 1):
                if hasattr(page, "markdown") and page.markdown:
                    markdown_content = page.markdown
                elif hasattr(page, "data") and hasattr(page.data, "markdown"):
                    markdown_content = page.data.markdown
                elif isinstance(page, dict) and page.get("markdown"):
                    markdown_content = page["markdown"]
                else:
                    continue

                with open(f"{collectio_path}/{i}.md", "w", encoding="utf-8") as f:
                    f.write(markdown_content)

                saved_count += 1
            
            return {"success": True, "files": saved_count}
        except Exception as e:
            print(f"Error on scraping: {str(e)}")
            return {"success": False, "error": str(e)}