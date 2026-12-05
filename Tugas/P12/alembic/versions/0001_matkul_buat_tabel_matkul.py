"""buat tabel matkul

Revision ID: 0001_matkul
Revises: 
Create Date: 2026-12-05 14:39:19.906485

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0001_matkul'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Buat tabel matkul, sama persis dengan definisi di schema.sql.

    Ditulis manual (bukan autogenerate) karena tabel ini sudah ada di
    krs_123140125. Di basis data itu revisi ini cukup ditandai dengan
    `alembic stamp head`; di basis data kosong `alembic upgrade head`
    akan benar-benar membuat tabelnya.
    Nama constraint disamakan dengan nama buatan PostgreSQL dari schema.sql.
    """
    op.create_table(
        'matkul',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('kode', sa.String(length=12), nullable=False),
        sa.Column('nama', sa.Text(), nullable=False),
        sa.Column('sks', sa.Integer(), nullable=False),
        sa.CheckConstraint('sks BETWEEN 1 AND 6', name='matkul_sks_check'),
        sa.PrimaryKeyConstraint('id', name='matkul_pkey'),
        sa.UniqueConstraint('kode', name='matkul_kode_key'),
    )


def downgrade() -> None:
    """Hapus tabel matkul."""
    op.drop_table('matkul')
