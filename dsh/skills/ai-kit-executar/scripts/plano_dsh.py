#!/usr/bin/env python3
"""Lado dsh do plano do ai-kit: lista e marca as tarefas com motor "dsh".

  python plano_dsh.py prontas [pasta]
      tarefas prontas para o dsh (JSON): motor dsh, status pendente,
      dependencias verificadas/dispensadas, nao comUsuario
  python plano_dsh.py marcar <id> feito --nota "<evidencia>" [--modelo <rota usada>] [pasta]
      implementada e verificacao da tarefa rodada -> status feito (o Claude verifica)
  python plano_dsh.py marcar <id> bloqueada --nota "<motivo>" [pasta]
      o dsh nao consegue -> a tarefa passa para o Claude (motor claude, executor/sonnet)

O dsh nunca marca "verificado": quem confere e o verificador do Claude.
Grava plano/plano.json de forma atomica e acrescenta uma entrada em plano/progresso.md.
So biblioteca padrao. Mensagens sem acentos (console do Windows).
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

LIBERA = {"verificado", "dispensada"}
CAMPOS = ("id", "titulo", "descricao", "arquivos", "tamanho", "modelo", "esforco", "criterios",
          "verificacao", "prd", "tentativas", "notas")


def die(msg: str) -> None:
    print(f"erro: {msg}", file=sys.stderr)
    sys.exit(2)


def motor(t: dict) -> str:
    return t.get("motor") or "claude"


def carregar(raiz: Path) -> dict:
    p = raiz / "plano" / "plano.json"
    if not p.exists():
        die(f"sem {p}; o plano e feito pelo Claude (/ai-kit:planejar)")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        die(f"plano/plano.json invalido: {e}")
    return {}


def gravar(raiz: Path, plano: dict) -> None:
    p = raiz / "plano" / "plano.json"
    fd, tmp = tempfile.mkstemp(prefix=".plano-", suffix=".json", dir=p.parent)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(plano, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, p)


def prontas(tarefas: list) -> list:
    ok = {t.get("id") for t in tarefas if t.get("status") in LIBERA}
    return [t for t in tarefas if motor(t) == "dsh" and t.get("status") == "pendente"
            and set(t.get("dependeDe", [])) <= ok and not t.get("comUsuario")]


def progresso(raiz: Path, titulo: str, linhas: list[str]) -> None:
    p = raiz / "plano" / "progresso.md"
    agora = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    bloco = f"\n## {agora} {titulo}\n" + "".join(f"- {x}\n" for x in linhas)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(bloco)


def cmd_prontas(raiz: Path) -> None:
    plano = carregar(raiz)
    t = plano.get("tarefas", [])
    p = prontas(t)
    dsh = [x for x in t if motor(x) == "dsh"]
    out = {
        "projeto": plano.get("projeto"),
        "branch": plano.get("branch"),
        "prontas": [{k: x.get(k) for k in CAMPOS if k in x} for x in p],
        "resumo": {
            "prontasDsh": len(p),
            "aguardandoClaude": sum(1 for x in dsh if x.get("status") == "feito"),
            "bloqueadasPorDependencia": sum(1 for x in dsh if x.get("status") == "pendente") - len(p),
        },
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))


def cmd_marcar(raiz: Path, tid: str, acao: str, nota: str, modelo: str) -> None:
    if acao not in ("feito", "bloqueada"):
        die("acao deve ser 'feito' ou 'bloqueada'")
    if not nota.strip():
        die("--nota e obrigatoria (evidencia da verificacao ou motivo do bloqueio)")
    plano = carregar(raiz)
    tarefa = next((x for x in plano.get("tarefas", []) if x.get("id") == tid), None)
    if tarefa is None:
        die(f"tarefa {tid} nao existe no plano")
    if motor(tarefa) != "dsh":
        die(f"{tid} e do Claude (motor {motor(tarefa)}); o dsh nao mexe nela")
    if tarefa.get("status") != "pendente":
        die(f"{tid} esta '{tarefa.get('status')}'; o dsh so pega tarefas pendentes")
    hoje = _dt.date.today().isoformat()
    anterior = (tarefa.get("notas") or "").strip()
    modelo = modelo or "rota nao informada"
    if acao == "feito":
        tarefa["status"] = "feito"
        tarefa["notas"] = (anterior + " | " if anterior else "") + f"dsh {hoje} ({modelo}): {nota.strip()}"
        titulo = f"{tid} — feito (dsh, {modelo})"
    else:
        tarefa["tentativas"] = int(tarefa.get("tentativas") or 0) + 1
        tarefa.update(motor="claude", agente="executor", modelo="sonnet", esforco="medium")
        tarefa["notas"] = (anterior + " | " if anterior else "") + f"BLOQUEADA no dsh {hoje}: {nota.strip()}"
        titulo = f"{tid} — bloqueada no dsh, passa para o Claude (executor/sonnet)"
    gravar(raiz, plano)
    progresso(raiz, titulo, [f"Tarefa: {tarefa.get('titulo', '')}", nota.strip()])
    print(f"ok: {tid} -> {tarefa['status']} (motor {motor(tarefa)})")


def main() -> None:
    args = sys.argv[1:]

    def opcao(nome: str) -> str:
        if nome in args:
            i = args.index(nome)
            if i + 1 >= len(args):
                die(f"{nome} sem valor")
            valor = args[i + 1]
            del args[i:i + 2]
            return valor
        return ""

    nota, modelo = opcao("--nota"), opcao("--modelo")
    if not args or args[0] not in ("prontas", "marcar"):
        print(__doc__)
        sys.exit(2)
    if args[0] == "prontas":
        cmd_prontas(Path(args[1] if len(args) > 1 else ".").resolve())
        return
    if len(args) < 3:
        die("uso: marcar <id> feito|bloqueada --nota \"...\" [pasta]")
    cmd_marcar(Path(args[3] if len(args) > 3 else ".").resolve(), args[1], args[2], nota, modelo)


if __name__ == "__main__":
    main()
