"""
Pantalla principal - Dashboard del vault
"""
import flet as ft
from typing import List
from ..model.credencial import Credencial
from ..controller.controlador_vault import ControladorVault


class PantallaPrincipal:
    """
    Pantalla principal con lista de credenciales y opciones.
    """
    
    def actualizar_estadisticas(self):
        stats = self.controlador.obtener_estadisticas()

        self._actualizar_contenedor_stat(self.stat_total, "Total", stats["total"], ft.Icons.KEY, ft.Colors.BLUE_400)
        self._actualizar_contenedor_stat(self.stat_debiles, "Débiles", stats["passwords_debiles"], ft.Icons.WARNING, ft.Colors.RED_400)
        self._actualizar_contenedor_stat(self.stat_fuertes, "Fuertes", stats["passwords_fuertes"], ft.Icons.SHIELD, ft.Colors.GREEN_400)
        self._actualizar_contenedor_stat(self.stat_promedio, "Promedio", f"{stats['promedio_fortaleza']}/100", ft.Icons.ANALYTICS, ft.Colors.ORANGE_400)

        self.page.update()


    def _crear_contenedor_stat(self):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Icon(ft.Icons.INFO, size=32, color=ft.Colors.BLUE_400),
                    ft.Text("0", size=24, weight=ft.FontWeight.BOLD),
                    ft.Text("...", size=12, color=ft.Colors.GREY_600),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=5
            ),
            width=150,
            padding=15,
            bgcolor=ft.Colors.SURFACE,
            border_radius=10
        )
        
    def _actualizar_contenedor_stat(self, contenedor, titulo, valor, icono, color):
        columna = contenedor.content
        columna.controls[0].icon = icono
        columna.controls[0].color = color
        columna.controls[1].value = str(valor)
        columna.controls[2].value = titulo


    
    def __init__(self, page: ft.Page, controlador: ControladorVault):
        self.page = page
        self.controlador = controlador
        
        self.stat_total = self._crear_contenedor_stat()
        self.stat_debiles = self._crear_contenedor_stat()
        self.stat_fuertes = self._crear_contenedor_stat()
        self.stat_promedio = self._crear_contenedor_stat()

        
        # Configurar callbacks del controlador
        self.controlador.on_credenciales_actualizadas = self.actualizar_lista
        self.controlador.on_error = self.mostrar_error
        self.controlador.on_exito = self.mostrar_exito
        
        # Campo de búsqueda
        self.campo_busqueda = ft.TextField(
            hint_text="Buscar por sitio o usuario...",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.buscar,
            width=400
        )
        
        # Lista de credenciales
        self.lista_credenciales = ft.ListView(
            expand=True,
            spacing=10,
            padding=20
        )
        
        # SnackBar para mensajes
        self.snackbar = ft.SnackBar(content=ft.Text(""))
        self.page.overlay.append(self.snackbar)
        
        # Dialog para agregar/editar
        self.dialogo_credencial = None
        self.credencial_editando = None
    
    def construir(self) -> ft.Column:
        """
        Construye la interfaz principal.
        """
        # Cargar credenciales iniciales
        self.actualizar_lista()
        
        return ft.Column(
            [
                # Header
                self._construir_header(),
                
                # Barra de búsqueda y acciones
                ft.Container(
                    content=ft.Row(
                        [
                            self.campo_busqueda,
                            ft.Row(
                                [
                                    ft.IconButton(
                                        icon=ft.Icons.REFRESH,
                                        tooltip="Actualizar",
                                        on_click=lambda e: self.actualizar_lista()
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.ADD_CIRCLE,
                                        tooltip="Agregar credencial",
                                        icon_size=32,
                                        icon_color=ft.Colors.BLUE_400,
                                        on_click=lambda e: self.mostrar_dialogo_agregar()
                                    ),
                                ],
                                spacing=5
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                    padding=20
                ),
                
                # Estadísticas
                self._construir_estadisticas(),
                
                ft.Divider(),
                
                # Lista de credenciales
                self.lista_credenciales
            ],
            expand=True
        )
    
    def _construir_header(self) -> ft.Container:
        """Construye el header de la aplicación."""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.LOCK_ROUNDED, size=32, color=ft.Colors.BLUE_400),
                    ft.Text("SecureVault", size=24, weight=ft.FontWeight.BOLD),
                    ft.Container(expand=True),
                    ft.TextButton(
                        "Exportar",
                        icon=ft.Icons.DOWNLOAD,
                        on_click=lambda e: self.exportar_vault()
                    ),
                    ft.TextButton(
                        "Importar",
                        icon=ft.Icons.UPLOAD,
                        on_click=lambda e: self.importar_vault()
                    ),
                ],
                alignment=ft.MainAxisAlignment.START
            ),
            bgcolor=ft.Colors.SURFACE,
            padding=15,
            border_radius=10,
            margin=ft.margin.all(10)
        )
    
    def _construir_estadisticas(self) -> ft.Container:
        return ft.Container(
            content=ft.Row(
                [
                    self.stat_total,
                    self.stat_debiles,
                    self.stat_fuertes,
                    self.stat_promedio,
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND
            ),
            padding=10
        )



    
    def _tarjeta_stat(self, titulo: str, valor_text: ft.Text, icono, color):
        """Crea una tarjeta de estadística."""
        return ft.Container(
            content=ft.Column(
                [
                    ft.Icon(icono, size=32, color=color),
                    valor_text,
                    ft.Text(titulo, size=12, color=ft.Colors.GREY_600),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=5
            ),
            width=150,
            padding=15,
            bgcolor=ft.Colors.SURFACE,
            border_radius=10
        )
    
    def actualizar_lista(self):
        """Actualiza la lista de credenciales."""
        credenciales = self.controlador.obtener_todas_credenciales()
        
        self.lista_credenciales.controls.clear()
        
        if not credenciales:
            self.lista_credenciales.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Icon(ft.Icons.LOCK_OPEN, size=64, color=ft.Colors.GREY_400),
                            ft.Text("No hay credenciales guardadas", size=16, color=ft.Colors.GREY_600),
                            ft.Text("Haz clic en + para agregar una", size=12, color=ft.Colors.GREY_500),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10
                    ),
                    alignment=ft.alignment.center,
                    padding=50
                )
            )
        else:
            for credencial in credenciales:
                self.lista_credenciales.controls.append(
                    self._crear_tarjeta_credencial(credencial)
                )
        
        # Actualizar estadísticas
        if hasattr(self, 'page'):
            self.actualizar_estadisticas()
            self.page.update()
    
    def _crear_tarjeta_credencial(self, credencial: Credencial) -> ft.Card:
        """Crea una tarjeta para mostrar una credencial."""
        return ft.Card(
            content=ft.Container(
                content=ft.Row(
                    [
                        # Icono
                        ft.Icon(ft.Icons.WEB, size=40, color=ft.Colors.BLUE_400),
                        
                        # Información
                        ft.Column(
                            [
                                ft.Text(credencial.sitio, size=16, weight=ft.FontWeight.BOLD),
                                ft.Text(credencial.usuario, size=12, color=ft.Colors.GREY_600),
                            ],
                            spacing=5,
                            expand=True
                        ),
                        
                        # Acciones
                        ft.Row(
                            [
                                ft.IconButton(
                                    icon=ft.Icons.COPY,
                                    tooltip="Copiar contraseña",
                                    on_click=lambda e, id=credencial.id: self.copiar_password(id)
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.EDIT,
                                    tooltip="Editar",
                                    on_click=lambda e, id=credencial.id: self.editar_credencial(id)
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE,
                                    tooltip="Eliminar",
                                    icon_color=ft.Colors.RED_400,
                                    on_click=lambda e, id=credencial.id: self.confirmar_eliminar(id)
                                ),
                            ],
                            spacing=0
                        )
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),
                padding=15
            ),
            elevation=2
        )
    
    def buscar(self, e):
        """Filtra las credenciales por término de búsqueda."""
        termino = self.campo_busqueda.value
        resultados = self.controlador.buscar_credenciales(termino)
        
        self.lista_credenciales.controls.clear()
        
        if not resultados:
            self.lista_credenciales.controls.append(
                ft.Container(
                    content=ft.Text(f"No se encontraron resultados para '{termino}'", 
                                   size=14, color=ft.Colors.GREY_600),
                    alignment=ft.alignment.center,
                    padding=20
                )
            )
        else:
            for credencial in resultados:
                self.lista_credenciales.controls.append(
                    self._crear_tarjeta_credencial(credencial)
                )
        
        self.page.update()
    
    def copiar_password(self, credencial_id: str):
        """Copia la contraseña al portapapeles."""
        self.controlador.copiar_password(credencial_id)
    
    def editar_credencial(self, credencial_id: str):
        """Abre el diálogo para editar una credencial."""
        credencial = self.controlador.obtener_credencial(credencial_id)
        if credencial:
            self.credencial_editando = credencial
            self.mostrar_dialogo_editar(credencial)
    
    def confirmar_eliminar(self, credencial_id: str):
        """Muestra diálogo de confirmación para eliminar."""
        credencial = self.controlador.obtener_credencial(credencial_id)
        if not credencial:
            return
        
        def cerrar_dialogo(e):
            dialogo.open = False
            self.page.update()
        
        def eliminar(e):
            self.controlador.eliminar_credencial(credencial_id)
            cerrar_dialogo(e)
        
        dialogo = ft.AlertDialog(
            title=ft.Text("¿Eliminar credencial?"),
            content=ft.Text(f"¿Estás seguro de eliminar la credencial de '{credencial.sitio}'?"),
            actions=[
                ft.TextButton("Cancelar", on_click=cerrar_dialogo),
                ft.TextButton("Eliminar", on_click=eliminar, style=ft.ButtonStyle(color=ft.Colors.RED_400)),
            ],
        )
        
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()
    
    def mostrar_dialogo_agregar(self):
        """Muestra el diálogo para agregar credencial."""
        from .formulario_credencial import FormularioCredencial
        
        formulario = FormularioCredencial(
            self.page,
            self.controlador,
            es_edicion=False,
            on_cerrar=lambda: self.cerrar_dialogo()
        )
        
        self.dialogo_credencial = ft.AlertDialog(
            title=ft.Text("Agregar Credencial"),
            content=formulario.construir(),
            actions=[],  # Las acciones están en el formulario
        )
        
        self.page.overlay.append(self.dialogo_credencial)
        self.dialogo_credencial.open = True
        self.page.update()
    
    def mostrar_dialogo_editar(self, credencial: Credencial):
        """Muestra el diálogo para editar credencial."""
        from .formulario_credencial import FormularioCredencial
        
        formulario = FormularioCredencial(
            self.page,
            self.controlador,
            es_edicion=True,
            credencial_actual=credencial,
            on_cerrar=lambda: self.cerrar_dialogo()
        )
        
        self.dialogo_credencial = ft.AlertDialog(
            title=ft.Text("Editar Credencial"),
            content=formulario.construir(),
            actions=[],
        )
        
        self.page.overlay.append(self.dialogo_credencial)
        self.dialogo_credencial.open = True
        self.page.update()
    
    def cerrar_dialogo(self):
        """Cierra el diálogo actual."""
        if self.dialogo_credencial:
            self.dialogo_credencial.open = False
            self.page.update()
    
    def exportar_vault(self):
        """Exporta el vault a un archivo."""
        from datetime import datetime
        nombre_archivo = f"vault_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        if self.controlador.exportar_vault(nombre_archivo):
            self.mostrar_exito(f"Vault exportado a '{nombre_archivo}'")
    
    def importar_vault(self):
        """Importa credenciales desde un archivo."""
        # En una aplicación real, aquí se abriría un file picker
        # Por simplicidad, asumimos un nombre de archivo
        self.mostrar_error("Funcionalidad de importar en desarrollo")
    
    def mostrar_error(self, mensaje: str):
        """Muestra un mensaje de error."""
        self.snackbar.content = ft.Text(mensaje)
        self.snackbar.bgcolor = ft.Colors.RED_400
        self.snackbar.open = True
        self.page.update()
    
    def mostrar_exito(self, mensaje: str):
        """Muestra un mensaje de éxito."""
        self.snackbar.content = ft.Text(mensaje)
        self.snackbar.bgcolor = ft.Colors.GREEN_400
        self.snackbar.open = True
        self.page.update()