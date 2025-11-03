defmodule BenchmarkAppExWeb.BenchmarkController do
  use BenchmarkAppExWeb, :controller
  alias BenchmarkAppEx.Accounts
  alias BenchmarkAppEx.Accounts.User
  require Logger

  def hello_world(conn, _params) do
    text(conn, "hello world")
  end

  def get_user(conn, %{"id" => id}) do
    case Accounts.get_user!(String.to_integer(id)) do
      %User{} = user ->
        json(conn, %{
          id: user.id,
          name: user.name,
          email: user.email,
          age: user.age,
          inserted_at: user.inserted_at,
          updated_at: user.updated_at
        })

      nil ->
        Logger.warning("User with id=#{id} not found")

        conn
        |> put_status(:not_found)
        |> json(%{detail: "User not found"})
    end
  rescue
    e in Ecto.NoResultsError ->
      Logger.error("Database error while fetching user: #{inspect(e)}")

      conn
      |> put_status(:internal_server_error)
      |> json(%{error: "Database error", detail: inspect(e)})
  end

  def complex_aggregation(conn, _params) do
    users = Accounts.list_users()

    grouped =
      users
      |> Enum.group_by(fn u -> u.age || 0 end)
      |> Enum.map(fn {age, users_in_group} ->
        name_lengths = Enum.map(users_in_group, &String.length(&1.name))

        avg_name_length =
          if(length(name_lengths) > 0) do
            Enum.sum(name_lengths) / length(name_lengths)
          else
            0.0
          end

        %{
          age_group: age,
          user_count: length(users_in_group),
          avg_name_length: avg_name_length,
          min_name_length: Enum.min(name_lengths, fn -> 0 end),
          max_name_length: Enum.max(name_lengths, fn -> 0 end),
          total_name_characters: Enum.sum(name_lengths),
          emails: Enum.map(users_in_group, & &1.email),
          users_sample:
            users_in_group
            |> Enum.map(& &1.name)
            |> Enum.take(5)
        }
      end)
      |> Enum.sort_by(& &1.age_group)

    json(conn, %{
      aggregation_result: grouped,
      total_users_processed: length(users),
      total_age_groups: length(grouped),
      processed_at: DateTime.utc_now()
    })
  rescue
    e ->
      Logger.error("Error during aggregation: #{inspect(e)}")

      conn
      |> put_status(:internal_server_error)
      |> json(%{error: "Processing error", detail: inspect(e)})
  end
end
