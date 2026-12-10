#!/usr/bin/env bash
# R8.4: деплой без рук — pull, зависимости, миграции, рестарт, smoke, откат.
#
# Использование: scripts/deploy.sh [ref]          — выкатить ref (по умолчанию origin/master)
#                scripts/deploy.sh --dry-run      — показать шаги, ничего не делая
#
# Smoke: после рестарта heartbeat-файл обязан посвежеть за 90 секунд.
# Откат: при провале любого шага возвращаем предыдущий ref и рестартим снова.
set -euo pipefail

APP_DIR="${APP_DIR:-/opt/cardbot}"
SUDO="${SUDO-sudo}"
SYSTEMCTL="${SYSTEMCTL:-systemctl}"
SERVICE="${SERVICE:-cardbot}"
DATA_DIR="${DATA_DIR:-$APP_DIR/data}"
HEARTBEAT_MAX_AGE="${HEARTBEAT_MAX_AGE:-90}"
DRY_RUN=0
REF="origin/master"

for arg in "$@"; do
    case "$arg" in
        --dry-run) DRY_RUN=1 ;;
        *) REF="$arg" ;;
    esac
done

log() { echo "[deploy $(date +%H:%M:%S)] $*"; }

restart_service() {
    if [ -n "$SUDO" ]; then
        $SUDO $SYSTEMCTL restart "$SERVICE"
    else
        $SYSTEMCTL restart "$SERVICE"
    fi
}
run() {
    if [ "$DRY_RUN" = "1" ]; then
        echo "  dry-run: $*"
    else
        "$@"
    fi
}

cd "$APP_DIR"

CURRENT_REF="$(git rev-parse HEAD)"
log "текущий ref: ${CURRENT_REF:0:8}, цель: $REF"

deploy_steps() {
    log "шаг 1/5: pull $REF"
    run git fetch origin
    run git checkout --detach "$REF"

    log "шаг 2/5: зависимости"
    run .venv/bin/pip install -q -e ".[whisper]"

    log "шаг 3/5: миграции базы"
    if [ -f "$DATA_DIR/cardbot.sqlite3" ]; then
        run .venv/bin/python -c "
import sys; sys.path.insert(0, 'src')
from cardbot.migrations import upgrade
upgrade('$DATA_DIR/cardbot.sqlite3')
print('миграции накатаны')"
    fi

    log "шаг 4/5: рестарт $SERVICE"
    if [ "$DRY_RUN" = "1" ]; then
        echo "  dry-run: $SUDO $SYSTEMCTL restart $SERVICE"
    else
        restart_service
    fi
}

smoke_check() {
    log "шаг 5/5: smoke — жду свежий heartbeat до $HEARTBEAT_MAX_AGE с"
    if [ "$DRY_RUN" = "1" ]; then
        echo "  dry-run: проверка heartbeat"
        return 0
    fi
    local waited=0
    while [ "$waited" -lt "$HEARTBEAT_MAX_AGE" ]; do
        if [ -f "$DATA_DIR/heartbeat.json" ]; then
            local ts now age
            ts="$(python3 -c "import json; print(int(json.load(open('$DATA_DIR/heartbeat.json'))['ts']))" 2>/dev/null || echo 0)"
            now="$(date +%s)"
            age=$((now - ts))
            if [ "$age" -lt 60 ]; then
                log "smoke пройден: heartbeat свежий (${age} с)"
                return 0
            fi
        fi
        sleep 10
        waited=$((waited + 10))
    done
    log "SMOKE ПРОВАЛЕН: heartbeat не посвежел за $HEARTBEAT_MAX_AGE с"
    return 1
}

rollback() {
    log "ОТКАТ на ${CURRENT_REF:0:8}"
    if [ "$DRY_RUN" = "1" ]; then
        echo "  dry-run: git checkout $CURRENT_REF && restart"
        return 0
    fi
    git checkout --detach "$CURRENT_REF"
    .venv/bin/pip install -q -e ".[whisper]" || true
    if [ -n "$SUDO" ]; then $SUDO $SYSTEMCTL restart "$SERVICE" || true; else $SYSTEMCTL restart "$SERVICE" || true; fi
    log "откат выполнен, сервис перезапущен на старой версии"
}

if deploy_steps && smoke_check; then
    log "деплой $REF завершён успешно"
else
    log "деплой провален — откатываю"
    rollback
    exit 1
fi
