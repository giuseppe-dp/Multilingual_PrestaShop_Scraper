import asyncio
from playwright.async_api import async_playwright

async def get_all_product_urls():
    categories = [
        "https://www.la-saponaria.com/organic-cosmetics",
        "https://www.la-saponaria.com/diy-cosmetics",
        "https://www.la-saponaria.com/complete-routines",
        "https://www.la-saponaria.com/best-seller",
        "https://www.la-saponaria.com/natural-makeup"
    ]
    
    product_links = set()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        cookie_accepted = False
        
        for base_url in categories:
            print(f"\n--- Inizio scraping categoria: {base_url} ---")
            current_page_number = 1
            has_next_page = True
            
            while has_next_page:
                url_to_visit = f"{base_url}?page={current_page_number}" if current_page_number > 1 else base_url
                print(f"Visito: {url_to_visit}")
                
                await page.goto(url_to_visit, wait_until="domcontentloaded")
                
                if not cookie_accepted:
                    try:
                        await page.click("button:has-text('Accetta')", timeout=3000)
                        cookie_accepted = True
                    except:
                        pass
                
                # --- NUOVO CONTROLLO DINAMICO FINE PAGINE ---
                # Cerchiamo la sezione con classe 'page-not-found-atis' vista nello screenshot
                is_empty_page = await page.locator("section#content.page-not-found").count()
                
                if is_empty_page > 0:
                    print(f"Pagine terminate per questa categoria! (Pagina {current_page_number} vuota)")
                    has_next_page = False
                    break  # Usciamo dal ciclo while e passiamo alla prossima categoria
                # ---------------------------------------------
                
                links = await page.locator("h2.product-title a, h3.product-title a").evaluate_all(
                    "elements => [ ...elements ].map(e => e.href)"
                )
                
                if not links:
                    print("Nessun link trovato nella griglia, proseguo comunque per sicurezza.")
                    
                for link in links:
                    product_links.add(link)
                    
                print(f"Trovati {len(links)} prodotti. Totale unici finora: {len(product_links)}")
                
                current_page_number += 1

        await browser.close()
        
        with open("product_urls_en.txt", "w") as file:
            for url in sorted(product_links):
                file.write(url + "\n")
                
        print(f"\n=== FINITO! ===")
        print(f"Salvati {len(product_links)} URL unici totali nel file product_urls_en.txt.")

asyncio.run(get_all_product_urls())