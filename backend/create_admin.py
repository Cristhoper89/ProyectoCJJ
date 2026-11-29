import asyncio
from getpass import getpass

from sqlalchemy import text

from core.database import AsyncSessionLocal
from core.security import hash_password
from modules.users.user_schema import UserCreate


BOOTSTRAP_LOCK_ID = 853101


async def create_first_admin() -> None:
    username = input("Usuario: ").strip()
    email = input("Correo: ").strip()
    nombre = input("Nombre completo: ").strip() or None
    telefono = input("Teléfono (opcional): ").strip() or None

    password = getpass("Contraseña (mínimo 6 caracteres): ")
    if password != getpass("Repite la contraseña: "):
        raise ValueError("Las contraseñas no coinciden.")

    async with AsyncSessionLocal() as db:
        async with db.begin():
            await db.execute(
                text("SELECT pg_advisory_xact_lock(:lock_id);"),
                {"lock_id": BOOTSTRAP_LOCK_ID},
            )

            user_count = await db.scalar(text("SELECT COUNT(*) FROM users;"))
            if user_count:
                raise RuntimeError(
                    "Ya existen usuarios. Este comando solo crea el primer administrador."
                )

            role_id = await db.scalar(
                text("SELECT id FROM roles WHERE name = 'Administrador';")
            )
            if role_id is None:
                role_id = await db.scalar(
                    text(
                        """
                        INSERT INTO roles (name, description)
                        VALUES ('Administrador', 'Acceso de administración')
                        RETURNING id;
                        """
                    )
                )

            user = UserCreate(
                username=username,
                email=email,
                nombre=nombre,
                telefono=telefono,
                password=password,
                role_id=role_id,
            )
            result = await db.execute(
                text(
                    """
                    INSERT INTO users
                        (username, email, nombre, telefono, hashed_password,
                         is_active, role_id, created_at)
                    VALUES
                        (:username, :email, :nombre, :telefono, :hashed_password,
                         TRUE, :role_id, NOW() AT TIME ZONE 'America/Bogota')
                    RETURNING id, username, email, role_id;
                    """
                ),
                {
                    "username": user.username,
                    "email": user.email,
                    "nombre": user.nombre,
                    "telefono": user.telefono,
                    "hashed_password": hash_password(user.password),
                    "role_id": user.role_id,
                },
            )
            created_user = result.mappings().one()

    print(
        "Administrador creado: "
        f"{created_user['username']} ({created_user['email']}), "
        f"ID {created_user['id']}."
    )


if __name__ == "__main__":
    asyncio.run(create_first_admin())
