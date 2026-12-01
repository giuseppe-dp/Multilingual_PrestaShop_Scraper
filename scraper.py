import asyncio
import re
import pandas as pd
from playwright.async_api import async_playwright

# === CONFIGURAZIONE ===
# FILE_URLS = "urls_en.txt"
# NOME_EXCEL = "LaSaponaria_EN.xlsx"

# FILE_URLS = "urls_it.txt"
# NOME_EXCEL = "LaSaponaria_IT.xlsx"

FILE_URLS = "urls_es.txt"
NOME_EXCEL = "LaSaponaria_ES.xlsx"

# ======================

async def get_text(page, selector):
    try:
        element = await page.query_selector(selector)
        return await element.inner_text() if element else ""
    except Exception:
        return ""

async def close_popups(page):
    try:
        await page.locator("button:has-text('Accept'), button:has-text('Accetta'), button:has-text('Aceptar')").first.click(timeout=1500)
    except: pass
    try:
        await page.keyboard.press("Escape")
        await asyncio.sleep(0.5) 
    except: pass

async def extract_product_data_from_current_page(page):
    product_info = {
        "Product name": "", "Short description": "", "Full description": "",
        "How to use": "", "Who it is indicated for": "", "Ingredients": "",
        "Green packaging": "", "Active ingredients": "", "Main ingredients": ""
    }

    try:
        product_info["Product name"] = await get_text(page, 'h1.sap--product-title')
        product_info["Short description"] = await get_text(page, 'div[id^="product-description-short"]')
    except: pass

    try:
        accordion_items = await page.locator('.accordion-item').all()
        for item in accordion_items:
            title = await item.locator('.accordion-button').inner_text()
            body_raw = await item.locator('.accordion-body').inner_text()
            title_lower = title.lower()
            body = re.sub(r'\s+', ' ', body_raw).strip()
            
            if any(word in title_lower for word in ["full description", "descripción completa", "descrizione completa"]):
                if not product_info["Full description"]: product_info["Full description"] = body
                    
            elif any(word in title_lower for word in ["how to use", "cómo utilizar", "come si usa"]):
                if not product_info["How to use"]: product_info["How to use"] = body
                    
            elif any(word in title_lower for word in ["for whom it is indicated", "para quien está indicado", "per chi è indicato"]):
                if not product_info["Who it is indicated for"]: product_info["Who it is indicated for"] = body
                    
            elif any(word in title_lower for word in ["ingredients", "ingredientes", "ingredienti"]):
                if not product_info["Ingredients"]: product_info["Ingredients"] = body
                        
            elif any(word in title_lower for word in ["packacking green", "embalaje e instrucciones de disposición", "packacking green: come riciclarlo", "green packaging"]):
                if not product_info["Green packaging"]: product_info["Green packaging"] = body
    except Exception as e:
        print(f"Errore lettura accordion: {e}")

	# === ESTRAZIONE INGREDIENTI ATTIVI (DALLO SLIDER VISIVO) ===
    if not product_info["Active ingredients"]:
        try:
            # Peschiamo tutti i blocchi che contengono le info dello slider
            active_ingredients_elements = await page.locator('.box-slider-content').all()
            active_ingredients_list = []
            visti = set() # Usiamo un 'set' per evitare di salvare i cloni del carosello
            
            for item in active_ingredients_elements:
                # Estraiamo titolo e sottotitolo direttamente dal Locator (senza usare get_text)
                try:
                    title = await item.locator('.box-slider-content-title').inner_text()
                except:
                    title = ""
                    
                try:
                    subtitle = await item.locator('.box-slider-content-subtitle').inner_text()
                except:
                    subtitle = ""
                
                title = title.strip()
                subtitle = subtitle.strip()
                
                if title:
                    # Uniamo titolo e sottotitolo
                    if subtitle:
                        ingrediente_completo = f"{title}: {subtitle}"
                    else:
                        ingrediente_completo = title
                        
                    # Se non lo abbiamo già aggiunto, lo inseriamo nella lista
                    if ingrediente_completo not in visti:
                        active_ingredients_list.append(ingrediente_completo)
                        visti.add(ingrediente_completo)
            
            if active_ingredients_list:
                product_info["Active ingredients"] = " | ".join(active_ingredients_list)
                
        except Exception as e:
            print(f"Errore lettura slider ingredienti attivi: {e}")

    return product_info

async def main():
    try:
        with open(FILE_URLS, "r") as f:
            urls = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Errore: file '{FILE_URLS}' non trovato.")
        return

    data = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        # Blocchiamo le immagini per far volare lo script
        await page.route("**/*", lambda route: route.abort() if route.request.resource_type == "image" else route.continue_())

        totale = len(urls)
        
        for i, url in enumerate(urls, 1):
            print(f"\n--- Scraping prodotto {i}/{totale} ---")
            try:
                await page.goto(url, wait_until="load", timeout=60000)
                await close_popups(page)
                res = await extract_product_data_from_current_page(page)
                res["URL"] = url 
                data.append(res)
            except Exception as e:
                print(f"Errore caricamento {url}: {e}")
                data.append({"URL": url})

        await browser.close()

    print("\nSalvataggio dei dati in Excel...")
    df = pd.DataFrame(data)
    df.to_excel(NOME_EXCEL, index=False)
        
    print(f"Lavoro completato! Dati salvati in {NOME_EXCEL}")
    input("\nPremi INVIO per chiudere lo script...")

if __name__ == "__main__":
    asyncio.run(main())