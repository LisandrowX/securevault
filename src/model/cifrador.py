"""
Módulo de cifrado - Implementa ABSTRACCIÓN, HERENCIA y POLIMORFISMO
"""
from abc import ABC, abstractmethod
import hashlib
import base64
import secrets
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend


class Cifrador(ABC):
    """
    Clase abstracta base para cifrado.
    Implementa ABSTRACCIÓN - oculta los detalles de implementación.
    """
    
    def __init__(self, clave_maestra: str):
        """
        Args:
            clave_maestra: PIN o contraseña maestra del usuario
        """
        self.clave = self._derivar_clave(clave_maestra)
    
    def _derivar_clave(self, clave_maestra: str) -> bytes:
        """
        Deriva una clave de 256 bits desde la clave maestra usando SHA-256.
        Método común para todas las subclases.
        """
        return hashlib.sha256(clave_maestra.encode('utf-8')).digest()
    
    @abstractmethod
    def cifrar(self, texto: str) -> str:
        """
        Cifra un texto plano.
        
        Args:
            texto: Texto a cifrar
            
        Returns:
            Texto cifrado (codificado en base64)
        """
        pass
    
    @abstractmethod
    def descifrar(self, texto_cifrado: str) -> str:
        """
        Descifra un texto cifrado.
        
        Args:
            texto_cifrado: Texto cifrado (en base64)
            
        Returns:
            Texto original descifrado
        """
        pass
    
    @abstractmethod
    def validar_clave(self) -> bool:
        """
        Valida que la clave de cifrado sea correcta.
        
        Returns:
            True si la clave es válida
        """
        pass


class CifradorAES(Cifrador):
    """
    Implementación con cifrado AES-256-CBC.
    HERENCIA de Cifrador.
    POLIMORFISMO - implementa métodos abstractos de forma específica.
    """
    
    def __init__(self, clave_maestra: str):
        super().__init__(clave_maestra)
        self.backend = default_backend()
    
    def cifrar(self, texto: str) -> str:
        """
        Cifra usando AES-256-CBC con IV aleatorio.
        
        El formato de salida es: IV (16 bytes) + texto cifrado
        Todo codificado en base64 para almacenamiento.
        """
        try:
            # Generar IV aleatorio de 16 bytes (128 bits)
            iv = secrets.token_bytes(16)
            
            # Crear cifrador AES en modo CBC
            cipher = Cipher(
                algorithms.AES(self.clave),
                modes.CBC(iv),
                backend=self.backend
            )
            encryptor = cipher.encryptor()
            
            # Padding PKCS7 manual
            texto_bytes = texto.encode('utf-8')
            padding_length = 16 - (len(texto_bytes) % 16)
            texto_padded = texto_bytes + bytes([padding_length] * padding_length)
            
            # Cifrar
            texto_cifrado = encryptor.update(texto_padded) + encryptor.finalize()
            
            # Concatenar IV + texto cifrado y codificar en base64
            resultado = iv + texto_cifrado
            return base64.b64encode(resultado).decode('utf-8')
            
        except Exception as e:
            raise RuntimeError(f"Error al cifrar: {str(e)}")
    
    def descifrar(self, texto_cifrado: str) -> str:
        """
        Descifra un texto cifrado con AES-256-CBC.
        
        Args:
            texto_cifrado: String en base64 con formato: IV + datos cifrados
        """
        try:
            # Decodificar de base64
            datos = base64.b64decode(texto_cifrado.encode('utf-8'))
            
            # Extraer IV (primeros 16 bytes)
            iv = datos[:16]
            texto_cifrado_bytes = datos[16:]
            
            # Crear descifrador
            cipher = Cipher(
                algorithms.AES(self.clave),
                modes.CBC(iv),
                backend=self.backend
            )
            decryptor = cipher.decryptor()
            
            # Descifrar
            texto_padded = decryptor.update(texto_cifrado_bytes) + decryptor.finalize()
            
            # Remover padding PKCS7
            padding_length = texto_padded[-1]
            texto_original = texto_padded[:-padding_length]
            
            return texto_original.decode('utf-8')
            
        except Exception as e:
            raise RuntimeError(f"Error al descifrar (clave incorrecta?): {str(e)}")
    
    def validar_clave(self) -> bool:
        """
        Valida la clave intentando cifrar y descifrar un texto de prueba.
        """
        try:
            texto_prueba = "validacion_clave_test"
            cifrado = self.cifrar(texto_prueba)
            descifrado = self.descifrar(cifrado)
            return descifrado == texto_prueba
        except:
            return False


class CifradorBase64(Cifrador):
    """
    Implementación simple con Base64 (NO SEGURO - solo para pruebas).
    HERENCIA de Cifrador.
    POLIMORFISMO - mismos métodos, diferente implementación.
    """
    
    def cifrar(self, texto: str) -> str:
        """
        Cifrado simple con base64 (NO ES SEGURO).
        Solo para demostración o testing.
        """
        texto_bytes = texto.encode('utf-8')
        cifrado = base64.b64encode(texto_bytes)
        return cifrado.decode('utf-8')
    
    def descifrar(self, texto_cifrado: str) -> str:
        """
        Descifrado simple desde base64.
        """
        try:
            cifrado_bytes = texto_cifrado.encode('utf-8')
            texto_bytes = base64.b64decode(cifrado_bytes)
            return texto_bytes.decode('utf-8')
        except Exception as e:
            raise RuntimeError(f"Error al descifrar: {str(e)}")
    
    def validar_clave(self) -> bool:
        """
        Base64 no requiere clave, siempre es válido.
        """
        return True


# Ejemplo de uso del POLIMORFISMO:
def ejemplo_polimorfismo():
    """
    Demuestra cómo el polimorfismo permite usar diferentes cifradores
    de manera intercambiable.
    """
    pin = "mi_pin_secreto"
    texto = "password123"
    
    # Lista de diferentes cifradores (POLIMORFISMO)
    cifradores = [
        CifradorAES(pin),
        CifradorBase64(pin)
    ]
    
    for cifrador in cifradores:
        # El mismo código funciona con CUALQUIER tipo de cifrador
        # Esto es POLIMORFISMO en acción
        print(f"\nUsando: {cifrador.__class__.__name__}")
        cifrado = cifrador.cifrar(texto)
        descifrado = cifrador.descifrar(cifrado)
        print(f"Original: {texto}")
        print(f"Cifrado: {cifrado[:50]}...")
        print(f"Descifrado: {descifrado}")
        print(f"¿Válido? {descifrado == texto}")


if __name__ == "__main__":
    ejemplo_polimorfismo()