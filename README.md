# La Saponaria – Multilingual PrestaShop Scraper

🇬🇧 [English](#english) | 🇮🇹 [Italiano](#italiano)

---

<a name="english"></a>
## 🇬🇧 English

An asynchronous Python web scraping pipeline built with **Playwright**, **Pandas**, and **OpenPyxl** to extract, clean, and format product data across three languages (**Italian**, **English**, and **Spanish**) from the PrestaShop e-commerce website *La Saponaria*.

### Key Features
* **3-Step Modular Pipeline:**
  1. `script_url.py`: Crawls main product categories across paginated results, automatically detects empty/404 pages, handles cookie banners, and saves deduplicated product URLs (`urls_it.txt`, `urls_en.txt`, `urls_es.txt`).
  2. `scraper.py`: Visits each product page (blocking images for speed), dismisses popups/cookie banners, extracts structured fields from dynamic Elementor accordion tabs, and scrapes deduplicated active ingredients from the visual slider (`.box-slider-content`).
  3. `script_excel_finale.py`: Merges the three language datasets into a single multi-sheet `.xlsx` workbook (`Italian`, `English`, `Spanish`) with custom styling (branded `#40251B` headers, custom column widths, and text wrapping) and generates a 5-row preview file (`Sample_LaSaponaria.xlsx`).
* **Extracted Fields:** Product Name, Short Description, Full Description, How to Use, Who it is Indicated For, Ingredients, Green Packaging, Active Ingredients, and Product URL.

### Project Structure
```text
├── script_url.py            # Step 1: Collects product URLs per language domain
├── scraper.py               # Step 2: Extracts product details into single-language Excel files
├── script_excel_finale.py   # Step 3: Merges & formats all languages into the final workbook
├── Sample_LaSaponaria.xlsx  # Sample output (first 5 rows per language)
├── requirements.txt         # Python dependencies
└── README.md
```

### Installation & Usage
1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/YOUR_REPO.git](https://github.com/YOUR_USERNAME/YOUR_REPO.git)
   cd YOUR_REPO
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies and Playwright browser:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Run the pipeline:**
   * **Step 1:** Set the target domain and categories in `script_url.py` (`.it`, `.com`, or `.es`) and run `python script_url.py` for each language.
   * **Step 2:** Set `FILE_URLS` and `NOME_EXCEL` in `scraper.py` and run `python scraper.py` for each language.
   * **Step 3:** Run `python script_excel_finale.py` to generate the final formatted multi-sheet Excel file (`LaSaponaria.xlsx`) and the sample (`Sample_LaSaponaria.xlsx`).

---

<a name="italiano"></a>
## 🇮🇹 Italiano

Una pipeline di web scraping asincrona in Python realizzata con **Playwright**, **Pandas** e **OpenPyxl** per estrarre, pulire e formattare i dati dei prodotti in tre lingue (**Italiano**, **Inglese** e **Spagnolo**) dall'e-commerce PrestaShop *La Saponaria*.

### Funzionalità Principali
* **Pipeline Modulare in 3 Fasi:**
  1. `script_url.py`: Naviga le categorie principali gestendo la paginazione, rileva automaticamente le pagine vuote/404, chiude il banner dei cookie e salva gli URL univoci dei prodotti (`urls_it.txt`, `urls_en.txt`, `urls_es.txt`).
  2. `scraper.py`: Visita ogni pagina prodotto (bloccando le immagini per velocizzare l'esecuzione), chiude popup e banner, estrae i testi puliti dagli accordion dinamici di Elementor e recupera gli ingredienti attivi dallo slider visivo (`.box-slider-content`) rimuovendo i duplicati del carosello.
  3. `script_excel_finale.py`: Unisce i tre dataset in un unico file Excel multi-foglio (`Italian`, `English`, `Spanish`) applicando una formattazione personalizzata (intestazioni `#40251B`, larghezze colonne ottimizzate e testo a capo) e genera un file di anteprima da 5 righe (`Sample_LaSaponaria.xlsx`).
* **Campi Estratti:** Nome prodotto, Descrizione breve, Descrizione completa, Come si usa, Per chi è indicato, Ingredienti, Packaging green, Ingredienti attivi e URL del prodotto.

### Struttura del Progetto
```text
├── script_url.py            # Fase 1: Raccolta URL dei prodotti per singolo dominio
├── scraper.py               # Fase 2: Estrazione dati in file Excel separati per lingua
├── script_excel_finale.py   # Fase 3: Unione e formattazione nel file Excel finale
├── Sample_LaSaponaria.xlsx  # File di esempio (prime 5 righe per ogni lingua)
├── requirements.txt         # Dipendenze Python
└── README.md
```

### Installazione e Utilizzo
1. **Clona il repository e crea un ambiente virtuale:**
   ```bash
   git clone [https://github.com/TUO_USERNAME/NOME_REPO.git](https://github.com/TUO_USERNAME/NOME_REPO.git)
   cd NOME_REPO
   python -m venv venv
   source venv/bin/activate  # Su Windows: venv\Scripts\activate
   ```

2. **Installa le dipendenze e il browser di Playwright:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Esegui la pipeline:**
   * **Fase 1:** Imposta il dominio e le categorie desiderate in `script_url.py` (`.it`, `.com` o `.es`) ed esegui `python script_url.py` per ciascuna lingua.
   * **Fase 2:** Imposta `FILE_URLS` e `NOME_EXCEL` in `scraper.py` ed esegui `python scraper.py` per ciascuna lingua.
   * **Fase 3:** Esegui `python script_excel_finale.py` per generare il file Excel finale formattato (`LaSaponaria.xlsx`) e il file di esempio (`Sample_LaSaponaria.xlsx`).
