#!/bin/bash
set -e

echo "Deploying portfolio..."

cd /home/sd/portfolio

mkdir -p frontend/dist/blog
mkdir -p frontend/dist/projects

cp frontend/index.html frontend/dist/index.html
cp frontend/public/projects.html frontend/dist/projects.html
cp frontend/public/resume.html frontend/dist/resume.html
cp frontend/public/blog.html frontend/dist/blog.html
cp frontend/public/resume.pdf frontend/dist/resume.pdf

if [ -d frontend/public/projects ]; then
  cp frontend/public/projects/*.html frontend/dist/projects/ 2>/dev/null || true
fi

if [ -d frontend/public/blog ]; then
  cp frontend/public/blog/*.html frontend/dist/blog/ 2>/dev/null || true
fi

echo "Deploy complete."

