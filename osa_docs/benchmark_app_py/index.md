# Benchmark Application – Python Module

## Overview  
This module implements a self-contained FastAPI service that exercises a PostgreSQL database through an asynchronous connection pool.  
Its core capabilities are:

* Lifecycle management – an async context manager builds the shared pool on startup and disposes of it on shutdown, guaranteeing clean resource usage.  
* Database access support – a helper retrieves the pool from application state and raises a clear 503 error when the database is unavailable.  
* Baseline route – a lightweight “Hello World” handler establishes the absolute minimum overhead for request/response round-trips.  
* User retrieval – a parameterised endpoint fetches an individual user record and serialises it into a concise data object that carries identifiers, contact details, timestamps and age.  
* Age-group aggregation – a computation-heavy endpoint reads the complete user table, groups rows by age bracket, and returns per-group statistics such as count, minimum/maximum/average name length, total characters, representative e-mails and sample users.  The aggregated payload is wrapped with global counters and a processing timestamp.  
* Unified error handling – dedicated handlers transform both expected HTTP errors and unexpected exceptions into consistent JSON structures that include status code, path and UTC timestamp.

Typed data models are employed throughout to ensure strict validation and clear documentation of the JSON schema exchanged by the service.

## Purpose  
The module is designed to act as a realistic yet compact workload for performance evaluation. It mixes trivial I/O (the greeting route) with moderately complex database interactions (single-row look-ups and full-table aggregations), allowing engineers to:

1. Benchmark FastAPI request handling under varying loads.  
2. Measure the impact of asyncpg connection pooling on throughput and latency.  
3. Observe how the framework behaves while streaming large result sets, performing CPU-bound post-processing, and serialising structured responses.  
4. Reuse the provided lifecycle hooks and error handlers as reference implementations in their own projects.

In short, this module offers a ready-to-run micro-service that mirrors common web-application patterns and is therefore ideal for stress testing, comparative analysis or educational demonstrations.