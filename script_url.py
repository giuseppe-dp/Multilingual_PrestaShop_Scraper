import asyncio
from playwright.async_api import async_playwright

# === CONFIGURAZIONE ===
# Sostituisci questi valori per raccogliere le altre lingue!
# DOMINIO = "https://www.la-saponaria.com"
# NOME_FILE = "urls_en.txt"

# DOMINIO = "https://www.lasaponaria.it"
# NOME_FILE = "urls_it.txt" 

DOMINIO = "https://www.lasaponaria.es"
NOME_FILE = "urls_es.txt" 
# ======================

async def get_all_product_urls():
    categories = [
        # f"{DOMINIO}/organic-cosmetics",
        # f"{DOMINIO}/diy-cosmetics",
        # f"{DOMINIO}/complete-routines",
        # f"{DOMINIO}/best-seller",
        # f"{DOMINIO}/natural-makeup"

		# f"{DOMINIO}/cosmetici-biologici",
        # f"{DOMINIO}/autoproduzione",
        # f"{DOMINIO}/routine-complete",
        # f"{DOMINIO}/best-seller",
        # f"{DOMINIO}/make-up-naturale"
        
		f"{DOMINIO}/cosmeticos-organicos",
        f"{DOMINIO}/autoproduccion",
        f"{DOMINIO}/rutinas-completas",
        f"{DOMINIO}/best-seller",
        f"{DOMINIO}/maquillaje-natural"
    ]
    
    product_links = set()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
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
                        await page.locator("button:has-text('Accept'), button:has-text('Accetta'), button:has-text('Aceptar')").first.click(timeout=2000)
                        cookie_accepted = True
                    except:
                        pass
                
                # Controllo pagina vuota
                is_empty_page = await page.locator("section#content.page-not-found").count()
                if is_empty_page > 0:
                    print(f"Pagine terminate per questa categoria! (Pagina {current_page_number} vuota)")
                    has_next_page = False
                    break 
                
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
        
        with open(NOME_FILE, "w") as file:
            for url in sorted(product_links):
                file.write(url + "\n")
                
        print(f"\n=== FINITO! ===")
        print(f"Salvati {len(product_links)} URL unici in {NOME_FILE}.")

if __name__ == "__main__":
    asyncio.run(get_all_product_urls())