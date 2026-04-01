# AGENTS.md — LiftIQ

## Project Overview
AI-assisted workout logging app for weight trainers.
Read /docs/prd.md for full product context.

## Docs to Read Before Writing Any Code
- /docs/tech-stack.md          — stack decisions and versions
- /docs/database-schema.md     — all table definitions
- /docs/api-endpoints.md       — all API contracts
- /docs/screen-architecture.md — all screens and navigation

## Stack (non-negotiable)
- Frontend: React Native + Expo SDK 52, Expo Router, TypeScript strict
- Backend: Python FastAPI, SQLAlchemy v2, Pydantic v2
- Database: PostgreSQL (self-hosted via Docker locally; managed PostgreSQL optional in production)
- State: Zustand (UI) + TanStack Query (server)
- Local storage: react-native-mmkv

## Hard Rules
- Never call Gemini directly — always use app/services/ai_service.py
- Never use AsyncStorage — always use react-native-mmkv
- Never create a users table — `user_id` comes from Supabase JWT (`sub`) and ownership is enforced in backend logic
- Register static FastAPI routes before dynamic /{id} routes
- All API routes prefixed with /api/v1/
- TypeScript strict mode — no implicit any
- All DB writes go through SQLAlchemy models, never raw SQL strings
- Supabase Auth is used exclusively for authentication. The database is fully decoupled and runs on a self-hosted PostgreSQL instance.

## Folder Structure
Follow exactly as defined in /docs/tech-stack.md Section 9.
Do not create files outside the defined structure.

## Code Style
- Python: snake_case, black formatting, type hints on all functions
- TypeScript: camelCase, no any, explicit return types on all functions
- No inline styles in React Native — use StyleSheet.create()

