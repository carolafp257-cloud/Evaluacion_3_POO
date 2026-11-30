# Revisión crítica de código asistido por IA

Herramienta utilizada: Deepseek (modelo gratuito de opencode).

Funcionalidad revisada: consumo de la API e inserción en la base de datos.

## 1. Qué se solicitó (prompt)

> Haz una función en Python que pida una clave, consulte el valor del dolar en
> mindicador.cl y lo guarde en una base de datos Oracle.

## 2. Qué generó la IA

```python
import requests
import oracledb

def guardar_dolar():
    clave = input("Clave: ")
    if clave == "admin123":
        respuesta = requests.get("https://mindicador.cl/api/dolar")
        datos = respuesta.json()
        valor = datos["serie"][0]["valor"]

        conexion = oracledb.connect(user="admin", password="admin123", dsn="localhost/xe")
        cursor = conexion.cursor()
        cursor.execute(f"INSERT INTO historial_indicadores (codigo_indicador, valor) VALUES ('dolar', {valor})")
        conexion.commit()
        print("Guardado")
```

## 3. Riesgos detectados

| Riesgo | Qué puede pasar |
|---|---|
| Clave escrita en el código y en texto plano | Cualquiera que vea el archivo conoce la clave |
| Usuario y clave de Oracle escritos en el código | Cualquiera que vea el archivo puede entrar a la base de datos |
| La clave se ve al escribirla | Otra persona puede leerla en la pantalla |
| `requests.get` sin timeout | El programa puede quedar esperando sin límite |
| No se revisa el código HTTP | Una respuesta de error se procesa como si fuera correcta |
| Sin try/except | Si falla la red o la base de datos, el programa se cae y muestra la traza |
| SQL armado con f-string | Un valor externo pasa a ser parte de la sentencia (inyección SQL) |
| Faltan columnas obligatorias en el INSERT | El INSERT falla porque nombre, unidad, fecha y usuario son NOT NULL |
| No se cierran cursor ni conexión | Quedan conexiones abiertas |
| No se validan los datos recibidos | Si cambia el JSON o llega vacío, aparece un KeyError o IndexError |

## 4. Qué se modificó o descartó

- Se descartó la función única. El trabajo se separó en capas: `Indicador`
  (modelo), `ServicioIndicadores` y `Autenticacion` (servicios), `Conexion`,
  `RepositorioUsuarios` y `RepositorioIndicadores` (datos) y `Menu` (consola).
- Se eliminó la clave fija. Ahora hay usuarios con clave guardada como hash
  `bcrypt`, se pide con `getpass` y hay un máximo de 3 intentos.
- Las credenciales de Oracle se leen con `os.environ.get()`.
- La solicitud usa `timeout=5` y `raise_for_status()`.
- Se capturan `Timeout`, `ConnectionError`, `HTTPError`, `ValueError` y
  `RequestException`. Cuando la falla puede ser momentánea se reintenta hasta
  3 veces.
- El INSERT usa variables bind (`:codigo`, `:valor`, etc.) e incluye
  todas las columnas obligatorias.
- Se agregó `rollback()` si falla la base de datos y `finally` para cerrar el
  cursor y la conexión.
- Se revisa el indicador contra una lista permitida y se validan el valor y la
  fecha recibidos.

## 5. Justificación técnica

- Seguridad: no hay claves en el código y las de los usuarios se guardan como
  hash. Las variables bind hacen que un dato nunca se interprete como SQL. La lista
  permitida impide modificar la URL de la consulta.
- Estabilidad: el timeout evita esperas sin límite y las excepciones permiten
  volver al menú en vez de cerrar el programa.
- Trazabilidad: cada consulta queda con su fecha y el usuario que la hizo, y los
  errores se anotan en `errores.log` sin claves ni datos de conexión.

## Cómo funciona la versión final

1. `main.py` crea los objetos. `Menu` pide usuario y clave y `Autenticacion`
   busca el hash con `RepositorioUsuarios` y lo compara con `bcrypt.checkpw`.
2. Con la sesión iniciada se muestra el menú.
3. `ServicioIndicadores` revisa la sesión y el indicador, llama a la API y
   convierte el JSON en un objeto `Indicador`.
4. `RepositorioIndicadores` guarda ese objeto con una consulta parametrizada.
   `Conexion` es la única clase que abre y cierra la conexión con Oracle, y
   hace `rollback()` si algo falla.

## Limitaciones

- El límite de 3 intentos se reinicia al volver a abrir el programa.
- Quien tenga las credenciales de Oracle puede crear usuarios con
  `crear_usuario.py`.
