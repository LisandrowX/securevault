"""
Controlador del Vault - Conecta Model y View
"""
from typing import List, Optional, Callable
from ..model.credencial import Credencial
from ..model.vault_manager import VaultManager
from ..model.analizador_seguridad import AnalizadorSeguridad
from ..model.generador_contrasenas import GeneradorContrasenas
import pyperclip


class ControladorVault:
    """
    Controlador principal que orquesta las operaciones del vault.
    Implementa el patrón MVC conectando Model y View.
    """
    
    def __init__(self, vault_manager: VaultManager):
        """
        Args:
            vault_manager: Instancia del gestor de credenciales
        """
        self.vault = vault_manager
        self.analizador = AnalizadorSeguridad()
        self.generador = GeneradorContrasenas()
        
        # Callbacks para actualizar la vista
        self.on_credenciales_actualizadas: Optional[Callable] = None
        self.on_error: Optional[Callable] = None
        self.on_exito: Optional[Callable] = None
    
    # ===== OPERACIONES CRUD =====
    
    def agregar_credencial(self, sitio: str, usuario: str, password: str, notas: str = "") -> bool:
        """
        Agrega una nueva credencial.
        
        Args:
            sitio: Nombre del sitio o aplicación
            usuario: Nombre de usuario o email
            password: Contraseña en texto plano (se cifrará)
            notas: Notas opcionales
            
        Returns:
            True si se agregó correctamente
        """
        # Validación de datos
        if not sitio or sitio.strip() == "":
            self._notificar_error("El nombre del sitio es obligatorio")
            return False
        
        if not usuario or usuario.strip() == "":
            self._notificar_error("El usuario es obligatorio")
            return False
        
        if not password or len(password) < 4:
            self._notificar_error("La contraseña debe tener al menos 4 caracteres")
            return False
        
        try:
            # Crear credencial
            credencial = Credencial(sitio.strip(), usuario.strip(), password, notas.strip())
            
            # Agregar al vault
            if self.vault.agregar(credencial):
                self._notificar_exito(f"Credencial '{sitio}' agregada correctamente")
                self._notificar_actualizacion()
                return True
            else:
                self._notificar_error("Error al guardar la credencial")
                return False
                
        except Exception as e:
            self._notificar_error(f"Error: {str(e)}")
            return False
    
    def actualizar_credencial(self, credencial_id: str, sitio: Optional[str] = None,
                             usuario: Optional[str] = None, password: Optional[str] = None,
                             notas: Optional[str] = None) -> bool:
        """
        Actualiza una credencial existente.
        """
        try:
            if self.vault.actualizar(credencial_id, sitio, usuario, password, notas):
                self._notificar_exito("Credencial actualizada correctamente")
                self._notificar_actualizacion()
                return True
            else:
                self._notificar_error("No se pudo actualizar la credencial")
                return False
                
        except Exception as e:
            self._notificar_error(f"Error al actualizar: {str(e)}")
            return False
    
    def eliminar_credencial(self, credencial_id: str) -> bool:
        """
        Elimina una credencial.
        """
        try:
            if self.vault.eliminar(credencial_id):
                self._notificar_exito("Credencial eliminada correctamente")
                self._notificar_actualizacion()
                return True
            else:
                self._notificar_error("No se pudo eliminar la credencial")
                return False
                
        except Exception as e:
            self._notificar_error(f"Error al eliminar: {str(e)}")
            return False
    
    def obtener_credencial(self, credencial_id: str) -> Optional[Credencial]:
        """
        Obtiene una credencial con la contraseña descifrada.
        """
        return self.vault.obtener(credencial_id, descifrar=True)
    
    def obtener_todas_credenciales(self) -> List[Credencial]:
        """
        Obtiene todas las credenciales (sin descifrar contraseñas por seguridad).
        """
        return self.vault.obtener_todas(descifrar=False)
    
    def buscar_credenciales(self, termino: str) -> List[Credencial]:
        """
        Busca credenciales por término.
        """
        if not termino or termino.strip() == "":
            return self.obtener_todas_credenciales()
        
        return self.vault.buscar(termino.strip(), descifrar=False)
    
    def contar_credenciales(self) -> int:
        """Retorna el número total de credenciales."""
        return self.vault.contar()
    
    # ===== OPERACIONES DE CONTRASEÑAS =====
    
    def copiar_password(self, credencial_id: str) -> bool:
        """
        Copia la contraseña de una credencial al portapapeles.
        
        Args:
            credencial_id: ID de la credencial
            
        Returns:
            True si se copió correctamente
        """
        try:
            credencial = self.vault.obtener(credencial_id, descifrar=True)
            if credencial:
                pyperclip.copy(credencial.password)
                self._notificar_exito(f"Contraseña de '{credencial.sitio}' copiada al portapapeles")
                return True
            else:
                self._notificar_error("Credencial no encontrada")
                return False
                
        except Exception as e:
            self._notificar_error(f"Error al copiar: {str(e)}")
            return False
    
    def generar_password(self, longitud: int = 16, mayusculas: bool = True,
                        numeros: bool = True, simbolos: bool = True) -> Optional[str]:
        """
        Genera una contraseña segura.
        
        Returns:
            Contraseña generada o None si hay error
        """
        try:
            return self.generador.generar(
                longitud=longitud,
                usar_mayusculas=mayusculas,
                usar_numeros=numeros,
                usar_simbolos=simbolos
            )
        except Exception as e:
            self._notificar_error(f"Error al generar contraseña: {str(e)}")
            return None
    
    def generar_password_memorable(self) -> Optional[str]:
        """Genera una contraseña memorable tipo 'Palabra-Palabra-123-!'"""
        try:
            return self.generador.generar_memorable()
        except Exception as e:
            self._notificar_error(f"Error al generar contraseña: {str(e)}")
            return None
    
    def analizar_password(self, password: str) -> dict:
        """
        Analiza la fortaleza de una contraseña.
        
        Returns:
            Diccionario con análisis completo
        """
        return self.analizador.analizar(password)
    
    # ===== IMPORTAR / EXPORTAR =====
    
    def exportar_vault(self, archivo_destino: str) -> bool:
        """
        Exporta todas las credenciales a un archivo.
        """
        try:
            if self.vault.exportar(archivo_destino):
                self._notificar_exito(f"Vault exportado a '{archivo_destino}'")
                return True
            else:
                self._notificar_error("Error al exportar el vault")
                return False
        except Exception as e:
            self._notificar_error(f"Error al exportar: {str(e)}")
            return False
    
    def importar_vault(self, archivo_origen: str) -> bool:
        """
        Importa credenciales desde un archivo.
        """
        try:
            cantidad = self.vault.importar(archivo_origen)
            if cantidad > 0:
                self._notificar_exito(f"{cantidad} credencial(es) importadas")
                self._notificar_actualizacion()
                return True
            else:
                self._notificar_error("No se importaron credenciales")
                return False
        except Exception as e:
            self._notificar_error(f"Error al importar: {str(e)}")
            return False
    
    # ===== ESTADÍSTICAS =====
    
    def obtener_estadisticas(self) -> dict:
        """
        Genera estadísticas del vault.
        
        Returns:
            Diccionario con estadísticas
        """
        try:
            # IMPORTANTE: descifrar=True para poder analizar las contraseñas
            credenciales = self.vault.obtener_todas(descifrar=True)
            
            if not credenciales or len(credenciales) == 0:
                return {
                    "total": 0,
                    "promedio_fortaleza": 0,
                    "passwords_debiles": 0,
                    "passwords_moderadas": 0,
                    "passwords_fuertes": 0
                }
            
            total = 0
            suma_puntuaciones = 0
            debiles = 0
            moderadas = 0
            fuertes = 0
            
            for cred in credenciales:
                if cred is None:
                    continue
                    
                try:
                    # Obtener credencial descifrada
                    cred_descifrada = self.vault.obtener(cred.id, descifrar=True)
                    if cred_descifrada and cred_descifrada.password:
                        analisis = self.analizador.analizar(cred_descifrada.password)
                        puntuacion = analisis["puntuacion"]
                        suma_puntuaciones += puntuacion
                        total += 1
                        
                        if puntuacion < 50:
                            debiles += 1
                        elif puntuacion < 80:
                            moderadas += 1
                        else:
                            fuertes += 1
                except Exception as e:
                    print(f"Error analizando credencial {cred.id}: {e}")
                    continue
            
            promedio = round(suma_puntuaciones / total, 1) if total > 0 else 0
            
            return {
                "total": total,
                "promedio_fortaleza": promedio,
                "passwords_debiles": debiles,
                "passwords_moderadas": moderadas,
                "passwords_fuertes": fuertes
            }
        except Exception as e:
            print(f"Error en obtener_estadisticas: {e}")
            return {
                "total": 0,
                "promedio_fortaleza": 0,
                "passwords_debiles": 0,
                "passwords_moderadas": 0,
                "passwords_fuertes": 0
            }
    
    # ===== CALLBACKS PARA LA VISTA =====
    
    def _notificar_actualizacion(self):
        """Notifica a la vista que las credenciales han cambiado."""
        if self.on_credenciales_actualizadas:
            self.on_credenciales_actualizadas()
    
    def _notificar_error(self, mensaje: str):
        """Notifica un error a la vista."""
        if self.on_error:
            self.on_error(mensaje)
    
    def _notificar_exito(self, mensaje: str):
        """Notifica una operación exitosa a la vista."""
        if self.on_exito:
            self.on_exito(mensaje)