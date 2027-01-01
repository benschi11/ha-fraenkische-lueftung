"""Konstanten der Integration Fränkische Lüftung."""

from datetime import timedelta

DOMAIN = "fraenkische_lueftung"

SCAN_INTERVAL = timedelta(seconds=30)

DEFAULT_HOST = "192.168.1.75"

STUFEN = ["stufe1", "stufe2", "stufe3", "stufe4"]

SERVICE_SET_STUFE = "set_stufe"
ATTR_STUFE = "stufe"
