
# HelpDesk TI - Microsserviços

**Aluno:** Joas Miguel Costa Silva  
**Matrícula:** 01780670  
**Disciplina:** Arquitetura de Software  
**Professor:** Filipe Cavalcante

**Vídeo de apresentação:** link a adicionar após a gravação.

## Sobre o projeto

O objetivo deste trabalho foi transformar o sistema HelpDesk TI, que inicialmente utilizava uma arquitetura monolítica, em uma arquitetura de microsserviços.

A proposta foi separar as responsabilidades do sistema, mantendo as funcionalidades existentes e melhorando a organização do código, a segurança e a independência dos serviços.

Projeto original:
https://github.com/prof-filipecavalcante/helpdesk-ti

## Arquitetura

```mermaid
flowchart TD
    A[Interface HelpDesk TI] --> B[API Gateway]
    B --> C[Usuarios]
    B --> D[Inventario]
    B --> E[Chamados]
    D -->|HTTP e JWT| C
    E -->|HTTP e JWT| C
    E -->|HTTP e JWT| D
    C --> F[(usuarios.db)]
    D --> G[(inventario.db)]
    E --> H[(chamados.db)]
    E --> I[Notificacoes]
```

## Microsserviços

### Usuários

Responsável pelo cadastro de usuários, login, autenticação JWT e controle de permissões.

Banco de dados: usuarios.db.

### Inventário

Responsável pelo cadastro e consulta dos equipamentos utilizados nos chamados.

Banco de dados: inventario.db.

### Chamados

Responsável pela abertura, atribuição, resolução, comentários e gerenciamento dos chamados.

Também mantém as notificações e os prazos de atendimento.

Banco de dados: chamados.db.

### API Gateway

Responsável por receber as solicitações da interface e encaminhar cada uma para o serviço correto.

O acesso ao sistema acontece pela porta 8000.

## Tecnologias utilizadas

- Python
- FastAPI
- SQLAlchemy
- SQLite
- HTTPX
- JWT
- Docker
- Docker Compose
- HTML
- CSS
- JavaScript
- Pytest
- Git e GitHub

## Como executar

É necessário ter o Docker Desktop instalado e funcionando.

Clone este repositório e abra a pasta do projeto.

Crie o arquivo .env a partir do arquivo .env.example:

```powershell
Copy-Item .env.example .env
```

Gere uma chave JWT:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Coloque a chave gerada no campo JWT_SEGREDO do arquivo .env.

Nunca envie o arquivo .env para o GitHub.

Inicie os containers:

```bash
docker compose up --build -d
```

Confira os containers:

```bash
docker compose ps
```

Acesse o sistema:

http://localhost:8000

## Contas de exemplo

| Email | Perfil |
|---|---|
| admin@empresa.com | Administrador |
| carla@empresa.com | Técnico |
| ana@empresa.com | Solicitante |

Senha de exemplo: Helpdesk2026

Essas contas são destinadas apenas ao ambiente de demonstração.

## Segurança

O sistema utiliza autenticação JWT e verifica as permissões de cada usuário.

Os solicitantes não podem acessar chamados de outros usuários nem realizar operações administrativas.

O token é repassado nas chamadas entre os serviços.

Cada serviço utiliza seu próprio banco de dados.

Somente o Gateway possui uma porta publicada no computador.

## Tratamento de falhas

A comunicação entre os serviços utiliza HTTP com limite de tempo para evitar que uma solicitação fique travada.

Quando um serviço fica indisponível, o sistema apresenta uma mensagem de erro.

Para simular a falha do Inventário:

```bash
docker compose stop inventario
```

Para iniciar novamente:

```bash
docker compose start inventario
```

A interface continua exibindo os chamados mesmo quando o Inventário está indisponível.

## Melhorias na interface

Além da separação dos serviços, a interface recebeu algumas melhorias:

- Menu lateral de navegação.
- Painel de atendimento reorganizado.
- Indicadores com cores diferentes.
- Formulários modernizados.
- Melhor organização da tabela de chamados.
- Layout adaptável a diferentes telas.

## Testes

Foram adicionados testes de integração para verificar:

- Funcionamento do Gateway.
- Login e autenticação.
- Tokens inválidos.
- Permissões de usuários.
- Consulta de equipamentos.
- Abertura e resolução de chamados.
- Privacidade dos chamados.

Com os containers em execução, instale as dependências de desenvolvimento:

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
```

Execute os testes:

```bash
python -m pytest testes_integracao -v
```

## Decisões do projeto

A utilização do SQLite permite manter os bancos separados sem aumentar muito a complexidade do projeto.

A comunicação HTTP foi escolhida por ser simples de implementar e testar.

O Docker Compose facilita a inicialização de todos os serviços com um único comando.

As notificações foram mantidas dentro do serviço de Chamados nesta versão.

## Conclusão

A arquitetura de microsserviços permitiu separar as responsabilidades do sistema e organizar melhor cada módulo.

Uma das principais vantagens dessa arquitetura é a possibilidade de manter e atualizar os serviços separadamente.

Por outro lado, é necessário ter mais cuidado com a comunicação pela rede, a autenticação e o tratamento de falhas entre os serviços.
