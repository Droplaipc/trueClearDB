import pandas as pd
from src.methods.quali import NormalizacionTexto, EliminarDuplicados, CastearColumnas
from src.methods.quanti import ImputarNulosNum, ImputarNulosCondicional

class CleanManager:
    def __init__(self, dataframe: pd.DataFrame, config_tipos=None, config_condicional=None):
        """
        Carga el dataframe y prepara el catálogo de métodos de limpieza.
        """
        self.df = dataframe.copy()
        self.config_tipos = config_tipos  # Guardamos la lista "antes de todo"
        self.config_condicional = config_condicional # Ej: {'Edad': 'Grado'}
            
        # Diccionario que mapea nombres legibles con las funciones reales
        self.metodos_disponibles = {
            "NormalizacionTexto": NormalizacionTexto,
            "EliminarDuplicados": EliminarDuplicados,
            "ImputarNulosMedia": lambda df: ImputarNulosNum(df, estrategia='mean'),
            "ImputarNulosMediana": lambda df: ImputarNulosNum(df, estrategia='median'),
            "CastearColumnas": lambda df: CastearColumnas(df, self.config_tipos),
            "ImputacionCondicional": lambda df: ImputarNulosCondicional(df, self.config_condicional, estrategia='mean')
            # Aquí irás añadiendo más métodos conforme los crees
        }

    def aplicar_pipeline(self, pasos: list):
        """
        Ejecuta en cadena los métodos indicados en la lista 'pasos'.
        """
        for paso in pasos:
            if paso in self.metodos_disponibles:
                print(f"Pipeline: Ejecutando '{paso}'...")
                # La función recibe el DF actual y devuelve el nuevo procesado
                self.df = self.metodos_disponibles[paso](self.df)
            else:
                print(f"Error: El método '{paso}' no está registrado en CleanManager.")
        
        print("Pipeline completado con éxito.")
        return self.df