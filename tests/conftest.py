"""Test-wide settings."""
import os

# The unattended Kotak login (india_quant/broker/kotak/vault.py) is never read by a test: a stored real login must not
# reach any test, whatever the test does.
os.environ["INDIA_QUANT_NO_VAULT"] = "1"
