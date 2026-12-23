# SWAG.exe

Кликер с рейтингом игроков. Flask и PostgreSQL 17. Образ приложения — seno4/swag-clicker:1.0.

## Docker Compose
```powershell
docker compose up --build -d
docker compose ps
```
Открыть http://localhost:8080. Остановка — `docker compose down`.
Пароль по умолчанию предназначен для локальной демонстрации. Для новой базы можно задать POSTGRES_PASSWORD через .env.

## Kubernetes
Используйте выданный kubeconfig, свой namespace и StorageClass local-path.
Для нового развёртывания через Kustomize выполните в PowerShell из корня проекта:

```powershell
$ns = "2303-kuptsov"
if (!(Test-Path .\k8s\db.env)) {
  $pw = [guid]::NewGuid().ToString("N")
  @("POSTGRES_USER=swag","POSTGRES_DB=swag","POSTGRES_PASSWORD=$pw","DATABASE_URL=postgresql://swag:$pw@swag-db:5432/swag") | Set-Content .\k8s\db.env -Encoding ascii
}
kubectl apply -k .\k8s -n $ns
kubectl get pods,svc,pvc -n $ns
kubectl port-forward svc/swag-app 8081:80 -n $ns
```
Открыть http://localhost:8081. После проверки остановить проброс Ctrl+C и выполнить `kubectl delete -k .\k8s -n $ns`.
Сохраните db.env до удаления базы.

## Helm
Для отдельного развёртывания с новой БД и автоматически созданным паролем:

```powershell
$ns = "2303-kuptsov"
helm lint .\helm
helm upgrade --install clicker .\helm -n $ns --wait --timeout 5m
kubectl port-forward svc/clicker-app 8082:80 -n $ns
```
Открыть http://localhost:8082, ввести ник и нажать +1 SWAG. После Ctrl+C проверить запись:

```powershell
kubectl exec clicker-db-0 -n $ns -- psql -U swag -d swag -c "SELECT * FROM swaggers;"
helm uninstall clicker -n $ns
```

Удаление StatefulSet оставляет PVC. Перед удалением релиза сохраните пароль, если планируете использовать том повторно.
Только для полного удаления учебных данных выполните соответствующую команду:
```powershell
kubectl delete pvc data-swag-db-0 -n $ns
kubectl delete pvc data-clicker-db-0 -n $ns
```
