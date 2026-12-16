#!/bin/bash

mkdir -p postgres_data
podman compose up $1
