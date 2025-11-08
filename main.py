import easyocr
import re
import pandas as pd
from typing import List, Tuple

def clean_text(text: str) -> str:
    """Clean and normalize text from OCR"""
    return ' '.join(text.strip().split())

def is_header_or_total(line: str) -> bool:
    """Check if line is a header or total line"""
    common_headers = r"(TICKET|FACTURA|TOTAL|IVA|TAX|SUBTOTAL|CASH|CARD|TARJETA|EFECTIVO|DATE|FECHA|TEL|HORA|TIME|NIF|CIF|€|%)"
    return bool(re.search(common_headers, line, re.IGNORECASE))

def extract_price(text: str) -> float:
    """Extract and convert price to float"""
    price_str = re.sub(r'[^0-9.,]', '', text)
    try:
        # Handle both comma and dot as decimal separator
        if ',' in price_str and '.' not in price_str:
            return float(price_str.replace(',', '.'))
        return float(price_str)
    except ValueError:
        return 0.0

def extract_products(results: List[str]) -> List[Tuple[str, float]]:
    products = []
    
    # Common price patterns
    price_patterns = [
        r"(.+?)\s+(\d+[.,]\d{2})\s*(?:€|EUR)?$",  # Standard price format
        r"(.+?)\s+(\d+[.,]\d{2})\s*(?:€|EUR)?/kg\s+(\d+[.,]\d{2})",  # Price per kg
        r"(\d+)?\s*x\s*(.+?)\s+(\d+[.,]\d{2})",  # Quantity format
    ]

    for line in results:
        line = clean_text(line)
        if not line or is_header_or_total(line):
            continue

        # Try each pattern
        for pattern in price_patterns:
            match = re.search(pattern, line)
            if match:
                if len(match.groups()) == 3:  # Quantity format or price per kg
                    product_name = match.group(2)
                    price = match.group(3)
                else:  # Standard format
                    product_name = match.group(1)
                    price = match.group(2)
                
                # Verify product name contains letters
                if re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúüÜ]", product_name):
                    price_value = extract_price(price)
                    if price_value > 0:
                        products.append([product_name.strip(), price_value])
                break

    return products

# Initialize OCR with multiple languages for better coverage
reader = easyocr.Reader(['es', 'en', 'fr', 'pt'])
results = reader.readtext('Ticket1.jpg', detail=0)

# Process the ticket
produits = extract_products(results)

# Create DataFrame and save results
df = pd.DataFrame(produits, columns=["Produit", "Prix (€)"])

if df.empty:
    print("⚠️ No products detected. OCR output for verification:\n")
    for ligne in results:
        print(ligne)
else:
    print(df)
    df.to_csv("ticket_produits.csv", index=False, encoding="utf-8-sig")
    print("\n✅ Results saved to 'ticket_produits.csv'")