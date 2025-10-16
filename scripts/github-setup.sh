#!/bin/bash

# Reemplaza 'YOUR_GITHUB_USERNAME' con tu usuario real de GitHub
GITHUB_USERNAME="YOUR_GITHUB_USERNAME"
REPO_NAME="personal-os-v2"

echo "Configurando repositorio remoto..."
git remote add origin "https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git"

echo "Haciendo push..."
git branch -M master
git push -u origin master

echo ""
echo "✅ Código subido!"
echo ""
echo "Ahora ve a: https://github.com/${GITHUB_USERNAME}/${REPO_NAME}/settings/pages"
echo "Y configura:"
echo "  - Source: Deploy from a branch"
echo "  - Branch: master"
echo "  - Folder: /docs"
echo ""
echo "Tu sitio estará en: https://${GITHUB_USERNAME}.github.io/${REPO_NAME}/"
