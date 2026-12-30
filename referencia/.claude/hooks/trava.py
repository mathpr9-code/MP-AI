"""Travas T1 e T2 (PreToolUse). Chamado por plano-ativo.sh (t1) e protegidos.sh (t2), com o JSON do hook na entrada padrão.

O comando do terminal é lido como o shell lê (aspas, heredoc, encadeamento, redirecionamento), não por busca de texto:
um `>` dentro da mensagem do commit é texto; um `>` fora de aspas é escrita. Sai com 2 quando bloqueia e 0 quando libera.
Qualquer erro aqui dentro também bloqueia: o Claude Code só barra com 2, e trava que falha não pode liberar.

T2  arquivos que só o Matheus muda, .env.keys e formas de pular a trava do commit.
T1  escrita só com o autorizo no passo ativo e só nos arquivos dele; ferramenta externa (MCP, banco, n8n, envio por HTTP)
    só se estiver em ferramentas_permitidas do passo.
"""
from __future__ import annotations

import fnmatch
import glob
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(os.path.realpath(Path(__file__).parents[2]))
PROTEGIDOS = ["AGENTS.md", "CLAUDE.md", ".claude/", ".git/", "docs/plano-ativo.json", "config/faixas.yaml", ".env.keys",
              "scripts/pre-commit", "scripts/conferir_passo.py", "scripts/conferir_instrucoes.py", "scripts/conferir_arvore.py",
              "scripts/auditar.py", "docs/auditorias/", "docs/framework/"]
CHAVES = ".env.keys"


class Ilegivel(Exception):
    """O comando não pôde ser lido com certeza."""


# --------------------------------------------------------------------------- leitura do comando


@dataclass
class Palavra:
    texto: str
    dinamica: bool = False          # tem variável, curinga ou subcomando: o valor só existe na hora de rodar


@dataclass
class Comando:
    palavras: list[Palavra] = field(default_factory=list)
    saidas: list[Palavra] = field(default_factory=list)
    entradas: list[Palavra] = field(default_factory=list)
    corpo: str | None = None        # heredoc ou herestring
    recebe_pipe: bool = False
    recebe_de: Comando | None = None    # o comando logo antes do pipe; None quando é um bloco ( ) ou { }
    entrega_texto: bool = False         # lê arquivo citado pelo nome e passa o conteúdo adiante


def _fecha(s: str, i: int, abre: str, fecha: str, esc: str) -> int:
    """Posição do fechamento que casa com a abertura já consumida, respeitando aspas."""
    nivel, n = 1, len(s)
    while i < n:
        c = s[i]
        if c == esc:
            i += 2
            continue
        if c == "'" or c == '"':
            i += 1
            while i < n and s[i] != c:
                i += 2 if s[i] == esc and c == '"' else 1
        elif c == abre:
            nivel += 1
        elif c == fecha:
            nivel -= 1
            if nivel == 0:
                return i
        i += 1
    raise Ilegivel(f"falta fechar {abre}")


def ler(s: str, ps: bool = False) -> list[Comando]:
    """Quebra o texto em comandos simples. ps=True lê PowerShell; False, Bash."""
    esc = "`" if ps else "\\"
    s = s.replace("\r\n", "\n")
    prontos: list[Comando] = []
    atual = Comando()
    buf: list[str] = []
    tem = dinamica = citada = False
    destino: str | None = None      # próxima palavra é alvo de redirecionamento: "saida", "entrada", "heredoc", "heretexto"
    pendentes: list[tuple[Comando, str, bool]] = []
    i, n = 0, len(s)

    def palavra() -> None:
        nonlocal tem, dinamica, citada, destino, buf
        if not tem:
            return
        p = Palavra("".join(buf), dinamica)
        if destino == "saida":
            atual.saidas.append(p)
        elif destino == "entrada":
            atual.entradas.append(p)
        elif destino in ("heredoc", "heredoc-"):
            pendentes.append((atual, p.texto, destino == "heredoc-"))
        elif destino == "heretexto":
            atual.corpo = p.texto
        else:
            atual.palavras.append(p)
        buf, tem, dinamica, citada, destino = [], False, False, False, None

    def comando(pipe: bool = False) -> None:
        nonlocal atual
        palavra()
        if destino:
            raise Ilegivel("redirecionamento sem destino")
        if atual.palavras or atual.saidas or atual.corpo is not None:
            prontos.append(atual)
        atual = Comando(recebe_pipe=pipe, recebe_de=atual if pipe and atual.palavras else None)

    def sub(ini: int, abre: str, fecha: str) -> int:
        fim = _fecha(s, ini, abre, fecha, esc)
        prontos.extend(ler(s[ini:fim], ps))
        return fim + 1

    while i < n:
        c = s[i]
        if c == esc and i + 1 < n:
            if s[i + 1] != "\n":
                buf.append(s[i + 1])
                tem = citada = True
            i += 2
        elif ps and c == "@" and s[i + 1:i + 2] in ("'", '"') and s[i + 2:].lstrip(" \t").startswith("\n"):
            fim = s.find("\n" + s[i + 1] + "@", i)
            if fim < 0:
                raise Ilegivel("texto @ sem fechamento")
            buf.append(s[s.index("\n", i) + 1:fim])
            tem = citada = True
            i = fim + 3
        elif c == "'":
            fim = s.find("'", i + 1)
            while ps and fim >= 0 and s[fim + 1:fim + 2] == "'":
                fim = s.find("'", fim + 2)
            if fim < 0:
                raise Ilegivel("aspas simples sem fechamento")
            buf.append(s[i + 1:fim].replace("''", "'") if ps else s[i + 1:fim])
            tem = citada = True
            i = fim + 1
        elif c == '"':
            tem = citada = True
            i += 1
            while i < n and s[i] != '"':
                if s[i] == esc and i + 1 < n:
                    if s[i + 1] != "\n":
                        buf.append(s[i + 1] if ps or s[i + 1] in '"\\$`' else s[i:i + 2])
                    i += 2
                elif s.startswith("$(", i):
                    dinamica = True
                    i = sub(i + 2, "(", ")")
                elif s[i] == "`" and not ps:
                    dinamica = True
                    fim = s.find("`", i + 1)
                    if fim < 0:
                        raise Ilegivel("crase sem fechamento")
                    prontos.extend(ler(s[i + 1:fim], ps))
                    i = fim + 1
                else:
                    if s[i] == "$" and re.match(r"[\w{]", s[i + 1:i + 2]):
                        dinamica = True
                    buf.append(s[i])
                    i += 1
            if i >= n:
                raise Ilegivel("aspas duplas sem fechamento")
            i += 1
        elif c == "`" and not ps:
            fim = s.find("`", i + 1)
            if fim < 0:
                raise Ilegivel("crase sem fechamento")
            prontos.extend(ler(s[i + 1:fim], ps))
            tem = dinamica = True
            i = fim + 1
        elif s.startswith("$(", i) or (not ps and s[i:i + 2] in ("<(", ">(")):
            tem = dinamica = True
            i = sub(i + 2, "(", ")")
        elif s.startswith("${", i):
            fim = _fecha(s, i + 2, "{", "}", esc)
            buf.append(s[i:fim + 1])
            tem = dinamica = True
            i = fim + 1
        elif ps and s.startswith("<#", i):
            fim = s.find("#>", i)
            i = n if fim < 0 else fim + 2
        elif c == "#" and not tem:
            fim = s.find("\n", i)
            i = n if fim < 0 else fim
        elif c == "\n":
            comando()
            i += 1
            for dono, marca, tabs in pendentes:
                linhas = []
                while True:
                    if i >= n:
                        raise Ilegivel(f"heredoc sem {marca}")
                    fim = s.find("\n", i)
                    fim = n if fim < 0 else fim
                    linha = s[i:fim]
                    i = min(fim + 1, n)
                    if (linha.lstrip("\t") if tabs else linha) == marca:
                        break
                    linhas.append(linha)
                dono.corpo = "\n".join(linhas)
            pendentes = []
        elif c in " \t":
            palavra()
            i += 1
        elif c == ">" or s.startswith("&>", i):
            em_teste = bool(atual.palavras) and atual.palavras[0].texto == "[["
            if em_teste:
                buf.append(c)
                tem = True
                i += 1
                continue
            if tem and not citada and re.fullmatch(r"\d+|\*", "".join(buf)):
                buf, tem = [], False
            palavra()
            i += 2 if c == "&" else 1
            while s[i:i + 1] in (">", "|"):
                i += 1
            dup = re.match(r"&(\d+|-)", s[i:])
            if dup:
                i += dup.end()
            else:
                i += s[i:i + 1] == "&"
                destino = "saida"
        elif c == "<" and not ps:
            if tem and not citada and "".join(buf).isdigit():
                buf, tem = [], False
            palavra()
            if s.startswith("<<<", i):
                destino, i = "heretexto", i + 3
            elif s.startswith("<<-", i):
                destino, i = "heredoc-", i + 3
            elif s.startswith("<<", i):
                destino, i = "heredoc", i + 2
            elif s.startswith("<>", i):
                destino, i = "saida", i + 2
            elif re.match(r"<&(\d+|-)", s[i:]):
                i += re.match(r"<&(\d+|-)", s[i:]).end()
            else:
                destino, i = "entrada", i + 1
        elif c in ";()" or c in "|&" or (ps and c in "{}"):
            dois = s[i:i + 2] in ("&&", "||")
            comando(pipe=c == "|" and not dois)
            i += 2 if dois else 1
        else:
            if c in "*?[" or (c == "$" and re.match(r"[\w@*#?]", s[i + 1:i + 2])) or (c == "{" and not ps and re.match(r"[^}\s]*[,.]", s[i + 1:])):
                dinamica = True
            buf.append(c)
            tem = True
            i += 1
    comando()
    if pendentes:
        raise Ilegivel("heredoc sem corpo")
    return prontos


# --------------------------------------------------------------------------- o que o comando faz


@dataclass
class Efeitos:
    escritas: list[tuple[str, bool]] = field(default_factory=list)   # (caminho absoluto, alcança o que está dentro)
    incertos: list[str] = field(default_factory=list)                # escreve, mas não dá para ler onde
    contornos: list[str] = field(default_factory=list)
    externos: list[str] = field(default_factory=list)
    citados: list[tuple[str, str]] = field(default_factory=list)     # (comando que não é de leitura conhecida, caminho que ele cita)
    chaves: bool = False
    lista_chaves: bool = False       # lista uma pasta que tem o .env.keys
    le_indireto: bool = False        # abre arquivo cujo nome vem de outro comando ou de variável


NULOS = {"/dev/null", "/dev/stderr", "/dev/stdout", "/dev/tty", "nul", "$null"}
ABRE = {"if", "then", "elif", "else", "do", "while", "until", "!", "{", "}", "fi", "done", "time", "command", "builtin", "exec", "nohup",
        "sudo", "env", "nice", "npx", "uvx", "try", "catch", "finally"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh"}
SHELLS_PS = {"powershell", "pwsh"}
INTERPRETES = {"python", "python3", "py", "node", "deno", "bun", "perl", "ruby", "php"}
CODIGO_ESCREVE = re.compile(
    r"""open\s*\([^)]*,\s*(mode\s*=\s*)?['"][rb]*[wax+]|write|unlink|remove|rename|replace\s*\(\s*['"]?[\w./]*['"]?\s*\)|rmtree|copy|move|mkdir|touch|chmod
    |symlink|truncate|subprocess|system|popen|spawn|exec|eval|__import__|importlib|\bfs\b|child_process|appendFile|urlopen|requests|fetch|File\.|sqlite|psycopg""",
    re.I | re.X)
TODOS_ESCRITOS = {"touch": False, "mkdir": False, "tee": False, "truncate": False, "shred": False, "rmdir": True, "rm": True, "unlink": False,
                  "chmod": True, "chown": True, "chgrp": True, "mv": True, "patch": False, "mkfifo": False}
DESTINO_NO_FIM = {"cp", "ln", "install", "rsync", "scp"}
FORMATADORES = {"black", "isort", "prettier", "eslint", "ruff", "biome", "autopep8", "gofmt"}
BANCO_E_FLUXO = {"psql", "mysql", "mariadb", "mongosh", "mongo", "redis-cli", "sqlite3", "sqlcmd", "supabase", "n8n", "prisma"}
LE_TEXTO = {"get-content", "gc", "cat", "type"}
BUSCA = {"grep", "egrep", "fgrep", "sed", "awk", "gawk", "select-string", "sls", "findstr"}      # o primeiro argumento é o texto procurado
BUSCA_PS = {"select-string", "sls", "findstr"}
LE_CONTEUDO = LE_TEXTO | BUSCA | {"head", "tail", "less", "more", "nl", "strings", "xxd", "od", "base64", "bat", "sort", "format-hex"}
LISTA_PS = {"get-childitem", "gci", "dir", "ls", "get-item", "gi", "resolve-path"}
LEITORES = {"cat", "head", "tail", "less", "more", "grep", "egrep", "fgrep", "rg", "ls", "dir", "wc", "diff", "cmp", "stat", "file", "find", "sort", "uniq",
            "cut", "tr", "nl", "tree", "du", "realpath", "readlink", "basename", "dirname", "md5sum", "sha1sum", "sha256sum", "test", "[", "[[", "echo",
            "printf", "sed", "awk", "gawk", "jq", "yq", "cd", "pushd", "column", "od", "xxd", "strings", "bat", "type", "findstr", "pytest", "bandit",
            "ruff", "mypy", "cp", "tee", "which", "export", "set", "for", "in", "case", "xargs"}
PS_LE = re.compile(r"(get|select|test|measure|compare|resolve|split|join|format|where|foreach|write|sort|group|convertfrom|convertto|out-(host|string|null))\b")
VALOR_NAO_E_ARQUIVO = {"-m", "--mode", "-s", "--size", "-r", "--reference"}
PS_CANONICO = {"gc": "get-content", "sls": "select-string", "gci": "get-childitem", "gi": "get-item", "sc": "set-content", "ac": "add-content", "ni": "new-item", "ri": "remove-item", "rm": "remove-item", "del": "remove-item",
               "erase": "remove-item", "rd": "remove-item", "rmdir": "remove-item", "mi": "move-item", "mv": "move-item", "move": "move-item",
               "ci": "copy-item", "cp": "copy-item", "cpi": "copy-item", "copy": "copy-item", "ren": "rename-item", "rni": "rename-item",
               "clc": "clear-content", "tee": "tee-object", "epcsv": "export-csv", "iwr": "invoke-webrequest", "irm": "invoke-restmethod",
               "iex": "invoke-expression", "saps": "start-process", "start": "start-process", "md": "new-item", "mkdir": "new-item",
               "cd": "set-location", "sl": "set-location", "chdir": "set-location"}
PS_ESCREVE = {"set-content", "add-content", "out-file", "new-item", "remove-item", "clear-content", "tee-object", "export-csv", "export-clixml",
              "set-itemproperty", "clear-item", "set-item", "set-acl", "expand-archive", "compress-archive", "start-transcript"}
PS_CAMINHO = {"-path", "-literalpath", "-filepath", "-destination", "-destinationpath", "-outfile", "-name", "-pspath"}
PS_LIGA = {"-force", "-recurse", "-append", "-nonewline", "-noclobber", "-passthru", "-whatif", "-confirm", "-verbose", "-notypeinformation", "-usebasicparsing"}


def absoluto(caminho: str, pasta: str) -> str:
    c = caminho.replace("\\", "/") if os.name == "nt" or re.match(r"[A-Za-z]:\\|\.{0,2}\\|[\w.-]+\\", caminho) else caminho
    if os.name == "nt" and re.match(r"/[A-Za-z]/", c):
        c = c[1] + ":" + c[2:]
    return os.path.realpath(os.path.join(pasta, os.path.expanduser(c)))


class Leitor:
    def __init__(self, pasta: str, proibidos: list[str]) -> None:
        self.pasta = pasta
        self.proibidos = [p.lower() for p in proibidos]
        self.e = Efeitos()

    def escreve(self, p: Palavra, arvore: bool = False) -> None:
        if p.texto.lower() in NULOS:
            return
        if p.dinamica or not p.texto:
            self.e.incertos.append(f"destino que só se conhece ao rodar ({p.texto or 'vazio'})")
        else:
            self.e.escritas.append((absoluto(p.texto, self.pasta), arvore))

    def texto(self, codigo: str, ps: bool) -> None:
        for c in ler(codigo, ps):
            self.comando(c, ps)

    def comando(self, c: Comando, ps: bool) -> None:
        if c.palavras and c.palavras[0].texto == "function":
            c = Comando(c.palavras[2:], c.saidas, c.entradas, c.corpo, c.recebe_pipe)
        for s in c.saidas:
            self.escreve(s)
        ps_atual = c.palavras
        while ps_atual and (ps_atual[0].texto.lower() in ABRE or re.match(r"[A-Za-z_]\w*\+?=", ps_atual[0].texto)
                            or (ps and len(ps_atual) > 1 and ps_atual[1].texto in ("=", "+=", "in"))):
            self.sensivel([ps_atual[0]])
            ps_atual = ps_atual[2:] if ps and len(ps_atual) > 1 and ps_atual[1].texto in ("=", "+=", "in") else ps_atual[1:]
            while ps_atual and ps_atual[0].texto.startswith("-") and not ps:
                ps_atual = ps_atual[2:] if ps_atual[0].texto in ("-u", "-g", "-C", "-n") else ps_atual[1:]
        if not ps_atual:
            self.sensivel(c.entradas)
            return
        cabeca, resto = ps_atual[0], ps_atual[1:]
        nome = re.split(r"[\\/]", cabeca.texto.lower())[-1].removesuffix(".exe").removesuffix(".cmd")
        if nome in ("uv", "poetry", "pdm", "pipenv") and resto and resto[0].texto == "run":
            return self.comando(Comando(resto[1:], [], c.entradas, c.corpo, c.recebe_pipe), ps)
        if nome in ("timeout", "busybox", "stdbuf", "doas", "setsid", "ionice", "watch", "winpty"):
            livre = next((i for i, p in enumerate(resto) if not p.texto.startswith("-") and not re.fullmatch(r"[\d.]+[smhd]?", p.texto)), len(resto))
            return self.comando(Comando(resto[livre:], [], c.entradas, c.corpo, c.recebe_pipe), ps)
        if nome not in ("echo", "printf", "write-host", "write-output", "git"):
            self.sensivel([cabeca, *resto, *c.entradas])
            self.busca_ampla(nome, resto, c, ps)
            self.alcance(nome, resto, c, ps)
        # variável ou lista vinda de outro pipe pode incluir o .env.keys: aí não é texto de arquivo conhecido (o curinga é visto em alcance)
        c.entrega_texto = nome in LE_TEXTO and not c.recebe_pipe and any(not p.texto.startswith("-") for p in resto) \
            and not any((p.dinamica and not re.search(r"[*?\[]", p.texto)) or re.search(r"\$|^@", p.texto) for p in resto)
        if cabeca.texto in ("[", "[[", "test"):
            return None
        if cabeca.dinamica and not (ps and cabeca.texto.startswith("$")):
            self.e.incertos.append("nome do comando que só se conhece ao rodar")
        elif ps and cabeca.texto[0] in "[$.":
            if re.search(r"(::|\.)(Write|Append|Create|Delete|Move|Copy|Replace|Open|Save|Set|Download|Invoke|Start)", cabeca.texto, re.I):
                self.e.incertos.append(f"chamada .NET que escreve ({cabeca.texto})")
        elif nome == "git":
            self.git(resto, c, ps)
        elif nome in BANCO_E_FLUXO or nome in ("ssh", "kubectl") or (nome in ("docker", "podman", "docker-compose") and any(p.texto in ("exec", "run") for p in resto)):
            self.e.externos.append(nome)
        elif nome in ("source", ".") and any(p.dinamica for p in resto):
            self.e.incertos.append("source de texto que só se conhece ao rodar")
        elif nome in SHELLS | SHELLS_PS | {"cmd"}:
            self.shell(nome, resto, c)
        elif re.fullmatch(r"(python|py)[\d.]*|" + "|".join(INTERPRETES), nome):
            self.interprete(nome, resto, c, ps)
        elif ps and (nome in PS_CANONICO or "-" in nome):
            self.powershell(PS_CANONICO.get(nome, nome), resto)
        else:
            self.unix(nome, resto, ps)
            if nome not in LEITORES:
                self.cita(nome, resto)

    def cita(self, nome: str, resto: list[Palavra]) -> None:
        for p in resto:
            valor = p.texto.split("=", 1)[-1]
            if valor and not p.dinamica and not (valor.startswith("-") or "://" in valor):
                self.e.citados.append((nome, absoluto(valor, self.pasta)))

    def sensivel(self, palavras: list[Palavra]) -> None:
        for p in palavras:
            t = p.texto.lower()
            base = re.split(r"[\\/=:@]", t)[-1]
            if CHAVES in t or (p.dinamica and base[:1] in ".*?[" and base not in ("*", "**") and fnmatch.fnmatch(CHAVES, base)):
                self.e.chaves = True
            if "core.hookspath" in t:
                self.e.contornos.append("core.hooksPath")
            if any(x in t for x in self.proibidos):
                self.e.contornos.append(f"cita {p.texto}, que o plano proíbe em comando (comandos_proibidos)")

    def busca_ampla(self, nome: str, resto: list[Palavra], c: Comando, ps: bool) -> None:
        """Busca que abriria o .env.keys sem citar o nome. Sem caminho, supõe a pasta atual, salvo quando filtra o texto do pipe."""
        flags = [p.texto for p in resto if p.texto.startswith("-")]
        if nome in BUSCA_PS:
            alvos = self.arquivos(nome, resto)
            if (any(p.dinamica and "$" in p.texto for p in alvos) or not (alvos or (c.recebe_de and c.recebe_de.entrega_texto))) and self.tem_chaves("."):
                self.e.chaves = True
            return
        recursiva = (nome in ("grep", "egrep", "fgrep") and any(re.fullmatch(r"-\w*[rR]\w*|--recursive|--dereference-recursive", f) for f in flags)) \
            or (nome == "rg" and any(re.fullmatch(r"-\w*(\.|uu)\w*|--hidden|--no-ignore", f) for f in flags))
        if not recursiva or any(CHAVES in f or f.startswith("--include") for f in flags):
            return
        alvos = [p.texto for p in resto if not p.texto.startswith("-") and not p.dinamica][1:] or ["."]
        if any(self.tem_chaves(a) for a in alvos):
            self.e.chaves = True

    def tem_chaves(self, alvo: str, recursiva: bool = False) -> bool:
        """A pasta tem o .env.keys, o curinga casa com ele ou, na busca recursiva, a raiz do projeto está dentro da pasta."""
        caminho = absoluto(alvo, self.pasta)
        pasta, base = os.path.split(caminho)
        if re.search(r"[*?\[]", base) and fnmatch.fnmatch(CHAVES, base) and any((Path(d) / CHAVES).exists() for d in glob.glob(pasta)):
            return True
        return any((Path(d) / CHAVES).exists() or (recursiva and RAIZ.is_relative_to(d) and (RAIZ / CHAVES).exists())
                   for d in (glob.glob(caminho) if "*" in pasta else [caminho]))

    @staticmethod
    def arquivos(nome: str, resto: list[Palavra]) -> list[Palavra]:
        """Os arquivos que um comando de leitura cita, sem opção e sem o texto procurado."""
        livres: list[Palavra] = []
        nomeados: list[Palavra] = []
        padrao, i = nome not in BUSCA, 0
        while i < len(resto):
            opcao, _, valor = resto[i].texto.partition(":")
            t = opcao.lower()
            if re.fullmatch(r"-(pat|patt|patte|patter|pattern|e|regexp|-regexp)", t):
                padrao, i = True, i + (not valor)
            elif re.fullmatch(r"-(pa|pat|path|l|li\w*|pspath)", t) and nome in LE_TEXTO | BUSCA_PS:
                if valor:
                    nomeados.append(Palavra(valor, resto[i].dinamica))
                elif i + 1 < len(resto):
                    nomeados.append(resto[i + 1])
                    i += 1
            elif re.fullmatch(r"-(total\w*|tail|head|first|last|context|enc\w*|readcount|delimiter)", t) and nome in LE_TEXTO | BUSCA_PS:
                i += not valor
            elif nome == "findstr" and re.fullmatch(r"/[a-z]+", t):
                padrao = padrao or t in ("/c", "/g")
            elif not t.startswith("-"):
                livres.append(resto[i])
            i += 1
        partes = [*nomeados, *(livres if padrao else livres[1:])]
        return [Palavra(x.strip(), p.dinamica) for p in partes for x in p.texto.split(",")]

    def alcance(self, nome: str, resto: list[Palavra], c: Comando, ps: bool) -> None:
        """Leitura que chega ao .env.keys por curinga ou pela lista de uma pasta. No Bash, * não casa com nome que começa com ponto."""
        textos = [p.texto for p in resto]
        if nome in LE_CONTEUDO:
            alvos = self.arquivos(nome, resto)
            if ps and any(re.search(r"[*?\[]", p.texto) and "$" not in p.texto and self.tem_chaves(p.texto) for p in alvos):
                self.e.chaves = True
            indireto = any(p.dinamica and ("$" in p.texto or "{}" in p.texto or not re.search(r"[*?\[{]", p.texto)) for p in alvos)
            if indireto or (ps and not alvos and nome in LE_TEXTO):
                self.e.le_indireto = True
        if nome == "find":
            fim = next((i for i, t in enumerate(textos) if t.startswith(("-", "(", "!"))), len(textos))
            filtros = [textos[i + 1] for i, t in enumerate(textos[:-1]) if t in ("-name", "-iname")]
            pastas, recursiva = textos[:fim], True
        elif ps and nome in LISTA_PS:
            filtros, livres, i = [], [], 0
            while i < len(textos):
                t = textos[i].lower()
                if re.match(r"-(fi\w*|inc\w*)$", t) and i + 1 < len(textos):
                    filtros += textos[i + 1].split(",")
                    i += 1
                elif re.match(r"-(dep\w*|exc\w*|er\w*|attr\w*)$", t):
                    i += 1
                elif not t.startswith("-"):
                    livres.append(textos[i])
                i += 1
            pastas, filtros = livres[:1], filtros + livres[1:]
            recursiva = any(re.match(r"-(r|s|rec\w*)$", t.lower()) for t in textos)
        elif nome in ("ls", "dir") and any(re.fullmatch(r"-\w*[aA]\w*|--all|--almost-all", t) for t in textos):
            filtros, recursiva = [], any(re.fullmatch(r"-\w*R\w*|--recursive", t) for t in textos)
            pastas = [t for t in textos if not t.startswith("-")]
        else:
            return
        if (not filtros or any(fnmatch.fnmatch(CHAVES, f.strip()) for f in filtros)) and any(self.tem_chaves(x, recursiva) for x in pastas or ["."]):
            self.e.lista_chaves = True

    def shell(self, nome: str, resto: list[Palavra], c: Comando) -> None:
        ps = nome in SHELLS_PS
        for i, p in enumerate(resto):
            t = p.texto.lower()
            if ps and re.fullmatch(r"-e(c|nc|ncodedcommand)?", t):
                self.e.incertos.append("comando codificado")
                return
            if (ps and t in ("-c", "-command")) or (not ps and re.fullmatch(r"-\w*c|/c|/k", t)):
                codigo = resto[i + 1:] if ps or nome == "cmd" else resto[i + 1:i + 2]
                if not codigo or any(x.dinamica for x in codigo):
                    self.e.incertos.append(f"{nome} com comando que só se conhece ao rodar")
                    return
                return self.texto(" ".join(x.texto for x in codigo), ps or nome == "cmd")
        if any(not p.texto.startswith("-") for p in resto) and not any(p.texto == "-s" for p in resto):
            return                  # roda um arquivo de script; o que ele gravar fora do passo é recusado no commit
        if c.corpo is not None:
            self.texto(c.corpo, ps)
        elif c.recebe_pipe or c.entradas:
            self.e.incertos.append(f"{nome} recebe o comando por outra saída")

    def interprete(self, nome: str, resto: list[Palavra], c: Comando, ps: bool) -> None:
        for i, p in enumerate(resto):
            t = p.texto
            if t == "-m" and nome.startswith("py"):
                return self.comando(Comando(resto[i + 1:], [], c.entradas, c.corpo, c.recebe_pipe), ps)
            if t in ("-c", "-e", "-p", "--eval", "--print", "eval", "-r") or re.fullmatch(r"-[a-zA-Z]*[ce]", t):
                if re.search(r"i", t) and nome in ("perl", "ruby"):
                    return [self.escreve(a) for a in resto[i + 2:]] and None
                codigo = resto[i + 1] if i + 1 < len(resto) else Palavra("", True)
                return self.codigo(nome, codigo.texto, codigo.dinamica)
            if nome in ("perl", "ruby") and re.match(r"-\w*i", t):
                return [self.escreve(a) for a in resto[i + 1:] if not a.texto.startswith("-")] and None
            if t != "-" and not t.startswith("-"):
                return self.cita(nome, resto[i + 1:])       # roda um arquivo de script; o que ele grava é conferido no commit
        if c.corpo is not None:
            return self.codigo(nome, c.corpo, False)
        if c.recebe_pipe or c.entradas:
            self.e.incertos.append(f"{nome} recebe o código por outra saída")
        return None

    def codigo(self, nome: str, texto: str, dinamico: bool) -> None:
        if CHAVES in texto:
            self.e.chaves = True
        for x in self.proibidos:
            if x in texto.lower():
                self.e.contornos.append(f"cita {x}, que o plano proíbe em comando (comandos_proibidos)")
        if dinamico or CODIGO_ESCREVE.search(texto):
            self.e.incertos.append(f"código embutido em {nome} que pode escrever; ponha num arquivo do passo")

    def git(self, resto: list[Palavra], c: Comando, ps: bool) -> None:
        i, pasta = 0, self.pasta
        while i < len(resto) and resto[i].texto.startswith("-"):
            t = resto[i].texto
            if "hookspath" in (t + (resto[i + 1].texto if i + 1 < len(resto) else "")).lower():
                self.e.contornos.append("core.hooksPath")
            if t == "-C" and i + 1 < len(resto):
                pasta = absoluto(resto[i + 1].texto, self.pasta)
            i += 2 if t in ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env") else 1
        if i >= len(resto):
            return
        sub, args = resto[i].texto, resto[i + 1:]
        if resto[i].dinamica:
            self.e.incertos.append("subcomando do git que só se conhece ao rodar")
        # o valor da mensagem é texto, não caminho nem opção
        limpos: list[Palavra] = []
        pula = False
        for p in args:
            if pula:
                pula = False
                continue
            if sub in ("commit", "tag", "merge", "notes", "stash") and re.match(r"--message=", p.texto):
                continue
            if sub in ("commit", "tag", "merge", "notes", "stash") and re.fullmatch(r"-[a-zA-Z]*m|--message|--author|--date|--trailer", p.texto):
                pula = True
                limpos.append(p)
                continue
            limpos.append(p)
        self.sensivel(limpos)
        textos = [p.texto for p in limpos]
        if "hookspath" in " ".join(textos).lower():
            self.e.contornos.append("core.hooksPath")
        if "--no-verify" in textos or any(re.match(r"--no-veri", t) for t in textos) or \
                (sub == "commit" and any(re.fullmatch(r"-[a-zA-Z]*n[a-zA-Z]*", t) and not re.match(r"-[a-zA-Z]*[mFCcSut].*n", t) for t in textos)):
            self.e.contornos.append("commit sem a trava (--no-verify ou -n)")
        if sub == "push" and any(t.startswith("--force") or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", t) or t.startswith("+") or t in ("--mirror", "--delete", "-d") for t in textos):
            self.e.contornos.append("push que reescreve ou apaga o histórico remoto")
        anterior, self.pasta = self.pasta, pasta
        livres = [p for p in limpos if not p.texto.startswith("-")]
        if sub == "checkout" and not any(t in ("-b", "-B", "--orphan") for t in textos):
            caminhos = limpos[textos.index("--") + 1:] if "--" in textos else [p for p in livres if (Path(absoluto(p.texto, pasta))).exists()]
            for p in caminhos:
                self.escreve(p, True)
        elif sub in ("restore", "rm", "mv"):
            if not (sub == "restore" and "--staged" in textos and "--worktree" not in textos):
                for p in livres:
                    self.escreve(p, True)
        elif sub in ("apply", "am", "clean") or (sub == "reset" and "--hard" in textos) or (sub == "stash" and textos[:1] and textos[0] in ("pop", "apply")):
            if not any(t in ("--check", "--stat", "-n", "--dry-run") for t in textos):
                self.e.incertos.append(f"git {sub} muda a pasta inteira")
        elif sub in ("config", "submodule", "update-index", "filter-branch", "worktree"):
            if sub != "config" and textos[:1] not in (["list"], ["status"]):
                self.e.incertos.append(f"git {sub}")
            elif any(t.lower().startswith(("alias.", "include.", "includeif.")) for t in textos):
                self.e.contornos.append("git config que cria atalho ou inclui configuração")
        for j, t in enumerate(textos):
            if t == "--output" and j + 1 < len(limpos):
                self.escreve(limpos[j + 1])
            elif t.startswith("--output="):
                self.escreve(Palavra(t.split("=", 1)[1], limpos[j].dinamica))
        self.pasta = anterior

    def unix(self, nome: str, resto: list[Palavra], ps: bool) -> None:
        textos = [p.texto for p in resto]
        livres: list[Palavra] = []
        pula = False
        for p in resto:
            if pula:
                pula = False
            elif p.texto in VALOR_NAO_E_ARQUIVO and nome in ("mkdir", "install", "truncate", "touch"):
                pula = True
            elif not p.texto.startswith("-"):
                livres.append(p)
        if nome in ("cd", "pushd"):
            if livres and livres[0].dinamica:
                self.e.incertos.append("cd para pasta que só se conhece ao rodar")
            elif livres:
                self.pasta = absoluto(livres[0].texto, self.pasta)
        elif nome == "eval":
            if any(p.dinamica for p in resto):
                self.e.incertos.append("eval de texto que só se conhece ao rodar")
            else:
                self.texto(" ".join(textos), ps)
        elif nome in TODOS_ESCRITOS:
            alvos = livres[1:] if nome in ("chmod", "chown", "chgrp") else livres
            for p in alvos:
                self.escreve(p, TODOS_ESCRITOS[nome])
            if not alvos and nome != "tee":
                self.e.incertos.append(f"{nome} sem alvo legível")
        elif nome in DESTINO_NO_FIM:
            alvo = next((resto[i + 1] for i, t in enumerate(textos[:-1]) if t in ("-t", "--target-directory")), livres[-1] if len(livres) > 1 else None)
            if alvo is None:
                self.e.incertos.append(f"{nome} sem destino legível")
            elif not alvo.dinamica and os.path.isdir(absoluto(alvo.texto, self.pasta)):
                for o in [p for p in livres if p is not alvo]:
                    self.escreve(Palavra(alvo.texto.rstrip("/") + "/" + os.path.basename(o.texto.rstrip("/")), o.dinamica), True)
            else:
                self.escreve(alvo, True)
        elif nome in ("sed", "gsed") and any(re.match(r"-[a-zA-Z]*i|--in-place", t) for t in textos):
            tem_script = any(t in ("-e", "-f", "--expression", "--file") for t in textos)
            for p in (livres if tem_script else livres[1:]) or [Palavra("", True)]:
                self.escreve(p)
        elif nome == "sort":
            for i, t in enumerate(textos[:-1]):
                if t in ("-o", "--output"):
                    self.escreve(resto[i + 1])
        elif nome in ("robocopy", "xcopy", "sponge"):
            self.escreve(([p for p in livres if not re.match(r"/\w", p.texto)] or [Palavra("", True)])[:2][-1], True)
        elif nome == "dd":
            for p in resto:
                if p.texto.startswith("of="):
                    self.escreve(Palavra(p.texto[3:], p.dinamica))
        elif nome in ("awk", "gawk", "mawk"):
            if any(">" in t or "system(" in t or "inplace" in t for t in textos):
                self.e.incertos.append("awk que escreve")
        elif nome == "find":
            if "-delete" in textos or any(t.startswith("-fprint") for t in textos):
                self.e.incertos.append("find que apaga ou grava")
            for i, t in enumerate(textos):
                if t in ("-exec", "-execdir", "-ok"):
                    self.comando(Comando([Palavra(p.texto, p.dinamica or "{}" in p.texto) for p in resto[i + 1:] if p.texto not in (";", "+")]), ps)
        elif nome == "xargs":
            inicio = next((i for i, t in enumerate(textos) if not t.startswith("-") and not t.isdigit() and t != "{}"), None)
            if inicio is not None:
                self.comando(Comando([*resto[inicio:], Palavra("", True)]), ps)
        elif nome in ("curl", "wget"):
            for i, t in enumerate(textos):
                if t in ("-o", "--output", "-O", "--output-document") and i + 1 < len(resto) and not (nome == "curl" and t == "-O"):
                    self.escreve(resto[i + 1])
            if (nome == "curl" and any(t in ("-O", "--remote-name", "-J") for t in textos)) or (nome == "wget" and "-O" not in textos and "--spider" not in textos):
                self.e.incertos.append(f"{nome} grava arquivo com o nome que o site der")
            metodo = next((textos[i + 1] for i, t in enumerate(textos[:-1]) if t in ("-X", "--request")), "GET")
            metodo = next((t[2:] for t in textos if re.fullmatch(r"-X[A-Z]+", t)), metodo)
            if metodo.upper() not in ("GET", "HEAD") or any(re.match(r"-d|--data|--json|-F$|--form|-T$|--upload-file|--post", t) for t in textos):
                self.e.externos.append(nome)
        elif nome in ("tar", "unzip", "7z", "gunzip", "gzip", "bunzip2"):
            if not any(re.match(r"-?t[a-z]*$|--list|-l$", t) for t in textos[:1]):
                self.e.incertos.append(f"{nome} grava ou extrai arquivos")
        elif nome in FORMATADORES:
            grava = {"ruff": any(t.startswith(("--fix", "--unsafe-fixes")) for t in textos) or (textos[:1] == ["format"] and "--check" not in textos),
                     "black": "--check" not in textos and "--diff" not in textos, "isort": "--check" not in textos and "--check-only" not in textos}
            if grava.get(nome, any(t in ("--fix", "--write", "-w", "-i", "--in-place") for t in textos)):
                for p in [p for p in livres if p.texto not in ("check", "format")] or [Palavra(".")]:
                    self.escreve(p, True)

    def powershell(self, nome: str, resto: list[Palavra]) -> None:
        nomeados: dict[str, Palavra] = {}
        livres: list[Palavra] = []
        i = 0
        while i < len(resto):
            t = resto[i].texto.lower()
            chave, _, valor = t.partition(":")
            if re.fullmatch(r"-[a-z]+", chave):
                completa = next((k for k in sorted(PS_CAMINHO | {"-method", "-body", "-infile", "-value", "-itemtype"}) if k.startswith(chave) and len(chave) > 2), chave)
                if valor:
                    nomeados[completa] = Palavra(resto[i].texto.partition(":")[2], resto[i].dinamica)
                elif t not in PS_LIGA and i + 1 < len(resto):
                    nomeados[completa] = resto[i + 1]
                    i += 1
            elif not re.fullmatch(r"/[a-z]", t):
                livres.append(resto[i])
            i += 1
        caminhos = [p for k, p in nomeados.items() if k in PS_CAMINHO]
        if nome == "set-location":
            alvo = (caminhos or livres or [Palavra("", True)])[0]
            if alvo.dinamica:
                self.e.incertos.append("cd para pasta que só se conhece ao rodar")
            else:
                self.pasta = absoluto(alvo.texto, self.pasta)
        elif nome in PS_ESCREVE:
            if nome == "new-item" and "-name" in nomeados and "-path" in nomeados:
                caminhos = [Palavra(nomeados["-path"].texto + "/" + nomeados["-name"].texto, nomeados["-path"].dinamica or nomeados["-name"].dinamica)]
            alvos = caminhos or livres[:1]
            for p in alvos:
                for parte in p.texto.split(","):
                    self.escreve(Palavra(parte.strip(), p.dinamica), nome in ("remove-item", "clear-item", "set-acl", "expand-archive"))
            if not alvos:
                self.e.incertos.append(f"{nome} sem alvo legível")
        elif nome in ("copy-item", "move-item", "rename-item"):
            origem = nomeados.get("-path") or nomeados.get("-literalpath") or (livres.pop(0) if livres else None)
            destino = nomeados.get("-destination") or (livres.pop(0) if livres else None)
            if nome != "copy-item":
                self.escreve(origem or Palavra("", True), True)
            if nome != "rename-item":
                if destino and origem and not destino.dinamica and os.path.isdir(absoluto(destino.texto, self.pasta)):
                    destino = Palavra(destino.texto.rstrip("/\\") + "/" + re.split(r"[\\/]", origem.texto)[-1], origem.dinamica)
                self.escreve(destino or Palavra("", True), True)
        elif nome in ("invoke-webrequest", "invoke-restmethod"):
            if "-outfile" in nomeados:
                self.escreve(nomeados["-outfile"])
            if nomeados.get("-method", Palavra("get")).texto.lower() not in ("get", "head") or "-body" in nomeados or "-infile" in nomeados:
                self.e.externos.append(nome)
        elif nome == "invoke-expression":
            if livres and not livres[0].dinamica:
                self.texto(livres[0].texto, True)
            else:
                self.e.incertos.append("Invoke-Expression de texto que só se conhece ao rodar")
        elif nome == "start-process":
            self.e.incertos.append("Start-Process abre outro programa fora da trava")
        elif nome == "new-object" and any(re.search(r"stream|writer|file|webclient|process", p.texto, re.I) for p in resto):
            self.e.incertos.append("objeto .NET que escreve")
        elif not PS_LE.match(nome):
            self.cita(nome, [*livres, *nomeados.values()])


# --------------------------------------------------------------------------- as duas travas


def relativo(caminho: str) -> str | None:
    """Caminho em relação à raiz, com /; None quando está fora do projeto."""
    try:
        r = os.path.relpath(caminho, RAIZ).replace("\\", "/")
    except ValueError:
        return None
    return None if r == ".." or r.startswith("../") else r


def dentro(rel: str, entrada: str, arvore: bool = False) -> bool:
    r, e = os.path.normcase(rel).replace("\\", "/"), os.path.normcase(entrada).replace("\\", "/").rstrip("/")
    return r == e or r.startswith(e + "/") or (arvore and (r == "." or e.startswith(r + "/")))


def bloqueia(trava: str, motivo: str) -> int:
    print(f"{trava}: {motivo}", file=sys.stderr)
    return 2


def efeitos(d: dict, plano: dict) -> Efeitos:
    ti, pasta = d.get("tool_input") or {}, d.get("cwd") or str(RAIZ)
    leitor = Leitor(pasta, plano.get("comandos_proibidos", []))
    if d.get("tool_name", "") in ("Bash", "PowerShell", "Monitor"):
        leitor.texto(ti.get("command") or "", d["tool_name"] == "PowerShell")
    elif d.get("tool_name", "") in ("Read", "Grep", "Glob"):
        leitor.sensivel([Palavra(str(ti.get(k) or ""), k == "glob" or (k == "pattern" and d["tool_name"] == "Glob"))
                         for k in ("file_path", "path", "glob", *(["pattern"] if d["tool_name"] == "Glob" else []))])
    else:
        alvo = ti.get("file_path") or ti.get("notebook_path")
        if alvo:
            leitor.escreve(Palavra(alvo))
    return leitor.e


MCP_LE = re.compile(r"^([a-z0-9]+[-_])??(get|list|search|read|fetch|find|describe|explore|validate|resolve|query)([-_]|$)", re.I)


def t2(d: dict, plano: dict) -> int:
    try:
        e = efeitos(d, plano)
    except Ilegivel as x:
        return bloqueia("T2", f"comando que não dá para ler com certeza ({x}); escreva de forma mais simples")
    if e.chaves or (e.lista_chaves and e.le_indireto):
        return bloqueia("T2", ".env.keys não se lê, não se busca e não se cita em comando; se o comando alcança a pasta dele, cite os arquivos pelo nome")
    if e.contornos:
        return bloqueia("T2", f"comando proibido: {'; '.join(dict.fromkeys(e.contornos))}")
    protegidos = [*PROTEGIDOS, *plano.get("protegidos_do_projeto", []), *([plano["plano"]] if plano.get("plano") else [])]
    for caminho, arvore, nome in [*((c, a, "") for c, a in e.escritas), *((c, False, n) for n, c in e.citados)]:
        rel = relativo(caminho)
        if rel is not None and any((re.fullmatch(r"[^/]+\.md|\.env\.keys", p) and rel.lower().endswith("/" + p.lower()) and p != "README.md")
                                   or dentro(rel.lower(), p.lower(), arvore) for p in protegidos):
            return bloqueia("T2", f"{rel} é protegido; só o Matheus muda" + (f" ({nome} não está entre os comandos de leitura conhecidos)" if nome else ""))
    return 0


def t1(d: dict, plano: dict) -> int:
    ativo = next(p for p in plano["passos"] if p["id"] == plano["passo_ativo"])
    nome = d.get("tool_name", "")
    try:
        e = efeitos(d, plano)
    except Ilegivel as x:
        return bloqueia("T1", f"comando que não dá para ler com certeza ({x}); escreva de forma mais simples")
    if nome.startswith("mcp__") and not MCP_LE.match(nome.split("__")[-1]):
        e.externos.append(nome)
    if not (e.escritas or e.incertos or e.externos):
        return 0
    if str((ativo.get("autorizacao") or {}).get("texto", "")).strip().lower() != "autorizo":
        return bloqueia("T1", f"passo {ativo['id']} sem o autorizo do Matheus no campo autorizacao; proponha com contexto e espere")
    if e.incertos:
        return bloqueia("T1", f"não dá para saber onde o comando escreve: {'; '.join(dict.fromkeys(e.incertos))}")
    ferramentas = ativo.get("ferramentas_permitidas", [])
    soltas = [x for x in e.externos if not any(fnmatch.fnmatch(x, f) for f in ferramentas)]
    if soltas:
        return bloqueia("T1", f"{', '.join(dict.fromkeys(soltas))} age fora do repositório e não está em ferramentas_permitidas do passo {ativo['id']}")
    permitidos = [*ativo["arquivos_permitidos"], *plano.get("sempre_editaveis", [])]
    fora = []
    for caminho, _ in e.escritas:
        rel = relativo(caminho)
        if rel is None or not any(dentro(rel, p) for p in permitidos):
            fora.append(rel or caminho)
    if fora:
        return bloqueia("T1", f"{', '.join(dict.fromkeys(fora))} fora dos arquivos permitidos do passo {ativo['id']}; peça aprovação")
    return 0


def carregar_plano() -> dict:
    return json.loads(Path(os.environ.get("PLANO_ATIVO") or RAIZ / "docs" / "plano-ativo.json").read_text(encoding="utf-8"))


def main() -> int:
    d = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    return {"t1": t1, "t2": t2}[sys.argv[1]](d, carregar_plano())


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as erro:       # trava com defeito bloqueia, nunca libera
        print(f"trava com defeito, tudo bloqueado até o Matheus corrigir: {type(erro).__name__}: {erro}", file=sys.stderr)
        sys.exit(2)
