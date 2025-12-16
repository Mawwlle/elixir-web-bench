# Results

## Overview
This module centralises the data objects returned by the API. It defines the structures that encapsulate both simple query outcomes and the richer statistical payloads produced by the aggregation endpoint. By collecting these response-focused definitions in one place, the application keeps its business logic, HTTP handlers, and database interactions cleanly separated from result formatting concerns.

## Purpose
The primary goal of the Results module is to provide a single source of truth for every response shape emitted by the service. Housing the result classes here ensures:

* Consistent, reusable response schemas for all endpoints.
* A clear contract between the database layer and the FastAPI routes.
* Easier maintenance when response formats evolve, because changes are confined to this module.

In short, the module acts as the definitive representation layer for anything the application returns to its callers.