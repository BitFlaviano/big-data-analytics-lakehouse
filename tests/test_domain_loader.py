# =============================================================================
# Testes Unitários - Domain Loader
# =============================================================================
# Testa o carregamento e parsing da configuração de domínio.
# =============================================================================

import pytest
from scripts.utils.domain_loader import (
    load_domain_config, get_entity_columns,
    get_dimension_names, get_fact_names, get_kpi_list
)


@pytest.fixture(scope="session")
def config():
    """Carrega a configuração de domínio uma vez para todos os testes."""
    return load_domain_config()


def test_config_loaded(config):
    """Verifica se a configuração foi carregada."""
    assert config is not None
    assert "domain" in config
    assert "entities" in config
    assert "dimensions" in config
    assert "facts" in config
    assert "kpis" in config


def test_domain_name(config):
    """Verifica se o nome do domínio está presente."""
    assert config["domain"]["name"] is not None
    assert len(config["domain"]["name"]) > 0


def test_entities_present(config):
    """Verifica se existem entidades definidas."""
    assert len(config["entities"]) > 0


def test_entity_columns(config):
    """Verifica se as entidades possuem atributos."""
    for entity_name, entity_data in config["entities"].items():
        assert "attributes" in entity_data
        assert len(entity_data["attributes"]) > 0


def test_entity_has_pk(config):
    """Verifica se cada entidade tem uma chave primária."""
    for entity_name, entity_data in config["entities"].items():
        attrs = entity_data["attributes"]
        has_pk = any(attr.get("pk") for attr in attrs)
        assert has_pk, f"Entidade {entity_name} não tem chave primária"


def test_dimensions(config):
    """Verifica se as dimensões estão configuradas."""
    dims = get_dimension_names(config)
    assert len(dims) > 0
    assert all("dim" in d.lower() for d in dims)


def test_facts(config):
    """Verifica se os fatos estão configurados."""
    facts = get_fact_names(config)
    assert len(facts) > 0
    assert all("fato" in f.lower() for f in facts)


def test_kpis(config):
    """Verifica se os KPIs estão configurados."""
    kpis = get_kpi_list(config)
    assert len(kpis) > 0


def test_facts_have_measures(config):
    """Verifica se os fatos possuem medidas."""
    for fact in config["facts"]:
        assert "measures" in fact
        assert len(fact["measures"]) > 0


def test_facts_have_dimensions(config):
    """Verifica se os fatos possuem dimensões associadas."""
    for fact in config["facts"]:
        assert "dimensions" in fact
        assert len(fact["dimensions"]) > 0


def test_quality_rules(config):
    """Verifica se existem regras de qualidade."""
    assert "quality" in config
    assert "rules" in config["quality"]
    assert len(config["quality"]["rules"]) > 0
