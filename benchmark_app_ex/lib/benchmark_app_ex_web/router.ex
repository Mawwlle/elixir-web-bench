defmodule BenchmarkAppExWeb.Router do
  use BenchmarkAppExWeb, :router

  pipeline :browser do
    plug(:accepts, ["html"])
    plug(:fetch_session)
    plug(:fetch_live_flash)
    plug(:put_root_layout, html: {BenchmarkAppExWeb.Layouts, :root})
    plug(:protect_from_forgery)
    plug(:put_secure_browser_headers)
  end

  pipeline :api do
    plug(:accepts, ["json"])
  end

  scope "/", BenchmarkAppExWeb do
    pipe_through(:browser)

    get("/", PageController, :home)
    get("/hello", BenchmarkController, :hello_world)
    get("/user/:id", BenchmarkController, :get_user)
    get("/aggregation", BenchmarkController, :complex_aggregation)
  end

  # Other scopes may use custom stacks.
  # scope "/api", BenchmarkAppExWeb do
  #   pipe_through :api
  # end

  # Enable LiveDashboard and Swoosh mailbox preview in development
  if Application.compile_env(:benchmark_app_ex, :dev_routes) do
    # If you want to use the LiveDashboard in production, you should put
    # it behind authentication and allow only admins to access it.
    # If your application does not have an admins-only section yet,
    # you can use Plug.BasicAuth to set up some basic authentication
    # as long as you are also using SSL (which you should anyway).
    import Phoenix.LiveDashboard.Router

    scope "/dev" do
      pipe_through(:browser)

      live_dashboard("/dashboard", metrics: BenchmarkAppExWeb.Telemetry)
      forward("/mailbox", Plug.Swoosh.MailboxPreview)
    end
  end
end
