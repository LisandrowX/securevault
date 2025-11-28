"""
Generador de contraseñas seguras
"""
import secrets
import string
from typing import List


class GeneradorContrasenas:
    """
    Genera contraseñas aleatorias y seguras.
    Utiliza el módulo 'secrets' que es criptográficamente seguro.
    """
    
    def __init__(self):
        self.minusculas = string.ascii_lowercase
        self.mayusculas = string.ascii_uppercase
        self.numeros = string.digits
        self.simbolos = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    def generar(self, longitud: int = 16, usar_mayusculas: bool = True,
                usar_numeros: bool = True, usar_simbolos: bool = True) -> str:
        """
        Genera una contraseña aleatoria segura.
        
        Args:
            longitud: Longitud de la contraseña (mínimo 4)
            usar_mayusculas: Incluir letras mayúsculas
            usar_numeros: Incluir números
            usar_simbolos: Incluir símbolos especiales
            
        Returns:
            Contraseña generada
            
        Raises:
            ValueError: Si la longitud es menor a 4 o no se selecciona ningún tipo
        """
        if longitud < 4:
            raise ValueError("La longitud mínima es 4 caracteres")
        
        # Construir el conjunto de caracteres disponibles
        caracteres = self.minusculas
        
        # Lista para asegurar que incluimos al menos un carácter de cada tipo
        obligatorios = [secrets.choice(self.minusculas)]
        
        if usar_mayusculas:
            caracteres += self.mayusculas
            obligatorios.append(secrets.choice(self.mayusculas))
        
        if usar_numeros:
            caracteres += self.numeros
            obligatorios.append(secrets.choice(self.numeros))
        
        if usar_simbolos:
            caracteres += self.simbolos
            obligatorios.append(secrets.choice(self.simbolos))
        
        if not caracteres or len(caracteres) == len(self.minusculas):
            if not usar_mayusculas and not usar_numeros and not usar_simbolos:
                # Solo minúsculas está bien
                pass
        
        # Generar el resto de caracteres aleatorios
        cantidad_restante = longitud - len(obligatorios)
        if cantidad_restante < 0:
            cantidad_restante = 0
        
        resto = [secrets.choice(caracteres) for _ in range(cantidad_restante)]
        
        # Combinar y mezclar
        password_lista = obligatorios + resto
        
        # Mezclar aleatoriamente usando secrets
        for i in range(len(password_lista) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            password_lista[i], password_lista[j] = password_lista[j], password_lista[i]
        
        return ''.join(password_lista)
    
    def generar_multiple(self, cantidad: int = 5, **kwargs) -> List[str]:
        """
        Genera múltiples contraseñas.
        
        Args:
            cantidad: Número de contraseñas a generar
            **kwargs: Argumentos para el método generar()
            
        Returns:
            Lista de contraseñas generadas
        """
        return [self.generar(**kwargs) for _ in range(cantidad)]
    
    def generar_memorable(self, num_palabras: int = 4, separador: str = "-") -> str:
        """
        Genera una contraseña memorable tipo "palabra-palabra-numero-simbolo".
        
        Args:
            num_palabras: Número de palabras a incluir
            separador: Caracter separador entre palabras
            
        Returns:
            Contraseña memorable
        """
        # Lista simple de palabras comunes en español
        palabras_base = [
            "casa", "perro", "gato", "libro", "mesa", "sol", "luna", "mar",
            "rio", "monte", "flor", "arbol", "cielo", "tierra", "fuego", "agua",
            "rojo", "azul", "verde", "blanco", "negro", "grande", "pequeño",
            "feliz", "triste", "rapido", "lento", "alto", "bajo", "nuevo", "viejo"
        ]
        
        # Seleccionar palabras aleatorias
        palabras = [secrets.choice(palabras_base).capitalize() 
                   for _ in range(num_palabras)]
        
        # Agregar un número aleatorio
        numero = str(secrets.randbelow(100))
        
        # Agregar un símbolo
        simbolo = secrets.choice(self.simbolos)
        
        # Combinar
        elementos = palabras + [numero, simbolo]
        return separador.join(elementos)


# Ejemplo de uso
if __name__ == "__main__":
    generador = GeneradorContrasenas()
    
    print("=== Contraseñas Seguras ===\n")
    
    # Contraseña completa
    print("1. Contraseña completa (16 chars):")
    print(generador.generar())
    
    # Solo letras y números
    print("\n2. Solo letras y números (12 chars):")
    print(generador.generar(longitud=12, usar_simbolos=False))
    
    # Muy segura (larga)
    print("\n3. Muy segura (24 chars):")
    print(generador.generar(longitud=24))
    
    # Múltiples opciones
    print("\n4. 5 opciones diferentes:")
    for i, pwd in enumerate(generador.generar_multiple(5, longitud=14), 1):
        print(f"   {i}. {pwd}")
    
    # Memorable
    print("\n5. Contraseña memorable:")
    print(generador.generar_memorable())