#!/bin/bash
cd "$(dirname "$0")/.." ; for f in js/*.js; do node --check $f 2>&1 | grep -E "^/|Error|\^" | cut -c1-200 | head -4; done
