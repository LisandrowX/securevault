# src/controller/__init__.py
"""
Módulo Controller - Controladores que conectan Model y View
"""
from .controlador_auth import ControladorAuth
from .controlador_vault import ControladorVault

__all__ = [
    'ControladorAuth',
    'ControladorVault'
]