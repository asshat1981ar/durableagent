#!/bin/bash
# Autonomous tick runner for DurableAgent cron job.
cd "$(dirname "$0")/../.."
PYTHONPATH=src:.deps python3 -m durableagent tick
