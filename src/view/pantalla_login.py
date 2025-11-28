"""
Pantalla de login - Vista de autenticación
"""
import flet as ft
from ..controller.controlador_auth import ControladorAuth


class PantallaLogin:
    """
    Pantalla de inicio de sesión con PIN maestro.
    """
    
    def __init__(self, page: ft.Page, controlador_auth: ControladorAuth, on_login_exitoso):
        self.page = page
        self.controlador = controlador_auth
        self.on_login_exitoso = on_login_exitoso
        
        # Determinar si es primer uso o login
        self.es_primer_uso = not controlador_auth.existe_pin()
        
        # Campos de entrada
        self.campo_pin = ft.TextField(
            label="PIN Maestro",
            password=True,
            can_reveal_password=True,
            width=300,
            autofocus=True,
            on_submit=lambda e: self.manejar_login()
        )
        
        self.campo_confirmacion = ft.TextField(
            label="Confirmar PIN",
            password=True,
            can_reveal_password=True,
            width=300,
            visible=self.es_primer_uso,
            on_submit=lambda e: self.manejar_login()
        )
        
        # Mensaje de error/info
        self.mensaje = ft.Text(
            "",
            color=ft.Colors.RED_400,
            size=12,
            text_align=ft.TextAlign.CENTER
        )
    
    def construir(self) -> ft.Container:
        """
        Construye la interfaz de la pantalla de login.
        """
        titulo = "🔐 Crear PIN Maestro" if self.es_primer_uso else "🔐 SecureVault"
        subtitulo = "Crea un PIN seguro (mínimo 8 caracteres)" if self.es_primer_uso else "Ingresa tu PIN maestro"
        
        boton_texto = "Crear PIN" if self.es_primer_uso else "Ingresar"
        
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=50),
                    
                    # Logo/Icono
                    ft.Icon(
                        ft.Icons.LOCK_ROUNDED,
                        size=80,
                        color=ft.Colors.BLUE_400
                    ),
                    
                    ft.Container(height=20),
                    
                    # Título
                    ft.Text(
                        titulo,
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER
                    ),
                    
                    ft.Container(height=10),
                    
                    # Subtítulo
                    ft.Text(
                        subtitulo,
                        size=14,
                        color=ft.Colors.GREY_600,
                        text_align=ft.TextAlign.CENTER
                    ),
                    
                    ft.Container(height=30),
                    
                    # Campos de entrada
                    self.campo_pin,
                    self.campo_confirmacion,
                    
                    # Mensaje
                    ft.Container(
                        content=self.mensaje,
                        padding=10
                    ),
                    
                    ft.Container(height=10),
                    
                    # Botón principal
                    ft.ElevatedButton(
                        text=boton_texto,
                        icon=ft.Icons.LOGIN if not self.es_primer_uso else ft.Icons.ADD_CIRCLE,
                        width=300,
                        height=50,
                        on_click=lambda e: self.manejar_login()
                    ),
                    
                    ft.Container(height=20),
                    
                    # Información adicional (solo en primer uso)
                    self._construir_info_primer_uso() if self.es_primer_uso else ft.Container(),
                    
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER
            ),
            alignment=ft.alignment.center,
            expand=True
        )
    
    def _construir_info_primer_uso(self) -> ft.Container:
        """Construye el panel informativo para primer uso."""
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text("⚠️ Importante:", weight=ft.FontWeight.BOLD, size=14),
                    ft.Text("• El PIN debe tener al menos 8 caracteres", size=12),
                    ft.Text("• Debe contener letras y números", size=12),
                    ft.Text("• Este PIN se usará para cifrar tus contraseñas", size=12),
                    ft.Text("• Si lo olvidas, NO podrás recuperar tus datos", size=12, color=ft.Colors.RED_400),
                ],
                spacing=5
            ),
            width=300,
            padding=15,
            bgcolor=ft.Colors.BLUE_50,
            border_radius=10
        )
    
    def manejar_login(self):
        """
        Maneja el evento de login o creación de PIN.
        """
        pin = self.campo_pin.value
        
        if not pin:
            self.mostrar_mensaje("Por favor ingresa el PIN", es_error=True)
            return
        
        if self.es_primer_uso:
            self._manejar_primer_uso(pin)
        else:
            self._manejar_login_normal(pin)
    
    def _manejar_primer_uso(self, pin: str):
        """Maneja la creación del primer PIN."""
        confirmacion = self.campo_confirmacion.value
        
        exito, mensaje = self.controlador.crear_pin(pin, confirmacion)
        
        if exito:
            self.mostrar_mensaje("✓ " + mensaje, es_error=False)
            # Esperar un momento y luego proceder
            self.page.run_task(self._login_exitoso_delayed, pin)
        else:
            self.mostrar_mensaje(mensaje, es_error=True)
    
    def _manejar_login_normal(self, pin: str):
        """Maneja el login con PIN existente."""
        if self.controlador.validar_pin(pin):
            self.mostrar_mensaje("✓ Acceso concedido", es_error=False)
            self.page.run_task(self._login_exitoso_delayed, pin)
        else:
            self.mostrar_mensaje("PIN incorrecto", es_error=True)
            self.campo_pin.value = ""
            self.campo_pin.focus()
            self.page.update()
    
    async def _login_exitoso_delayed(self, pin: str):
        """Ejecuta el callback de login exitoso con un pequeño delay."""
        import asyncio
        await asyncio.sleep(0.5)
        self.on_login_exitoso(pin)
    
    def mostrar_mensaje(self, texto: str, es_error: bool = True):
        """
        Muestra un mensaje al usuario.
        """
        self.mensaje.value = texto
        self.mensaje.color = ft.Colors.RED_400 if es_error else ft.Colors.GREEN_400
        self.page.update()
    
    def limpiar_campos(self):
        """Limpia los campos de entrada."""
        self.campo_pin.value = ""
        self.campo_confirmacion.value = ""
        self.mensaje.value = ""
        self.page.update()