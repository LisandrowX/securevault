"""
Modelo de credencial - Encapsula datos de una cuenta
"""
from datetime import datetime
from typing import Optional


class Credencial:
    """
    Representa una credencial (usuario/contraseña) para un sitio.
    Implementa ENCAPSULAMIENTO con atributos privados.
    """
    
    def __init__(self, sitio: str, usuario: str, password: str, notas: str = ""):
        """
        Inicializa una credencial.
        
        Args:
            sitio: Nombre del sitio web o aplicación
            usuario: Nombre de usuario o email
            password: Contraseña (se guardará cifrada)
            notas: Notas adicionales opcionales
        """
        self.__sitio = sitio
        self.__usuario = usuario
        self.__password = password
        self.__notas = notas
        self.__fecha_creacion = datetime.now()
        self.__fecha_modificacion = datetime.now()
        self.__id = self.__generar_id()
    
    def __generar_id(self) -> str:
        """Genera un ID único basado en sitio y timestamp"""
        timestamp = int(self.__fecha_creacion.timestamp() * 1000)
        return f"{self.__sitio.lower().replace(' ', '_')}_{timestamp}"
    
    # GETTERS (Encapsulamiento - acceso controlado)
    
    @property
    def sitio(self) -> str:
        return self.__sitio
    
    @property
    def usuario(self) -> str:
        return self.__usuario
    
    @property
    def password(self) -> str:
        return self.__password
    
    @property
    def notas(self) -> str:
        return self.__notas
    
    @property
    def fecha_creacion(self) -> datetime:
        return self.__fecha_creacion
    
    @property
    def fecha_modificacion(self) -> datetime:
        return self.__fecha_modificacion
    
    @property
    def id(self) -> str:
        return self.__id
    
    # SETTERS (Encapsulamiento - modificación controlada)
    
    @sitio.setter
    def sitio(self, valor: str):
        if not valor or valor.strip() == "":
            raise ValueError("El sitio no puede estar vacío")
        self.__sitio = valor
        self.__fecha_modificacion = datetime.now()
    
    @usuario.setter
    def usuario(self, valor: str):
        if not valor or valor.strip() == "":
            raise ValueError("El usuario no puede estar vacío")
        self.__usuario = valor
        self.__fecha_modificacion = datetime.now()
    
    @password.setter
    def password(self, valor: str):
        if not valor or len(valor) < 4:
            raise ValueError("La contraseña debe tener al menos 4 caracteres")
        self.__password = valor
        self.__fecha_modificacion = datetime.now()
    
    @notas.setter
    def notas(self, valor: str):
        self.__notas = valor
        self.__fecha_modificacion = datetime.now()
    
    # MÉTODOS PÚBLICOS
    
    def actualizar(self, sitio: Optional[str] = None, usuario: Optional[str] = None,
                   password: Optional[str] = None, notas: Optional[str] = None):
        """
        Actualiza los campos de la credencial que se proporcionen.
        """
        if sitio is not None:
            self.sitio = sitio
        if usuario is not None:
            self.usuario = usuario
        if password is not None:
            self.password = password
        if notas is not None:
            self.notas = notas
    
    def to_dict(self) -> dict:
        """
        Convierte la credencial a diccionario para serialización.
        """
        return {
            "id": self.__id,
            "sitio": self.__sitio,
            "usuario": self.__usuario,
            "password": self.__password,
            "notas": self.__notas,
            "fecha_creacion": self.__fecha_creacion.isoformat(),
            "fecha_modificacion": self.__fecha_modificacion.isoformat()
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Credencial':
        """
        Crea una credencial desde un diccionario.
        """
        credencial = Credencial(
            sitio=data["sitio"],
            usuario=data["usuario"],
            password=data["password"],
            notas=data.get("notas", "")
        )
        # Restaurar fechas y ID
        credencial._Credencial__id = data["id"]
        credencial._Credencial__fecha_creacion = datetime.fromisoformat(data["fecha_creacion"])
        credencial._Credencial__fecha_modificacion = datetime.fromisoformat(data["fecha_modificacion"])
        return credencial
    
    def __str__(self) -> str:
        """Representación en string (sin mostrar la contraseña)"""
        return f"Credencial(sitio={self.__sitio}, usuario={self.__usuario})"
    
    def __repr__(self) -> str:
        return self.__str__()