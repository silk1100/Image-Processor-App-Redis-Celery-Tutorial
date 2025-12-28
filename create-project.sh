#!/bin/bash

mkdir -p app

if [ ! -f "app/__init__.py" ]; then
    touch app/__init__.py
fi

if [ ! -f "app/__init__.py" ]; then
    touch app/main.py
fi

if [ ! -f "app/__init__.py" ]; then
    touch app/config.py
fi

if [ ! -f "app/__init__.py" ]; then
    touch app/utils.py
fi

if [ ! -f "app/__init__.py" ]; then
    touch app/tasks.py
fi

if [ ! -f "app/models.py" ]; then
    touch app/models.py
fi


mkdir -p app/api

if [ ! -f "app/api/__init__.py" ]; then
    touch app/api/__init__.py
fi

if [ ! -f "app/api/routes.py" ]; then
    touch app/api/routes.py
fi

mkdir -p app/services

if [ ! -f "app/services/image_processor.py" ]; then
    touch "app/services/image_processor.py"
fi


mkdir -p uploads
mkdir -p processed

if [ ! -f "README.md" ]; then
    touch "README.md"
fi

if [ ! -f ".env" ]; then
    touch ".env"
fi

if [ ! -f ".gitignore" ]; then
    touch ".gitignore"
fi
if [ ! -f ".dockerignore" ]; then
    touch ".dockerignore"
fi
if [ ! -f ".env.example" ]; then
    touch ".env.example"
fi
if [ ! -f "docker-compose.yml" ]; then
    touch "docker-compose.yml"
fi

if [ ! -f "Dockerfile" ]; then
    touch "Dockerfile"
fi
