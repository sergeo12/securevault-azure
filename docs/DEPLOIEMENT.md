# Déploiement Azure (pas à pas)

### 0. Pré-requis
```bash
az login
az account set --subscription "VOTRE_SUBSCRIPTION"
```

### 1. Groupe de ressources + tags (gouvernance)
```bash
az group create -n rg-securevault -l francecentral \
  --tags projet=securevault cours=ST2GID owner=equipe
```

### 2. Stockage Blob (privé par défaut)
```bash
az storage account create -n stsecurevault<unique> -g rg-securevault \
  -l francecentral --sku Standard_LRS --allow-blob-public-access false
az storage container create --account-name stsecurevault<unique> -n documents
```

### 3. Base Azure SQL
```bash
az sql server create -n sql-securevault<unique> -g rg-securevault \
  -l francecentral -u sqladmin -p "<MOT_DE_PASSE_FORT>"
az sql db create -g rg-securevault -s sql-securevault<unique> \
  -n securevault --service-objective Basic
```

### 4. Construire et pousser l'image (Azure Container Registry)
```bash
az acr create -n acrsecurevault<unique> -g rg-securevault --sku Basic --admin-enabled true
az acr build -r acrsecurevault<unique> -t securevault-api:v1 ./api
```

### 5. Déployer la Container App
```bash
az containerapp env create -n cae-securevault -g rg-securevault -l francecentral
az containerapp create -n ca-securevault-api -g rg-securevault \
  --environment cae-securevault \
  --image acrsecurevault<unique>.azurecr.io/securevault-api:v1 \
  --target-port 8000 --ingress external \
  --registry-server acrsecurevault<unique>.azurecr.io
```

### 6. Déployer le frontend (Static Web App)
```bash
az staticwebapp create -n swa-securevault -g rg-securevault -l westeurope
# Puis déployer le contenu de frontend/ (CLI swa ou portail).
# Avant : remplacer la constante API dans index.html par l'URL de la Container App.
```

### 7. Récupérer l'URL en ligne
```bash
az containerapp show -n ca-securevault-api -g rg-securevault \
  --query properties.configuration.ingress.fqdn -o tsv
```

## Nettoyage (fin de projet)
```bash
az group delete -n rg-securevault --yes --no-wait
```
