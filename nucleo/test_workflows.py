"""
Testes do que os workflows prometem e que nenhum linter confere.

Uma promessa: a auditoria do lock passa pelo filtro que só reprova em severidade alta,
crítica ou desconhecida, e não pelo código de saída do pip-audit, que reprova com
qualquer aviso.
Isolamento: os workflows são lidos como texto (sem biblioteca de YAML); nada é executado
nem fala com a rede.
"""

from __future__ import annotations

import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

# A pasta dos workflows, a partir da raiz do repositório (um nível acima da pasta do
# app).
_WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"

# ---------------------------------------------------------------------------
# Auditoria do lock
# ---------------------------------------------------------------------------


def test_a_auditoria_do_lock_passa_pelo_filtro_de_severidade() -> None:
    for nome in ("pip-audit.yml",):
        # O comando longo vem quebrado com `\` no fim da linha; junta antes de procurar.
        texto = re.sub(
            r" \\\n\s+", " ", (_WORKFLOWS / nome).read_text(encoding="utf-8")
        )
        auditorias = [
            linha for linha in texto.splitlines() if "pip-audit --requirement" in linha
        ]

        # O pip-audit grava o JSON e o filtro decide; sem o filtro, qualquer aviso
        # reprovaria.
        assert len(auditorias) == 1, nome
        assert "--format json --output auditoria.json" in auditorias[0], nome
        assert (
            "run: uv run --no-project scripts/auditoria_severidade.py auditoria.json"
            in texto
        ), nome
