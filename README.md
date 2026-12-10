# Úkolníček

Jednoduchý úkolníček s prioritami a kalendářem.

- **Nejdůležitější**: přidání úkolu a seznam nesplněných úkolů seřazený podle priority a termínu
- **Kalendář**: měsíční přehled úkolů, barva podle priority

## Architektura

| Služba | Image | Popis |
|---|---|---|
| `postgresqldb` | `postgres:17` | databáze, data ve volume `data` (v Kubernetes v PersistentVolumeClaim `postgres-data`) |
| `setup` | `ukolnicek-setup` | vytvoří tabulku a vloží ukázková data, pak skončí |
| `backend` | `ukolnicek-backend` | REST API (Flask + Flask-SQLAlchemy) |
| `frontend` | `ukolnicek-frontend` | webové rozhraní (Flask + šablony), volá backend |

V Docker Compose jsou služby rozdělené do sítí `frontnet` a `backnet`, takže frontend nemá přístup do databáze. V Kubernetes se tyto sítě nepoužívají a všechny Service jsou dostupné v celém clusteru.

## Spuštění v Docker Compose

```bash
docker compose up --build
```

Aplikace běží na http://localhost:8181.

## Spuštění v Kubernetes (Minikube)

Manifesty jsou ve složce `k8s/`:

| Soubor | Obsah |
|---|---|
| `01-secret.yml` | přihlašovací údaje k databázi (Secret) |
| `02-configmap.yml` | adresa databáze a backendu (ConfigMap) |
| `03-postgres.yml` | PostgreSQL: PersistentVolumeClaim, Deployment a Service |
| `04-setup-job.yml` | Job, který vytvoří tabulku a vloží ukázková data |
| `05-backend.yml` | backend: Deployment (2 repliky) a Service |
| `06-frontend.yml` | frontend: Deployment (2 repliky) a Service typu NodePort |

### Převod z Docker Compose

| Docker Compose | Kubernetes |
|---|---|
| služba `postgresqldb`, `backend`, `frontend` | Deployment + Service |
| služba `setup` | Job |
| volume `data` | PersistentVolumeClaim `postgres-data` |
| `environment` | Secret `ukolnicek-db` a ConfigMap `ukolnicek-config` |
| `healthcheck` | readinessProbe a livenessProbe |
| `depends_on` | opakování Jobu (`backoffLimit`) a initContainer `wait-for-schema` v backendu |
| `ports: "8181:5000"` | Service `frontend` typu NodePort |

### 1. Spuštění clusteru

```bash
minikube start
```

### 2. Sestavení images

Images se sestaví přímo v Minikube, registry není potřeba (manifesty používají `imagePullPolicy: Never`). Příkazy se spouštějí z kořenové složky repozitáře:

```bash
minikube image build -t ukolnicek-setup:1.0 setup
minikube image build -t ukolnicek-backend:1.0 backend
minikube image build -t ukolnicek-frontend:1.0 frontend
```

### 3. Nasazení

```bash
kubectl apply -f k8s/
```

Průběh:

```bash
kubectl get pods -w
```

Aplikace je připravená, když má pod `ukolnicek-setup-…` stav `Completed` a ostatní pody `Running` s `READY 1/1`. Backend čeká, dokud Job nevytvoří tabulku.

### 4. Otevření aplikace

```bash
minikube service frontend
```

Otevře aplikaci v prohlížeči. Na macOS a Windows musí terminál s tímto příkazem zůstat otevřený.

### Ověření

Přehled všech objektů:

```bash
kubectl get all,pvc,configmap,secret
```

Data přežijí restart databáze:

```bash
kubectl delete pod -l app=postgresqldb
```

### Změna kódu

Po úpravě kódu je potřeba image znovu sestavit a restartovat Deployment, aby si pody načetly novou verzi, například pro backend:

```bash
minikube image build -t ukolnicek-backend:1.0 backend
kubectl rollout restart deployment backend
```

### Odstranění

```bash
kubectl delete -f k8s/
```

Smaže všechny objekty včetně PersistentVolumeClaim, tedy i data. Cluster se vypne příkazem `minikube stop`.

## REST API backendu

| Metoda | Cesta | Popis |
|---|---|---|
| GET | `/health` | stav služby |
| GET | `/tasks` | všechny úkoly |
| GET | `/tasks/important` | nesplněné úkoly podle priority a termínu |
| POST | `/tasks` | nový úkol (`title`, `due_date`, `priority`) |
| POST | `/tasks/<id>/done` | označí úkol jako splněný |
| DELETE | `/tasks/<id>` | smaže úkol |
