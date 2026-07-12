# GraphQLPractice

A small Flask + Ariadne GraphQL project with a cleaner package structure.

## Project structure

- app.py - top-level entrypoint
- api/__init__.py - package exports
- api/graphql_app.py - Flask app factory and GraphQL endpoint setup
- api/models.py - SQLAlchemy models
- api/resolvers.py - GraphQL resolver functions
- api/schema.graphql - GraphQL schema

## Run locally

1. Activate the virtual environment
   ```bash
   cd GraphQLPractice
   ./.venv/bin/activate
   ```
2. Start the server
   ```bash
   python app.py
   ```
3. Open the GraphQL playground at
   ```text
   http://127.0.0.1:8080/graphql
   ```
