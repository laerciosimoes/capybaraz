-- Runs as POSTGRES_USER (biohacking) on first startup.
-- Grant CREATEDB so subsequent CREATE DATABASE statements succeed.
ALTER USER biohacking CREATEDB;

-- One database per microservice
-- CREATE DATABASE biohacking_auth;
CREATE DATABASE biohacking_health;
CREATE DATABASE biohacking_finance;
CREATE DATABASE biohacking_lifestyle;
CREATE DATABASE biohacking_clinical;
CREATE DATABASE biohacking_documents;
CREATE DATABASE biohacking_provider;
CREATE DATABASE biohacking_conversation;
CREATE DATABASE biohacking_agents;
CREATE DATABASE biohacking_capybaraz;
CREATE DATABASE biohacking_events;

-- FHIR-First EHR Ingestion Pipeline (spec 003)
CREATE DATABASE biohacking_ehr;
CREATE DATABASE biohacking_ingestion;
CREATE DATABASE biohacking_nlp;
CREATE DATABASE biohacking_consent;
CREATE DATABASE biohacking_audit;
CREATE DATABASE biohacking_orchestrator;
