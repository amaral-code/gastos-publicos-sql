import uuid

import pytest

import banco


@pytest.fixture
def vazio():
    """Banco montado do zero num esquema descartável, sem dado nenhum."""
    esquema = f"teste_{uuid.uuid4().hex[:8]}"
    con = banco.conectar(esquema)
    banco.montar(con, esquema)
    yield con
    con.execute(f'DROP SCHEMA "{esquema}" CASCADE')
    con.close()


@pytest.fixture(scope="session")
def amostra():
    """A amostra (10% das unidades) carregada pelo caminho de produção."""
    esquema = f"teste_{uuid.uuid4().hex[:8]}"
    con = banco.conectar(esquema)
    banco.montar(con, esquema)
    resumo = banco.carregar(con, banco.AMOSTRA, "amostra")
    yield con, resumo
    con.execute(f'DROP SCHEMA "{esquema}" CASCADE')
    con.close()


@pytest.fixture(scope="session")
def completo():
    """O esquema gastos com a carga completa. Só existe na máquina de quem baixou os arquivos."""
    con = banco.conectar("gastos")
    existe = con.execute("SELECT to_regclass('gastos.fonte') IS NOT NULL").fetchone()[0]
    if not existe or con.execute("SELECT pasta FROM fonte").fetchone() != ("completo",):
        pytest.skip("rode `python banco.py` com os arquivos da CGU (extrair/cgu.py)")
    yield con
    con.close()
