# Guia de Configuração Lakebase para Databricks Apps

## ✅ Método Recomendado: Lakebase como Recurso (app.yaml)

Esta é a **forma mais simples e segura** - não requer criação manual de secrets!

### Como Funciona

Quando você adiciona Lakebase como recurso no `app.yaml`, o Databricks automaticamente:

1. ✅ Injeta as variáveis de ambiente necessárias
2. ✅ Gerencia as permissões do Service Principal
3. ✅ Configura a conexão de forma segura

### Configuração no app.yaml

```yaml
command:
  - streamlit
  - run
  - app.py

resources:
  - name: support-ticketing-db
    lakebase:
      project: support-ticketing-system
      branch: production
      endpoint: primary
      database: databricks_postgres
```

### Variáveis de Ambiente Injetadas Automaticamente

Quando você usa `resources`, estas variáveis ficam disponíveis automaticamente:

- `PGHOST` - Hostname do endpoint Lakebase
- `PGDATABASE` - Nome do database (databricks_postgres)
- `PGUSER` - Username (Service Principal do app)
- `PGPORT` - Porta (5432)
- `DATABRICKS_CLIENT_ID` - Client ID do Service Principal

### Código Python (app.py)

```python
import os
import psycopg
from databricks.sdk import WorkspaceClient

def get_db_connection():
    w = WorkspaceClient()
    
    # Variáveis injetadas automaticamente pelo recurso Lakebase
    host = os.environ.get("PGHOST")
    database = os.environ.get("PGDATABASE")
    user = os.environ.get("PGUSER")
    port = os.environ.get("PGPORT", "5432")
    
    # Gerar token OAuth (válido por 1 hora)
    endpoint_name = "projects/support-ticketing-system/branches/production/endpoints/primary"
    token = w.postgres.generate_database_credential(endpoint=endpoint_name).token
    
    return psycopg.connect(
        host=host,
        dbname=database,
        user=user,
        port=port,
        password=token,
        sslmode="require"
    )
```

---

## ⚠️ Alternativa: Usando Databricks Secrets (Mais Complexo)

Se você **realmente precisar** usar secrets manualmente (não recomendado para este caso):

### Passo 1: Criar Secret Scope

```bash
# Via CLI
databricks secrets create-scope --scope lakebase-secrets
```

Ou via UI: **Settings → Secrets → Create Scope**

### Passo 2: Adicionar Secrets

```bash
# Hostname
databricks secrets put-secret --scope lakebase-secrets --key host --string-value "ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com"

# Database
databricks secrets put-secret --scope lakebase-secrets --key database --string-value "databricks_postgres"

# User (email do service principal)
databricks secrets put-secret --scope lakebase-secrets --key user --string-value "app-1v6vt5@service-principal.databricks.com"
```

### Passo 3: Configurar app.yaml

```yaml
command:
  - streamlit
  - run
  - app.py

env:
  - name: LAKEBASE_HOST
    valueFrom: "{{secrets/lakebase-secrets/host}}"
  - name: LAKEBASE_DATABASE
    valueFrom: "{{secrets/lakebase-secrets/database}}"
  - name: LAKEBASE_USER
    valueFrom: "{{secrets/lakebase-secrets/user}}"
```

### Passo 4: Código Python

```python
import os
import psycopg
from databricks.sdk import WorkspaceClient

def get_db_connection():
    w = WorkspaceClient()
    
    # Ler dos secrets
    host = os.environ.get("LAKEBASE_HOST")
    database = os.environ.get("LAKEBASE_DATABASE")
    user = os.environ.get("LAKEBASE_USER")
    
    # Ainda precisa gerar token OAuth
    endpoint_name = "projects/support-ticketing-system/branches/production/endpoints/primary"
    token = w.postgres.generate_database_credential(endpoint=endpoint_name).token
    
    return psycopg.connect(
        host=host,
        dbname=database,
        user=user,
        password=token,
        sslmode="require"
    )
```

---

## 🔍 Comparação das Abordagens

| Aspecto | Lakebase como Recurso | Secrets Manuais |
|---------|----------------------|------------------|
| **Simplicidade** | ✅ Muito simples | ⚠️ Requer múltiplos passos |
| **Segurança** | ✅ Gerenciado pelo Databricks | ✅ Seguro, mas manual |
| **Manutenção** | ✅ Zero manutenção | ⚠️ Atualizar secrets manualmente |
| **Permissões** | ✅ Automáticas | ⚠️ Configurar manualmente |
| **Recomendado?** | ✅ **SIM** | ❌ Só se necessário |

---

## 🚀 Deploy da Configuração Atual

O projeto **JÁ ESTÁ CONFIGURADO** com a abordagem recomendada (Lakebase como recurso).

### Para fazer deploy:

1. **Na UI do Databricks Apps**, clique em **"Deploy"**
2. Confirme o source path: `/Workspace/Users/thdf85@gmail.com/projeto-databricks`
3. Aguarde o deploy completar (~30 segundos)
4. Acesse a URL do app

### Verificar se funcionou:

```bash
# Ver status
databricks apps get support-ticketing --output JSON

# Ver logs
databricks apps logs support-ticketing
```

Procure por:
- ✅ `"status": "RUNNING"`
- ✅ `"Streamlit app in your browser"`
- ❌ Nenhum erro de conexão com Lakebase

---

## 🔧 Troubleshooting

### Erro: "PGHOST not found"

**Causa**: Lakebase não está configurado como recurso

**Solução**: Verificar se `app.yaml` tem a seção `resources` com Lakebase

### Erro: "permission denied for schema"

**Causa**: Service Principal não tem permissão no Lakebase

**Solução**: 
1. Verificar que o app foi deployed (não apenas rodando localmente)
2. O Service Principal deve criar o schema na primeira vez
3. Se o schema já existe e pertence a outro usuário, você precisa transferir ownership

### Erro: "token expired"

**Causa**: Token OAuth expira após 1 hora

**Solução**: O código já está configurado para gerar um novo token a cada conexão

### Erro: "cannot connect to Lakebase"

**Causa**: Endpoint pode estar em scale-to-zero

**Solução**: O endpoint acorda automaticamente em ~100ms. Implementar retry:

```python
import time

def get_db_connection_with_retry(max_retries=3):
    for attempt in range(max_retries):
        try:
            return get_db_connection()
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(0.5)
                continue
            raise
```

---

## 📝 Detalhes do Projeto

**Lakebase:**
- Projeto: `support-ticketing-system`
- Branch: `production`
- Endpoint: `primary`
- Database: `databricks_postgres`
- Host: `ep-billowing-shadow-d8fs5dsf.database.us-east-2.cloud.databricks.com`

**App:**
- Nome: `support-ticketing`
- Source: `/Workspace/Users/thdf85@gmail.com/projeto-databricks`
- URL: `https://support-ticketing-7474645770139217.aws.databricksapps.com`

**Tabelas:**
- `tickets` (ticket_id, title, status, created_by, created_at, description, priority, category)
- `ticket_messages` (message_id, ticket_id, message_text, author, created_at)

---

## ✅ Resumo

**Use a configuração atual (Lakebase como recurso) - já está pronta!**

1. ✅ Arquivo `app.yaml` configurado com `resources.lakebase`
2. ✅ Arquivo `app.py` usando as variáveis de ambiente automáticas
3. ✅ Não precisa criar secrets manualmente
4. ✅ Basta fazer deploy na UI do Databricks Apps

**Próximo passo: Clicar em "Deploy" na UI do app!**