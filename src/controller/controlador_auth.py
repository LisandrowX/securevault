"""
Controlador de autenticación
"""
import hashlib
import json
import os
from typing import Optional


class ControladorAuth:
    """
    Controla la autenticación y gestión del PIN maestro.
    """
    
    def __init__(self, archivo_config: str = "data/config.json"):
        """
        Args:
            archivo_config: Archivo donde se guarda el hash del PIN
        """
        self.archivo_config = archivo_config
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(archivo_config), exist_ok=True)
    
    def _hash_pin(self, pin: str) -> str:
        """
        Genera un hash SHA-256 del PIN.
        
        Args:
            pin: PIN en texto plano
            
        Returns:
            Hash del PIN en hexadecimal
        """
        return hashlib.sha256(pin.encode('utf-8')).hexdigest()
    
    def existe_pin(self) -> bool:
        """
        Verifica si ya existe un PIN configurado.
        
        Returns:
            True si ya hay un PIN configurado
        """
        return os.path.exists(self.archivo_config)
    
    def crear_pin(self, pin: str, confirmacion: str) -> tuple[bool, str]:
        """
        Crea un nuevo PIN maestro.
        
        Args:
            pin: PIN nuevo
            confirmacion: Confirmación del PIN
            
        Returns:
            (éxito, mensaje)
        """
        # Validar que no exista ya un PIN
        if self.existe_pin():
            return False, "Ya existe un PIN configurado"
        
        # Validar longitud mínima
        if len(pin) < 8:
            return False, "El PIN debe tener al menos 8 caracteres"
        
        # Validar que coincidan
        if pin != confirmacion:
            return False, "Los PINs no coinciden"
        
        # Validar complejidad básica
        if not any(c.isdigit() for c in pin):
            return False, "El PIN debe contener al menos un número"
        
        if not any(c.isalpha() for c in pin):
            return False, "El PIN debe contener al menos una letra"
        
        try:
            # Guardar hash del PIN
            config = {
                "pin_hash": self._hash_pin(pin),
                "version": "1.0"
            }
            
            with open(self.archivo_config, 'w') as f:
                json.dump(config, f, indent=2)
            
            return True, "PIN creado correctamente"
            
        except Exception as e:
            return False, f"Error al crear PIN: {str(e)}"
    
    def validar_pin(self, pin: str) -> bool:
        """
        Valida si el PIN proporcionado es correcto.
        
        Args:
            pin: PIN a validar
            
        Returns:
            True si el PIN es correcto
        """
        if not self.existe_pin():
            return False
        
        try:
            with open(self.archivo_config, 'r') as f:
                config = json.load(f)
            
            pin_hash_guardado = config.get("pin_hash")
            pin_hash_ingresado = self._hash_pin(pin)
            
            return pin_hash_guardado == pin_hash_ingresado
            
        except Exception as e:
            print(f"Error al validar PIN: {e}")
            return False
    
    def cambiar_pin(self, pin_actual: str, pin_nuevo: str, confirmacion: str) -> tuple[bool, str]:
        """
        Cambia el PIN maestro.
        
        Args:
            pin_actual: PIN actual
            pin_nuevo: Nuevo PIN
            confirmacion: Confirmación del nuevo PIN
            
        Returns:
            (éxito, mensaje)
        """
        # Validar PIN actual
        if not self.validar_pin(pin_actual):
            return False, "PIN actual incorrecto"
        
        # Validar nuevo PIN
        if len(pin_nuevo) < 8:
            return False, "El nuevo PIN debe tener al menos 8 caracteres"
        
        if pin_nuevo != confirmacion:
            return False, "Los PINs nuevos no coinciden"
        
        if pin_actual == pin_nuevo:
            return False, "El nuevo PIN debe ser diferente al actual"
        
        try:
            # Guardar nuevo hash
            config = {
                "pin_hash": self._hash_pin(pin_nuevo),
                "version": "1.0"
            }
            
            with open(self.archivo_config, 'w') as f:
                json.dump(config, f, indent=2)
            
            return True, "PIN cambiado correctamente"
            
        except Exception as e:
            return False, f"Error al cambiar PIN: {str(e)}"
    
    def resetear_pin(self) -> bool:
        """
        Elimina el PIN configurado (PELIGROSO - se pierden todas las credenciales).
        
        Returns:
            True si se reseteo correctamente
        """
        try:
            if os.path.exists(self.archivo_config):
                os.remove(self.archivo_config)
            return True
        except Exception as e:
            print(f"Error al resetear PIN: {e}")
            return False