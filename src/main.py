"""
SecureVault - Administrador de Contraseñas con Cifrado
Punto de entrada principal de la aplicación
"""
import flet as ft
from src.controller.controlador_auth import ControladorAuth
from src.controller.controlador_vault import ControladorVault
from src.model.cifrador import CifradorAES
from src.model.vault_manager import VaultManager
from src.view.pantalla_login import PantallaLogin
from src.view.pantalla_principal import PantallaPrincipal


class SecureVaultApp:
    """
    Aplicación principal que orquesta toda la interfaz.
    """
    
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "SecureVault - Administrador de Contraseñas"
        self.page.window.width = 900
        self.page.window.height = 700
        self.page.window.min_width = 800
        self.page.window.min_height = 600
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.padding = 0
        
        # Controladores (se inicializan después del login)
        self.controlador_auth = ControladorAuth()
        self.controlador_vault = None
        self.vault_manager = None
        
        # Iniciar con pantalla de login
        self.mostrar_login()
    
    def mostrar_login(self):
        """Muestra la pantalla de login."""
        pantalla_login = PantallaLogin(
            self.page,
            self.controlador_auth,
            on_login_exitoso=self.on_login_exitoso
        )
        
        self.page.controls.clear()
        self.page.controls.append(pantalla_login.construir())
        self.page.update()
    
    def on_login_exitoso(self, pin: str):
        """
        Callback cuando el login es exitoso.
        Inicializa los controladores con el PIN y muestra la pantalla principal.
        """
        try:
            # Crear cifrador con el PIN
            cifrador = CifradorAES(pin)
            
            # Crear vault manager
            self.vault_manager = VaultManager(cifrador)
            
            # Crear controlador del vault
            self.controlador_vault = ControladorVault(self.vault_manager)
            
            # Mostrar pantalla principal
            self.mostrar_principal()
            
        except Exception as e:
            print(f"Error al inicializar aplicación: {e}")
            # Si hay error, volver al login
            self.mostrar_login()
    
    def mostrar_principal(self):
        """Muestra la pantalla principal del vault."""
        pantalla_principal = PantallaPrincipal(
            self.page,
            self.controlador_vault
        )
        
        self.page.controls.clear()
        self.page.controls.append(pantalla_principal.construir())
        self.page.update()


def main(page: ft.Page):
    """
    Función principal que inicia la aplicación Flet.
    """
    SecureVaultApp(page)


if __name__ == "__main__":
    # Iniciar aplicación Flet
    ft.app(target=main)