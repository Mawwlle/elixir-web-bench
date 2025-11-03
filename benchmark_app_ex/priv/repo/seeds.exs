alias BenchmarkAppEx.Accounts

# Create 100 test users
for i <- 1..100 do
  Accounts.create_user(%{
    name: "User #{i}",
    email: "user#{i}@example.com",
    age: Enum.random(18..65)
  })
end

IO.puts("Seeded 100 users")
