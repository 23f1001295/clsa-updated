# Local Run Instructions

## 1. Clone & Setup

```bash
git clone <this-repo>
cd <repo>
cp .env.example .env
```

Edit `.env` for details (see comments inside).

## 2. Start Docker Compose

```bash
make dev
# or:
docker-compose up --build
```

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend: [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger)

## 3. Ingest Sample Data

```bash
make ingest-sample
```

- Ingests supply PDFs and preloads ticker `AMZN`
- Can also upload PDFs via Admin UI

## 4. Run Tests

```bash
make test
```

## 5. Shut Down

```bash
docker-compose down
```

Optional: to clear volumes/data, add `-v`

---

For advanced: see [`docs/deploy.md`](deploy.md)
