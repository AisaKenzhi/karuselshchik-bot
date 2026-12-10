#!/usr/bin/env bash
# Автономный цикл работы по роадмапу IMPROVEMENTS.md.
# Каждая итерация — одна неинтерактивная сессия devin --print,
# продолжающая предыдущую через --continue. Контекст компактируется
# сводками — тот же механизм, что в интерактивных сессиях.
#
# Запуск:  ./scripts/roadmap_loop.sh            — в терминале/tmux
#          nohup ./scripts/roadmap_loop.sh &    — в фоне
# Стоп:    Ctrl+C или kill по PID; состояние не портится — следующий
#          запуск подхватит ту же сессию.
#
# Опции:   --dry-run  показать команды, ничего не запуская
#          --once     одна итерация и выход (для проверки)
#          MAX_ITERS=N (по умолчанию 100) — предохранитель от бесконечности

set -u

# скрипт в cardbot/scripts/, корень репо — двумя уровнями выше
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
LOGS="$HOME/roadmap-loop-logs"
STATE="$LOGS/.loop-started"
MAX_ITERS="${MAX_ITERS:-100}"
SLEEP_BETWEEN=30
FAIL_BACKOFF=300
MAX_CONSEC_FAILS=5

DRY=0; ONCE=0
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    --once) ONCE=1 ;;
  esac
done

mkdir -p "$LOGS"
cd "$REPO" || exit 1

PROMPT_CONTINUE='Продолжай работу по роадмапу cardbot/IMPROVEMENTS.md строго по протоколу в AGENTS.md: бери следующий открытый или частичный пункт, закрывай, коммить и пушь в master. Не жди подтверждений. Если осмысленных открытых пунктов не осталось (R12-эпики будущего и пункты, требующие участия пользователя — R10.7, R11.1 — не считаются), выведи ровно ROADMAP_COMPLETE и ничего больше не делай.'

PROMPT_FIRST='Работай по роадмапу cardbot/IMPROVEMENTS.md строго по протоколу в AGENTS.md (прочти его первым). Бери открытые и частичные пункты, закрывай по одному, коммить и пушь в master после каждой проверенной порции. Не жди подтверждений, не останавливайся между пунктами. Если осмысленных открытых пунктов не осталось (R12-эпики будущего и пункты, требующие участия пользователя — R10.7, R11.1 — не считаются), выведи ровно ROADMAP_COMPLETE и ничего больше не делай.'

iter=0
fails=0
echo "[loop] репо: $REPO, логи: $LOGS, макс. итераций: $MAX_ITERS"

while [ "$iter" -lt "$MAX_ITERS" ]; do
  iter=$((iter + 1))
  ts="$(date +%Y%m%d-%H%M%S)"
  log="$LOGS/iter-$ts.log"

  if [ -f "$STATE" ]; then
    args=(--continue --print "$PROMPT_CONTINUE")
  else
    args=(--print "$PROMPT_FIRST")
  fi

  echo "[loop] итерация $iter, лог: $log"
  if [ "$DRY" = 1 ]; then
    echo "[dry-run] devin ${args[*]} --permission-mode dangerous --respect-workspace-trust false"
    [ "$ONCE" = 1 ] && { echo "[loop] --once: выход после одной итерации"; exit 0; }
    continue
  fi

  devin "${args[@]}" --permission-mode dangerous --respect-workspace-trust false >"$log" 2>&1
  rc=$?

  if [ ! -f "$STATE" ]; then
    touch "$STATE"
  fi

  if grep -q "ROADMAP_COMPLETE" "$log"; then
    echo "[loop] роадмап закрыт — маркер ROADMAP_COMPLETE в выводе. Стоп."
    exit 0
  fi

  if [ "$rc" -ne 0 ]; then
    fails=$((fails + 1))
    echo "[loop] итерация завершилась с кодом $rc (подряд падений: $fails)"
    if [ "$fails" -ge "$MAX_CONSEC_FAILS" ]; then
      echo "[loop] $MAX_CONSEC_FAILS подряд падений — стоп, смотри логи в $LOGS"
      exit 1
    fi
    echo "[loop] backoff ${FAIL_BACKOFF}s"
    sleep "$FAIL_BACKOFF"
  else
    fails=0
    sleep "$SLEEP_BETWEEN"
  fi

  [ "$ONCE" = 1 ] && { echo "[loop] --once: выход после одной итерации"; exit 0; }
done
echo "[loop] достигнут предел итераций ($MAX_ITERS)"
