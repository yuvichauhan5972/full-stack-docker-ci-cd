# Python Full-Stack Task Manager (Docker Compose)

A small full-stack app using Flask (Python), HTML/CSS, and MySQL. Docker Compose starts the web and database containers together.

## Requirements
- Docker Desktop (Windows/macOS) or Docker Engine + Docker Compose plugin (Linux/EC2)
- Git (optional)

## Run locally

1. Open a terminal in this project directory.
2. Create your environment file:
   - Windows PowerShell: `Copy-Item .env.example .env`
   - macOS/Linux/Git Bash: `cp .env.example .env`
3. Edit `.env` and replace the example passwords and Flask secret.
4. Build and start both containers:

   ```bash
   docker compose up -d --build
   ```

5. Open `http://localhost:5000` in your browser.
6. Check the application health: `http://localhost:5000/health`

## Useful commands

```bash
docker compose ps                 # show services
docker compose logs -f web        # follow Python app logs
docker compose logs -f db         # follow MySQL logs
docker compose down               # stop and remove containers/network
docker compose down -v            # ALSO delete MySQL data (destructive)
docker compose up -d --build      # rebuild and start after code changes
```

## Deploy on Ubuntu EC2

1. Launch an Ubuntu EC2 instance. In its Security Group, allow inbound TCP 22 from your IP and TCP 5000 from your IP (for testing). For a public production website, put a reverse proxy and HTTPS in front rather than exposing Flask directly.
2. SSH into the instance.
3. Install Docker Engine and the Docker Compose plugin using the official Docker instructions for your Ubuntu version.
4. Copy/clone this project onto the EC2 instance.
5. Create `.env` from `.env.example`; use strong, unique passwords.
6. From the project directory run:

   ```bash
   docker compose up -d --build
   docker compose ps
   docker compose logs -f web
   ```

7. Browse to `http://EC2-PUBLIC-IP:5000` (only if your Security Group allows your client IP).

## Architecture

- `web`: Flask application, exposed on host port 5000.
- `db`: MySQL 8.4 database, reachable by the web service at hostname `db`.
- `mysql_data`: named Docker volume that keeps database data when containers are recreated.

The database port is not published to the host. The app connects to MySQL over Compose's private network.
