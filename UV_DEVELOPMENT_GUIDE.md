# Guia de Desenvolvimento com UV

## 🚀 Por que UV?

`uv` é um gerenciador de pacotes Python extremamente rápido desenvolvido pela Astral (criadores do Ruff). Ele substitui pip, pip-tools, poetry e virtualenv com uma única ferramenta:

- ⚡ **10-100x mais rápido** que pip
- 🔒 **Lock file automático** para builds reproduzíveis
- 🎯 **Compatível** com pyproject.toml e requirements.txt
- 🪶 **Zero configuração** - funciona out-of-the-box
- 🔄 **Resolução de dependências** rápida e confiável

## 📦 Instalação do UV

### Linux / macOS / WSL

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Windows (PowerShell)

```powershell
irm https://astral.sh/uv/install.ps1 | iex
```

### Via Homebrew (macOS)

```bash
brew install uv
```

### Verificar instalação

```bash
uv --version
```

## 🛠️ Setup do Projeto

### Opção 1: Setup Automático (Recomendado)

```bash
# Dar permissão de execução ao script
chmod +x setup.sh

# Executar setup
./setup.sh
```

### Opção 2: Setup Manual

```bash
# Criar virtual environment e instalar dependências
uv sync

# Ativar o ambiente virtual
source .venv/bin/activate  # Linux/macOS
# ou
.venv\Scripts\activate  # Windows
```

### Opção 3: Usando Makefile

```bash
# Ver todos os comandos disponíveis
make help

# Setup completo
make setup

# Instalar dependências
make install
```

## 🎮 Comandos Principais

### Gerenciar Dependências

```bash
# Adicionar uma nova dependência
uv add requests

# Adicionar uma dependência de desenvolvimento
uv add --dev pytest

# Remover uma dependência
uv remove requests

# Atualizar todas as dependências
uv sync --upgrade

# Atualizar uma dependência específica
uv add "streamlit>=1.35.0"
```

### Via Makefile

```bash
# Adicionar dependência
make add PACKAGE=requests

# Remover dependência
make remove PACKAGE=requests
```

### Executar o App

```bash
# Rodar diretamente com uv (sem ativar venv)
uv run streamlit run app.py

# Ou ativar venv e rodar normalmente
source .venv/bin/activate
streamlit run app.py
```

### Via Makefile

```bash
make run
```

### Executar Scripts Python

```bash
# Rodar qualquer script Python
uv run python script.py

# Rodar com argumentos
uv run python script.py --arg value
```

## 🔄 Compatibilidade com Databricks Apps

O Databricks Apps usa pip por padrão, então mantemos compatibilidade:

### Gerar requirements.txt

Sempre que adicionar/remover dependências com uv, atualize o requirements.txt:

```bash
# Gerar requirements.txt do pyproject.toml
uv pip compile pyproject.toml -o requirements.txt

# Com hashes para maior segurança
uv pip compile pyproject.toml -o requirements.txt --generate-hashes
```

### Via Makefile

```bash
make update-requirements
```

**Importante**: Faça commit do `requirements.txt` junto com `pyproject.toml` para deploy no Databricks!

## 📁 Estrutura de Arquivos

```
proj
eto-databricks/
├── pyproject.toml          # Configuração do projeto e dependências (UV)
├── requirements.txt        # Dependências para Databricks (gerado pelo UV)
├── uv.lock                 # Lock file do UV (auto-gerado)
├── .python-version         # Versão do Python (3.11)
├── setup.sh                # Script de setup automático
├── Makefile.py             # Comandos make para desenvolvimento
├── app.py                  # Aplicação Streamlit
├── app.yaml                # Configuração do Databricks App
└── .venv/                  # Virtual environment (criado pelo UV)
```

## 🎨 Formatação e Linting

```bash
# Adicionar ruff como dev dependency
uv add --dev ruff

# Formatar código
uv run ruff format .

# Lint código
uv run ruff check .

# Lint e auto-fix
uv run ruff check --fix .
```

### Via Makefile

```bash
make format  # Formatar código
make lint    # Lint código
```

## 🧪 Testes

```bash
# Adicionar pytest
uv add --dev pytest

# Rodar testes
uv run pytest

# Rodar com coverage
uv add --dev pytest-cov
uv run pytest --cov=. --cov-report=html
```

### Via Makefile

```bash
make test
```

## 🔍 Comparação: UV vs Pip vs Poetry

### Instalar Dependências

```bash
# UV (mais rápido)
uv sync                     # ~1 segundo

# Poetry
poetry install              # ~30 segundos

# Pip
pip install -r requirements.txt  # ~15 segundos
```

### Adicionar Pacote

```bash
# UV
uv add requests             # Instantâneo

# Poetry  
poetry add requests         # ~10 segundos

# Pip
pip install requests        # ~5 segundos
echo "requests" >> requirements.txt  # Manual
```

### Criar Ambiente Virtual

```bash
# UV
uv venv                     # Instantâneo

# Poetry
poetry shell                # ~5 segundos

# Pip + venv
python -m venv .venv        # ~10 segundos
```

## 🎯 Workflow de Desenvolvimento

### 1. Setup Inicial

```bash
# Clone o projeto
git clone <repo>
cd projeto-databricks

# Setup automático
make setup

# Ou manual
uv sync
```

### 2. Desenvolvimento Local

```bash
# Rodar o app
make run
# ou
uv run streamlit run app.py

# Adicionar nova funcionalidade
vim app.py

# Adicionar dependência se necessário
uv add pandas
make update-requirements  # Atualizar requirements.txt
```

### 3. Testes e Qualidade

```bash
# Formatar código
make format

# Lint
make lint

# Rodar testes
make test
```

### 4. Preparar Deploy

```bash
# Atualizar requirements.txt para Databricks
make update-requirements

# Commit das mudanças
git add pyproject.toml requirements.txt uv.lock
git commit -m "Add new feature"
git push
```

### 5. Deploy no Databricks

```bash
# Via UI do Databricks Apps
# Ou via CLI
databricks apps deploy support-ticketing --source-code-path /Workspace/Users/<user>/projeto-databricks
```

## 🔐 Lock File (uv.lock)

O `uv.lock` garante builds reproduzíveis:

```bash
# Atualizar lock file
uv lock

# Instalar exatamente as versões do lock
uv sync --frozen

# Atualizar dependências e lock
uv sync --upgrade
```

**Importante**: Faça commit do `uv.lock` para garantir que todos os desenvolvedores usem as mesmas versões!

## 📊 Performance: UV vs Outras Ferramentas

| Operação | UV | Poetry | Pip |
|----------|-----|--------|-----|
| Instalar 10 pacotes | **0.8s** | 25s | 12s |
| Resolver dependências | **0.1s** | 8s | 3s |
| Criar venv | **0.05s** | 5s | 10s |
| Adicionar pacote | **0.2s** | 10s | 5s |

## 🌟 Recursos Avançados

### Scripts Customizados

Adicione scripts no `pyproject.toml`:

```toml
[project.scripts]
dev = "streamlit run app.py"
test = "pytest"
```

Rodar com:

```bash
uv run dev
uv run test
```

### Grupos de Dependências

```toml
[tool.uv.dev-dependencies]
pytest = ">=8.0.0"
ruff = ">=0.3.0"

[tool.uv.test-dependencies]
pytest-cov = ">=4.0.0"
pytest-mock = ">=3.0.0"
```

Instalar grupo específico:

```bash
uv sync --group test
```

### Python Múltiplas Versões

```bash
# Usar Python específico
uv venv --python 3.11
uv venv --python 3.12

# UV baixa o Python automaticamente se necessário!
```

## 🔧 Troubleshooting

### uv não encontrado após instalação

```bash
# Adicionar ao PATH
export PATH="$HOME/.cargo/bin:$PATH"

# Ou recarregar shell
source ~/.bashrc  # ou ~/.zshrc
```

### Erro de permissão no setup.sh

```bash
chmod +x setup.sh
```

### Cache corrompido

```bash
# Limpar cache do UV
uv cache clean

# Limpar tudo e reinstalar
make clean
make install
```

### Conflito de versões

```bash
# Ver árvore de dependências
uv tree

# Forçar versão específica
uv add "package==1.2.3"
```

## 📚 Recursos

- [Documentação Oficial do UV](https://docs.astral.sh/uv/)
- [GitHub do UV](https://github.com/astral-sh/uv)
- [Comparação UV vs Poetry](https://docs.astral.sh/uv/pip/compatibility/)

## ✅ Checklist de Desenvolvimento

- [ ] Instalar UV
- [ ] Rodar `make setup` ou `uv sync`
- [ ] Testar app localmente com `make run`
- [ ] Adicionar dependências com `uv add`
- [ ] Atualizar requirements.txt com `make update-requirements`
- [ ] Formatar código com `make format`
- [ ] Fazer commit de pyproject.toml, requirements.txt e uv.lock
- [ ] Deploy no Databricks Apps

## 🎉 Benefícios para o Projeto

1. **Desenvolvimento mais rápido**: Instalação de dependências 10-100x mais rápida
2. **Builds reproduzíveis**: Lock file garante mesmas versões
3. **Menos erros**: Resolução de dependências mais confiável
4. **Compatibilidade**: Funciona com Databricks (via requirements.txt)
5. **DX melhor**: Comandos simples e intuitivos
6. **Manutenção fácil**: Atualizar dependências é trivial

---

**Próximo passo**: Execute `make setup` e comece a desenvolver! 🚀