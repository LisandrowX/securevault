# 🔐 SecureVault - Administrador de Contraseñas con Cifrado

## 1. Descripción general

**SecureVault** es un administrador de contraseñas local que utiliza cifrado AES-256 para proteger tus credenciales. El sistema permite almacenar, generar y gestionar contraseñas de forma segura, con una interfaz intuitiva desarrollada en Flet.

### ¿Qué problema resuelve?
- Evita reutilizar la misma contraseña en múltiples sitios
- Genera contraseñas seguras y aleatorias
- Almacena credenciales de forma cifrada localmente
- Evalúa la fortaleza de las contraseñas existentes

### ¿Quiénes serían los usuarios típicos?
- Estudiantes que manejan múltiples cuentas académicas
- Profesionales que necesitan gestionar credenciales de trabajo
- Cualquier persona preocupada por la seguridad digital

---

## 2. Objetivos del proyecto

### Objetivo general
Desarrollar un sistema seguro de gestión de contraseñas que implemente cifrado robusto, generación inteligente de contraseñas y análisis de seguridad, aplicando los principios de POO y el patrón MVC.

### Objetivos específicos
- Implementar cifrado AES-256 para proteger credenciales
- Crear un generador de contraseñas configurable y seguro
- Desarrollar un analizador de fortaleza de contraseñas
- Diseñar una interfaz gráfica intuitiva con Flet
- Aplicar correctamente los 4 pilares de POO

---

## 3. Funcionalidades principales

- [x] **Autenticación con PIN maestro**: Protección con contraseña maestra
- [x] **Agregar credenciales**: Guardar usuario, contraseña, sitio web y notas
- [x] **Generador de contraseñas**: Configurable (longitud, mayúsculas, números, símbolos)
- [x] **Análisis de seguridad**: Evalúa la fortaleza de contraseñas
- [x] **Cifrado AES-256**: Todas las contraseñas se almacenan cifradas
- [x] **Búsqueda y filtrado**: Encuentra credenciales rápidamente
- [x] **Copiar al portapapeles**: Copia contraseñas de forma segura
- [x] **Editar y eliminar**: Gestión completa de credenciales
- [x] **Exportar/Importar**: Respaldo de datos cifrados

---

## 4. Arquitectura del software (MVC + POO)

### 4.1 Diseño MVC

**Modelo (Model)** - `src/model/`

Contiene toda la lógica de negocio y manejo de datos:

- **`credencial.py`**: Clase `Credencial` que encapsula datos de una cuenta (sitio, usuario, contraseña, notas)
- **`cifrador.py`**: Clase abstracta `Cifrador` e implementaciones:
  - `CifradorAES`: Cifrado/descifrado con AES-256-CBC
  - `CifradorBase64`: Implementación simple para demostración
- **`generador_contrasenas.py`**: Clase `GeneradorContrasenas` con algoritmos para crear contraseñas seguras
- **`analizador_seguridad.py`**: Clase `AnalizadorSeguridad` que evalúa la fortaleza de contraseñas (entropía, patrones, diccionario)
- **`vault_manager.py`**: Clase `VaultManager` que gestiona el repositorio de credenciales (agregar, eliminar, buscar, exportar)

**Reglas de negocio que manejan:**
- Cifrado/descifrado de contraseñas antes de guardar/recuperar
- Validación de fortaleza de contraseñas (mínimo 8 caracteres, etc.)
- Generación de contraseñas con diferentes configuraciones
- Persistencia en archivo JSON cifrado

**Vista (View)** - `src/view/`

Tecnología: **Flet** (framework moderno de UI en Python)

Archivos de interfaz:
- **`pantalla_login.py`**: Pantalla de autenticación con PIN maestro
- **`pantalla_principal.py`**: Dashboard principal con lista de credenciales
- **`formulario_credencial.py`**: Formulario para agregar/editar credenciales
- **`dialogo_generador.py`**: Diálogo interactivo para generar contraseñas
- **`componentes.py`**: Componentes reutilizables (tarjetas, botones, campos)

**Qué cosas NO debe hacer la vista:**
- ❌ No accede directamente a archivos o base de datos
- ❌ No realiza cálculos de seguridad
- ❌ No cifra/descifra contraseñas
- ✅ Solo renderiza datos y captura eventos del usuario

**Controlador (Controller)** - `src/controller/`

Archivos que conectan vista y modelo:
- **`controlador_auth.py`**: Maneja autenticación y validación de PIN maestro
- **`controlador_vault.py`**: Orquesta operaciones CRUD de credenciales
- **`controlador_generador.py`**: Conecta el generador con la interfaz

**Flujo de ejemplo:**

1. **Usuario hace clic en "Agregar Credencial"**
   ```
   Vista (botón) → Controlador.agregar_credencial()
   ```

2. **Controlador recibe datos del formulario**
   ```python
   def agregar_credencial(self, sitio, usuario, password, notas):
       # Valida datos
       if not sitio or not password:
           self.vista.mostrar_error("Campos obligatorios")
           return
       
       # Llama al modelo
       credencial = Credencial(sitio, usuario, password, notas)
       self.vault_manager.agregar(credencial)
   ```

3. **Modelo procesa y guarda**
   ```python
   # VaultManager cifra y guarda
   password_cifrada = self.cifrador.cifrar(credencial.password)
   # Guarda en archivo
   ```

4. **Controlador actualiza la vista**
   ```python
   self.vista.actualizar_lista(self.vault_manager.obtener_todas())
   self.vista.mostrar_exito("Credencial guardada")
   ```

---

### 4.2 Aplicación de los pilares de POO

#### **Encapsulamiento**

La clase `Credencial` protege sus atributos privados:

```python
class Credencial:
    def __init__(self, sitio, usuario, password, notas=""):
        self.__sitio = sitio
        self.__usuario = usuario
        self.__password = password  # Contraseña cifrada
        self.__notas = notas
        self.__fecha_creacion = datetime.now()
    
    # Getters controlados
    @property
    def password(self):
        return self.__password
    
    # No hay setter directo para password
    # Solo se puede cambiar a través de métodos específicos
    def actualizar_password(self, nueva_password, cifrador):
        # Valida y cifra antes de actualizar
        if len(nueva_password) < 8:
            raise ValueError("Contraseña muy corta")
        self.__password = cifrador.cifrar(nueva_password)
```

**Beneficios:**
- No se puede modificar la contraseña sin pasar por el proceso de cifrado
- Los atributos privados (con `__`) no son accesibles desde fuera
- Control total sobre cómo se accede y modifica la información

---

#### **Abstracción**

La clase abstracta `Cifrador` oculta los detalles de implementación:

```python
from abc import ABC, abstractmethod

class Cifrador(ABC):
    @abstractmethod
    def cifrar(self, texto: str) -> str:
        """Cifra un texto y devuelve el resultado"""
        pass
    
    @abstractmethod
    def descifrar(self, texto_cifrado: str) -> str:
        """Descifra un texto y devuelve el original"""
        pass
    
    @abstractmethod
    def validar_clave(self) -> bool:
        """Verifica que la clave de cifrado sea válida"""
        pass
```

**El usuario del `Cifrador` NO necesita saber:**
- ¿Usa AES? ¿RSA? ¿Otro algoritmo?
- ¿Cómo genera el vector de inicialización?
- ¿Qué modo de cifrado utiliza (CBC, GCM)?

**Solo necesita saber:**
```python
cifrador = CifradorAES(clave_maestra)
texto_cifrado = cifrador.cifrar("mi_password_123")
```

Esto permite cambiar el algoritmo de cifrado sin modificar el resto del código.

---

#### **Herencia**

Jerarquía de clases con herencia:

```python
# Clase base abstracta
class Cifrador(ABC):
    def __init__(self, clave_maestra: str):
        self.clave = self._derivar_clave(clave_maestra)
    
    def _derivar_clave(self, clave_maestra: str):
        # Método común para todas las subclases
        return hashlib.sha256(clave_maestra.encode()).digest()

# Subclase 1: Cifrado robusto con AES
class CifradorAES(Cifrador):
    def cifrar(self, texto: str) -> str:
        # Implementación específica con AES-256-CBC
        cipher = Cipher(algorithms.AES(self.clave), modes.CBC(iv))
        # ... lógica de cifrado
        return base64.b64encode(iv + texto_cifrado).decode()
    
    def descifrar(self, texto_cifrado: str) -> str:
        # Implementación específica de descifrado AES
        # ...

# Subclase 2: Cifrado simple para testing
class CifradorBase64(Cifrador):
    def cifrar(self, texto: str) -> str:
        # Implementación simple (NO seguro, solo para demos)
        return base64.b64encode(texto.encode()).decode()
    
    def descifrar(self, texto_cifrado: str) -> str:
        return base64.b64decode(texto_cifrado).decode()
```

**Otros ejemplos de herencia:**
- `PantallaBase` → `PantallaLogin`, `PantallaPrincipal`
- `ValidadorPassword` → `ValidadorBasico`, `ValidadorAvanzado`

---

#### **Polimorfismo**

El método `cifrar()` se comporta diferente según la subclase:

```python
# En el VaultManager, no importa QUÉ tipo de cifrador sea
class VaultManager:
    def __init__(self, cifrador: Cifrador):
        self.cifrador = cifrador  # Puede ser cualquier subclase
    
    def agregar_credencial(self, credencial: Credencial):
        # El polimorfismo en acción:
        # Llama a cifrar(), pero el comportamiento depende
        # de si es CifradorAES o CifradorBase64
        password_cifrada = self.cifrador.cifrar(credencial.password)
        # ... guarda
```

**Uso en el código real:**
```python
# Configuración en producción (seguro)
cifrador = CifradorAES(pin_maestro)
vault = VaultManager(cifrador)

# Configuración en testing (rápido)
cifrador_test = CifradorBase64(pin_maestro)
vault_test = VaultManager(cifrador_test)

# ¡El VaultManager funciona igual con ambos!
# Esto es polimorfismo: mismo método, diferente comportamiento
```

**Otro ejemplo de polimorfismo:**

El método `calcular_fortaleza()` en el analizador:
```python
class AnalizadorSeguridad:
    def calcular_fortaleza(self, password: str) -> dict:
        # Llama a métodos que pueden ser sobrescritos
        entropia = self._calcular_entropia(password)
        patrones = self._detectar_patrones(password)
        # ...
        return {"puntuacion": puntuacion, "nivel": nivel}

# Subclases pueden personalizar el cálculo
class AnalizadorAvanzado(AnalizadorSeguridad):
    def _detectar_patrones(self, password: str):
        # Implementación más sofisticada
        # Detecta patrones de teclado, secuencias, etc.
```

---

## 5. Librerías de Python utilizadas

### Librerías principales:

1. **`cryptography`** (v41.0.0+)
   - **Para qué:** Cifrado AES-256 robusto y seguro
   - **Uso:** Proteger contraseñas antes de guardarlas en disco

2. **`flet`** (v0.24.0+)
   - **Para qué:** Interfaz gráfica moderna y responsiva
   - **Uso:** Crear todas las pantallas y componentes visuales

3. **`pyperclip`** (v1.8.0+)
   - **Para qué:** Copiar contraseñas al portapapeles del sistema
   - **Uso:** Permitir copiar contraseñas sin mostrarlas en pantalla

### Librerías estándar (no van en requirements.txt):
- `hashlib`: Derivación de claves con SHA-256
- `secrets`: Generación criptográficamente segura de contraseñas
- `json`: Persistencia de datos
- `datetime`: Marcas de tiempo en credenciales
- `re`: Validación de patrones en contraseñas

---

## 6. Instalación y ejecución

### Requisitos previos:
- Python 3.10 o superior
- pip actualizado

### Pasos de instalación:

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/securevault.git
cd securevault

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar la aplicación
python -m src.main
```

### Primera ejecución:
1. Se te pedirá crear un **PIN maestro** (mínimo 8 caracteres)
2. Este PIN se usa para cifrar/descifrar todas tus contraseñas
3. **⚠️ IMPORTANTE:** Si olvidas el PIN maestro, NO podrás recuperar tus contraseñas

---

## 7. Estructura del proyecto

```
securevault/
├── src/
│   ├── model/
│   │   ├── __init__.py
│   │   ├── credencial.py              # Clase Credencial
│   │   ├── cifrador.py                # Cifrador (abstracto) + CifradorAES
│   │   ├── generador_contrasenas.py   # GeneradorContrasenas
│   │   ├── analizador_seguridad.py    # AnalizadorSeguridad
│   │   └── vault_manager.py           # VaultManager (gestor principal)
│   │
│   ├── view/
│   │   ├── __init__.py
│   │   ├── pantalla_login.py          # Pantalla de autenticación
│   │   ├── pantalla_principal.py      # Dashboard principal
│   │   ├── formulario_credencial.py   # Formulario agregar/editar
│   │   ├── dialogo_generador.py       # Generador de contraseñas UI
│   │   └── componentes.py             # Componentes reutilizables
│   │
│   ├── controller/
│   │   ├── __init__.py
│   │   ├── controlador_auth.py        # Autenticación
│   │   ├── controlador_vault.py       # CRUD de credenciales
│   │   └── controlador_generador.py   # Generación de contraseñas
│   │
│   └── main.py                         # Punto de entrada
│
├── tests/                              # Tests unitarios (opcional)
│   ├── test_cifrador.py
│   ├── test_generador.py
│   └── test_analizador.py
│
├── data/                               # Carpeta para datos (se crea automáticamente)
│   └── vault.enc                       # Archivo cifrado con credenciales
│
├── requirements.txt                    # Dependencias del proyecto
├── .gitignore                          # Ignorar data/ y archivos sensibles
└── README.md                           # Este archivo
```

---

## 8. Uso de la aplicación

### Agregar una credencial:
1. Click en botón "➕ Agregar"
2. Completa: Sitio web, Usuario, Contraseña
3. Opcionalmente usa el generador de contraseñas
4. Guarda

### Generar contraseña segura:
1. En el formulario, click en "🎲 Generar"
2. Configura: longitud, mayúsculas, números, símbolos
3. Click en "Generar"
4. La contraseña se copia automáticamente al formulario

### Ver análisis de seguridad:
- Al escribir una contraseña, aparece un indicador de fortaleza
- Verde: Fuerte (80-100 puntos)
- Amarillo: Moderada (50-79 puntos)
- Rojo: Débil (0-49 puntos)

### Copiar contraseña:
1. Click en el icono 📋 junto a la credencial
2. La contraseña se copia al portapapeles por 30 segundos
3. Mensaje de confirmación aparece

---

## 9. Limitaciones y trabajo futuro

### Limitaciones actuales:
- Almacenamiento local únicamente (no sincroniza en la nube)
- PIN maestro no recuperable si se olvida
- No incluye autenticación de dos factores (2FA)
- Generador no verifica contra diccionarios de contraseñas filtradas

### Mejoras futuras (v2.0):
- [ ] Sincronización en la nube cifrada de extremo a extremo
- [ ] Autenticación biométrica (huella dactilar)
- [ ] Generador que verifica contra base de datos "Have I Been Pwned"
- [ ] Autocompletado en navegadores mediante extensión
- [ ] Alertas de contraseñas comprometidas
- [ ] Compartir credenciales de forma segura
- [ ] Aplicación móvil (Android/iOS)
- [ ] Importar desde otros gestores (LastPass, 1Password)

---

## 10. Checklist de POO y MVC

### POO
- [x] Tenemos al menos 3 clases con responsabilidades claras (`Credencial`, `Cifrador`, `VaultManager`, `GeneradorContrasenas`, `AnalizadorSeguridad`)
- [x] Explicamos en este README cómo usamos **encapsulamiento** (atributos privados en `Credencial`, getters/setters controlados)
- [x] Explicamos en este README cómo usamos **abstracción** (clase abstracta `Cifrador` oculta detalles de implementación)
- [x] Explicamos qué **herencias** existen en el proyecto (`CifradorAES(Cifrador)`, `CifradorBase64(Cifrador)`)
- [x] Dimos al menos un ejemplo concreto de **polimorfismo** (método `cifrar()` se comporta diferente según subclase, `VaultManager` funciona con cualquier `Cifrador`)

### MVC
- [x] Tenemos al menos un módulo/carpeta `model` con clases de lógica de negocio
- [x] Tenemos un módulo/carpeta `view` para la interfaz (Flet)
- [x] Tenemos un módulo/carpeta `controller` que conecta modelo y vista
- [x] La vista **no** accede directamente a los datos, lo hace a través del controlador
- [x] Documentamos en este README un diagrama o explicación sencilla del flujo MVC
- [x] Usamos al menos una librería externa de Python (`cryptography`, `flet`, `pyperclip`) y explicamos para qué

---

## 11. Seguridad

### Prácticas de seguridad implementadas:
✅ **Cifrado AES-256-CBC**: Estándar de la industria
✅ **Derivación de clave con SHA-256**: PIN maestro → clave de 256 bits
✅ **Vector de inicialización (IV) aleatorio**: Diferente para cada credencial
✅ **No almacenamos el PIN maestro**: Solo su hash para validación
✅ **Portapapeles temporal**: Se limpia automáticamente después de copiar

### ⚠️ Advertencias de seguridad:
- Este es un proyecto educativo, NO para uso en producción crítica
- Para uso real, considera gestores profesionales (Bitwarden, KeePass)
- El archivo `vault.enc` debe mantenerse seguro y con backups

---

## 12. Contribuciones

Este proyecto fue desarrollado como parte del parcial de Programación Orientada a Objetos.

**Desarrollador:** [Tu Nombre]  
**Curso:** POO - [Año]  
**Institución:** [Tu Universidad]

---

## 13. Licencia

MIT License - Libre para uso educativo y personal.

---

## 14. Contacto y soporte

Para preguntas o sugerencias sobre el proyecto:
- GitHub Issues: [URL del repositorio]
- Email: [tu-email@ejemplo.com]

---

**⚠️ Recordatorio final:** NUNCA compartas tu PIN maestro. Si lo olvidas, tus contraseñas serán irrecuperables.