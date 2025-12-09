#!/usr/bin/env bash
# File: start.sh
# Jalankan Gunicorn: -w 4 (4 workers), app:app (modul app, objek Flask app)
gunicorn --workers 4 --bind 0.0.0.0:$PORT app:app