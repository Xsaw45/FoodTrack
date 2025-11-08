import openfoodfacts
import easyocr
import re

# User-Agent is mandatory
api = openfoodfacts.API(user_agent="MyTicketApp (erwanhouadec1506@gmail.com)")

# Extraction du texte avec OCR
reader = easyocr.Reader(['es'])
results = reader.readtext('Ticket1.jpg', detail=0)

print("=== TEXTE DU TICKET ===")
for ligne in results:

    palabras = re.findall(r"[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ]+", ligne)

    print(palabras)

