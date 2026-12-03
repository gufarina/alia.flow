#!/bin/bash
grep -rn --include='*.py' --include='*.md' 'TODO' . | head -50
