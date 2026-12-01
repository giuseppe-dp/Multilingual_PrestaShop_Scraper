import asyncio
import re
import pandas as pd
from playwright.async_api import async_playwright

async def get_text(page, selector):
    try:
        element = await page.query_selector(selector)
        return await element.inner_text() if element else ""
    except Exception:
        return ""

async def close_popups(page):
    # Chiude il banner dei cookie se presente (cerca nelle 3 lingue)
    try:
        await page.locator("button:has-text('Accept'), button:has-text('Accetta'), button:has-text('Aceptar')").first.click(timeout=1500)
    except:
        pass
    
    # Chiude il popup della newsletter simulando la pressione del tasto ESC
    try:
        await page.keyboard.press("Escape")
        await asyncio.sleep(0.5) # Pausa leggerissima per far finire l'animazione di chiusura
    except:
        pass

async def extract_product_data_from_current_page(page):
    product_info = {
        "Product name": "",
        "Short description": "",
        "Full description": "",
        "How to use": "",
        "Who it is indicated for": "",
        "Ingredients": "",
        "Green packaging": "",
        "Active ingredients": "",
        "Main ingredients": ""
    }

    try:
        product_info["Product name"] = await get_text(page, 'h1.sap--product-title')
        product_info["Short description"] = await get_text(page, 'div[id^="product-description-short"]')
    except:
        pass

    try:
        accordion_items = await page.locator('.accordion-item').all()
        for item in accordion_items:
            title = await item.locator('.accordion-button').inner_text()
            body_raw = await item.locator('.accordion-body').inner_text()
            print("title:", title, "\n")
            title_lower = title.lower()
            
            # Pulisce gli spazi e i ritorni a capo giganti compattandoli
            body = re.sub(r'\s+', ' ', body_raw).strip()
            print("body:", body, "\n")
            
            # Usiamo "if not" per assicurarci di NON sovrascrivere un dato 
            # se lo abbiamo già trovato in un tab precedente
            if any(word in title_lower for word in ["full description", "descripción completa", "descrizione completa"]):
                if not product_info["Full description"]:
                    product_info["Full description"] = body
                    
            elif any(word in title_lower for word in ["how to use", "cómo utilizar", "come si usa"]):
                if not product_info["How to use"]:
                    product_info["How to use"] = body
                    
            elif any(word in title_lower for word in ["for whom it is indicated", "para quien está indicado", "per chi è indicato"]):
                if not product_info["Who it is indicated for"]:
                    product_info["Who it is indicated for"] = body
                    
            elif any(word in title_lower for word in ["ingredients", "ingredientes", "ingredienti"]):
                if not product_info["Ingredients"]:
                    product_info["Ingredients"] = body
                        
            elif any(word in title_lower for word in ["packacking green", "embalaje e instrucciones de disposición", "Packacking green: come riciclarlo"]):
                if not product_info["Green packaging"]:
                    product_info["Green packaging"] = body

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
        with open("product_urls_en.txt", "r") as f:
            en_urls = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("Errore: file 'product_urls_en.txt' non trovato.")
        return

    data_en, data_it, data_es = [], [], []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        # Blocchiamo solo le immagini per velocizzare. Non blocchiamo più i font per evitare problemi di rete.
        await page.route("**/*", lambda route: route.abort() if route.request.resource_type == "image" else route.continue_())

        totale = len(en_urls)
        
        for i, en_url in enumerate(en_urls, 1):
            print(f"\n--- Scraping prodotto {i}/{totale} ---")
            
            # === INGLESE ===
            try:
                await page.goto(en_url, wait_until="load", timeout=60000)
                await close_popups(page)
            except Exception as e:
                print(f"Errore caricamento EN {en_url}: {e}")
                continue

            # --- Ricerca dei link tradotti ---
            it_url = None
            es_url = None
            
            # Togliendo la 'a' iniziale, cercherà ovunque: sia nei <link> nascosti che nel menu!
            it_locator = page.locator('[hreflang="it-it"]')
            if await it_locator.count() > 0:
                it_url = await it_locator.first.get_attribute('href')
                
            es_locator = page.locator('[hreflang="es-es"]')
            if await es_locator.count() > 0:
                es_url = await es_locator.first.get_attribute('href')
            # -----------------------------------------------------------

            res_en = await extract_product_data_from_current_page(page)
            res_en["URL"] = en_url 
            data_en.append(res_en)

            # === ITALIANO ===
            if it_url:
                try:
                    await page.goto(it_url, wait_until="load", timeout=60000)
                    await close_popups(page)
                    res_it = await extract_product_data_from_current_page(page)
                    res_it["URL"] = it_url
                    data_it.append(res_it)
                except Exception as e:
                    print(f"Errore caricamento IT {it_url}: {e}")
                    data_it.append({"URL": it_url})
            else:
                data_it.append({})

            # === SPAGNOLO ===
            if es_url:
                try:
                    await page.goto(es_url, wait_until="load", timeout=60000)
                    await close_popups(page)
                    res_es = await extract_product_data_from_current_page(page)
                    res_es["URL"] = es_url
                    data_es.append(res_es)
                except Exception as e:
                    print(f"Errore caricamento ES {es_url}: {e}")
                    data_es.append({"URL": es_url})
            else:
                data_es.append({})

        await browser.close()

    print("\nSalvataggio dei dati in Excel...")
    with pd.ExcelWriter('LaSaponaria_Products_Scrape.xlsx') as writer:
        pd.DataFrame(data_it).to_excel(writer, sheet_name='Italian', index=False)
        pd.DataFrame(data_en).to_excel(writer, sheet_name='English', index=False)
        pd.DataFrame(data_es).to_excel(writer, sheet_name='Spanish', index=False)
        
    print("Finito")
    input("\nPremi INVIO per chiudere lo script...")

if __name__ == "__main__":
    asyncio.run(main())
    