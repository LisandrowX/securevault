"""
Analizador de seguridad de contraseñas
"""
import re
import math
from typing import Dict, List


class AnalizadorSeguridad:
    """
    Analiza la fortaleza y seguridad de contraseñas.
    """
    
    def __init__(self):
        # Diccionario de contraseñas comunes (top 20 más usadas)
        self.passwords_comunes = {
            "123456", "password", "12345678", "qwerty", "123456789",
            "12345", "1234", "111111", "1234567", "dragon",
            "123123", "baseball", "iloveyou", "trustno1", "1234567890",
            "sunshine", "master", "welcome", "shadow", "ashley",
            "password1", "admin", "root", "letmein", "monkey"
        }
        
        # Patrones de teclado comunes
        self.patrones_teclado = [
            "qwerty", "asdfgh", "zxcvbn", "qwertyuiop",
            "asdfghjkl", "zxcvbnm", "1234567890"
        ]
    
    def analizar(self, password: str) -> Dict:
        """
        Analiza una contraseña y retorna un reporte completo.
        
        Args:
            password: Contraseña a analizar
            
        Returns:
            Diccionario con:
            - puntuacion: 0-100
            - nivel: "Muy débil", "Débil", "Moderada", "Fuerte", "Muy fuerte"
            - longitud: número de caracteres
            - entropia: bits de entropía
            - problemas: lista de problemas detectados
            - sugerencias: lista de mejoras sugeridas
        """
        puntuacion = 0
        problemas = []
        sugerencias = []
        
        # 1. Verificar longitud (0-25 puntos)
        longitud = len(password)
        if longitud < 8:
            problemas.append("Muy corta (mínimo 8 caracteres)")
            sugerencias.append("Aumenta la longitud a al menos 12 caracteres")
            puntuacion += longitud * 2  # Máximo 14 puntos si tiene 7 chars
        elif longitud < 12:
            puntuacion += 15
        elif longitud < 16:
            puntuacion += 20
        else:
            puntuacion += 25
        
        # 2. Verificar variedad de caracteres (0-40 puntos)
        tiene_minusculas = bool(re.search(r'[a-z]', password))
        tiene_mayusculas = bool(re.search(r'[A-Z]', password))
        tiene_numeros = bool(re.search(r'\d', password))
        tiene_simbolos = bool(re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password))
        
        variedad = sum([tiene_minusculas, tiene_mayusculas, tiene_numeros, tiene_simbolos])
        
        if variedad == 1:
            problemas.append("Solo usa un tipo de carácter")
            sugerencias.append("Combina mayúsculas, minúsculas, números y símbolos")
            puntuacion += 5
        elif variedad == 2:
            puntuacion += 15
        elif variedad == 3:
            puntuacion += 30
        else:  # variedad == 4
            puntuacion += 40
        
        # 3. Calcular entropía (0-20 puntos)
        entropia = self._calcular_entropia(password)
        if entropia < 28:
            problemas.append("Baja entropía (poca aleatoriedad)")
            puntuacion += 5
        elif entropia < 36:
            puntuacion += 10
        elif entropia < 60:
            puntuacion += 15
        else:
            puntuacion += 20
        
        # 4. Detectar patrones comunes (-30 puntos)
        if password.lower() in self.passwords_comunes:
            problemas.append("¡Contraseña muy común!")
            sugerencias.append("Esta contraseña está en listas de contraseñas filtradas")
            puntuacion -= 30
        
        # 5. Detectar patrones de teclado (-10 puntos)
        password_lower = password.lower()
        for patron in self.patrones_teclado:
            if patron in password_lower or patron[::-1] in password_lower:
                problemas.append("Contiene patrón de teclado")
                sugerencias.append("Evita secuencias como 'qwerty' o '12345'")
                puntuacion -= 10
                break
        
        # 6. Detectar repeticiones (-5 puntos)
        if self._tiene_repeticiones(password):
            problemas.append("Tiene caracteres repetidos")
            puntuacion -= 5
        
        # 7. Detectar secuencias (-5 puntos)
        if self._tiene_secuencias(password):
            problemas.append("Contiene secuencias (abc, 123)")
            puntuacion -= 5
        
        # Limitar puntuación entre 0 y 100
        puntuacion = max(0, min(100, puntuacion))
        
        # Determinar nivel
        if puntuacion < 20:
            nivel = "Muy débil"
            color = "red"
        elif puntuacion < 40:
            nivel = "Débil"
            color = "orange"
        elif puntuacion < 60:
            nivel = "Moderada"
            color = "yellow"
        elif puntuacion < 80:
            nivel = "Fuerte"
            color = "lightgreen"
        else:
            nivel = "Muy fuerte"
            color = "green"
        
        # Agregar sugerencias generales si no es muy fuerte
        if puntuacion < 80 and not sugerencias:
            if longitud < 16:
                sugerencias.append("Considera aumentar la longitud")
            if variedad < 4:
                sugerencias.append("Agrega más variedad de caracteres")
        
        return {
            "puntuacion": puntuacion,
            "nivel": nivel,
            "color": color,
            "longitud": longitud,
            "entropia": round(entropia, 2),
            "tiene_minusculas": tiene_minusculas,
            "tiene_mayusculas": tiene_mayusculas,
            "tiene_numeros": tiene_numeros,
            "tiene_simbolos": tiene_simbolos,
            "problemas": problemas,
            "sugerencias": sugerencias
        }
    
    def _calcular_entropia(self, password: str) -> float:
        """
        Calcula la entropía de Shannon de la contraseña.
        Mayor entropía = más aleatoria.
        
        Returns:
            Entropía en bits
        """
        if not password:
            return 0.0
        
        # Calcular el tamaño del espacio de caracteres
        espacio = 0
        if re.search(r'[a-z]', password):
            espacio += 26
        if re.search(r'[A-Z]', password):
            espacio += 26
        if re.search(r'\d', password):
            espacio += 10
        if re.search(r'[^a-zA-Z0-9]', password):
            espacio += 32  # Estimación de símbolos comunes
        
        # Entropía = longitud * log2(espacio)
        if espacio > 0:
            entropia = len(password) * math.log2(espacio)
            return entropia
        return 0.0
    
    def _tiene_repeticiones(self, password: str) -> bool:
        """
        Detecta si tiene 3+ caracteres iguales consecutivos.
        Ejemplo: "aaa", "111"
        """
        return bool(re.search(r'(.)\1{2,}', password))
    
    def _tiene_secuencias(self, password: str) -> bool:
        """
        Detecta secuencias ascendentes o descendentes.
        Ejemplo: "abc", "321", "xyz"
        """
        password_lower = password.lower()
        
        for i in range(len(password_lower) - 2):
            # Verificar secuencia ascendente
            if ord(password_lower[i+1]) == ord(password_lower[i]) + 1 and \
               ord(password_lower[i+2]) == ord(password_lower[i+1]) + 1:
                return True
            
            # Verificar secuencia descendente
            if ord(password_lower[i+1]) == ord(password_lower[i]) - 1 and \
               ord(password_lower[i+2]) == ord(password_lower[i+1]) - 1:
                return True
        
        return False
    
    def comparar_passwords(self, password1: str, password2: str) -> Dict:
        """
        Compara dos contraseñas y retorna cuál es más segura.
        """
        analisis1 = self.analizar(password1)
        analisis2 = self.analizar(password2)
        
        if analisis1["puntuacion"] > analisis2["puntuacion"]:
            ganador = "Primera contraseña"
        elif analisis2["puntuacion"] > analisis1["puntuacion"]:
            ganador = "Segunda contraseña"
        else:
            ganador = "Empate"
        
        return {
            "ganador": ganador,
            "password1": analisis1,
            "password2": analisis2,
            "diferencia": abs(analisis1["puntuacion"] - analisis2["puntuacion"])
        }


# Ejemplo de uso
if __name__ == "__main__":
    analizador = AnalizadorSeguridad()
    
    # Ejemplos de contraseñas
    passwords = [
        "123456",                    # Muy débil
        "password",                  # Muy débil
        "Hola123",                   # Débil
        "MiPassword2024!",           # Moderada
        "C0ntr@s3ñ@_S3gur@_2024",  # Fuerte
        "xK9#mL2$pQ7&nR4@vB8",     # Muy fuerte
    ]
    
    print("=== Análisis de Contraseñas ===\n")
    
    for pwd in passwords:
        resultado = analizador.analizar(pwd)
        print(f"Contraseña: {pwd}")
        print(f"  Nivel: {resultado['nivel']} ({resultado['puntuacion']}/100)")
        print(f"  Entropía: {resultado['entropia']} bits")
        
        if resultado['problemas']:
            print(f"  ⚠️  Problemas:")
            for problema in resultado['problemas']:
                print(f"      - {problema}")
        
        if resultado['sugerencias']:
            print(f"  💡 Sugerencias:")
            for sugerencia in resultado['sugerencias']:
                print(f"      - {sugerencia}")
        
        print()