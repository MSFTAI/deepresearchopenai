# Deep Research OpenAI

## Environment Variables

Create a `.env` file with the following variables:

- `OPENAI_API_KEY`: API key for OpenAI.
- `MINDSDB_SERVER_URL`: URL of the MindsDB MCP server.
- `MINDSDB_MCP_ACCESS_TOKEN`: Access token for the MCP server.
- `OPENAI_WEBHOOK_SECRET`: Secret used to verify OpenAI webhooks.
- `SMTP_SERVER`: SMTP server used to send email reports.
- `SMTP_PORT`: Port for the SMTP server (defaults to 587).
- `EMAIL_SENDER`: Email address that sends reports.
- `EMAIL_PASSWORD`: Password or app token for the sender email.
- `POSTGRES_DB`: Name of the PostgreSQL database.
- `POSTGRES_USER`: PostgreSQL user name.
- `POSTGRES_PASSWORD`: Password for the PostgreSQL user.

## Startup

Build and start the application using Docker Compose:

```bash
docker-compose up --build
```

The FastAPI service will be available at `http://localhost:8000`, and PostgreSQL will listen on `localhost:5432`.
