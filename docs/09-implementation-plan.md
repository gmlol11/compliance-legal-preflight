# Implementation Plan

## Stage 0. Repository preparation

Goal: prepare project skeleton and documentation.

Tasks:

- create monorepo;
- add /docs;
- add backend/frontend folders;
- add docker-compose;
- add env examples;
- add README.

Done when:

- repository opens locally;
- docs are committed;
- backend/frontend folders exist.

## Stage 1. Backend skeleton

Goal: create FastAPI backend.

Tasks:

- FastAPI app;
- GET /health;
- config via env;
- SQLAlchemy;
- Alembic;
- PostgreSQL connection;
- base models;
- first migration.

Models:

- Project;
- Creative;
- CreativeFile;
- AnalysisJob.

Done when:

- docker compose starts backend + db;
- /health returns ok;
- migration applies successfully.

## Stage 2. Frontend skeleton

Goal: create React app.

Tasks:

- Vite + React + TypeScript;
- routing;
- base layout;
- pages:
  - checks list;
  - create check;
  - upload;
  - report placeholder.

Done when:

- frontend opens locally;
- navigation works;
- can see placeholder pages.

## Stage 3. Creative creation and upload

Goal: user can create creative and upload file.

Tasks:

- POST /creatives;
- GET /creatives;
- upload endpoint;
- local file storage;
- frontend form;
- file uploader;
- preview.

Done when:

- user creates creative;
- uploads image;
- sees preview.

## Stage 4. Mock analysis pipeline

Goal: implement analysis without real AI.

Tasks:

- POST /creatives/{id}/analyze;
- create AnalysisJob;
- mock extracted content;
- mock legal check results;
- mock risk assessment;
- mock report;
- report UI.

Done when:

- user clicks analyze;
- job completes;
- report appears.

## Stage 5. Real extraction pipeline

Goal: connect OCR/vision later behind interfaces.

Tasks:

- define Extractor interface;
- implement mock extractor;
- optionally implement real OCR;
- save ExtractedContent;
- show extracted text in UI.

Done when:

- system has replaceable extractor interface;
- no business logic depends directly on model provider.

## Stage 6. Rules engine

Goal: add structured legal rules.

Tasks:

- LegalRule model;
- seed starter rules;
- rule matching service;
- check execution service;
- LegalCheckResult model;
- UI checks table.

Done when:

- rules are stored;
- checks are generated from extracted content and context.

## Stage 7. Risk scoring

Goal: calculate risk/confidence.

Tasks:

- scoring service;
- risk factors;
- human review logic;
- tests for scoring.

Done when:

- same input produces predictable score;
- unit tests cover high-risk scenarios.

## Stage 8. Report generation

Goal: generate useful report.

Tasks:

- report JSON;
- report markdown;
- UI report page;
- recommendations panel;
- export markdown.

Done when:

- report is readable by account/creator/legal.

## Stage 9. Human review

Goal: add manual review.

Tasks:

- ReviewDecision model;
- endpoint;
- UI block;
- status changes;
- history.

Done when:

- reviewer can approve/reject/request changes.

## Stage 10. Integration hardening

Goal: prepare for demo.

Tasks:

- error states;
- loading states;
- tests;
- README;
- seed data;
- Docker smoke test.

Done when:

- clean local setup works by README.
