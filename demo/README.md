# Container Control Panel (demo)

A web app that manages containers through Podman's REST API using podman-py (github.com/containers/podman-py).
Stack: browser -> FastAPI -> podman-py -> Podman socket -> conmon + crun + netavark + container-libs -> Linux namespaces/cgroups.

The panel runs as a container inside Podman's Linux environment, so the demo is the same on Windows, macOS and Linux.

## Windows (PowerShell) and macOS
Install Podman (podman.io, or Podman Desktop; on macOS `brew install podman`). Windows needs WSL2.

    podman machine init
    podman machine start
    pip install podman-compose
    cd panel
    podman-compose up -d --build

Open http://localhost:8000 (panel) and http://localhost:8081 (sample app).
The Linux VM created by `podman machine` is where containers really run; the panel talks to the Podman socket inside it.
If you made the machine rootful (`podman machine set --rootful`), set PODMAN_SOCK=/run/podman/podman.sock before `podman-compose`.

## Linux
    systemctl --user enable --now podman.socket
    cd panel && podman-compose up -d --build
(Quick dev alternative: `pip install -r requirements.txt && uvicorn main:app --reload`. Not supported directly on Windows.)
If your Linux user id is not 1000: `export PODMAN_SOCK=$XDG_RUNTIME_DIR/podman/podman.sock` first.

## Demo script (~10 min)
1. Header chips: Podman version, crun runtime, netavark network, rootless.
2. Containers table: the whoami sample app (compose) is listed; open localhost:8081.
3. Run a new container: docker.io/library/nginx:alpine, name web, host 8082, container 80; open localhost:8082.
4. Stop, start and restart it; read its Logs.
5. Show the Images table (pulled by the panel through podman-py).
6. Explain: the panel is itself a container that talks to the Podman socket of the machine it runs in.

## Stop
    podman-compose down
