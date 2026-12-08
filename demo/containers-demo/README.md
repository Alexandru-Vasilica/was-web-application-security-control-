# Todo board: a multi-service app on the containers stack

Services: web (nginx) -> api (FastAPI) -> db (PostgreSQL, volume) + cache (Redis).
Started with podman-compose. Services find each other by name (netavark + aardvark-dns).
Optional "stats" service is added live at the end.

## Run (Windows PowerShell / macOS / Linux, Podman machine running)
    podman-compose up -d --build
Open http://localhost:8080 . Add a few todos, then press Reload.

## Talk track (~10 min)
1. `podman-compose up -d --build`: one file, four containers (podman-compose).
2. `podman ps`: each container is watched by conmon, started by crun.
3. `podman info --format "{{.Host.OCIRuntime.Name}} {{.Host.NetworkBackend}}"`: crun and netavark.
4. `podman network ls` then `podman network inspect containers-demo_default`: the app network, DNS enabled.
5. Use the app: add a task (answered by PostgreSQL), press Reload (answered by Redis, faster). The right panel shows which service answered and the live status of each container.
6. `podman volume ls`: the database lives in a volume; `podman-compose down` then `up` again keeps the todos.

## Live finale: add a new service and put it in a container
The right panel shows a dashed "stats" box ("not deployed yet"); nobody answers yet.

    podman build -t localhost/todo-stats:1.0 ./stats
    podman run -d --name stats --network containers-demo_default -e DATABASE_URL=postgresql://app:app@db:5432/app localhost/todo-stats:1.0

Within 3 seconds the dashed box turns solid and shows the numbers. The api found the new container by name, with no config change.
(Network name = <folder name>_default; check with `podman network ls`.)
To make it permanent, add a `stats` service to compose.yaml with `build: ./stats` and the same environment.

## Stop
    podman rm -f stats
    podman-compose down        # add -v to also delete the database volume
