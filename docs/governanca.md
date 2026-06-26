# Governança de Dados

## 1. LGPD (Lei Geral de Proteção de Dados - Lei 13.709/2018)

### Base Legal para Tratamento

| Finalidade | Base Legal | Art. LGPD |
|-----------|-----------|-----------|
| Assistência à saúde | Tutela da saúde (art. 7, VIII) | Art. 7º, VIII |
| Faturamento de convênios | Execução de contrato (art. 7, V) | Art. 7º, V |
| Pesquisa clínica anonimizada | Legítimo interesse (art. 10) | Art. 10 |
| Relatórios gerenciais | Legítimo interesse (art. 10) | Art. 10 |

### Dados Sensíveis Identificados

| Tipo de Dado | Classificação | Medida |
|-------------|---------------|--------|
| CPF | Sensível | Mascaramento parcial (***.345.***-**) |
| Nome completo | Pessoal | Pseudonimização para relatórios |
| Diagnóstico médico | Sensível | Controle de acesso restrito |
| CID (doença) | Sensível | Acesso apenas por equipe clínica |
| Telefone/E-mail | Pessoal | Mascaramento em consultas não autorizadas |
| Data de nascimento | Pessoal | Faixa etária em análises agregadas |

## 2. Segurança e Controle de Acesso

### Modelo RBAC (Role-Based Access Control)

| Perfil | Bronze | Silver | Gold | Descrição |
|--------|--------|--------|------|-----------|
| ADMIN | RW | RW | RW | Administração total |
| ENG_DADOS | RW | RW | RW | Engenheiros de dados |
| ANALISTA | R | R | R | Analistas de BI |
| MEDICO | - | R | R | Corpo clínico (apenas dados não sensíveis) |
| AUDITOR | R | R | R | Auditoria com anonimização |

### Políticas de Segurança

1. **Criptografia em repouso**: Dados na Bronze e Silver criptografados com AES-256
2. **Criptografia em trânsito**: Todas as conexões via TLS 1.3
3. **Mascaramento**: Dados sensíveis mascarados nas camadas Silver e Gold
4. **Auditoria**: Log de todas as operações de leitura e escrita
5. **Retenção**: Dados Bronze retidos por 5 anos; Silver e Gold por 2 anos

## 3. Catálogo de Dados

### Metadados Gerenciados

```
Tabela: fato_atendimento
  ├── Última atualização: 2024-01-15 14:30:00
  ├── Linhas: 487.234
  ├── Tamanho: 45 MB (Delta + Parquet + Snappy)
  ├── Dono: Engenharia de Dados
  ├── Frequência: Diária
  ├── SLA: D-1 até 08:00
  └── Tags: [gold, atendimento, saude, kpi]
```

### Data Lineage (Rastreabilidade)

Cada registro mantém lineage desde a origem até o consumo:

```
CSV (pacientes.csv) 
  → Bronze (data/bronze/paciente/) 
    → Silver (data/silver/paciente/) 
      → Gold (data/gold/dim_paciente/)
        → Dashboard (Power BI)
```

## 4. Quality Gates

| Gate | Camada | Frequência | Responsável |
|------|--------|-----------|-------------|
| Schema Validation | Bronze | Cada batch | Ingestão |
| Null Check | Silver | Cada batch | Silver Pipeline |
| Uniqueness | Silver | Cada batch | Silver Pipeline |
| Range Check | Silver | Cada batch | Silver Pipeline |
| Referential Integrity | Gold | Cada batch | Gold Pipeline |
| Freshness | Todas | Horária | Airflow SLA |
| Volume Anomaly | Todas | Diária | Monitoramento |

## 5. Políticas de Retenção

| Camada | Retenção | Ação Após Período |
|--------|----------|-------------------|
| Bronze | 5 anos | Archive para Cold Storage (S3 Glacier) |
| Silver | 2 anos | Delete |
| Gold | Indefinido | Manter (dados agregados) |
| Logs | 1 ano | Delete |
| Checkpoints | 30 dias | Delete |
