#!/usr/bin/env bash

# USR1 switches the running shell's file descriptors after startup.
trap 'exec >> "${ALIVE_LOG:-$HOME/alive.log}" 2>&1' USR1

while true; do
    echo "I am still alive"
    sleep 1
done