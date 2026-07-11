# inlineApp

**Turning wait moments into service efficiency.**

A B2B SaaS platform for frontline teams. inlineApp is a Digital Waiting Room — a real-time queue management system built to evolve into a full-service appointment scheduling platform with integrated database capabilities.

---

## The Evolution Path

inlineApp follows a phased growth strategy. The MVP delivers a focused Digital Waiting Room experience: customers enter a queue, staff manage flow in real time, and everyone stays informed. From this foundation, the platform expands into a complete scheduling ecosystem — handling appointments, resources, and client data — without requiring a migration or rearchitecture. One product, continuous value.

---

## Tech Stack

| Layer    | Technology       |
|----------|------------------|
| Backend  | FastAPI (Python) |
| Frontend | React + Vite     |
| ORM      | Prisma           |
| Database | PostgreSQL       |
| Infra    | Docker Compose   |

---

## Quick Start

```bash
# Clone the repository
git clone https://github.com/your-org/inline-app.git
cd inline-app

# Copy environment files and configure
cp .env.example .env

# Start all services
docker-compose up --build
```

| Service  | URL                     |
|----------|-------------------------|
| API      | http://localhost:8000   |
| Frontend | http://localhost:3000   |
| API Docs | http://localhost:8000/docs |

---

## Architecture

```
inline-app/
├── api/              # FastAPI backend
│   ├── app/
│   │   ├── core/         # Config, dependencies, security
│   │   ├── domains/      # Business modules (auth, users, bookings)
│   │   ├── middleware/    # Request middleware
│   │   └── main.py       # Application entrypoint
│   ├── prisma/           # Database schema & migrations
│   └── tests/
├── web/              # React + Vite frontend
└── docker/           # Dockerfiles
```

The backend follows a **modular domain architecture**. Each business capability — auth, users, bookings — is encapsulated in its own module with dedicated routes, schemas, and services. This design allows new domains such as queues, notifications, and analytics to be added without coupling to existing code.

The data layer is built around multi-tenant organizations, with role-based access control (Admin, Manager, Staff) managed at the database level through Prisma.

---

## License

[MIT](LICENSE)
