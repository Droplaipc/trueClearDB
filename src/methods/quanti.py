import pandas as pd

#-------------------------------------------------------------------------------

def ImputarNulosNum(df, estrategia='median'):
    """
    Imputación inteligente:
    - Si la variable es DISCRETA: Siempre usa Mediana.
    - Si la variable es CONTINUA: Usa la estrategia elegida (mean o median).
    """
    df_cleaned = df.copy()
    cols_num = df_cleaned.select_dtypes(include=['number']).columns
    
    for col in cols_num:
        total_nulos = df_cleaned[col].isnull().sum()
        
        if total_nulos > 0:
            # Identificar si es discreta: 
            # 1. ¿Es tipo entero? 
            # 2. Si es flotante, ¿todos sus valores decimales son .0?
            val_sin_nulos = df_cleaned[col].dropna()
            es_discreta = pd.api.types.is_integer_dtype(df_cleaned[col]) or \
                          (val_sin_nulos % 1 == 0).all()
            
            if es_discreta:
                # Forzamos mediana para discretas
                valor_imputacion = df_cleaned[col].median()
                tipo_var = "Discreta (Forzado: Mediana)"
            else:
                # Respetamos la elección para continuas
                tipo_var = f"Continua (Estrategia: {estrategia})"
                if estrategia == 'mean':
                    valor_imputacion = df_cleaned[col].mean()
                else:
                    valor_imputacion = df_cleaned[col].median()
            
            # Redondeamos si es discreta para evitar que un float .0 ensucie el tipo
            if es_discreta:
                valor_imputacion = int(round(valor_imputacion))
                
            df_cleaned[col] = df_cleaned[col].fillna(valor_imputacion)
            
            print(f"   [ImputarNulosNum]: '{col}' -> {total_nulos} filas. Tipo: {tipo_var}. Valor: {valor_imputacion}")
            
    return df_cleaned

#-------------------------------------------------------------------------------

def ImputarNulosCondicional(df, mapeo_condicional, estrategia='mean'):
    """
    Rellena nulos en una columna basándose en el promedio/mediana de otra columna agrupada.
    mapeo_condicional: dict {'columna_a_rellenar': 'columna_guia'}
    """
    df_cleaned = df.copy()
    
    if not mapeo_condicional:
        print("   [Advertencia]: No se proporcionó un mapeo para la imputación condicional.")
        return df_cleaned

    for col_objetivo, col_guia in mapeo_condicional.items():
        if col_objetivo in df_cleaned.columns and col_guia in df_cleaned.columns:
            nulos_antes = df_cleaned[col_objetivo].isnull().sum()
            
            if nulos_antes > 0:
                # Calculamos el estadístico por grupo
                if estrategia == 'mean':
                    valores_agrupados = df_cleaned.groupby(col_guia)[col_objetivo].transform('mean')
                else:
                    valores_agrupados = df_cleaned.groupby(col_guia)[col_objetivo].transform('median')
                
                # Rellenamos solo los nulos de la columna objetivo con su correspondiente de grupo
                df_cleaned[col_objetivo] = df_cleaned[col_objetivo].fillna(valores_agrupados)
                
                nulos_despues = df_cleaned[col_objetivo].isnull().sum()
                print(f"   [ImputacionCondicional]: '{col_objetivo}' limpia según '{col_guia}' -> {nulos_antes - nulos_despues} filas imputadas.")
            else:
                print(f"   [ImputacionCondicional]: '{col_objetivo}' no tiene nulos. Saltando.")
        else:
            print(f"   [Error]: No se encontraron las columnas '{col_objetivo}' o '{col_guia}' en el DataFrame.")
            
    return df_cleaned