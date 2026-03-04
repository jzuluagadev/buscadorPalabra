import pandas as pd
import re
from difflib import SequenceMatcher

class DetectorPalabrasVariadas:
    def __init__(self, palabra_objetivo):
        self.palabra_objetivo = palabra_objetivo.lower()

        
        # Diccionario de sustituciones comunes
        self.sustituciones = {
            'a': ['@', '4', 'á', 'à'],
            'e': ['3', 'é', 'è', '€'],
            'i': ['1', '!', 'í', 'ì', '|'],
            'o': ['0', 'ó', 'ò'],
            'u': ['ú', 'ù'],
            's': ['$', '5'],
            't': ['7', '+'],
            'l': ['1', '|'],
            'b': ['8'],
            'g': ['9'],
        }
    
    def normalizar_texto(self, texto):
        """Elimina espacios y normaliza el texto"""
        if pd.isna(texto):
            return ""
        texto = str(texto).lower()
        # Eliminar espacios
        texto = texto.replace(" ", "")
        return texto
    
    def revertir_sustituciones(self, texto):
        """Genera posibles versiones originales del texto"""
        texto_normalizado = texto.lower()
        
        # Reemplazar símbolos por letras originales
        for letra, simbolos in self.sustituciones.items():
            for simbolo in simbolos:
                texto_normalizado = texto_normalizado.replace(simbolo, letra)
        
        return texto_normalizado
    
    def similitud(self, texto1, texto2):
        """Calcula similitud entre dos textos"""
        return SequenceMatcher(None, texto1, texto2).ratio()
    
    def contiene_palabra_variada(self, texto, umbral_similitud=0.75):
        """
        Detecta si el texto contiene la palabra objetivo con variaciones
        """
        if pd.isna(texto):
            return False
        
        texto_str = str(texto).lower()
        
        # 1. Búsqueda directa
        if self.palabra_objetivo in texto_str:
            return True
        
        # 2. Sin espacios
        texto_sin_espacios = self.normalizar_texto(texto_str)
        if self.palabra_objetivo in texto_sin_espacios:
            return True
        
        # 3. Palabra al revés
        palabra_reversa = self.palabra_objetivo[::-1]
        if palabra_reversa in texto_sin_espacios:
            return True
        
        # 4. Con sustituciones
        texto_revertido = self.revertir_sustituciones(texto_sin_espacios)
        if self.palabra_objetivo in texto_revertido:
            return True
        
        # 5. Palabra al revés con sustituciones
        if palabra_reversa in texto_revertido:
            return True
        
        # 6. Búsqueda por similitud en segmentos del texto
        longitud_palabra = len(self.palabra_objetivo)
        for i in range(len(texto_revertido) - longitud_palabra + 1):
            segmento = texto_revertido[i:i + longitud_palabra]
            
            # Comparar con palabra normal
            if self.similitud(segmento, self.palabra_objetivo) >= umbral_similitud:
                return True
            
            # Comparar con palabra reversa
            if self.similitud(segmento, palabra_reversa) >= umbral_similitud:
                return True
        
        return False
    
    def analizar_excel(self, archivo_excel, columnas_analizar=None, umbral=0.75):
        """
        Analiza un archivo Excel y extrae filas que contengan la palabra
        
        Parámetros:
        - archivo_excel: ruta del archivo Excel
        - columnas_analizar: lista de nombres de columnas a analizar (None = todas)
        - umbral: umbral de similitud (0.75 = 75% similar)
        """
        # Leer Excel
        df = pd.read_excel(archivo_excel)
        
        print(f"📊 Archivo cargado: {len(df)} filas totales")
        print(f"🔍 Buscando variaciones de: '{self.palabra_objetivo}'")
        print("-" * 60)
        
        # Determinar columnas a analizar
        if columnas_analizar is None:
            columnas_analizar = df.columns.tolist()
        
        # Filtrar filas
        filas_encontradas = []
        
        for idx, fila in df.iterrows():
            encontrado = False
            columnas_match = []
            
            for columna in columnas_analizar:
                if columna in df.columns:
                    valor = fila[columna]
                    if self.contiene_palabra_variada(valor, umbral):
                        encontrado = True
                        columnas_match.append(columna)
            
            if encontrado:
                filas_encontradas.append({
                    'indice': idx,
                    'fila': fila,
                    'columnas_match': columnas_match
                })
        
        # Crear DataFrame con resultados
        if filas_encontradas:
            indices = [item['indice'] for item in filas_encontradas]
            df_resultado = df.loc[indices].copy()
            
            print(f"✅ Se encontraron {len(df_resultado)} filas con la palabra\n")
            
            return df_resultado, filas_encontradas
        else:
            print("❌ No se encontraron coincidencias\n")
            return pd.DataFrame(), []


# ===== EJEMPLO DE USO =====
if __name__ == "__main__":
    
    # 1. Configurar
    palabra_buscar = "VENTILADOR"  # Cambia esta palabra por la que necesites
    archivo = "existencias_26_12_2025.xlsx"  # Cambia por tu archivo
    #archivo = "INFORME 07 DE NOV 2024.xlsx"  # Cambia por tu archivo 
    
    # 2. Crear detector
    detector = DetectorPalabrasVariadas(palabra_buscar)
    
    # 3. Analizar Excel (puedes especificar columnas o dejar None para todas)
    df_resultado, detalles = detector.analizar_excel(
        archivo, 
        columnas_analizar=None,  # None = todas las columnas
        umbral=0.75  # 75% de similitud mínima
    )
    
    # 4. Guardar resultados
    if not df_resultado.empty:
        archivo_salida = "resultados_filtrados.xlsx"
        df_resultado.to_excel(archivo_salida, index=False)
        print(f"💾 Resultados guardados en: {archivo_salida}")
        
        # Mostrar ejemplos
        print("\n📋 Primeras filas encontradas:")
        print(df_resultado.head())
        
        # Mostrar detalles de qué columnas tuvieron match
        print("\n🎯 Detalles de coincidencias:")
        for item in detalles[:5]:  # Mostrar primeros 5
            print(f"  Fila {item['indice']}: columnas {item['columnas_match']}")
        
        # Mostrar detalles más completos
        print("\n" + "="*80)
        print("📌 ANÁLISIS DETALLADO DE CADA COINCIDENCIA:")
        print("="*80)
        for i, item in enumerate(detalles, 1):
            idx = item['indice']
            fila = item['fila']
            columnas = item['columnas_match']
            print(f"\n✓ Coincidencia #{i}")
            print(f"  📍 Fila: {idx}")
            print(f"  📌 Columnas encontradas: {', '.join(columnas)}")
            for col in columnas:
                valor = fila[col]
                print(f"  📝 Contenido: '{valor}'")