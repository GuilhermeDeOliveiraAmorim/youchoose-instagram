"""Gravação de YAML legível no git: texto de várias linhas em bloco literal."""
from pathlib import Path

import yaml


class _Dumper(yaml.SafeDumper):
    pass


_Dumper.add_representer(str, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", v, style="|" if "\n" in v else None))


def ler(caminho: Path):
    return (yaml.safe_load(caminho.read_text(encoding="utf-8")) or {}) if caminho.exists() else {}


def gravar(caminho: Path, cabecalho: str, dados):
    caminho.write_text(cabecalho + yaml.dump(dados, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=110),
                       encoding="utf-8")
