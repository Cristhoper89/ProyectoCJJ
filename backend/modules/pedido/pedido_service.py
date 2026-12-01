from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class PedidoService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_orders(self, role_name: str) -> list[dict]:
        result = await self.db.execute(text("""
            SELECT
                mc.id,
                mc.id_producto,
                mc.id_mov AS id_movimiento,
                mc.cantidad,
                LEAST(
                    mc.cantidad,
                    CASE
                        WHEN COALESCE(mc.preparado, FALSE) THEN mc.cantidad
                        ELSE COALESCE(mc.cantidad_completada, 0)
                    END
                ) AS cantidad_completada,
                CASE
                    WHEN COALESCE(mc.preparado, FALSE) THEN TRUE
                    ELSE COALESCE(mc.cantidad_completada, 0) >= mc.cantidad
                END AS preparado,
                mc.notas,
                mc.fecha_creacion,
                p.nombre AS producto_nombre,
                p.preparacion,
                CASE
                    WHEN :role_name = 'Administrador' THEN TRUE
                    WHEN :role_name = 'Cocina' AND p.preparacion IS TRUE THEN TRUE
                    WHEN :role_name = 'Mesero' AND p.preparacion IS FALSE THEN TRUE
                    ELSE FALSE
                END AS puede_marcar,
                COALESCE(
                    NULLIF(m.nombre, ''),
                    'Mesa ' || m.id::text
                ) AS ubicacion,
                mci.id AS modificador_id,
                mci.id_ingrediente,
                i.nombre AS ingrediente_nombre,
                mci.accion::text AS accion
            FROM mesa_consumo mc
            JOIN mesa m ON m.estado IS TRUE
                AND (
                    m.id_mov = mc.id_mov
                    OR EXISTS (
                        SELECT 1
                        FROM barra b
                        WHERE b.id_mesa = m.id AND b.id_movimiento = mc.id_mov
                    )
                )
            JOIN productos p ON p.id = mc.id_producto
            LEFT JOIN mesa_consumo_ingredientes mci
                ON mci.id_mesa_consumo = mc.id AND mci.accion::text IN ('agregar', 'quitar')
            LEFT JOIN ingredientes i ON i.id = mci.id_ingrediente
            WHERE COALESCE(mc.subtotal, 0) > 0
                AND (
                    :role_name = 'Administrador'
                    OR :role_name = 'Mesero'
                    OR (:role_name = 'Cocina' AND p.preparacion IS TRUE)
                )
            ORDER BY mc.fecha_creacion ASC, mc.id ASC, mci.id ASC;
        """), {"role_name": role_name})

        orders: dict[int, dict] = {}
        for row in result.mappings().all():
            order_id = row["id_movimiento"]
            order = orders.setdefault(order_id, {
                "id_movimiento": order_id,
                "ubicacion": row["ubicacion"],
                "fecha_creacion": row["fecha_creacion"],
                "items": {},
            })
            item = order["items"].setdefault(row["id"], {
                "id": row["id"],
                "id_producto": row["id_producto"],
                "producto_nombre": row["producto_nombre"],
                "cantidad": row["cantidad"],
                "cantidad_completada": row["cantidad_completada"],
                "preparado": row["preparado"],
                "preparacion": row["preparacion"],
                "puede_marcar": row["puede_marcar"],
                "notas": row["notas"],
                "modificadores": [],
            })
            if row["modificador_id"] is not None:
                item["modificadores"].append({
                    "id": row["modificador_id"],
                    "id_ingrediente": row["id_ingrediente"],
                    "nombre": row["ingrediente_nombre"],
                    "accion": row["accion"],
                })

        return [
            {**order, "items": list(order["items"].values())}
            for order in orders.values()
        ]

    async def set_prepared(
        self,
        consumo_id: int,
        preparado: bool,
        role_name: str,
        cantidad: int | None = None,
    ) -> dict:
        result = await self.db.execute(text("""
            WITH consumo_a_actualizar AS (
                SELECT
                    mc.id,
                    CASE
                        WHEN COALESCE(mc.preparado, FALSE) THEN mc.cantidad
                        ELSE COALESCE(mc.cantidad_completada, 0)
                    END AS cantidad_actual
                FROM mesa_consumo mc
                WHERE mc.id = :id
                    AND COALESCE(mc.subtotal, 0) > 0
                    AND EXISTS (
                        SELECT 1
                        FROM productos p
                        WHERE p.id = mc.id_producto
                            AND (
                                :role_name = 'Administrador'
                                OR (:role_name = 'Cocina' AND p.preparacion IS TRUE)
                                OR (:role_name = 'Mesero' AND p.preparacion IS FALSE)
                            )
                    )
                    AND EXISTS (
                        SELECT 1
                        FROM mesa m
                        WHERE m.estado IS TRUE
                            AND (
                                m.id_mov = mc.id_mov
                                OR EXISTS (
                                    SELECT 1
                                    FROM barra b
                                    WHERE b.id_mesa = m.id AND b.id_movimiento = mc.id_mov
                                )
                            )
                    )
                FOR UPDATE OF mc
            )
            UPDATE mesa_consumo mc
            SET
                cantidad_completada = CASE
                    WHEN :preparado THEN LEAST(
                        mc.cantidad,
                        consumo_a_actualizar.cantidad_actual + COALESCE(:cantidad, mc.cantidad)
                    )
                    ELSE 0
                END,
                preparado = CASE
                    WHEN :preparado THEN
                        consumo_a_actualizar.cantidad_actual + COALESCE(:cantidad, mc.cantidad) >= mc.cantidad
                    ELSE FALSE
                END
            FROM consumo_a_actualizar
            WHERE mc.id = consumo_a_actualizar.id
                AND (NOT :preparado OR consumo_a_actualizar.cantidad_actual < mc.cantidad)
            RETURNING mc.id, mc.preparado, mc.cantidad_completada;
        """), {
            "id": consumo_id,
            "preparado": preparado,
            "role_name": role_name,
            "cantidad": cantidad,
        })
        row = result.mappings().first()
        if row is None:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El producto del pedido no existe o no puede actualizarse.",
            )

        await self.db.commit()
        return dict(row)