import re

def transformar_uci(valor: str) -> str:
        match = re.search(r'UCIINT(\d+)', valor)
        if match:
            numero = int(match.group(1))
            if 1 <= numero <= 18:
                return str(600 + numero)

        match_a = re.search(r'UCIA?(\d+)', valor)
        if match_a:
            numero = int(match_a.group(1))
            if 1 <= numero <= 18:
                return str(500 + numero)
            
        match_b = re.search(r'UCIINT5?(\d+)', valor)
        if match_b:
            numero = int(match_b.group(1))
            if 1 <= numero <= 29:
                return str(500 + numero)

        return valor
        
def separar_numero_letra(valor: str) -> str:
    # Buscar el primer número y eliminar todo lo anterior
    match = re.search(r'\d+', valor)
    if match:
        valor = valor[match.start():]  # Cortar desde el número

    # Separar número y letras si están pegados (ej. 728B → 728 B)
    valor = re.sub(r'(\d+)([A-Za-z]+)', r'\1 \2', valor)
    
    # Eliminar "SU" y espacios sobrantes
    valor = re.sub(r'\s*SU\s*', ' ', valor).strip()

    return valor