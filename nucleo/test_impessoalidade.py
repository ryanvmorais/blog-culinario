"""
Testes de que o repositório fala com quem o clonou, não com o mantenedor.

Tudo o que é versionado é lido por quem clona o projeto: o nome do mantenedor
fica restrito à autoria (``LICENSE``); o ``CLAUDE.md`` e as specs descrevem o
projeto sem apontar para skills pessoais; e nenhum arquivo cita pasta que só
existe na máquina de quem o escreveu, link de sessão do Claude nem nota da
memória dele. Os testes varrem o texto dos arquivos versionados e falham
quando uma dessas referências volta.

Estratégia de isolamento: só a lista de arquivos do Git (``git ls-files``) e o
texto deles são lidos, sem banco nem cliente HTTP. Sem o Git instalado ou fora
de um clone (um tarball do código, por exemplo), os testes são pulados; dentro
de um clone, um ``git ls-files`` que falha derruba o teste.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

RAIZ = Path(__file__).resolve().parent.parent

# Nome do mantenedor como palavra inteira: as URLs e o e-mail de contato ficam em
# minúsculas e colados ("ryanvmorais"), então só a prosa e a assinatura casam.
NOME = re.compile(r"\bRyan\b")

# Autoria é exceção: a licença leva o nome, e este arquivo precisa citá-lo para
# testar a regra.
COM_NOME_PERMITIDO = {"LICENSE", "nucleo/test_impessoalidade.py"}

# Comando de skill pessoal ("/idioma", "/spec"...). As famílias ("auditoria-",
# "atualizar-" e "enxugar-") vão por padrão, para a skill nova da família já cair
# aqui. O lookbehind evita casar caminhos como "docs/stack.md".
PESSOAL = re.compile(
    r"(?<![\w./-])/(?:idioma|spec|estilo-arquivos|fechar-sessao|atualizar-[a-z]+"
    r"|revisar-dependabot|nova-interface|stack|novo-projeto|qualidade(?:-python)?"
    r"|auditoria-[a-z]+|limpar-branches|preparar-release|retrospectiva"
    r"|enxugar-[a-z]+)\b"
)

# Onde o PESSOAL vale: os textos para quem contribui com o Claude e as specs.
COM_SKILL_VEDADA = ("CLAUDE.md", ".claude/", "specs/")

# Pasta ou documento que só existe na máquina do mantenedor, e o link de uma
# sessão do Claude. Um caminho de exemplo ("C:\Users\voce", "/home/app") passa.
SO_NA_MAQUINA = re.compile(
    r"CLAUDE\.md global|regra global|~[/\\]\.claude\b"
    r"|[A-Za-z]:[/\\]+Users[/\\]+ryanv\b|/home/ryan[a-z]*\b|orientacoes-pessoais"
    r"|claude\.ai/(?:code/)?artifacts?/",
    re.IGNORECASE,
)

# Nota da memória do Claude: wikilink com hífen ("[[blog-decisoes]]") ou caminho
# "memory/<nome>". Um "[[tool.mypy.overrides]]" do TOML (sem hífen, com ponto) e
# um "in-memory/" (hífen antes) não casam.
LINK_MEMORIA = re.compile(
    r"\[\[[a-z0-9]+(?:-[a-z0-9]+)+\]\]|(?<![\w/-])memory/[a-z0-9]+(?:-[a-z0-9]+)+"
)

# Este arquivo cita os padrões para testá-los.
COM_MAQUINA_PERMITIDA = {"nucleo/test_impessoalidade.py"}


# ---------------------------------------------------------------------------
# Apoio
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def versionados() -> dict[str, str]:
    """
    Lê o texto de cada arquivo versionado, indexado pelo caminho relativo.

    Returns:
        dict[str, str]: Caminho com ``/`` como separador e o conteúdo em UTF-8.
            Arquivo binário (fontes, imagens) fica de fora.
    """
    if shutil.which("git") is None or not (RAIZ / ".git").exists():
        pytest.skip("sem o Git ou fora de um clone, não há arquivos versionados")
    saida = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=RAIZ,
        check=True,
        capture_output=True,
    ).stdout

    textos: dict[str, str] = {}
    for bruto in saida.decode("utf-8").split("\0"):
        if not bruto:
            continue
        try:
            textos[bruto] = (RAIZ / bruto).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
    return textos


# ---------------------------------------------------------------------------
# Os padrões
# ---------------------------------------------------------------------------

# Os testes da varredura esperam zero casamentos, e um padrão que nunca casa
# também dá zero. Cada palavra tem aqui um texto que ela acusa, na ordem do
# PESSOAL, e os quase-acertos ao lado mostram o que fica de fora.


@pytest.mark.parametrize(
    "texto",
    [
        "rode a /idioma antes",
        "veja a /spec",
        "pela /estilo-arquivos",
        "feche com /fechar-sessao",
        "rode /atualizar-docs",
        "use /revisar-dependabot",
        "pela /nova-interface",
        "rode a /stack",
        "pela /novo-projeto",
        "rode /qualidade-python",
        "rode a /qualidade",
        "rode /auditoria-testes",
        "rode /limpar-branches",
        "pela /preparar-release",
        "pela /retrospectiva",
        "rode /enxugar-memoria",
        "rode /enxugar-skill",
    ],
)
def test_padrao_pessoal_acusa_cada_skill(texto: str) -> None:
    assert PESSOAL.search(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "docs/stack.md",
        "specs/README.md",
        "a pasta /specs/",
        "https://exemplo.com/stack",
        "./stack",
        "o arquivo .claude/settings.json",
    ],
)
def test_padrao_pessoal_deixa_passar_caminho_do_projeto(texto: str) -> None:
    assert not PESSOAL.search(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "veja o CLAUDE.md global",
        "pela regra global",
        "em ~/.claude/regras",
        r"em C:\Users\ryanv\Documents",
        "em c:/users/ryanv/Documents",
        "em /home/ryan/repos",
        "a pasta orientacoes-pessoais/blog",
        "https://claude.ai/artifacts/abc",
        "https://claude.ai/code/artifact/abc",
    ],
)
def test_padrao_da_maquina_acusa_cada_caminho_e_o_link(texto: str) -> None:
    assert SO_NA_MAQUINA.search(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "o arquivo .claude/settings.json",
        r"em C:\Users\voce\projeto",
        "em /home/app/blog",
        "o CLAUDE.md do projeto",
        "https://claude.ai/",
    ],
)
def test_padrao_da_maquina_deixa_passar_caminho_de_exemplo(texto: str) -> None:
    assert not SO_NA_MAQUINA.search(texto)


@pytest.mark.parametrize(
    "texto",
    ["veja [[blog-culinario-decisoes]]", "em memory/lacunas-conhecidas.md"],
)
def test_padrao_da_memoria_acusa_a_nota(texto: str) -> None:
    assert LINK_MEMORIA.search(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "[[tool.mypy.overrides]]",
        "[[entry]]",
        "cache in-memory/rapido-demais",
        "memory/notas",
    ],
)
def test_padrao_da_memoria_deixa_passar_toml_e_caminho_comum(texto: str) -> None:
    assert not LINK_MEMORIA.search(texto)


def test_padrao_do_nome_acusa_so_a_palavra_inteira() -> None:
    assert NOME.search("escrito por Ryan.")
    assert not NOME.search("github.com/ryanvmorais")
    assert not NOME.search("Bryan e Ryanzinho")


# ---------------------------------------------------------------------------
# Testes
# ---------------------------------------------------------------------------


def test_a_varredura_enxerga_os_arquivos_do_projeto(
    versionados: dict[str, str],
) -> None:
    """Guarda contra uma lista vazia, que deixaria os outros testes passarem à toa."""
    assert "README.md" in versionados
    assert "CLAUDE.md" in versionados
    assert any(caminho.startswith("specs/") for caminho in versionados)


def test_o_nome_do_mantenedor_so_aparece_na_autoria(
    versionados: dict[str, str],
) -> None:
    """O nome do mantenedor só aparece na autoria (``LICENSE``)."""
    com_nome = sorted(
        caminho
        for caminho, texto in versionados.items()
        if caminho not in COM_NOME_PERMITIDO and NOME.search(texto)
    )
    assert com_nome == []


def test_claude_md_e_specs_nao_apontam_para_skills_pessoais(
    versionados: dict[str, str],
) -> None:
    """O ``CLAUDE.md``, o ``.claude/`` e as specs não citam skill pessoal."""
    pessoais = sorted(
        caminho
        for caminho, texto in versionados.items()
        if caminho.startswith(COM_SKILL_VEDADA) and PESSOAL.search(texto)
    )
    assert pessoais == []


def test_nenhum_arquivo_cita_a_maquina_ou_a_sessao(
    versionados: dict[str, str],
) -> None:
    """Nenhum arquivo cita pasta da máquina, link de sessão nem nota da memória."""
    com_maquina = sorted(
        caminho
        for caminho, texto in versionados.items()
        if caminho not in COM_MAQUINA_PERMITIDA
        and (SO_NA_MAQUINA.search(texto) or LINK_MEMORIA.search(texto))
    )
    assert com_maquina == []
