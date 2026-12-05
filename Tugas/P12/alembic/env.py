import os
import sys
from logging.config import fileConfig
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, pool

from alembic import context

# Folder Tugas/P12 dimasukkan ke sys.path supaya `import app...` berhasil,
# dari mana pun perintah alembic dijalankan.
FOLDER_PROYEK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FOLDER_PROYEK))

from app.database import Base  # noqa: E402
import app.models  # noqa: E402,F401  (mendaftarkan model ke Base.metadata)

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# URL basis data dibaca dari .env, bukan dari alembic.ini, supaya password
# tidak ikut ter-commit. URL tidak dimasukkan ke config.set_main_option()
# karena configparser akan salah membaca tanda % pada password yang di-encode.
load_dotenv(FOLDER_PROYEK / ".env")
DATABASE_URL = os.environ["DATABASE_URL"]

# Metadata model untuk dukungan autogenerate.
target_metadata = Base.metadata


def include_name(name, type_, parent_names):
    """Batasi autogenerate hanya pada tabel yang punya model.

    Tabel mahasiswa dan krs dibuat oleh schema.sql dan tidak punya model
    SQLAlchemy. Tanpa filter ini, autogenerate akan mengira kedua tabel itu
    harus dihapus dan menulis op.drop_table() untuknya.
    """
    if type_ == "table":
        return name in target_metadata.tables
    return True


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (mencetak SQL tanpa terhubung)."""
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        include_name=include_name,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode (terhubung ke basis data)."""
    connectable = create_engine(DATABASE_URL, poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_name=include_name,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
