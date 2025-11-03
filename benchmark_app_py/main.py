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
    id: int
    name: str
    email: str
    age: int | None = None
    inserted_at: datetime | None = None
    updated_at: datetime | None = None


class AggregationGroup(BaseModel):
    age_group: int
    user_count: int
    avg_name_length: float
    min_name_length: int
    max_name_length: int
    total_name_characters: int
    emails: list[str]
    users_sample: list[str]


class AggregationResponse(BaseModel):
    aggregation_result: list[AggregationGroup]
    total_users_processed: int
    total_age_groups: int
    processed_at: datetime


async def get_db_pool(request: Request) -> asyncpg.Pool:
    pool = getattr(request.app.state, "pool", None)

    if pool is None:
        logger.error("Database connection pool is unavailable")
        raise HTTPException(
            status_code=503, detail="Database connection pool unavailable"
        )

    return pool


@app.get("/hello")
async def hello_world() -> str:
    return "hello world"


@app.get("/user/{user_id}", response_model=UserModel)
async def get_user(
    user_id: int, pool: asyncpg.Pool = Depends(get_db_pool)
) -> UserModel:
    """Get a user by ID."""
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
