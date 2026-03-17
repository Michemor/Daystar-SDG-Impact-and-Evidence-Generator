# SDG Impact Dashboard - Backend

This is the Django backend for the Automated SDG Impact & Evidence Generator.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: This includes heavy ML libraries like torch and sentence-transformers.*

2. **Initialize Project**:
   Run the setup script to create the project structure and apply initial configurations:
   ```bash
   bash setup_project.sh
   ```

3. **Database**:
   By default, it uses SQLite. To use PostgreSQL, set `DATABASE_URL` in `.env`.

4. **Run Server**:
   ```bash
   python manage.py runserver
   ```

5. **Run Celery**:
   ```bash
   celery -A daystar_sdg worker --loglevel=info
   ```

## Apps

- **impact_tracker**: Core app managing Projects, Publications, and SDG Classifications.
- **services**: (Planned) Logic for AI classification and scraping.

## Key Models

- `Project` / `Publication` / `Activity`: The main impact entities.
- `SDG`: The 17 Goals.
- `SDGClassification`: The link between an entity and an SDG, with confidence scores and evidence.

