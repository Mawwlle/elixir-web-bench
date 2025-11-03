# Elixir web bench
This is super simple benchmark which represents an Elixir (Phoenix) vs Python(FastAPI) comparison  :q

Maybe better to compare Elixir and Django, but result is predictable.

# So, code is not clean, not optimized, but it is a case
In real world we have no pure code. It's always shit.
And how much mistakes we can avoid it determines DX. What is real case

# Results
(testing device - macbook air m3)


![Base performance comparing](./results/base_performance.png)
![Data transfer](./results/additional_data.png)

## A few words about my experience
I'm full time working on python and that's example is really bad. I can make many improvements here. However, I don't want to do that. In python, you think about how to organize your code correctly, how to do it beautifully. In elixir, you just solve the problem. It is clear that my elixir example [lacks typespec, doc](./benchmark_app_ex/lib/benchmark_app_ex_web/controllers/benchmark_controller.ex) and other things. However, the code on elixir seems much more concise to me (I spent the same amount of time)

# So for local running
## Setup a database (I made some configuration to reproducing results)
```shell
docker compose up -d
```

## Start an elixir web app
```shell
cd benchmark_app_ex
```

## Fill database
```
mix run priv/repo/seeds.exs
```

## Start an app
```shell
MIX_ENV=prod mix release
```

```shell
PORT=4000 \
MIX_ENV=prod PHX_SERVER=true \
DATABASE_URL=postgres://benchmark_user:benchmark_pass@localhost:5432/benchmark_prod \
SECRET_KEY_BASE=rZuPl/XI5PYgnbQEtLzvPBuk6HulNpLypaYCpIous08saQ6EgUyU3LXNIedXOBry \
_build/prod/rel/benchmark_app_ex/bin/benchmark_app_ex start
```

## Start load testing (elixir)
```shell
# Simple hello world
wrk -t12 -c400 -d30s http://localhost:4000/hello

# Simple DB query
wrk -t12 -c400 -d30s http://localhost:4000/user/1

# Complex aggregation
wrk -t12 -c400 -d30s http://localhost:4000/aggregation
```

## Start load testing (python)
```shell
# Simple hello world
wrk -t12 -c400 -d30s http://localhost:4000/hello

# Simple DB query
wrk -t12 -c400 -d30s http://localhost:4000/user/1

# Complex aggregation
wrk -t12 -c400 -d30s http://localhost:4000/aggregation
```
