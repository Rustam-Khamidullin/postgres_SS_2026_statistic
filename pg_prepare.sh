set -e

PG_BIN_PATH=~/Work/postgres/bin/rel-18.4

git checkout REL_18_4

./configure CFLAGS="-g -O2" --prefix=${PG_BIN_PATH}

make -j 20 -s

make install

${PG_BIN_PATH}/bin/initdb -D ${PG_BIN_PATH}/data -U postgres

${PG_BIN_PATH}/bin/pg_ctl -D ${PG_BIN_PATH}/data start -l ${PG_BIN_PATH}/log.log

