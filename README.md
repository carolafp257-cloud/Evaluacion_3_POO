# Consulta de indicadores - EcoTech Solutions

## Carpetas

    main.py                           arma los objetos y arranca el programa
    crear_usuario.py                  crea los usuarios del sistema
    ui/menu.py                        clase Menu: inicio de sesión y opciones por consola
    models/indicador.py               clase Indicador
    services/autenticacion.py         login con bcrypt
    services/servicio_api.py          consumo de la API mindicador.cl
    data/conexion.py                  conexión a Oracle (lee las variables de entorno)
    data/repositorio_usuarios.py      consultas a la tabla usuarios
    data/repositorio_indicadores.py   consultas a la tabla historial_indicadores
    sql/crear_tablas.sql              creación de las tablas
    docs/                             revisión del código generado con IA

## Pasos para ejecutar

1. Instalar las librerías:

       pip install -r requirements.txt

2. Abrir SQL Developer, conectarse, abrir sql/crear_tablas.sql y ejecutarlo
   con F5.

3. Definir las variables de entorno en la misma terminal donde se ejecutará.
   Son los mismos datos de la conexión de SQL Developer.

   PowerShell:

       $env:ORACLE_USER="su_usuario"
       $env:ORACLE_PASSWORD="su_clave"
       $env:ORACLE_DSN="localhost:1521/XEPDB1"

   CMD:

       set ORACLE_USER=su_usuario
       set ORACLE_PASSWORD=su_clave
       set ORACLE_DSN=localhost:1521/XEPDB1

   Linux o macOS:

       export ORACLE_USER=su_usuario
       export ORACLE_PASSWORD=su_clave
       export ORACLE_DSN=localhost:1521/XEPDB1

   El DSN se arma como host:puerto/nombre_del_servicio.

4. Desde la carpeta principal del proyecto, crear un usuario:

       python crear_usuario.py

5. Ejecutar el programa:

       python main.py

La clave se pide con getpass, así que al escribirla no se ve nada en pantalla.
Conviene ejecutarlo desde una terminal y no desde IDLE.

Para revisar los datos guardados, en SQL Developer:

    SELECT * FROM historial_indicadores;

Los errores quedan anotados en errores.log, sin claves ni datos de conexión.
