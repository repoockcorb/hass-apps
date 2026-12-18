ENV_MAPPING = {
    # General
    "allow_signup": "ALLOW_SIGNUP",
    "require_login": "REQUIRE_LOGIN",
    "log_level": "LOG_LEVEL",
    "base_url": "BASE_URL",

    # Database
    "db_engine": "DB_ENGINE",
    "postgres_user": "POSTGRES_USER",
    "postgres_password": "POSTGRES_PASSWORD",
    "postgres_server": "POSTGRES_SERVER",
    "postgres_port": "POSTGRES_PORT",
    "postgres_db": "POSTGRES_DB",

    # Email
    "smtp_host": "SMTP_HOST",
    "smtp_port": "SMTP_PORT",
    "smtp_from_name": "SMTP_FROM_NAME",
    "smtp_auth_strategy": "SMTP_AUTH_STRATEGY",
    "smtp_from_email": "SMTP_FROM_EMAIL",
    "smtp_user": "SMTP_USER",
    "smtp_password": "SMTP_PASSWORD",

    # OpenAI
    "openai_api_key": "OPENAI_API_KEY",
    "openai_base_url": "OPENAI_BASE_URL",
    "openai_model": "OPENAI_MODEL",
    "openai_enable_image_services": "OPENAI_ENABLE_IMAGE_SERVICES",
    "openai_send_database_data": "OPENAI_SEND_DATABASE_DATA",
}

for option, env_var in ENV_MAPPING.items():
    value = options.get(option)

    if value is None or value == "":
        continue

    if isinstance(value, bool):
        value = str(value).lower()

    os.environ[env_var] = str(value)
