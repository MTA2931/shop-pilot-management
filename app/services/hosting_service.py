"""Hosting service for ShopPilot Management business logic."""
from app import db
from app.models.shop import Shop
from app.models.hosting import HostingAccount
from app.models.activity_log import ActivityLog
import flask
import urllib.request
import socket
import ssl
from datetime import datetime, timezone