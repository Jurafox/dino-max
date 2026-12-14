#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
set -eu
cd "$(dirname "$0")"
export DINO_MAX_LOW="${DINO_MAX_LOW:-1}"
exec /usr/bin/python3 -B -m dino_max
