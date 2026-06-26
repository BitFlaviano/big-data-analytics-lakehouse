# =============================================================================
# Carregador de Configuração de Domínio (DOMAIN LOADER)
# =============================================================================
# Lê o domain_config.yaml e disponibiliza todas as entidades, métricas,
# fontes e regras como objetos Python.
# =============================================================================

import yaml
import os
from pathlib import Path
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "domain_config.yaml"


def load_domain_config(path: str = None) -> Dict[str, Any]:
    """Carrega a configuração de domínio do arquivo YAML."""
    config_file = path or str(CONFIG_PATH)
    if not os.path.exists(config_file):
        raise FileNotFoundError(f"Arquivo de configuração não encontrado: {config_file}")

    with open(config_file, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    logger.info(f"Configuração carregada: {config['domain']['name']} - {config['domain']['display_name']}")
    return config


def get_entity_columns(config: Dict[str, Any], entity_name: str) -> list:
    """Retorna as colunas de uma entidade."""
    for entity in config["entities"].values():
        if entity["table"] == entity_name:
            return [(attr["name"], attr["type"], attr.get("pk", False), attr.get("fk", None))
                    for attr in entity["attributes"]]
    return []


def get_dimension_names(config: Dict[str, Any]) -> list:
    """Retorna lista de nomes de dimensões."""
    return [dim["name"] for dim in config["dimensions"]]


def get_fact_names(config: Dict[str, Any]) -> list:
    """Retorna lista de nomes de fatos."""
    return [fact["name"] for fact in config["facts"]]


def get_kpi_list(config: Dict[str, Any]) -> list:
    """Retorna lista de KPIs."""
    return [kpi["name"] for kpi in config["kpis"]]


if __name__ == "__main__":
    cfg = load_domain_config()
    print(f"Domínio: {cfg['domain']['display_name']}")
    print(f"Empresa: {cfg['domain']['context']['company']}")
    print(f"Dimensões: {get_dimension_names(cfg)}")
    print(f"Fatos: {get_fact_names(cfg)}")
    print(f"KPIs: {get_kpi_list(cfg)}")
