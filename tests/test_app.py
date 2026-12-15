import pytest
import app as sistema


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    monkeypatch.setattr(
        sistema, "DATABASE", tmp_path / "pruebas.db"
    )

    sistema.inicializar_bd()

    sistema.app.config["TESTING"] = True

    return sistema.app.test_client()


def crear_tarea(cliente):
    cliente.post("/registrar", data={
        "nombre": "Tarea de prueba",
        "descripcion": "Descripcion de prueba",
        "prioridad": "Alta"
    })


def consultar_bd():
    conexion = sistema.conectar_bd()
    tareas = conexion.execute(
        "SELECT * FROM tareas ORDER BY id"
    ).fetchall()
    conexion.close()
    return tareas


# CP01 - Registrar una tarea
def test_registrar_tarea(cliente):
    crear_tarea(cliente)

    tareas = consultar_bd()

    assert len(tareas) == 1
    assert tareas[0]["nombre"] == "Tarea de prueba"


# CP02 - Registrar sin nombre
def test_registro_sin_nombre(cliente):
    respuesta = cliente.post("/registrar", data={
        "nombre": "",
        "descripcion": "Prueba",
        "prioridad": "Alta"
    }, follow_redirects=True)

    assert "El nombre es obligatorio" in respuesta.get_data(as_text=True)
    assert len(consultar_bd()) == 0


# CP03 - Consultar tareas
def test_consultar_tareas(cliente):
    crear_tarea(cliente)

    respuesta = cliente.get("/")

    assert respuesta.status_code == 200
    assert "Tarea de prueba" in respuesta.get_data(as_text=True)


# CP04 - Editar una tarea
def test_editar_tarea(cliente):
    crear_tarea(cliente)

    id_tarea = consultar_bd()[0]["id"]

    cliente.post(f"/editar/{id_tarea}", data={
        "nombre": "Tarea modificada",
        "descripcion": "Nueva descripcion",
        "prioridad": "Media",
        "estado": "Pendiente"
    })

    tarea = consultar_bd()[0]

    assert tarea["nombre"] == "Tarea modificada"
    assert tarea["descripcion"] == "Nueva descripcion"


# CP05 - Eliminar una tarea
def test_eliminar_tarea(cliente):
    crear_tarea(cliente)

    id_tarea = consultar_bd()[0]["id"]

    cliente.post(f"/eliminar/{id_tarea}")

    assert len(consultar_bd()) == 0


# CP06 - Cambiar estado
def test_cambiar_estado(cliente):
    crear_tarea(cliente)

    id_tarea = consultar_bd()[0]["id"]

    cliente.post(f"/editar/{id_tarea}", data={
        "nombre": "Tarea de prueba",
        "descripcion": "Descripcion de prueba",
        "prioridad": "Alta",
        "estado": "Terminada"
    })

    assert consultar_bd()[0]["estado"] == "Terminada"


# CP07 - Asignar prioridad
def test_asignar_prioridad(cliente):
    cliente.post("/registrar", data={
        "nombre": "Tarea urgente",
        "descripcion": "Actividad importante",
        "prioridad": "Alta"
    })

    assert consultar_bd()[0]["prioridad"] == "Alta"
