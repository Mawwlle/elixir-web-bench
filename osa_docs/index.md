# Elixir Web Bench – Python Service

## Overview
This repository delivers a compact FastAPI application that talks to PostgreSQL through an asyncpg connection pool. It offers:

* a minimal “hello world” route for baseline latency checks,  
* an endpoint for retrieving individual users, and  
* an aggregation route that loads all users, groups them by age, and returns detailed statistics.

Lifecycle hooks initialise and shut down the shared database pool, while unified exception handlers return JSON-formatted error information.

## Purpose
The project provides a small yet representative workload for performance or load-testing scenarios. By combining trivial and moderately complex database operations behind HTTP endpoints, it serves as a ready-to-run benchmark or reference implementation when assessing FastAPI, asyncpg, or general web-service behaviour under stress.