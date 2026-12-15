-- ============================================================================
-- File: oracle/run_all.sql (Master Oracle SQL*Plus / SQL Developer Script)
-- Project: Personal Expense Tracker and Budget Dashboard (Project No. 9)
-- ============================================================================

SET DEFINE OFF;
SET SERVEROUTPUT ON;
SET PAGESIZE 100;
SET LINESIZE 180;

PROMPT === Step 1: Creating Oracle Star-Schema Tables ===
@01_schema.sql

PROMPT === Step 2: Loading Cleaned Star-Schema Data ===
@02_load_data.sql

PROMPT === Step 3: Creating Reporting Views ===
@03_views.sql

PROMPT === Step 4: Executing 7 Business Queries ===
@04_queries.sql

PROMPT === Step 5: Compiling & Running PL/SQL Budget Check ===
@05_plsql_budget_check.sql
