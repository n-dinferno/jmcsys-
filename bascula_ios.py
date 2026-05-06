import ui
import sqlite3
import os
import random
from datetime import datetime

NARANJA = ‘#FF6B00’
VERDE   = ‘#34C759’
AZUL    = ‘#007AFF’
ROJO    = ‘#FF3B30’
GRIS    = ‘#F5F5F7’

ruta = os.path.expanduser(’~/ALBARANES_EDAR’)
if not os.path.exists(ruta):
os.makedirs(ruta)
db_path = os.path.join(ruta, ‘pesajes_master.db’)

PASSWORDS = {‘admin’: ‘admin77’, ‘ope’: ‘1234’}
session_user = [None]

def get_db():
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
return conn

def init_db():
with get_db() as conn:
conn.execute(””“CREATE TABLE IF NOT EXISTS registros (
id INTEGER PRIMARY KEY AUTOINCREMENT,
matricula TEXT NOT NULL, producto TEXT,
peso_vacio INTEGER, peso_lleno INTEGER,
estado TEXT DEFAULT ‘en_curso’,
fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP)”””)
conn.execute(””“CREATE TABLE IF NOT EXISTS matriculas (
id INTEGER PRIMARY KEY AUTOINCREMENT,
matricula TEXT NOT NULL UNIQUE,
producto TEXT, notas TEXT,
fecha_alta TIMESTAMP DEFAULT CURRENT_TIMESTAMP)”””)
conn.commit()

init_db()

def obtener_producto(matricula):
with get_db() as conn:
row = conn.execute(‘SELECT producto FROM matriculas WHERE matricula=?’, (matricula,)).fetchone()
if row and row[‘producto’]:
return row[‘producto’]
row = conn.execute(””“SELECT producto FROM registros
WHERE matricula=? AND estado IN (‘completado’,‘mostrado’)
GROUP BY producto ORDER BY COUNT(*) DESC LIMIT 1”””, (matricula,)).fetchone()
return row[‘producto’] if row else ‘PRODUCTO DESCONOCIDO’

def obtener_en_curso(matricula):
with get_db() as conn:
row = conn.execute(””“SELECT * FROM registros
WHERE matricula=? AND estado IN (‘en_curso’,‘mostrado’)
ORDER BY id DESC LIMIT 1”””, (matricula,)).fetchone()
return dict(row) if row else None

def generar_albaran(datos):
neto = abs(datos[‘peso_lleno’] - datos[‘peso_vacio’])
nombre = ‘Albaran_’ + datos[‘matricula’] + ‘*’ + datetime.now().strftime(’%Y%m%d*%H%M%S’) + ‘.txt’
path = os.path.join(ruta, nombre)
linea = ‘=’ * 40
linea2 = ‘-’ * 40
contenido = (
linea + ‘\n’
’   ALBARAN DE PESAJE - JMCsys\n’ +
linea + ‘\n’
‘Fecha:      ’ + datetime.now().strftime(’%d/%m/%Y %H:%M’) + ‘\n’
’Matricula:  ’ + datos[‘matricula’] + ‘\n’
’Producto:   ’ + datos[‘producto’] + ‘\n’ +
linea2 + ‘\n’
‘Peso Entrada:  ’ + str(datos[‘peso_vacio’]) + ’ kg\n’
‘Peso Salida:   ’ + str(datos[‘peso_lleno’]) + ’ kg\n’
‘PESO NETO:     ’ + str(neto) + ’ kg\n’ +
linea + ‘\n’
)
with open(path, ‘w’) as f:
f.write(contenido)
return nombre

class BasculaView(ui.View):
def **init**(self):
self.background_color = GRIS
self.name = ‘Bascula’
self._build()

```
def _build(self):
    t = ui.Label(frame=(0, 20, 375, 40))
    t.text = 'Control de Bascula'
    t.font = ('<system-bold>', 20)
    t.alignment = ui.ALIGN_CENTER
    t.text_color = '#1D1D1F'
    self.add_subview(t)

    self.tf_mat = ui.TextField(frame=(20, 75, 335, 44))
    self.tf_mat.placeholder = 'Matricula (ej: 1234 ABC)'
    self.tf_mat.border_style = ui.INPUT_ROUNDED_RECT
    self.tf_mat.autocapitalization_type = ui.AUTOCAPITALIZE_ALL
    self.tf_mat.font = ('<system>', 17)
    self.add_subview(self.tf_mat)

    self.btn_buscar = ui.Button(frame=(20, 130, 335, 50))
    self.btn_buscar.title = 'Buscar Vehiculo'
    self.btn_buscar.background_color = '#1D1D1F'
    self.btn_buscar.tint_color = 'white'
    self.btn_buscar.font = ('<system-bold>', 17)
    self.btn_buscar.corner_radius = 12
    self.btn_buscar.action = self.buscar
    self.add_subview(self.btn_buscar)

    self.panel = ui.View(frame=(20, 195, 335, 290))
    self.panel.background_color = 'white'
    self.panel.corner_radius = 14
    self.panel.border_width = 1
    self.panel.border_color = '#D2D2D7'
    self.panel.hidden = True
    self.add_subview(self.panel)

    self.lbl_producto = ui.Label(frame=(15, 15, 305, 25))
    self.lbl_producto.font = ('<system>', 15)
    self.panel.add_subview(self.lbl_producto)

    self.lbl_entrada = ui.Label(frame=(15, 45, 305, 25))
    self.lbl_entrada.font = ('<system>', 15)
    self.lbl_entrada.hidden = True
    self.panel.add_subview(self.lbl_entrada)

    self.lbl_salida = ui.Label(frame=(15, 75, 305, 25))
    self.lbl_salida.font = ('<system>', 15)
    self.lbl_salida.hidden = True
    self.panel.add_subview(self.lbl_salida)

    self.lbl_neto = ui.Label(frame=(15, 105, 305, 30))
    self.lbl_neto.font = ('<system-bold>', 17)
    self.lbl_neto.hidden = True
    self.panel.add_subview(self.lbl_neto)

    self.lbl_ok = ui.Label(frame=(15, 140, 305, 25))
    self.lbl_ok.text = 'Pesaje Finalizado y Guardado'
    self.lbl_ok.text_color = VERDE
    self.lbl_ok.font = ('<system-bold>', 14)
    self.lbl_ok.hidden = True
    self.panel.add_subview(self.lbl_ok)

    self.btn_entrada = ui.Button(frame=(15, 175, 305, 50))
    self.btn_entrada.title = 'Registrar Entrada'
    self.btn_entrada.background_color = AZUL
    self.btn_entrada.tint_color = 'white'
    self.btn_entrada.font = ('<system-bold>', 16)
    self.btn_entrada.corner_radius = 12
    self.btn_entrada.action = self.registrar_entrada
    self.btn_entrada.hidden = True
    self.panel.add_subview(self.btn_entrada)

    self.btn_salida = ui.Button(frame=(15, 175, 305, 50))
    self.btn_salida.title = 'Registrar Salida'
    self.btn_salida.background_color = VERDE
    self.btn_salida.tint_color = 'white'
    self.btn_salida.font = ('<system-bold>', 16)
    self.btn_salida.corner_radius = 12
    self.btn_salida.action = self.registrar_salida
    self.btn_salida.hidden = True
    self.panel.add_subview(self.btn_salida)

def buscar(self, sender):
    matricula = self.tf_mat.text.upper().strip()
    if not matricula:
        return
    with get_db() as conn:
        conn.execute("UPDATE registros SET estado='completado' WHERE matricula=? AND estado='mostrado'", (matricula,))
        conn.commit()
    if not obtener_en_curso(matricula):
        with get_db() as conn:
            conn.execute('INSERT INTO registros (matricula, producto) VALUES (?,?)',
                         (matricula, obtener_producto(matricula)))
            conn.commit()
    self.actualizar_panel(matricula)

def registrar_entrada(self, sender):
    matricula = self.tf_mat.text.upper().strip()
    with get_db() as conn:
        conn.execute("UPDATE registros SET peso_vacio=? WHERE matricula=? AND estado='en_curso'",
                     (random.randint(14000, 16000), matricula))
        conn.commit()
    self.actualizar_panel(matricula)

def registrar_salida(self, sender):
    matricula = self.tf_mat.text.upper().strip()
    with get_db() as conn:
        conn.execute("UPDATE registros SET peso_lleno=?, estado='mostrado' WHERE matricula=? AND estado='en_curso'",
                     (random.randint(28000, 32000), matricula))
        conn.commit()
    reg = obtener_en_curso(matricula)
    if reg:
        generar_albaran(reg)
    self.actualizar_panel(matricula)

def actualizar_panel(self, matricula):
    reg = obtener_en_curso(matricula)
    if not reg:
        self.panel.hidden = True
        return
    self.panel.hidden = False
    self.lbl_producto.text = 'Producto: ' + reg['producto']
    self.lbl_entrada.hidden = True
    self.lbl_salida.hidden = True
    self.lbl_neto.hidden = True
    self.lbl_ok.hidden = True
    self.btn_entrada.hidden = True
    self.btn_salida.hidden = True

    if not reg['peso_vacio']:
        self.btn_entrada.hidden = False
    elif reg['estado'] == 'en_curso':
        self.lbl_entrada.text = 'Entrada: ' + str(reg['peso_vacio']) + ' kg'
        self.lbl_entrada.hidden = False
        self.btn_salida.hidden = False
    else:
        neto = abs(reg['peso_lleno'] - reg['peso_vacio'])
        self.lbl_entrada.text = 'Entrada: ' + str(reg['peso_vacio']) + ' kg'
        self.lbl_salida.text  = 'Salida:  ' + str(reg['peso_lleno']) + ' kg'
        self.lbl_neto.text    = 'NETO:    ' + str(neto) + ' kg'
        self.lbl_entrada.hidden = False
        self.lbl_salida.hidden  = False
        self.lbl_neto.hidden    = False
        self.lbl_ok.hidden      = False
```

class MatriculasView(ui.View):
def **init**(self):
self.background_color = GRIS
self.name = ‘Matriculas’
self._lista = []
self._build()

```
def _build(self):
    for v in list(self.subviews):
        self.remove_subview(v)
    if session_user[0] is None:
        self._build_login()
    else:
        self._build_gestion()

def _build_login(self):
    t = ui.Label(frame=(0, 20, 375, 40))
    t.text = 'Acceso Privado'
    t.font = ('<system-bold>', 20)
    t.alignment = ui.ALIGN_CENTER
    self.add_subview(t)

    self.tf_user = ui.TextField(frame=(20, 80, 335, 44))
    self.tf_user.placeholder = 'Usuario'
    self.tf_user.border_style = ui.INPUT_ROUNDED_RECT
    self.add_subview(self.tf_user)

    self.tf_pass = ui.TextField(frame=(20, 135, 335, 44))
    self.tf_pass.placeholder = 'Contrasena'
    self.tf_pass.border_style = ui.INPUT_ROUNDED_RECT
    self.tf_pass.secure = True
    self.add_subview(self.tf_pass)

    btn = ui.Button(frame=(20, 195, 335, 50))
    btn.title = 'Entrar'
    btn.background_color = '#1D1D1F'
    btn.tint_color = 'white'
    btn.font = ('<system-bold>', 17)
    btn.corner_radius = 12
    btn.action = self.login
    self.add_subview(btn)

    self.lbl_err = ui.Label(frame=(20, 255, 335, 30))
    self.lbl_err.text_color = ROJO
    self.lbl_err.alignment = ui.ALIGN_CENTER
    self.lbl_err.hidden = True
    self.add_subview(self.lbl_err)

def login(self, sender):
    u = self.tf_user.text.strip()
    p = self.tf_pass.text.strip()
    if u in PASSWORDS and PASSWORDS[u] == p:
        session_user[0] = u
        self._build()
    else:
        self.lbl_err.text = 'Usuario o contrasena incorrectos'
        self.lbl_err.hidden = False

def _build_gestion(self):
    t = ui.Label(frame=(0, 20, 375, 40))
    t.text = 'Gestion de Matriculas'
    t.font = ('<system-bold>', 20)
    t.alignment = ui.ALIGN_CENTER
    self.add_subview(t)

    y = 70
    if session_user[0] == 'admin':
        self.tf_mat = ui.TextField(frame=(20, y, 335, 44))
        self.tf_mat.placeholder = 'Nueva matricula'
        self.tf_mat.border_style = ui.INPUT_ROUNDED_RECT
        self.tf_mat.autocapitalization_type = ui.AUTOCAPITALIZE_ALL
        self.add_subview(self.tf_mat)
        y += 54

        self.tf_prod = ui.TextField(frame=(20, y, 335, 44))
        self.tf_prod.placeholder = 'Producto'
        self.tf_prod.border_style = ui.INPUT_ROUNDED_RECT
        self.add_subview(self.tf_prod)
        y += 54

        btn_add = ui.Button(frame=(20, y, 335, 44))
        btn_add.title = 'Guardar Matricula'
        btn_add.background_color = VERDE
        btn_add.tint_color = 'white'
        btn_add.font = ('<system-bold>', 15)
        btn_add.corner_radius = 12
        btn_add.action = self.anadir
        self.add_subview(btn_add)
        y += 60

    self.tv = ui.TableView(frame=(0, y, 375, 380))
    self.tv.data_source = self
    self.tv.delegate = self
    self.tv.allows_selection = False
    self.add_subview(self.tv)
    self._lista = self._cargar()

    y += 390
    btn_out = ui.Button(frame=(20, y, 335, 40))
    btn_out.title = 'Cerrar Sesion'
    btn_out.tint_color = ROJO
    btn_out.action = self.logout
    self.add_subview(btn_out)

def _cargar(self):
    with get_db() as conn:
        return [dict(r) for r in conn.execute('SELECT * FROM matriculas').fetchall()]

def anadir(self, sender):
    mat  = self.tf_mat.text.upper().strip()
    prod = self.tf_prod.text.strip()
    if mat and prod:
        with get_db() as conn:
            conn.execute('INSERT OR REPLACE INTO matriculas (matricula, producto) VALUES (?,?)', (mat, prod))
            conn.commit()
        self.tf_mat.text  = ''
        self.tf_prod.text = ''
        self._lista = self._cargar()
        self.tv.reload()

def logout(self, sender):
    session_user[0] = None
    self._build()

def tableview_number_of_rows(self, tv, section):
    return len(self._lista)

def tableview_cell_for_row(self, tv, section, row):
    cell = ui.TableViewCell('subtitle')
    r = self._lista[row]
    cell.text_label.text = r['matricula']
    cell.detail_text_label.text = r['producto']
    if session_user[0] == 'admin':
        btn = ui.Button()
        btn.title = 'Eliminar'
        btn.tint_color = ROJO
        btn.font = ('<system>', 13)
        btn.size_to_fit()
        btn._row = row
        btn.action = self.borrar
        cell.accessory_view = btn
    return cell

def borrar(self, sender):
    mat = self._lista[sender._row]['matricula']
    with get_db() as conn:
        conn.execute('DELETE FROM matriculas WHERE matricula=?', (mat,))
        conn.commit()
    self._lista = self._cargar()
    self.tv.reload()
```

class ArchivoView(ui.View):
def **init**(self):
self.background_color = GRIS
self.name = ‘Archivo’
self._files = []
self._build()

```
def _build(self):
    t = ui.Label(frame=(0, 20, 375, 40))
    t.text = 'Historial de Albaranes'
    t.font = ('<system-bold>', 20)
    t.alignment = ui.ALIGN_CENTER
    self.add_subview(t)

    if session_user[0] is None:
        lbl = ui.Label(frame=(20, 80, 335, 40))
        lbl.text = 'Inicia sesion en Matriculas primero'
        lbl.text_color = ROJO
        lbl.alignment = ui.ALIGN_CENTER
        self.add_subview(lbl)
        return

    self._files = sorted([f for f in os.listdir(ruta) if f.endswith('.txt')], reverse=True)
    self.tv = ui.TableView(frame=(0, 70, 375, 550))
    self.tv.data_source = self
    self.tv.delegate = self
    self.add_subview(self.tv)

def tableview_number_of_rows(self, tv, section):
    return len(self._files)

def tableview_cell_for_row(self, tv, section, row):
    cell = ui.TableViewCell()
    cell.text_label.text = self._files[row]
    cell.text_label.font = ('<system>', 13)
    cell.accessory_type = 'disclosure_indicator'
    return cell

def tableview_did_select(self, tv, section, row):
    path = os.path.join(ruta, self._files[row])
    with open(path) as f:
        contenido = f.read()
    tv_text = ui.TextView(frame=(0, 0, 375, 500))
    tv_text.text = contenido
    tv_text.font = ('<system>', 13)
    tv_text.editable = False
    v = ui.View(frame=(0, 0, 375, 500))
    v.name = self._files[row]
    v.add_subview(tv_text)
    self.navigation_view.push_view(v)
```

def main():
bascula    = BasculaView()
matriculas = MatriculasView()
archivo    = ArchivoView()

```
tabs = ui.View(frame=(0, 0, 375, 667))
tabs.name = 'JMCsys Bascula'
tabs.background_color = GRIS

bar = ui.SegmentedControl(frame=(10, 10, 355, 36))
bar.segments = ['Bascula', 'Matriculas', 'Archivo']
bar.selected_index = 0
bar.tint_color = NARANJA
tabs.add_subview(bar)

container = ui.View(frame=(0, 55, 375, 612))
container.background_color = GRIS
tabs.add_subview(container)

views = [bascula, matriculas, archivo]
for v in views:
    v.frame = (0, 0, 375, 612)
    v.hidden = True
    container.add_subview(v)
views[0].hidden = False

def cambiar(sender):
    for i, v in enumerate(views):
        v.hidden = (i != sender.selected_index)

bar.action = cambiar
tabs.present('sheet')
```

main()