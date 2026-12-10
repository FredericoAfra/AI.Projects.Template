#!/usr/bin/env python3
"""Resumo do estado do projeto para retomar o trabalho (so le arquivos e git).

  python estado.py [pasta]             resumo completo (Markdown)
  python estado.py [pasta] --curto     uma linha (hook de inicio de sessao)
  python estado.py [pasta] --conferir  condicao do modo autonomo; sai 0 quando
                                       nao ha mais tarefa para agentes, 1 caso contrario
Le plano/plano.json, o fim de plano/progresso.md e o git. So biblioteca padrao.
"""
from __future__ import annotations

import collections
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

LIBERA = {"verificado", "dispensada"}  # status que liberam dependentes
VALIDOS = {"pendente", "feito", "verificado", "aguardando-usuario", "dispensada", "falhou"}


def git(raiz: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=raiz, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=10)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def carregar(raiz: Path) -> dict | None:
    p = raiz / "plano" / "plano.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return {"_erro": str(e)}


def motor(t: dict) -> str:
    return t.get("motor") or "claude"


def liberadas(tarefas: list) -> list:
    ok = {t["id"] for t in tarefas if t.get("status") in LIBERA}
    return [t for t in tarefas if t.get("status") in ("pendente", "feito")
            and set(t.get("dependeDe", [])) <= ok and not t.get("comUsuario")]


def prontas(tarefas: list) -> list:
    """Trabalho do Claude: tarefas dele e as que o dsh entregou (feito) para verificar."""
    return [t for t in liberadas(tarefas) if motor(t) != "dsh" or t.get("status") == "feito"]


def prontas_dsh(tarefas: list) -> list:
    """Tarefas que esperam o DeepSeek Harness (skill ai-kit-executar)."""
    return [t for t in liberadas(tarefas) if motor(t) == "dsh" and t.get("status") == "pendente"]


def entradas_progresso(raiz: Path, n: int) -> list[str]:
    p = raiz / "plano" / "progresso.md"
    if not p.exists():
        return []
    blocos = re.split(r"(?m)^(?=## )", p.read_text(encoding="utf-8", errors="replace"))
    blocos = [b.strip() for b in blocos if b.startswith("## ")]
    return blocos[-n:]


def resumo_curto(raiz: Path, plano: dict | None) -> str:
    if plano is None:
        return ""
    if "_erro" in plano:
        return f"[ai-kit] plano/plano.json invalido ({plano['_erro']}). Use /ai-kit:retomar."
    t = plano.get("tarefas", [])
    c = collections.Counter(x.get("status") for x in t)
    partes = [f"{len(prontas(t))} prontas"]
    if prontas_dsh(t):
        partes.append(f"{len(prontas_dsh(t))} com o dsh")
    if c["aguardando-usuario"] or any(x.get("comUsuario") and x.get("status") not in LIBERA for x in t):
        partes.append(f"{c['aguardando-usuario'] + sum(1 for x in t if x.get('comUsuario') and x.get('status') == 'pendente')} esperando voce")
    if c["falhou"]:
        partes.append(f"{c['falhou']} falharam")
    sujo = git(raiz, "status", "--porcelain")
    if sujo:
        partes.append(f"{len(sujo.splitlines())} arquivos sem commit")
    feitas = sum(c[s] for s in LIBERA)
    return (f"[ai-kit] Plano '{plano.get('projeto', '?')}': {feitas}/{len(t)} concluidas, "
            + ", ".join(partes) + ". Para retomar: /ai-kit:retomar")


def resumo(raiz: Path, plano: dict | None) -> str:
    L = [f"# Estado de {raiz.name}", ""]
    branch = git(raiz, "branch", "--show-current")
    if branch or git(raiz, "rev-parse", "--git-dir"):
        L.append(f"**Git:** branch `{branch or '?'}`" + (f" (plano pede `{plano.get('branch')}`)"
                 if plano and plano.get("branch") and plano.get("branch") != branch else ""))
        log = git(raiz, "log", "-5", "--format=%ad %s", "--date=format:%Y-%m-%d %H:%M")
        if log:
            L += ["Ultimos commits:"] + [f"- {x}" for x in log.splitlines()]
        sujo = git(raiz, "status", "--porcelain")
        if sujo:
            linhas = sujo.splitlines()
            L += [f"Sem commit ({len(linhas)}):"] + [f"- `{x}`" for x in linhas[:15]]
            if len(linhas) > 15:
                L.append(f"- ... +{len(linhas) - 15}")
        L.append("")

    if plano is None:
        L.append("Sem plano/plano.json.")
        return "\n".join(L)
    if "_erro" in plano:
        L.append(f"plano/plano.json invalido: {plano['_erro']}")
        return "\n".join(L)

    t = plano.get("tarefas", [])
    c = collections.Counter(x.get("status") for x in t)
    L += [f"## Plano: {plano.get('projeto', '?')}", f"Objetivo: {plano.get('objetivo', '')}",
          "Status: " + ", ".join(f"{k}={v}" for k, v in c.most_common()), ""]

    def linha(x: dict) -> str:
        nota = (x.get("notas") or "").replace("\n", " ")
        quem = "dsh" if motor(x) == "dsh" else x.get("modelo", "?")
        return (f"- {x['id']} [{x.get('tamanho', '?')}/{quem}] {x.get('titulo', '')}"
                + (f" — {nota[:160]}" if nota else ""))

    grupos = [
        ("Em andamento (feito, falta verificar)", [x for x in t if x.get("status") == "feito"]),
        ("Prontas para executar (Claude)", [x for x in prontas(t) if x.get("status") == "pendente"]),
        ("Prontas para o dsh (skill ai-kit-executar no DeepSeek Harness)", prontas_dsh(t)),
        ("Esperando voce", [x for x in t if x.get("status") == "aguardando-usuario"
                            or (x.get("comUsuario") and x.get("status") == "pendente")]),
        ("Falharam", [x for x in t if x.get("status") == "falhou"]),
    ]
    for titulo, xs in grupos:
        if xs:
            L += [f"### {titulo} ({len(xs)})"] + [linha(x) for x in xs[:10]] + [""]
    real = [x for x in t if x.get("verificacaoReal") and x.get("status") == "verificado"
            and "conferido" not in (x.get("notas") or "").lower()]
    if real:
        L += [f"### Conferencia no ambiente real ainda nao registrada ({len(real)})"]
        L += [f"- {x['id']}: " + "; ".join(x["verificacaoReal"])[:200] for x in real[:10]] + [""]
    fora = sorted({str(x.get("status")) for x in t} - VALIDOS)
    if fora:
        L += [f"**Aviso:** status fora do contrato: {', '.join(fora)} (ver skill planejar).", ""]

    ult = entradas_progresso(raiz, 3)
    if ult:
        L.append("## Ultimas entradas de plano/progresso.md")
        for b in ult:
            linhas = b.splitlines()
            L += linhas[:8] + (["  ..."] if len(linhas) > 8 else []) + [""]
    return "\n".join(L)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    raiz = Path(args[0] if args else ".").resolve()
    plano = carregar(raiz)
    if "--curto" in sys.argv:
        s = resumo_curto(raiz, plano)
        if s:
            print(s)
        return
    if "--conferir" in sys.argv:
        if not plano or "_erro" in plano:
            print("sem plano valido")
            sys.exit(1)
        t = plano.get("tarefas", [])
        p = prontas(t)
        c = collections.Counter(x.get("status") for x in t)
        print(f"prontas={len(p)} dsh={len(prontas_dsh(t))} " + " ".join(f"{k}={v}" for k, v in sorted(c.items())))
        if p:
            print("proximas: " + ", ".join(x["id"] for x in p[:5]))
        sys.exit(0 if not p else 1)
    print(resumo(raiz, plano))


if __name__ == "__main__":
    main()
