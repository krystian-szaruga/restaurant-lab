#!/bin/bash

./start_app.sh -d
podman compose exec web python3 game.py
