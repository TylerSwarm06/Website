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

mkdir -p frontend/dist/projects/assets

# Publish only the intended website images; keep Draw.io source files private.
cp frontend/public/projects/assets/hoth-infrastructure.svg frontend/dist/projects/assets/
cp frontend/public/projects/assets/hoth-network-topology.svg frontend/dist/projects/assets/
cp frontend/public/projects/assets/grafana-infrastructure.png frontend/dist/projects/assets/
cp frontend/public/projects/assets/grafana-docker.png frontend/dist/projects/assets/
cp frontend/public/projects/assets/grafana-monitoring.png frontend/dist/projects/assets/

rm -f frontend/dist/projects/assets/hoth-infrastructure.drawio
rm -f frontend/dist/projects/assets/hoth-infrastructure.backup.drawio

# Publish blog articles.
if [ -d frontend/public/blog ]; then
  cp frontend/public/blog/*.html frontend/dist/blog/ 2>/dev/null || true
fi

# Publish approved blog images.
mkdir -p frontend/dist/blog/assets
if [ -f frontend/public/blog/assets/RebootCheck.png ]; then
  cp frontend/public/blog/assets/RebootCheck.png frontend/dist/blog/assets/
fi

echo "Deploy complete."
