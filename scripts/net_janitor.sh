#!/bin/bash
# Docker Compose 2.4.1 panics in `down --rmi local` after removing containers, leaking each trial's
# network. g003's daemon has ~31 address pools, so leaks block new trials. Every 30 s, remove
# Harbor trial networks (*__env_default, *__verifier__trial_default) that have no containers and are older than 2 minutes.
source /etc/profile.d/modules.sh
module load docker/20.10.26
while true; do
  now=$(date +%s)
  for n in $(docker network ls --filter name=_default --format "{{.Name}}" | grep -E "__(env|verifier__trial)_default$"); do
    read c created < <(docker network inspect -f '{{len .Containers}} {{.Created}}' "$n" 2>/dev/null) || continue
    [ "$c" = 0 ] || continue
    age=$(( now - $(date -d "${created% *}" +%s 2>/dev/null || echo $now) ))
    [ $age -gt 120 ] && docker network rm "$n" >/dev/null 2>&1 && echo "$(date -u +%T) removed $n (age ${age}s)"
  done
  sleep 30
done
