set -e

echo "=== Скрипт запуска pgbench с сбором TPS и latency ==="
echo ""

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

PG_BIN_PATH=~/Work/postgres/bin/rel-18.4

SCALE=${SCALE:-100}
DURATION=${DURATION:-60}
CLIENTS=${CLIENTS:-1}
JOBS=${JOBS:-1}
SCENARIO=${SCENARIO:-tpcb-like}
PERCENTILE=${PERCENTILE:-99}
PROTOCOL=${PROTOCOL:-simple}

SCENARIO_FLAG=""
if [ -n "$SCENARIO" ]; then
    if [ -f "$SCENARIO" ]; then
        SCENARIO_FLAG="-f $SCENARIO"
    else
        SCENARIO_FLAG="-b $SCENARIO"
    fi
fi

echo "Инициализация БД pgbench с scale=${SCALE}..."
${PG_BIN_PATH}/bin/pgbench -U postgres -d postgres -i -s $SCALE

echo "Перезапуск сервера..."
${PG_BIN_PATH}/bin/pg_ctl -D ${PG_BIN_PATH}/data restart -l ${PG_BIN_PATH}/log.log

echo "Включение логирования длительности запросов (log_duration=on)..."
${PG_BIN_PATH}/bin/psql -U postgres -c "alter system set log_duration=on;"
${PG_BIN_PATH}/bin/psql -U postgres -c "select pg_reload_conf();"

echo "Очистка лог-файла сервера перед тестом..."
echo "" > ${PG_BIN_PATH}/log.log

DATE_DIR=pgbench_$(date +%H:%M:%S)
echo "Создание директории результатов: ${DATE_DIR}"
mkdir -p "$DATE_DIR"
cd "$DATE_DIR"

echo "Запись параметров запуска в config.txt..."
cat > config.txt <<EOF
Дата запуска:          $(date '+%Y-%m-%d %H:%M:%S')
Путь к PostgreSQL:     ${PG_BIN_PATH}
Scale:                 ${SCALE}
Длительность (сек):    ${DURATION}
Клиенты:               ${CLIENTS}
Jobs:                  ${JOBS}
Сценарий:              ${SCENARIO}
Протокол:              ${PROTOCOL}
Перцентиль:            ${PERCENTILE}
EOF
echo "Параметры запуска записаны в config.txt"

echo "Запуск pgbench: clients=${CLIENTS}, jobs=${JOBS}, duration=${DURATION}s, protocol=${PROTOCOL}..."
${PG_BIN_PATH}/bin/pgbench -c ${CLIENTS} -j ${JOBS} -T ${DURATION} -M ${PROTOCOL} ${SCENARIO_FLAG} -U postgres -d postgres -P 1 2> pgbench_tps.log

echo "Извлечение записей о длительности из лога сервера..."
grep "duration" ${PG_BIN_PATH}/log.log  > pgbench_lat.log

echo "Выключение логирования длительности запросов (log_duration=off)..."
${PG_BIN_PATH}/bin/psql -U postgres -c "alter system set log_duration=off;"
${PG_BIN_PATH}/bin/psql -U postgres -c "select pg_reload_conf();"

echo "Извлечение TPS и латенси из логов в raw-файлы..."
python3 "$SCRIPT_DIR/extract_tps.py" pgbench_tps.log
python3 "$SCRIPT_DIR/extract_latency.py" pgbench_lat.log

echo "Вычисление статистики (среднее, медиана, перцентили)..."
python3 "$SCRIPT_DIR/compute_stats.py" raw_pgbench_tps.log raw_pgbench_lat.log

echo "Построение гистограмм и графиков процентилей (p${PERCENTILE})..."
python3 "$SCRIPT_DIR/plot_histogram.py" -percentile "$PERCENTILE" raw_pgbench_tps.log
python3 "$SCRIPT_DIR/plot_histogram.py" -percentile "$PERCENTILE" raw_pgbench_lat.log

echo "Готово. Результаты в директории: ${DATE_DIR}"
