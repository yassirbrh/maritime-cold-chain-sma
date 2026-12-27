#!/bin/bash

cd "$(dirname "$0")/.." || exit 1

export LD_LIBRARY_PATH="$PWD/.broker/root/usr/lib/x86_64-linux-gnu:$PWD/.broker/root/lib/x86_64-linux-gnu"

exec .broker/root/usr/sbin/mosquitto -p 1883 -v
