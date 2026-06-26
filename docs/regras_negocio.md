# Regras de Negócio

## Domínio: Saúde - Vitalis Saúde S.A.

### 1. Regras de Cadastro

| Regra | Descrição | Severidade |
|-------|-----------|------------|
| RN001 | CPF do paciente deve ser único no sistema | Error |
| RN002 | Nome do paciente é obrigatório | Error |
| RN003 | CRM do médico deve ser único | Error |
| RN004 | Data de nascimento deve ser anterior à data atual | Error |
| RN005 | Paciente deve ter no mínimo 0 anos e no máximo 120 anos | Warn |
| RN006 | E-mail deve conter "@" quando informado | Warn |

### 2. Regras de Atendimento

| Regra | Descrição | Severidade |
|-------|-----------|------------|
| RN010 | Todo atendimento deve ter um paciente associado | Error |
| RN011 | Todo atendimento deve ter um médico responsável | Error |
| RN012 | Data do atendimento não pode ser futura | Error |
| RN013 | Custo do atendimento deve ser maior ou igual a zero | Warn |
| RN014 | Receita do atendimento deve ser maior ou igual a zero | Warn |
| RN015 | Satisfação do paciente deve estar entre 0 e 100 | Error |
| RN016 | Duração do atendimento deve ser positiva | Warn |
| RN017 | Tipo de atendimento deve ser: consulta, exame, procedimento ou urgencia | Error |
| RN018 | Margem de lucro é calculada como (receita - custo) / receita * 100 | Calculado |
| RN019 | Lucro é calculado como receita - custo | Calculado |

### 3. Regras de Internação

| Regra | Descrição | Severidade |
|-------|-----------|------------|
| RN020 | Toda internação deve ter paciente e médico responsável | Error |
| RN021 | Data de saída deve ser posterior ou igual à data de entrada | Error |
| RN022 | Dias de internação é calculado como data_saida - data_entrada | Calculado |
| RN023 | CID principal deve existir na tabela de referência | Warn |
| RN024 | Tempo máximo de internação: 365 dias | Warn |

### 4. Regras de Convênio

| Regra | Descrição | Severidade |
|-------|-----------|------------|
| RN030 | Tipo de convênio deve ser Privado, Público ou Particular | Error |
| RN031 | Desconto percentual deve estar entre 0 e 100 | Error |

### 5. Regras Financeiras

| Regra | Descrição | Severidade |
|-------|-----------|------------|
| RN040 | Valor do desconto não pode exceder o valor bruto | Error |
| RN041 | Status do lançamento: pago, pendente ou cancelado | Error |
| RN042 | Receita líquida = receita bruta - descontos | Calculado |

### 6. Regras de Qualidade (DQ)

| Regra | Descrição | Ação |
|-------|-----------|------|
| DQ001 | Rejeitar registros com chave primária nula | Rejeitar |
| DQ002 | Rejeitar registros duplicados (manter primeiro) | Deduplicar |
| DQ003 | Substituir strings nulas por "NAO INFORMADO" | Corrigir |
| DQ004 | Substituir valores numéricos nulos por 0 | Corrigir |
| DQ005 | Padronizar strings para lowercase sem espaços extras | Transformar |
| DQ006 | Registrar todas as falhas de qualidade em log de auditoria | Auditar |

### 7. Regras de Carga

| Regra | Descrição |
|-------|-----------|
| LC001 | Bronze: carga incremental (append), nunca alterar dados existentes |
| LC002 | Silver: carga full (overwrite) a cada execução do pipeline |
| LC003 | Gold: carga full (overwrite) a cada execução do modelo dimensional |
| LC004 | Particionamento: Bronze e Silver por ano/mês |
| LC005 | Manter histórico de 7 versões no Delta Lake (otimizável) |

### 8. Glossário de Termos

| Termo | Definição |
|-------|-----------|
| Paciente | Pessoa física atendida pelos serviços de saúde |
| Médico | Profissional de saúde habilitado para realizar atendimentos |
| Atendimento | Evento de prestação de serviço de saúde (consulta, exame, etc.) |
| Internação | Permanência do paciente em leito hospitalar |
| Convênio | Plano de saúde ou entidade pagadora |
| CID | Classificação Internacional de Doenças (OMS) |
| NPS | Net Promoter Score (métrica de satisfação) |
| Taxa de Ocupação | Percentual de leitos ocupados em determinado período |
| Ticket Médio | Valor médio de receita por atendimento |
| Readmissão | Nova internação em até 30 dias após a alta |
