#!/usr/bin/env python3
"""aikit - instala o AI.Projects.Template em projetos.

  aikit install [pasta] [--tipo painel-web|apps-script|automacao-python] [--profile core|autonomo|devcontainer|full]
                [--marketplace github|local] [--dry-run]
  aikit update  [pasta]   reaplica a versao atual sem sobrescrever o que voce editou
  aikit status  [pasta]   versao instalada e arquivos editados
  aikit validate          confere skills, agentes e JSONs do kit
  aikit equipe [--dry-run]  instala a equipe de agentes (vale para todos os projetos):
                          skills do dsh em ~/.dsh/skills, agente revisor do Copilot em
                          ~/.copilot/agents e as regras globais (equipe/regras.md) num bloco
                          marcado em ~/.claude/CLAUDE.md, ~/.dsh/AGENTS.md e
                          ~/.copilot/copilot-instructions.md.  'aikit dsh' = mesmo comando.

Skills e agentes vem do plugin 'ai-kit' (o projeto so declara o marketplace no
.claude/settings.json). O instalador copia apenas os arquivos do projeto.
So usa a biblioteca padrao do Python 3.8+.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
VERSION = (KIT / "VERSION").read_text(encoding="utf-8").strip()
PLUGIN = KIT / "plugins" / "ai-kit"
MARKETPLACE, PLUGIN_NAME, GITHUB_REPO = "ai-projects-template", "ai-kit", "FredericoAfra/AI.Projects.Template"
MANIFEST = ".ai-kit/manifest.json"
PROFILES = {"core": ["core"], "autonomo": ["core", "autonomo"], "devcontainer": ["core", "devcontainer"],
            "full": ["core", "autonomo", "devcontainer"]}
ALIASES = {"ralph": "autonomo"}  # perfil antigo (ate 3.1)
PROJECT_OWNED = {"AGENTS.md", "CLAUDE.md", "PRD.md"}  # criados uma vez, nunca sobrescritos
TIPOS_DIR = KIT / "kit" / "tipos"  # convencoes por tipo de projeto (nao e perfil)
DSH_SKILLS = KIT / "dsh" / "skills"  # skills do DeepSeek Harness (lado de baixo esforco)
COPILOT_AGENTS = KIT / "copilot" / "agents"  # agente revisor do GitHub Copilot CLI
REGRAS = KIT / "equipe" / "regras.md"  # regras da equipe: fonte unica
BLOCO_INI, BLOCO_FIM = "<!-- ai-kit:equipe inicio (gerado por 'aikit equipe'; edite equipe/regras.md no kit) -->", "<!-- ai-kit:equipe fim -->"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()[:16]


def die(msg: str) -> None:
    sys.exit(f"erro: {msg}")


def load_manifest(target: Path) -> dict:
    p = target / MANIFEST
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        kv = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if kv:
            out[kv.group(1)] = kv.group(2).strip().strip("\"'")
    return out


def deep_merge(base: dict, extra: dict) -> dict:
    out = dict(base)
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        elif isinstance(v, list) and isinstance(out.get(k), list):
            out[k] = out[k] + [x for x in v if x not in out[k]]
        elif k not in out:
            out[k] = v
    return out


class Writer:
    """Grava arquivos rastreando o hash: na atualizacao, arquivo editado pelo usuario
    nao e sobrescrito; a versao nova vai para <arquivo>.aikit-new."""

    def __init__(self, target: Path, dry: bool):
        self.target, self.dry = target, dry
        self.manifest = load_manifest(target)
        self.files = dict(self.manifest.get("files", {}))
        self.log = {"criado": [], "atualizado": [], "conflito": [], "mantido": [], "igual": []}

    def put(self, dest: Path, data: bytes) -> None:
        if not self.dry:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)

    def write(self, rel: str, data: bytes) -> None:
        dest, new, owned = self.target / rel, sha(data), rel in PROJECT_OWNED
        if not dest.exists():
            self.put(dest, data)
            self.log["criado"].append(rel)
            if not owned:
                self.files[rel] = new
            return
        cur = sha(dest.read_bytes())
        if cur == new:
            self.log["igual"].append(rel)
        elif owned:
            self.log["mantido"].append(rel)
        elif self.files.get(rel) == cur:
            self.put(dest, data)
            self.log["atualizado"].append(rel)
            self.files[rel] = new
        else:
            self.put(dest.with_name(dest.name + ".aikit-new"), data)
            self.log["conflito"].append(rel)

    def save(self, **extra) -> None:
        self.manifest.update(extra, kitVersion=VERSION, files=dict(sorted(self.files.items())),
                             updatedAt=_dt.datetime.now().isoformat(timespec="seconds"))
        if not self.dry:
            p = self.target / MANIFEST
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(self.manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def report(self, title: str) -> None:
        print(f"\n== {title}{' (simulacao: nada gravado)' if self.dry else ''}")
        for k, label in [("criado", "criados"), ("atualizado", "atualizados"),
                         ("conflito", "CONFLITOS - voce editou; versao nova salva como .aikit-new"),
                         ("mantido", "mantidos (arquivos do projeto)")]:
            if self.log[k]:
                print(f"  {label}:\n" + "\n".join(f"    - {f}" for f in self.log[k]))
        print(f"  sem mudanca: {len(self.log['igual'])}")


def settings(w: Writer, marketplace: str) -> None:
    rel = ".claude/settings.json"
    base = json.loads((KIT / "kit/core/.claude/settings.json").read_text(encoding="utf-8"))
    src = {"source": "directory", "path": str(KIT)} if marketplace == "local" else {"source": "github", "repo": GITHUB_REPO}
    base["extraKnownMarketplaces"] = {MARKETPLACE: {"source": src}}
    base["enabledPlugins"] = {f"{PLUGIN_NAME}@{MARKETPLACE}": True}
    dest = w.target / rel
    try:
        cur = json.loads(dest.read_text(encoding="utf-8") or "{}") if dest.exists() else {}
    except json.JSONDecodeError:
        w.log["conflito"].append(rel + " (JSON invalido; nao alterado)")
        return
    merged = deep_merge(cur, base)
    merged["extraKnownMarketplaces"][MARKETPLACE] = base["extraKnownMarketplaces"][MARKETPLACE]
    data = (json.dumps(merged, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if dest.exists() and sha(dest.read_bytes()) == sha(data):
        w.log["igual"].append(rel)
    else:
        w.log["atualizado" if dest.exists() else "criado"].append(rel + (" (mesclado)" if dest.exists() else ""))
        w.put(dest, data)


def gitignore(w: Writer, tipo: str) -> None:
    """Cria o .gitignore do projeto; se ja existe, so acrescenta as regras que faltam (nunca remove)."""
    kit = (KIT / "kit/core/gitignore").read_text(encoding="utf-8").rstrip("\n") + "\n"
    extra = trecho_tipo(tipo, "gitignore")
    if extra:
        kit += "\n" + extra.rstrip("\n") + "\n"
    dest = w.target / ".gitignore"
    if not dest.exists():
        w.put(dest, kit.encode("utf-8"))
        w.log["criado"].append(".gitignore")
        return
    atual = dest.read_bytes()
    try:
        texto = atual.decode("utf-8-sig")
    except UnicodeDecodeError:
        w.log["mantido"].append(".gitignore (ATENCAO: nao e UTF-8 e o git nao o le direito; regrave em UTF-8 e rode o update)")
        return
    tem = {l.strip() for l in texto.splitlines()}
    faltam = [l for l in kit.splitlines() if l.strip() and not l.startswith("#") and l.strip() not in tem]
    if not faltam:
        w.log["igual"].append(".gitignore")
        return
    nl = "\r\n" if b"\r\n" in atual else "\n"
    bloco = (nl if texto and not texto.endswith("\n") else "") + nl + "# ai-kit " + VERSION + nl + nl.join(faltam) + nl
    w.put(dest, (texto + bloco).encode("utf-8"))
    w.log["atualizado"].append(f".gitignore (+{len(faltam)} regras)")


def tipos() -> list[str]:
    return sorted(p.name for p in TIPOS_DIR.iterdir() if p.is_dir()) if TIPOS_DIR.is_dir() else []


def trecho_tipo(tipo: str, arquivo: str) -> str:
    p = TIPOS_DIR / tipo / arquivo
    return p.read_text(encoding="utf-8") if tipo and p.exists() else ""


def install(target: Path, profile: str, marketplace: str, dry: bool, update: bool = False, tipo: str = "") -> None:
    if not target.is_dir():
        die(f"pasta nao encontrada: {target}")
    if target == KIT:
        die("o destino e o proprio kit; informe a pasta de outro projeto")
    profile = ALIASES.get(profile, profile)
    if tipo and tipo not in tipos():
        die(f"tipo invalido: {tipo} ({', '.join(tipos())})")
    if profile not in PROFILES:
        die(f"perfil invalido: {profile} ({', '.join(PROFILES)})")
    w = Writer(target, dry)
    for part in PROFILES[profile]:
        root = KIT / "kit" / part
        for src in sorted(p for p in root.rglob("*") if p.is_file()):
            rel = src.relative_to(root).as_posix()
            if rel in (".claude/settings.json", "gitignore"):
                continue
            data = src.read_bytes()
            if rel.endswith(".md"):
                texto = data.decode("utf-8").replace("{{PROJECT_NAME}}", target.name)
                for marca, arq in (("CONVENCOES_TIPO", "agents.md"), ("SECOES_TIPO", "prd.md")):
                    texto = re.sub("{{" + marca + "}}\r?\n", lambda _m, a=arq: trecho_tipo(tipo, a), texto)
                data = texto.encode("utf-8")
            w.write(rel, data)
    claude_md = target / "CLAUDE.md"
    if claude_md.exists() and "@AGENTS.md" not in claude_md.read_text(encoding="utf-8"):
        w.put(claude_md, ("@AGENTS.md\n\n" + claude_md.read_text(encoding="utf-8")).encode("utf-8"))
        w.log["mantido"] = [f for f in w.log["mantido"] if f != "CLAUDE.md"]
        w.log["atualizado"].append("CLAUDE.md (+ @AGENTS.md no topo)")
    settings(w, marketplace)
    gitignore(w, tipo)
    w.save(profile=profile, marketplace=marketplace, tipo=tipo)
    w.report(f"{'Atualizacao' if update else 'Instalacao'} do ai-kit {VERSION} em {target}")
    if not update:
        src = GITHUB_REPO if marketplace == "github" else KIT
        print(f"\nProximos passos:\n  - Preencha AGENTS.md (1-2 frases e os comandos) e PRD.md (o produto),\n"
              f"    ou deixe o PRD para o /ai-kit:grill-me e o /ai-kit:planejar preencherem.\n"
              f"  - Abra o Claude Code na pasta e aceite instalar o plugin ai-kit\n"
              f"    (ou: /plugin marketplace add {src}  e  /plugin install {PLUGIN_NAME}@{MARKETPLACE}).\n"
              f"  - Equipe (dsh para tarefas P/M, Copilot revisor): uma vez por maquina, 'aikit equipe'.\n"
              f"  - Projeto novo: /ai-kit:planejar. Pedido avulso: /ai-kit:fazer.\n"
              f"  - Nas proximas sessoes: /ai-kit:retomar (e /ai-kit:retomar fim ao encerrar).")


def cmd_install(a) -> None:
    install(Path(a.target).resolve(), a.profile, a.marketplace, a.dry_run, tipo=a.tipo)


def cmd_update(a) -> None:
    t = Path(a.target).resolve()
    m = load_manifest(t) or die("projeto sem .ai-kit/manifest.json; rode 'aikit install'")
    print(f"Instalado: {m.get('kitVersion')}  ->  kit atual: {VERSION}")
    install(t, m.get("profile", "core"), m.get("marketplace", "github"), a.dry_run, update=True,
            tipo=a.tipo or m.get("tipo", ""))


def cmd_status(a) -> None:
    t = Path(a.target).resolve()
    m = load_manifest(t) or die("projeto sem .ai-kit/manifest.json")
    files = m.get("files", {})
    changed = [f for f, h in files.items() if (t / f).exists() and sha((t / f).read_bytes()) != h]
    missing = [f for f in files if not (t / f).exists()]
    print(f"{t}\n  kit {m.get('kitVersion')} (atual {VERSION}) · perfil {m.get('profile')} · plugin via {m.get('marketplace')}")
    print(f"  rastreados: {len(files)} · editados: {len(changed)} · removidos: {len(missing)}")
    for f in changed:
        print(f"    ~ {f}")
    for f in missing:
        print(f"    - {f}")
    for p in t.rglob("*.aikit-new"):
        print(f"    ! conflito pendente: {p.relative_to(t).as_posix()}")


def dsh_home() -> Path:
    import os
    return Path(os.environ.get("DSH_HOME") or Path.home() / ".dsh")


def copilot_home() -> Path:
    import os
    return Path(os.environ.get("COPILOT_HOME") or Path.home() / ".copilot")


def texto(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def copiar_pasta(src: Path, alvo: Path, dry: bool) -> None:
    """Sobrescreve arquivo a arquivo: o dsh aberto vigia a pasta e o Windows nega apagar diretorios."""
    import shutil
    novos = {f.relative_to(src) for f in src.rglob("*") if f.is_file() and "__pycache__" not in f.parts}
    if dry:
        return
    for rel in sorted(novos):
        (alvo / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, alvo / rel)
    for velho in (f for f in alvo.rglob("*") if f.is_file() and f.relative_to(alvo) not in novos):
        if "__pycache__" not in velho.parts:
            velho.unlink()
            print(f"    removido: {velho.relative_to(alvo).as_posix()}")


def bloco_global(arq: Path, titulo: str, dry: bool) -> str:
    """Grava as regras da equipe entre marcadores, preservando o resto do arquivo."""
    bloco = f"{BLOCO_INI}\n{texto(REGRAS).rstrip()}\n{BLOCO_FIM}\n"
    existia = arq.exists()
    atual = texto(arq) if existia else f"{titulo}\n\n"
    if BLOCO_INI.split(" (")[0] in atual and BLOCO_FIM in atual:
        ini = atual.index(BLOCO_INI.split(" (")[0])
        fim = atual.index(BLOCO_FIM) + len(BLOCO_FIM)
        novo = atual[:ini] + bloco.rstrip("\n") + atual[fim:]
    else:
        novo = atual.rstrip("\n") + "\n\n" + bloco
    if novo == atual:
        return "igual"
    if not dry:
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(novo, encoding="utf-8")
    return "atualizado" if existia else "criado"


def cmd_equipe(a) -> None:
    dry = a.dry_run
    print(f"== Equipe de agentes{' (simulacao: nada gravado)' if dry else ''}")
    destino = dsh_home() / "skills"
    print(f"  dsh: skills -> {destino}")
    for src in sorted(p for p in DSH_SKILLS.iterdir() if (p / "SKILL.md").exists()):
        print(f"    - {src.name}{' (substituida)' if (destino / src.name).exists() else ''}")
        copiar_pasta(src, destino / src.name, dry)
    agentes = copilot_home() / "agents"
    print(f"  copilot: agentes -> {agentes}")
    for src in sorted(COPILOT_AGENTS.glob("*.agent.md")):
        print(f"    - {src.name}")
        if not dry:
            agentes.mkdir(parents=True, exist_ok=True)
            (agentes / src.name).write_bytes(src.read_bytes())
    print("  regras globais (equipe/regras.md):")
    for arq, titulo in ((Path.home() / ".claude" / "CLAUDE.md", "# Instrucoes globais (Claude Code)"),
                        (dsh_home() / "AGENTS.md", "# Instrucoes globais (DeepSeek Harness)"),
                        (copilot_home() / "copilot-instructions.md", "# Instrucoes globais (GitHub Copilot CLI)")):
        print(f"    - {arq}: {bloco_global(arq, titulo, dry)}")
    print("\nDsh: 'execute as tarefas do plano' (ai-kit-executar) ou pedidos simples (ai-kit-fazer).\n"
          "Copilot: o Claude o chama na revisao (copilot -p ... --agent ai-kit-revisor).")


def cmd_validate(a) -> None:
    errs = []
    regras = texto(REGRAS)
    secoes = ["## " + x for x in regras.split("\n## ")[0:]]
    secoes[0] = secoes[0][3:]
    for alvo in (KIT / "kit/core/AGENTS.md", KIT / "CLAUDE.md"):
        for sec in secoes:
            if sec.strip() not in texto(alvo):
                errs.append(f"{alvo.name}: secao '{sec.splitlines()[0]}' difere de equipe/regras.md")
    for p in sorted(COPILOT_AGENTS.glob("*.agent.md")):
        if not frontmatter(p.read_text(encoding="utf-8")).get("description"):
            errs.append(f"{p}: description ausente")
    for p in sorted(DSH_SKILLS.glob("*/SKILL.md")):
        fm = frontmatter(p.read_text(encoding="utf-8"))
        if fm.get("name") != p.parent.name or not NAME_RE.match(p.parent.name):
            errs.append(f"{p}: name deve ser igual a pasta ({p.parent.name})")
        if not fm.get("description") or len(fm["description"]) > 1024:
            errs.append(f"{p}: description ausente ou > 1024 caracteres")
    for p in sorted(PLUGIN.glob("skills/*/SKILL.md")):
        fm = frontmatter(p.read_text(encoding="utf-8"))
        if fm.get("name") != p.parent.name or not NAME_RE.match(p.parent.name):
            errs.append(f"{p}: name deve ser igual a pasta ({p.parent.name})")
        if not fm.get("description") or len(fm["description"]) > 1024:
            errs.append(f"{p}: description ausente ou > 1024 caracteres")
    for p in sorted(PLUGIN.glob("agents/*.md")):
        fm = frontmatter(p.read_text(encoding="utf-8"))
        if fm.get("name") != p.stem:
            errs.append(f"{p}: name deve ser igual ao arquivo ({p.stem})")
        if not fm.get("description"):
            errs.append(f"{p}: description ausente")
        if fm.get("effort") and fm["effort"] not in ("low", "medium", "high", "xhigh", "max"):
            errs.append(f"{p}: effort invalido")
    for j in [KIT / ".claude-plugin/marketplace.json", PLUGIN / ".claude-plugin/plugin.json", KIT / "kit/core/.claude/settings.json",
              PLUGIN / "hooks/hooks.json"]:
        try:
            json.loads(j.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            errs.append(f"{j}: JSON invalido ({e})")
    mkt = json.loads((KIT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    versions = {VERSION, json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8")).get("version"),
                mkt.get("metadata", {}).get("version"), *(x.get("version") for x in mkt.get("plugins", []))}
    if len(versions) > 1:
        errs.append(f"versoes diferentes entre VERSION, plugin.json e marketplace.json: {versions}")
    for t in tipos():
        for f in ("agents.md", "prd.md", "gitignore"):
            if not (TIPOS_DIR / t / f).exists():
                errs.append(f"kit/tipos/{t}: falta {f}")
    for f, marca in (("AGENTS.md", "{{CONVENCOES_TIPO}}"), ("PRD.md", "{{SECOES_TIPO}}")):
        if marca not in (KIT / "kit/core" / f).read_text(encoding="utf-8"):
            errs.append(f"kit/core/{f}: falta o marcador {marca}")
    if errs:
        print("\n".join(f"- {e}" for e in errs))
        sys.exit(1)
    skills = len(list(PLUGIN.glob("skills/*/SKILL.md")))
    agents = len(list(PLUGIN.glob("agents/*.md")))
    dsh = len(list(DSH_SKILLS.glob("*/SKILL.md")))
    cop = len(list(COPILOT_AGENTS.glob("*.agent.md")))
    print(f"OK: {skills} skills, {agents} agentes, {dsh} skills do dsh, {cop} agente do Copilot, {len(tipos())} tipos, JSONs validos (versao {VERSION})")


def main() -> None:
    ap = argparse.ArgumentParser(prog="aikit", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"aikit {VERSION}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("install", help="instala o kit em um projeto")
    p.add_argument("target", nargs="?", default=".")
    p.add_argument("--profile", default="core", help="core | autonomo | devcontainer | full")
    p.add_argument("--tipo", default="", help="tipo do projeto (convencoes no AGENTS.md e secoes no PRD.md): "
                   + " | ".join(tipos()))
    p.add_argument("--marketplace", choices=["github", "local"], default="github",
                   help="origem do plugin: repositorio no GitHub ou esta pasta local")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_install)
    p = sub.add_parser("update", help="atualiza para a versao atual do kit")
    p.add_argument("target", nargs="?", default=".")
    p.add_argument("--tipo", default="", help="registra/troca o tipo (so afeta arquivos ainda nao criados)")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_update)
    p = sub.add_parser("status", help="versao instalada e arquivos editados")
    p.add_argument("target", nargs="?", default=".")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("validate", help="valida o kit")
    p.set_defaults(fn=cmd_validate)
    for nome in ("equipe", "dsh"):
        p = sub.add_parser(nome, help="instala a equipe de agentes (dsh, Copilot e regras globais)")
        p.add_argument("--dry-run", action="store_true")
        p.set_defaults(fn=cmd_equipe)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
