import asyncpg
import statistics
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel


DATABASE_URL = (
    "postgresql://benchmark_user:benchmark_pass@localhost:5432/benchmark_prod"
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("benchmark_app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle application-wide startup and shutdown duties by opening and later
    closing a shared asyncpg connection pool.
    
    WHY: Creating the pool once and keeping it in `app.state` lets every request
    reuse existing PostgreSQL connections, removing the cost of hand-shaking on
    each call and preventing resource leaks when the service terminates.
    
    This coroutine is designed to be assigned to `FastAPI.lifespan`; it runs
    exactly once at process start, yields control so the server can accept
    traffic, and then performs clean-up right before the event loop stops.
    
    Args:
        app (FastAPI): The application instance whose `state` attribute will be
            populated with `pool`, an `asyncpg.Pool` ready for use by routes,
            dependencies, or background tasks.
    
    Yields:
        None: Control is yielded back to FastAPI after the pool has been created,
        signalling that the server can begin handling incoming requests.
    
    Raises:
        Exception: Propagates any error that occurs while establishing the
        connection pool so that the server fails fast instead of running without
        database access.
    """
    logger.info("Starting up application...")

    try:
        app.state.pool = await asyncpg.create_pool(
            DATABASE_URL,
            min_size=5,
            max_size=20,
            command_timeout=60,
        )
        logger.info("Database pool created successfully")
        yield
    except Exception as e:
        logger.exception(f"Database connection failed: {e}")
        raise
    finally:
        if hasattr(app.state, "pool") and app.state.pool:
            await app.state.pool.close()
            logger.info("Database pool closed successfully")
        logger.info("Application shutdown complete")


app = FastAPI(lifespan=lifespan)


class UserModel(BaseModel):
    """
    <triple_quotes>
        Represents an application user and encapsulates the core account information persisted for that user.
    
        Attributes:
        - id: Unique identifier assigned to each user record.
        - name: The user’s full name.
        - email: Contact e-mail address associated with the account.
        - age: The user’s age.
        - inserted_at: Timestamp marking when the record was first created.
        - updated_at: Timestamp of the most recent modification to the record.
        <triple_quotes>
    """

    id: int
    name: str
    email: str
    age: int | None = None
    inserted_at: datetime | None = None
    updated_at: datetime | None = None


class AggregationGroup(BaseModel):
    """
    Aggregates and stores statistical information about a collection of users
        belonging to the same age bracket.
    
        Attributes:
            age_group: The age bracket shared by all users in the group (e.g., '18-24').
            user_count: Total number of users included in the aggregation.
            avg_name_length: Average length, in characters, of the users’ names.
            min_name_length: Length of the shortest user name in the group.
            max_name_length: Length of the longest user name in the group.
            total_name_characters: Sum of all characters across every user’s name; used
                to derive average and other length-based metrics.
            emails: A set or list of the users’ e-mail addresses, useful for quick
                look-ups or notifications.
            users_sample: A representative subset of user objects kept for inspection
                or debugging purposes.
    """

    age_group: int
    user_count: int
    avg_name_length: float
    min_name_length: int
    max_name_length: int
    total_name_characters: int
    emails: list[str]
    users_sample: list[str]


class AggregationResponse(BaseModel):
    """
    <triple_quotes>
        Represents the outcome of an offline age–group aggregation job, bundling together the computed results, related counters, and the time at which the job finished.
    
        Attributes:
            aggregation_result: Holds the final aggregation output, typically a dictionary keyed by age–group with the corresponding calculated statistics as values.
            total_users_processed: The total count of user records that were read and included in the aggregation run.
            total_age_groups: The number of distinct age groups that appear in `aggregation_result`.
            processed_at: Datetime value indicating when the aggregation finished; useful for cache invalidation or chronological ordering of multiple runs.
        <triple_quotes>
    """

    aggregation_result: list[AggregationGroup]
    total_users_processed: int
    total_age_groups: int
    processed_at: datetime


async def get_db_pool(request: Request) -> asyncpg.Pool:
    """
    Fetch the shared asyncpg connection pool that was attached to the FastAPI
    application during start-up.
    
    A single, long-lived pool avoids the overhead of opening a new TCP
    connection for every request and provides efficient concurrency by
    handing out lightweight connections on demand. Endpoints that perform
    database work depend on this pool; therefore, when it is missing the
    service considers the database layer unhealthy and responds with *503
    Service Unavailable* so that clients or load-balancers can react
    appropriately.
    
    Args:
        request (fastapi.Request): The current incoming HTTP request whose
            ``app.state`` container is probed for the pre-initialised
            connection pool.
    
    Returns:
        asyncpg.Pool: The reusable pool that supplies connections for all
        database interactions in the application lifecycle.
    
    Raises:
        fastapi.HTTPException: Raised with status code 503 when the pool is
        absent, indicating that the backend database cannot be reached.
    """
    pool = getattr(request.app.state, "pool", None)

    if pool is None:
        logger.error("Database connection pool is unavailable")
        raise HTTPException(
            status_code=503, detail="Database connection pool unavailable"
        )

    return pool


@app.get("/hello")
async def hello_world() -> str:
    """
    Return a fixed “hello world” string for the /hello endpoint.
    
    This asynchronous handler is intentionally minimal: by emitting a constant,
    zero-cost payload it provides a rapid health probe and a baseline latency
    measurement that is unaffected by database access or business logic.
    
    Why: Isolating framework and network overhead allows observers to confirm the
    service is alive and to establish reference timings before invoking more
    complex routes.
    
    Args:
        None
    
    Returns:
        str: The literal text "hello world".
    """
    return "hello world"


@app.get("/user/{user_id}", response_model=UserModel)
async def get_user(
    user_id: int, pool: asyncpg.Pool = Depends(get_db_pool)
) -> UserModel:
    """
    Retrieve a single user record from the database and expose it as a Pydantic model.
    
    The endpoint isolates the most common read-pattern—fetching one row by primary key—so that clients (or benchmarks) can observe straightforward database access without confounding logic.
    
    Args:
        user_id (int): Identifier of the user to be fetched, supplied via the path parameter.
        pool (asyncpg.Pool, optional): Shared asyncpg connection pool injected by FastAPI; provided automatically by the dependency system.
    
    Returns:
        UserModel: Populated with the selected user’s columns if the record is found.
    
    Raises:
        HTTPException:
            404 – when no user exists for the given ID.
            500 – for any database-level or unexpected server error.
    """
    try:
        async with pool.acquire() as connection:
            query = """
                SELECT id, name, email, age, inserted_at, updated_at
                FROM users
                WHERE id = $1
            """
            user = await connection.fetchrow(query, user_id)

            if not user:
                raise HTTPException(status_code=404, detail="User not found")

            return UserModel(**dict(user))

    except asyncpg.PostgresError as e:
        logger.exception("Database error while fetching user")
        raise HTTPException(status_code=500, detail=f"Database error: {e}")
    except Exception as e:
        logger.exception("Unexpected error while fetching user")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")


@app.get("/aggregation", response_model=AggregationResponse)
async def complex_aggregation(
    pool: asyncpg.Pool = Depends(get_db_pool),
) -> AggregationResponse:
    """
    Compute per-age statistics for every user in the database and return them as a single summary object.
    
    Instead of delegating the heavy lifting to SQL, the endpoint purposefully pulls the entire user table into Python, groups rows by age and calculates several metrics (population size, name-length figures, etc.) per cohort. Performing the aggregation inside the application layer gives the route a meaningful amount of CPU and memory work, providing a realistic, non-trivial workload for clients to hit while still delivering useful information.
    
    Processing outline:
    1. Acquire a connection from the shared asyncpg pool.
    2. Fetch id, name, email and age for all users.
    3. Build an in-memory map keyed by age and collect auxiliary data (name lengths, emails, sample names).
    4. For each age construct an AggregationGroup with:
       • user_count  
       • average / minimum / maximum name length  
       • total characters across all names  
       • list of emails belonging to the cohort  
       • up to five example user names
    5. Sort the groups by age and pack them into an AggregationResponse together with global counters and a UTC timestamp.
    6. Translate any database or processing failure into a 500-level HTTPException so callers always receive a consistent JSON error.
    
    Args:
        pool (asyncpg.Pool): Dependency-injected connection pool used to execute the SELECT query.
    
    Returns:
        AggregationResponse: Object containing
            • aggregation_result – list of AggregationGroup instances, one per age  
            • total_users_processed – total number of users read from the database  
            • total_age_groups – number of distinct ages encountered  
            • processed_at – UTC datetime when the aggregation was produced
    
    Raises:
        HTTPException: If a Postgres or general processing error occurs, with status code 500.
    """
    try:
        async with pool.acquire() as connection:
            query = "SELECT id, name, email, age FROM users"
            users = await connection.fetch(query)

        if not users:
            return AggregationResponse(
                aggregation_result=[],
                total_users_processed=0,
                total_age_groups=0,
                processed_at=datetime.utcnow(),
            )

        users_list = [dict(u) for u in users]
        age_groups: dict[int, dict[str, Any]] = {}

        for user in users_list:
            age = user["age"] or 0
            age_groups.setdefault(age, {"users": [], "name_lengths": [], "emails": []})
            age_groups[age]["users"].append(user)
            age_groups[age]["name_lengths"].append(len(user["name"]))
            age_groups[age]["emails"].append(user["email"])

        result = []
        for age, data in age_groups.items():
            name_lengths = data["name_lengths"]
            users_in_group = data["users"]

            result.append(
                AggregationGroup(
                    age_group=age,
                    user_count=len(users_in_group),
                    avg_name_length=statistics.mean(name_lengths)
                    if name_lengths
                    else 0.0,
                    min_name_length=min(name_lengths) if name_lengths else 0,
                    max_name_length=max(name_lengths) if name_lengths else 0,
                    total_name_characters=sum(name_lengths),
                    emails=data["emails"],
                    users_sample=[u["name"] for u in users_in_group[:5]],
                )
            )

        result.sort(key=lambda x: x.age_group)

        return AggregationResponse(
            aggregation_result=result,
            total_users_processed=len(users_list),
            total_age_groups=len(result),
            processed_at=datetime.utcnow(),
        )

    except asyncpg.PostgresError as e:
        logger.exception("Database error during aggregation")
        raise HTTPException(status_code=500, detail=f"Database error: {e}")
    except Exception as e:
        logger.exception("Processing error during aggregation")
        raise HTTPException(status_code=500, detail=f"Processing error: {e}")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Return a structured JSON error reply whenever any FastAPI endpoint raises an
    HTTPException.
    
    Keeping error responses uniform allows automated clients and benchmarking
    scripts to treat failures just as predictably as successful calls, while the
    centralised log entry produced here captures the context needed for later
    analysis. The handler therefore converts the original exception into a small,
    machine-readable payload and preserves the HTTP status code so that latency or
    load-test figures remain meaningful.
    
    Args:
        request (fastapi.Request): The incoming HTTP request that caused the
            exception.
        exc (fastapi.HTTPException): The exception instance holding the status code
            and human-readable error detail.
    
    Returns:
        fastapi.responses.JSONResponse: A response that mirrors the original status
        code and contains:
            • error (str): the exception message,  
            • path (str): the requested URL path,  
            • timestamp (str): current UTC time in ISO-8601 format.
    """
    logger.error(f"HTTPException at {request.url.path}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Catch-all exception handler that logs any uncaught error and turns it into a
    predictable JSON payload, ensuring clients always receive a structured response
    instead of a raw traceback.
    
    Why:
    Providing a consistent 500-response schema simplifies client logic, keeps test
    harnesses and benchmarks stable, and prevents accidental leakage of internal
    implementation details while preserving full diagnostics in the server logs.
    
    Args:
        request (fastapi.Request): The HTTP request that triggered the exception.
        exc (Exception): The unhandled exception instance.
    
    Returns:
        fastapi.responses.JSONResponse: A response with HTTP status 500 whose body
        includes a generic error label, the exception message, the request path, and
        a UTC timestamp.
    """
    logger.exception(f"Unhandled exception at {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc),
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


if __name__ == "__main__":
    import uvicorn

    logger.info("Starting FastAPI app with Uvicorn...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
