"""
Formulario para agregar/editar credenciales
"""
import flet as ft
from typing import Optional
from ..model.credencial import Credencial
from ..controller.controlador_vault import ControladorVault


class FormularioCredencial:
    """
    Formulario para agregar o editar una credencial.
    """
    
    def __init__(self, page: ft.Page, controlador: ControladorVault, 
                 es_edicion: bool = False, credencial_actual: Optional[Credencial] = None,
                 on_cerrar=None):
        self.page = page
        self.controlador = controlador
        self.es_edicion = es_edicion
        self.credencial_actual = credencial_actual
        self.on_cerrar = on_cerrar
        
        # Campos del formulario
        self.campo_sitio = ft.TextField(
            label="Sitio web o aplicación *",
            hint_text="Ej: Gmail, Facebook, GitHub",
            value=credencial_actual.sitio if credencial_actual else "",
            width=400
        )
        
        self.campo_usuario = ft.TextField(
            label="Usuario o Email *",
            hint_text="Ej: usuario@email.com",
            value=credencial_actual.usuario if credencial_actual else "",
            width=400
        )
        
        self.campo_password = ft.TextField(
            label="Contraseña *",
            password=True,
            can_reveal_password=True,
            value=credencial_actual.password if credencial_actual else "",
            width=400,
            on_change=self.analizar_password
        )
        
        self.campo_notas = ft.TextField(
            label="Notas (opcional)",
            multiline=True,
            min_lines=3,
            max_lines=5,
            value=credencial_actual.notas if credencial_actual else "",
            width=400
        )
        
        # Indicador de fortaleza
        self.indicador_fortaleza = ft.Column(visible=False)
    
    def construir(self) -> ft.Container:
        """
        Construye el formulario completo.
        """
        return ft.Container(
            content=ft.Column(
                [
                    self.campo_sitio,
                    self.campo_usuario,
                    
                    # Password con botón generar
                    ft.Row(
                        [
                            self.campo_password,
                            ft.IconButton(
                                icon=ft.Icons.REFRESH,
                                tooltip="Generar contraseña",
                                on_click=lambda e: self.generar_password_rapida()
                            )
                        ],
                        spacing=10,
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    
                    # Indicador de fortaleza
                    self.indicador_fortaleza,
                    
                    self.campo_notas,
                    
                    ft.Container(height=10),
                    
                    # Botones de acción
                    ft.Row(
                        [
                            ft.TextButton(
                                "Cancelar",
                                on_click=lambda e: self.cancelar()
                            ),
                            ft.ElevatedButton(
                                "Guardar" if not self.es_edicion else "Actualizar",
                                icon=ft.Icons.SAVE,
                                on_click=lambda e: self.guardar()
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=10
                    )
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            width=500,
            height=600,
            alignment=ft.alignment.center
        )
    
    def analizar_password(self, e):
        """Analiza y muestra la fortaleza de la contraseña."""
        password = self.campo_password.value
        
        if not password or len(password) < 4:
            self.indicador_fortaleza.visible = False
            if hasattr(self, 'page') and self.page:
                self.page.update()
            return
        
        try:
            analisis = self.controlador.analizar_password(password)
            
            # Color según nivel
            colores = {
                "Muy débil": ft.Colors.RED_900,
                "Débil": ft.Colors.RED_400,
                "Moderada": ft.Colors.YELLOW_600,
                "Fuerte": ft.Colors.LIGHT_GREEN_400,
                "Muy fuerte": ft.Colors.GREEN_600
            }
            
            color = colores.get(analisis["nivel"], ft.Colors.GREY_400)
            
            # Construir indicador
            self.indicador_fortaleza.controls.clear()
            self.indicador_fortaleza.controls.extend([
                ft.Row(
                    [
                        ft.Text("Fortaleza:", size=12),
                        ft.Container(
                            content=ft.Text(
                                f"{analisis['nivel']} ({analisis['puntuacion']}/100)",
                                size=12,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE
                            ),
                            padding=5,
                            bgcolor=color,
                            border_radius=5
                        ),
                    ],
                    spacing=10
                ),
                
                # Problemas
                ft.Column(
                    [ft.Text(f"⚠️ {p}", size=10, color=ft.Colors.RED_400) 
                    for p in analisis.get("problemas", [])],
                    spacing=2
                ) if analisis.get("problemas") else ft.Container(),
                
                # Sugerencias
                ft.Column(
                    [ft.Text(f"💡 {s}", size=10, color=ft.Colors.BLUE_400) 
                    for s in analisis.get("sugerencias", [])],
                    spacing=2
                ) if analisis.get("sugerencias") else ft.Container(),
            ])
            
            self.indicador_fortaleza.visible = True
            if hasattr(self, 'page') and self.page:
                self.page.update()
        except Exception as ex:
            print(f"Error analizando password: {ex}")
    
    def generar_password_rapida(self):
        """Genera una contraseña rápida (16 caracteres, completa)."""
        password = self.controlador.generar_password(
            longitud=16,
            mayusculas=True,
            numeros=True,
            simbolos=True
        )
        
        if password:
            self.campo_password.value = password
            self.analizar_password(None)
            self.page.update()
    
    def mostrar_generador(self):
        """Muestra el diálogo del generador avanzado."""
        # Campos de configuración
        slider_longitud = ft.Slider(
            min=8,
            max=32,
            value=16,
            divisions=24,
            label="{value}",
            width=300
        )
        
        check_mayusculas = ft.Checkbox(label="Mayúsculas (A-Z)", value=True)
        check_numeros = ft.Checkbox(label="Números (0-9)", value=True)
        check_simbolos = ft.Checkbox(label="Símbolos (!@#$...)", value=True)
        
        password_generada = ft.TextField(
            label="Contraseña generada",
            read_only=True,
            width=400
        )
        
        def generar():
            pwd = self.controlador.generar_password(
                longitud=int(slider_longitud.value),
                mayusculas=check_mayusculas.value,
                numeros=check_numeros.value,
                simbolos=check_simbolos.value
            )
            password_generada.value = pwd
            self.page.update()
        
        def usar_password():
            if password_generada.value:
                self.campo_password.value = password_generada.value
                # Cerrar el diálogo primero
                dialogo.open = False
                self.page.update()
                # Forzar el análisis de la contraseña
                self.analizar_password(None)

        def cerrar_dialogo():
            dialogo.open = False
            self.page.update()
        
        # Generar una inicial
        generar()
        
        dialogo = ft.AlertDialog(
            title=ft.Text("Generador de Contraseñas"),
            content=ft.Column(
                [
                    ft.Text(f"Longitud: {int(slider_longitud.value)} caracteres"),
                    slider_longitud,
                    ft.Divider(),
                    check_mayusculas,
                    check_numeros,
                    check_simbolos,
                    ft.Container(height=10),
                    ft.ElevatedButton(
                        "🎲 Generar nueva",
                        on_click=lambda e: generar()
                    ),
                    password_generada,
                ],
                spacing=10,
                scroll=ft.ScrollMode.AUTO
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: cerrar_dialogo()),
                ft.ElevatedButton("Usar esta contraseña", on_click=lambda e: usar_password()),
            ],
        )
        
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()
    
    def guardar(self):
        """Guarda la credencial (nueva o editada)."""
        sitio = self.campo_sitio.value
        usuario = self.campo_usuario.value
        password = self.campo_password.value
        notas = self.campo_notas.value
        
        if self.es_edicion and self.credencial_actual:
            # Actualizar credencial existente
            exito = self.controlador.actualizar_credencial(
                self.credencial_actual.id,
                sitio=sitio,
                usuario=usuario,
                password=password,
                notas=notas
            )
        else:
            # Agregar nueva credencial
            exito = self.controlador.agregar_credencial(sitio, usuario, password, notas)
        
        if exito and self.on_cerrar:
            self.on_cerrar()
    
    def cancelar(self):
        """Cancela la operación."""
        if self.on_cerrar:
            self.on_cerrar()