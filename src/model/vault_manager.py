"""
VaultManager - Gestor principal de credenciales
"""
import json
import os
from typing import List, Optional, Dict
from .credencial import Credencial
from .cifrador import Cifrador


class VaultManager:
    """
    Gestor principal del vault de contraseñas.
    Maneja todas las operaciones CRUD y persistencia.
    """
    
    def __init__(self, cifrador: Cifrador, archivo_datos: str = "data/vault.enc"):
        """
        Args:
            cifrador: Instancia de Cifrador para cifrar/descifrar contraseñas
            archivo_datos: Ruta del archivo donde se guardan las credenciales
        """
        self.cifrador = cifrador
        self.archivo_datos = archivo_datos
        self.credenciales: Dict[str, Credencial] = {}
        
        # Crear directorio data si no existe
        os.makedirs(os.path.dirname(archivo_datos), exist_ok=True)
        
        # Cargar credenciales existentes
        self.cargar()
    
    def agregar(self, credencial: Credencial) -> bool:
        """
        Agrega una nueva credencial al vault.
        
        Args:
            credencial: Credencial a agregar
            
        Returns:
            True si se agregó correctamente
        """
        try:
            # Cifrar la contraseña antes de guardar
            credencial_cifrada = Credencial(
                sitio=credencial.sitio,
                usuario=credencial.usuario,
                password=self.cifrador.cifrar(credencial.password),
                notas=credencial.notas
            )
            
            # Usar el ID de la credencial original
            credencial_cifrada._Credencial__id = credencial.id
            credencial_cifrada._Credencial__fecha_creacion = credencial.fecha_creacion
            
            self.credenciales[credencial.id] = credencial_cifrada
            self.guardar()
            return True
            
        except Exception as e:
            print(f"Error al agregar credencial: {e}")
            return False
    
    def actualizar(self, credencial_id: str, sitio: Optional[str] = None,
                  usuario: Optional[str] = None, password: Optional[str] = None,
                  notas: Optional[str] = None) -> bool:
        """
        Actualiza una credencial existente.
        
        Args:
            credencial_id: ID de la credencial a actualizar
            sitio, usuario, password, notas: Nuevos valores (opcional)
            
        Returns:
            True si se actualizó correctamente
        """
        if credencial_id not in self.credenciales:
            return False
        
        try:
            credencial = self.credenciales[credencial_id]
            
            if sitio is not None:
                credencial.sitio = sitio
            if usuario is not None:
                credencial.usuario = usuario
            if password is not None:
                # Cifrar la nueva contraseña
                credencial.password = self.cifrador.cifrar(password)
            if notas is not None:
                credencial.notas = notas
            
            self.guardar()
            return True
            
        except Exception as e:
            print(f"Error al actualizar credencial: {e}")
            return False
    
    def eliminar(self, credencial_id: str) -> bool:
        """
        Elimina una credencial del vault.
        
        Args:
            credencial_id: ID de la credencial a eliminar
            
        Returns:
            True si se eliminó correctamente
        """
        if credencial_id in self.credenciales:
            del self.credenciales[credencial_id]
            self.guardar()
            return True
        return False
    
    def obtener(self, credencial_id: str, descifrar: bool = True) -> Optional[Credencial]:
        """
        Obtiene una credencial por su ID.
        
        Args:
            credencial_id: ID de la credencial
            descifrar: Si es True, descifra la contraseña
            
        Returns:
            Credencial o None si no existe
        """
        if credencial_id not in self.credenciales:
            return None
        
        credencial = self.credenciales[credencial_id]
        
        if descifrar:
            # Crear una copia con la contraseña descifrada
            try:
                password_descifrada = self.cifrador.descifrar(credencial.password)
                credencial_descifrada = Credencial(
                    sitio=credencial.sitio,
                    usuario=credencial.usuario,
                    password=password_descifrada,
                    notas=credencial.notas
                )
                credencial_descifrada._Credencial__id = credencial.id
                credencial_descifrada._Credencial__fecha_creacion = credencial.fecha_creacion
                credencial_descifrada._Credencial__fecha_modificacion = credencial.fecha_modificacion
                return credencial_descifrada
            except Exception as e:
                print(f"Error al descifrar credencial: {e}")
                return None
        
        return credencial
    
    def obtener_todas(self, descifrar: bool = False) -> List[Credencial]:
        """
        Obtiene todas las credenciales.
        
        Args:
            descifrar: Si es True, descifra las contraseñas
            
        Returns:
            Lista de credenciales
        """
        if descifrar:
            return [self.obtener(cred_id, descifrar=True) 
                   for cred_id in self.credenciales.keys()]
        
        return list(self.credenciales.values())
    
    def buscar(self, termino: str, descifrar: bool = False) -> List[Credencial]:
        """
        Busca credenciales que contengan el término en sitio o usuario.
        
        Args:
            termino: Término de búsqueda
            descifrar: Si es True, descifra las contraseñas
            
        Returns:
            Lista de credenciales que coinciden
        """
        termino_lower = termino.lower()
        resultados = []
        
        for credencial in self.credenciales.values():
            if (termino_lower in credencial.sitio.lower() or 
                termino_lower in credencial.usuario.lower()):
                if descifrar:
                    resultados.append(self.obtener(credencial.id, descifrar=True))
                else:
                    resultados.append(credencial)
        
        return resultados
    
    def obtener_por_sitio(self, sitio: str, descifrar: bool = True) -> List[Credencial]:
        """
        Obtiene todas las credenciales de un sitio específico.
        """
        return [cred for cred in self.obtener_todas(descifrar=descifrar)
                if cred.sitio.lower() == sitio.lower()]
    
    def contar(self) -> int:
        """Retorna el número total de credenciales."""
        return len(self.credenciales)
    
    def guardar(self) -> bool:
        """
        Guarda todas las credenciales en el archivo.
        
        Returns:
            True si se guardó correctamente
        """
        try:
            datos = {
                "version": "1.0",
                "credenciales": [cred.to_dict() for cred in self.credenciales.values()]
            }
            
            with open(self.archivo_datos, 'w', encoding='utf-8') as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error al guardar datos: {e}")
            return False
    
    def cargar(self) -> bool:
        """
        Carga las credenciales desde el archivo.
        
        Returns:
            True si se cargó correctamente
        """
        if not os.path.exists(self.archivo_datos):
            return True  # Archivo nuevo, está bien
        
        try:
            with open(self.archivo_datos, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            
            self.credenciales = {}
            for cred_dict in datos.get("credenciales", []):
                credencial = Credencial.from_dict(cred_dict)
                self.credenciales[credencial.id] = credencial
            
            return True
            
        except Exception as e:
            print(f"Error al cargar datos: {e}")
            return False
    
    def exportar(self, archivo_destino: str) -> bool:
        """
        Exporta todas las credenciales a un archivo JSON.
        Las contraseñas se mantienen cifradas.
        
        Args:
            archivo_destino: Ruta del archivo de exportación
            
        Returns:
            True si se exportó correctamente
        """
        try:
            datos = {
                "version": "1.0",
                "fecha_exportacion": Credencial("temp", "temp", "temp").fecha_creacion.isoformat(),
                "total_credenciales": self.contar(),
                "credenciales": [cred.to_dict() for cred in self.credenciales.values()]
            }
            
            with open(archivo_destino, 'w', encoding='utf-8') as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error al exportar: {e}")
            return False
    
    def importar(self, archivo_origen: str) -> int:
        """
        Importa credenciales desde un archivo JSON exportado.
        
        Args:
            archivo_origen: Ruta del archivo de importación
            
        Returns:
            Número de credenciales importadas
        """
        try:
            with open(archivo_origen, 'r', encoding='utf-8') as f:
                datos = json.load(f)
            
            contador = 0
            for cred_dict in datos.get("credenciales", []):
                # Evitar duplicados
                if cred_dict["id"] not in self.credenciales:
                    credencial = Credencial.from_dict(cred_dict)
                    self.credenciales[credencial.id] = credencial
                    contador += 1
            
            if contador > 0:
                self.guardar()
            
            return contador
            
        except Exception as e:
            print(f"Error al importar: {e}")
            return 0
    
    def limpiar(self) -> bool:
        """
        Elimina todas las credenciales (PELIGROSO).
        
        Returns:
            True si se limpió correctamente
        """
        self.credenciales = {}
        return self.guardar()


# Ejemplo de uso
if __name__ == "__main__":
    from cifrador import CifradorAES
    
    # Crear cifrador
    pin = "mi_pin_maestro_123"
    cifrador = CifradorAES(pin)
    
    # Crear vault manager
    vault = VaultManager(cifrador, "test_vault.enc")
    
    # Agregar credenciales de prueba
    cred1 = Credencial("Gmail", "usuario@gmail.com", "MiPassword123!", "Cuenta personal")
    cred2 = Credencial("Facebook", "miusuario", "Fb_Pass_2024", "")
    cred3 = Credencial("GitHub", "developer", "GitHub$ecure99", "Cuenta de trabajo")
    
    vault.agregar(cred1)
    vault.agregar(cred2)
    vault.agregar(cred3)
    
    print(f"Total de credenciales: {vault.contar()}")
    
    # Listar todas (sin descifrar)
    print("\n=== Todas las credenciales ===")
    for cred in vault.obtener_todas():
        print(f"- {cred.sitio} ({cred.usuario})")
    
    # Obtener una específica (descifrada)
    print("\n=== Credencial de Gmail (descifrada) ===")
    gmail = vault.obtener(cred1.id, descifrar=True)
    if gmail:
        print(f"Sitio: {gmail.sitio}")
        print(f"Usuario: {gmail.usuario}")
        print(f"Password: {gmail.password}")
    
    # Buscar
    print("\n=== Búsqueda: 'git' ===")
    resultados = vault.buscar("git", descifrar=True)
    for cred in resultados:
        print(f"- {cred.sitio}: {cred.usuario}")
    
    # Limpiar archivo de prueba
    import os
    if os.path.exists("test_vault.enc"):
        os.remove("test_vault.enc")