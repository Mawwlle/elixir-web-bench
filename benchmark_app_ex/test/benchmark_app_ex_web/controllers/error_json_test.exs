defmodule BenchmarkAppExWeb.ErrorJSONTest do
  use BenchmarkAppExWeb.ConnCase, async: true

  test "renders 404" do
    assert BenchmarkAppExWeb.ErrorJSON.render("404.json", %{}) == %{errors: %{detail: "Not Found"}}
  end

  test "renders 500" do
    assert BenchmarkAppExWeb.ErrorJSON.render("500.json", %{}) ==
             %{errors: %{detail: "Internal Server Error"}}
  end
end
