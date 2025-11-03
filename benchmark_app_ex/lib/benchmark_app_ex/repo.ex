defmodule BenchmarkAppEx.Repo do
  use Ecto.Repo,
    otp_app: :benchmark_app_ex,
    adapter: Ecto.Adapters.Postgres
end
