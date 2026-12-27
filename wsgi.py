# -*- coding: utf-8 -*-
"""
ملف WSGI للاستضافات التي تعتمد على Passenger / uWSGI مثل PythonAnywhere و cPanel.
"""
from app import app as application

__all__ = ["application"]
