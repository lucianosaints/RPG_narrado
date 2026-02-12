# RPG Narrado

Plataforma de RPG Solo com Narrador IA, suportando múltiplos sistemas (D&D, Cyberpunk, GURPS) e combate tático visual.

## 🚀 Tecnologias Utilizadas

### Backend
- **Python 3.10+**
- **Django 5.2.9** & **Django Rest Framework**
- **SQLite** (Banco de dados padrão)
- **python-dotenv** (Gerenciamento de variáveis de ambiente)
- **CORS Headers** (Integração Frontend-Backend)

### Frontend
- **React 18** (via Vite)
- **TypeScript**
- **TailwindCSS** (Estilização)
- **Axios** (Requisições HTTP)
- **Lucide React** (Ícones)
- **React Markdown** (Renderização de texto rico)

## 📋 Pré-requisitos

- Node.js (v16+)
- Python (v3.10+)
- Git

## 🛠️ Instalação e Configuração

### 1. Backend (Django)

```bash
# Navegue até a pasta raiz
cd rpg_backend

# (Opcional) Crie e ative um ambiente virtual
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
# Caso não tenha o arquivo, instale manualmente:
# pip install django djangorestframework django-cors-headers python-dotenv requests

# Realize as migrações do banco de dados
python manage.py migrate

# Inicie o servidor
python manage.py runserver
```

### 2. Frontend (React)

```bash
# Em um novo terminal, navegue até a pasta do frontend
cd rpg-frontend

# Instale as dependências
npm install

# Inicie o servidor de desenvolvimento
npm run dev
```

O frontend estará rodando em `http://localhost:5173` e o backend em `http://127.0.0.1:8000`.

## 📚 Funcionalidades

- **Criação de Personagens**: Fichas adaptáveis para diferentes sistemas.
- **Narrador IA**: Mestre de jogo inteligente que responde às ações do jogador.
- **Sistema de Combate**: Interface visual para gerenciar combates, iniciativa e HP.
- **Histórico de Aventura**: Registro de todas as interações e eventos.

## 📄 Licença

Este projeto está sob a licença MIT.
