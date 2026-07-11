# AI First CRM HCP

A full-stack AI-enabled CRM application for managing Healthcare Professional (HCP) engagement workflows. The system supports HCP profile management, interaction logging, follow-up tracking, and AI-assisted CRM recommendations using LangGraph and Groq.

## Overview

AI First CRM HCP is designed to help users manage HCP relationships and record field interactions efficiently. The application combines a structured CRM interface with an AI assistant that can summarize HCP context, recommend next actions, and assist with logging interaction details from natural language input.

## Core Features

- HCP profile management
- HCP search and filtering
- Interaction logging
- Interaction create, read, update, and delete APIs
- Follow-up task tracking
- AI-assisted interaction logging
- AI-generated CRM summaries
- Next-best-action recommendations
- LangGraph workflow execution
- PostgreSQL-backed persistence
- Responsive React interface
- Backend validation and structured logging

## Technology Stack

### Frontend

- React
- Redux Toolkit
- Vite
- Google Inter Font

### Backend

- FastAPI
- LangGraph
- Groq SDK
- Groq model: `gemma2-9b-it`
- SQLAlchemy
- Pydantic

### Database

- PostgreSQL
- Docker

## Project Structure

```text
AI-First-CRM-HCP/
  backend/
    app/
      ai/
        graph.py
        tools.py
      api/
        routes.py
      core/
        config.py
        logging.py
      db/
        session.py
      models/
        crm.py
      repositories/
        crm_repository.py
      schemas/
        crm.py
      services/
        seed.py
      main.py
    requirements.txt

  frontend/
    src/
      app/
        store.js
      features/
        assistant/
          assistantSlice.js
        crm/
          crmSlice.js
      services/
        api.js
      App.jsx
      main.jsx
      styles.css
    package.json
    package-lock.json

  .env.example
  .gitignore
