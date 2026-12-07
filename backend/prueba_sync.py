import os
os.environ.setdefault("JWT_SECRET", "x" * 40)
os.environ.setdefault("USE_SECRETS_MANAGER", "false")

from types import SimpleNamespace
from app.services import productos_sync as s

almacen = {"postgres": set(), "mysql": set(), "dynamo": set()}
pendientes = []
datos = SimpleNamespace(name="Licuadora", category="Hogar", price=500, stock=3)


def tienda(nombre, falla_escribir=False, falla_borrar=False):
    def escribir(p):
        if falla_escribir:
            raise RuntimeError("fallo")
        almacen[nombre].add(p["id"])

    def borrar(pid):
        if falla_borrar:
            raise RuntimeError("fallo")
        almacen[nombre].discard(pid)

    return (nombre, escribir, borrar)


def preparar(**fallas):
    for conjunto in almacen.values():
        conjunto.clear()
    pendientes.clear()
    s.TIENDAS = [tienda(n, **fallas.get(n, {})) for n in ("postgres", "mysql", "dynamo")]
    s._nuevo_id = lambda: 1_000_001
    s._vendedor = lambda uid: "Prueba"
    s._registrar_pendiente = lambda pid, t, err: pendientes.append((pid, t))


def vacio():
    return all(not v for v in almacen.values())


preparar()
s.crear_producto(1, datos)
assert all(1_000_001 in v for v in almacen.values())
print("✅ Todo bien: el producto quedó en las tres bases")

preparar(dynamo={"falla_escribir": True})
try:
    s.crear_producto(1, datos)
    raise SystemExit("❌ debió fallar")
except s.SincronizacionFallida as e:
    assert e.tienda == "dynamo" and vacio() and not pendientes
print("✅ Falla DynamoDB: se borró de PostgreSQL y MySQL")

preparar(mysql={"falla_escribir": True})
try:
    s.crear_producto(1, datos)
    raise SystemExit("❌ debió fallar")
except s.SincronizacionFallida as e:
    assert e.tienda == "mysql" and vacio() and not pendientes
print("✅ Falla MySQL: se borró de PostgreSQL y DynamoDB nunca se escribió")

preparar(dynamo={"falla_escribir": True}, mysql={"falla_borrar": True})
try:
    s.crear_producto(1, datos)
    raise SystemExit("❌ debió fallar")
except s.SincronizacionFallida as e:
    assert e.quedaron_pendientes and pendientes == [(1_000_001, "mysql")]
print("✅ Falla el borrado en MySQL: quedó registrado como pendiente")
