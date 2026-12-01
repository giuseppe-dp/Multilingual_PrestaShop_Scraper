import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# Carica i tre file appena generati
df_it = pd.read_excel('LaSaponaria_IT.xlsx')
df_en = pd.read_excel('LaSaponaria_EN.xlsx')
df_es = pd.read_excel('LaSaponaria_ES.xlsx')

def format_excel_sheet(writer, sheet_name, df):
    # Salva il dataframe nel foglio
    df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    # Recupera il foglio di lavoro da openpyxl
    workbook = writer.book
    worksheet = workbook[sheet_name]
    
    # Stile intestazione: Sfondo marrone scuro (#40251B), testo bianco, grassetto
    header_fill = PatternFill(start_color="40251B", end_color="40251B", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    # Applica lo stile alla prima riga
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
        
    # Gestione delle larghezze delle colonne e del testo a capo
    for col_idx, col_name in enumerate(df.columns, 1):
        column_letter = get_column_letter(col_idx)
        
        # Larghezze personalizzate per colonna
        if col_name == 'Product name':
            worksheet.column_dimensions[column_letter].width = 35
        elif col_name == 'URL':
            worksheet.column_dimensions[column_letter].width = 45
        else:
            # Colonne con molto testo (Descrizioni, Ingredienti, ecc.)
            worksheet.column_dimensions[column_letter].width = 60
            
        # Applica l'allineamento in alto e il testo a capo per tutte le righe di dati
        for row in range(2, len(df) + 2):
            worksheet[f"{column_letter}{row}"].alignment = Alignment(vertical="top", wrap_text=True)

# CREA IL FILE FINALE COMPLETO
print("Generazione del file completo in corso...")
with pd.ExcelWriter('LaSaponaria.xlsx', engine='openpyxl') as writer:
    format_excel_sheet(writer, 'Italian', df_it)
    format_excel_sheet(writer, 'English', df_en)
    format_excel_sheet(writer, 'Spanish', df_es)

# CREA IL SAMPLE DA ALLEGARE ALLA PROPOSTA (prime 5 righe)
print("Generazione del file Sample in corso...")
with pd.ExcelWriter('Sample_LaSaponaria.xlsx', engine='openpyxl') as writer:
    format_excel_sheet(writer, 'Italian', df_it.head(5))
    format_excel_sheet(writer, 'English', df_en.head(5))
    format_excel_sheet(writer, 'Spanish', df_es.head(5))

print("\nFatto!")