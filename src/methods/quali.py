import pandas as pd
import unicodedata

#-------------------------------------------------------------------------------

def NormalizacionTexto(df):
    """
    Identifica columnas cualitativas y normaliza el texto:
    - Convierte a minúsculas.
    - Elimina acentos/tildes.
    - Elimina espacios en blanco extra a los lados.
    """
    df_cleaned = df.copy()
    
    # Identificar columnas tipo 'object' o 'category'
    cols_quali = df_cleaned.select_dtypes(include=['object', 'category']).columns
    
    def limpiar_valor(texto):
        if pd.isna(texto) or not isinstance(texto, str):
            return texto
        
        # 1. Normalizar para separar caracteres de sus acentos
        # 2. Codificar en ASCII ignorando errores (elimina acentos)
        # 3. Decodificar de nuevo a string
        # 4. Pasar a minúsculas y quitar espacios
        texto_sin_acentos = (
            unicodedata.normalize('NFKD', texto)
            .encode('ascii', 'ignore')
            .decode('utf-8', 'ignore')
        )
        return texto_sin_acentos.lower().strip()

    for col in cols_quali:
        df_cleaned[col] = df_cleaned[col].apply(limpiar_valor)
    
    return df_cleaned

#-------------------------------------------------------------------------------

def EliminarDuplicados(df):
    """
    Elimina registros filas exactamente iguales en el DataFrame.
    Mantiene la primera aparición y elimina las siguientes.
    """
    df_cleaned = df.copy()
    
    antes = len(df_cleaned)
    df_cleaned = df_cleaned.drop_duplicates().reset_index(drop=True)
    despues = len(df_cleaned)
    
    print(f"   [EliminarDuplicados]: Se eliminaron {antes - despues} filas duplicadas.")
    
    return df_cleaned

#-------------------------------------------------------------------------------

def CastearColumnas(df, lista_tipos):
    """
    Cambia los tipos de datos de las columnas basándose en una lista enviada.
    La lista debe tener el mismo tamaño que el número de columnas del df.
    """
    df_cleaned = df.copy()
    columnas = df_cleaned.columns
    
    if lista_tipos is None:
        print("   [Advertencia]: No se proporcionó lista de tipos. Saltando 'CastearColumnas'.")
        return df_cleaned
    
    if len(lista_tipos) != len(columnas):
        print(f"   [Error]: La lista tiene {len(lista_tipos)} elementos, pero el DF tiene {len(columnas)} columnas.")
        return df_cleaned

    for i, col in enumerate(columnas):
        tipo_destino = lista_tipos[i]
        tipo_original = str(df_cleaned[col].dtype)
        
        try:
            # Intento de conversión
            if tipo_destino == "datetime":
                df_cleaned[col] = pd.to_datetime(df_cleaned[col], errors='coerce')
            else:
                df_cleaned[col] = df_cleaned[col].astype(tipo_destino)
            
            print(f"   [CastearColumnas]: '{col}' de {tipo_original} -> {tipo_destino}")
            
        except Exception as e:
            print(f"   [Error]: No se pudo convertir '{col}' a {tipo_destino}. Motivo: {e}")
            
    return df_cleaned