# FarAlpha Technologies — Flask Application on Kubernetes

## 1. Project Overview

This project demonstrates the deployment of a Flask web application with MongoDB on a local Kubernetes cluster using Minikube.

The application provides REST APIs to:
- Display a welcome message with the current timestamp.
- Insert JSON documents into MongoDB.
- Retrieve stored documents from MongoDB.

The application is containerized using Docker and deployed on Kubernetes with multiple Flask replicas, persistent MongoDB storage, and Horizontal Pod Autoscaling (HPA).

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application programming language |
| Flask | REST API framework |
| MongoDB | NoSQL database |
| PyMongo | MongoDB connectivity |
| Docker | Application containerization |
| Kubernetes | Container orchestration |
| Minikube | Local Kubernetes cluster |
| Persistent Volume (PV) | Persistent storage |
| Persistent Volume Claim (PVC) | Storage allocation |
| HPA | Automatic pod scaling |

## 3. Project Structure

```text
farAlpha Assignment/
│
├── app/
│   ├── app.py
│   └── requirements.txt
│
├── kubernetes/
│   ├── flask-deployment.yaml
│   ├── flask-service.yaml
│   ├── mongodb-secrets.yaml
│   ├── mongodb-pv.yaml
│   ├── mongodb-pvc.yaml
│   ├── mongodb-statefulset.yaml
│   ├── mongodb-service.yaml
│   └── flask-hpa.yaml
│
├── screenshots/
│
├── Dockerfile
├── .dockerignore
├── .gitignore
├── load_test.py
└── README.md
```

## 4. Application API Endpoints

### GET /

Returns a welcome message along with the current server timestamp.

### POST /data

Accepts a JSON object and inserts it into the MongoDB collection.

Example request:

```json
{
  "name": "Jaswant",
  "project": "FarAlpha Kubernetes"
}
```

Successful response:

```json
{
  "status": "Data Inserted"
}
```

### GET /data

Retrieves all stored documents from MongoDB.

## 5. Docker Configuration

The Flask application is packaged using Docker.

### Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY app/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .

EXPOSE 5000

CMD ["python", "app.py"]
```

### Build the Docker image

```cmd
docker build -t faralpha-flask:v2 .
```

### Verify the image

```cmd
docker images
```

### Load the image into Minikube

```cmd
minikube image load faralpha-flask:v2
```

### Optional: Push the image to Docker Hub

Replace `YOUR_DOCKERHUB_USERNAME` with your Docker Hub username.

```cmd
docker tag faralpha-flask:v2 YOUR_DOCKERHUB_USERNAME/faralpha-flask:v2
docker login
docker push YOUR_DOCKERHUB_USERNAME/faralpha-flask:v2
```

For a remote Kubernetes cluster, update the deployment manifest to use the pushed image.

**Note:** The image used in the final local Minikube deployment is `faralpha-flask:v2`. The Docker Hub push commands are provided as instructions; they do not indicate that an image has already been pushed.

## 6. Kubernetes Deployment

The application is deployed using Kubernetes manifests.

### Step 1: Start Minikube

```cmd
minikube start --driver=docker
```

### Step 2: Enable Metrics Server

```cmd
minikube addons enable metrics-server
```

### Step 3: Apply MongoDB Secret

```cmd
kubectl apply -f kubernetes/mongodb-secrets.yaml
```

### Step 4: Create Persistent Volume

```cmd
kubectl apply -f kubernetes/mongodb-pv.yaml
```

### Step 5: Create Persistent Volume Claim

```cmd
kubectl apply -f kubernetes/mongodb-pvc.yaml
```

### Step 6: Deploy MongoDB StatefulSet

```cmd
kubectl apply -f kubernetes/mongodb-statefulset.yaml
```

### Step 7: Create MongoDB Service

```cmd
kubectl apply -f kubernetes/mongodb-service.yaml
```

### Step 8: Deploy Flask Application

```cmd
kubectl apply -f kubernetes/flask-deployment.yaml
```

### Step 9: Create Flask Service

```cmd
kubectl apply -f kubernetes/flask-service.yaml
```

### Step 10: Configure Horizontal Pod Autoscaler

```cmd
kubectl apply -f kubernetes/flask-hpa.yaml
```

### Verify deployment

```cmd
kubectl get pods
kubectl get deployments
kubectl get services
kubectl get pv,pvc
kubectl get hpa
```

## 7. Kubernetes Architecture

The deployment consists of the following components:

- **Flask Deployment:** Runs two application replicas initially.
- **Flask Service:** Exposes the Flask application through a NodePort service.
- **MongoDB StatefulSet:** Runs the MongoDB database with persistent storage.
- **MongoDB Service:** Provides internal access to MongoDB through a ClusterIP service.
- **Persistent Volume:** Provides storage for MongoDB data.
- **Persistent Volume Claim:** Requests storage for the MongoDB StatefulSet.
- **Kubernetes Secret:** Stores MongoDB authentication credentials.
- **HPA:** Automatically adjusts the number of Flask replicas based on CPU utilization.

## 8. Kubernetes DNS and Service Communication

Kubernetes provides DNS-based service discovery through CoreDNS.

The Flask application connects to MongoDB using the service name:

```text
mongodb
```

The MongoDB connection URI follows this structure:

```text
mongodb://USERNAME:PASSWORD@mongodb:27017/flask_db?authSource=admin
```

Here:

- `mongodb` is the MongoDB Kubernetes Service name.
- `27017` is the MongoDB default port.
- `flask_db` is the application database.
- `authSource=admin` specifies the authentication database.

Within the same Kubernetes namespace, the Flask pod can resolve the MongoDB Service name through Kubernetes DNS.

The fully qualified service DNS name is:

```text
mongodb.default.svc.cluster.local
```

The Flask application communicates with MongoDB through the internal ClusterIP Service. MongoDB does not need to be exposed externally.

## 9. Resource Requests and Limits

The following resource configurations are applied to the Flask containers:

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 200m | 500m |
| Memory | 250Mi | 500Mi |

These values reserve the minimum requested resources and define the maximum resource consumption allowed for each container.

## 10. Persistent Storage

MongoDB uses Kubernetes Persistent Volume and Persistent Volume Claim.

| Configuration | Value |
|---|---|
| PV Name | mongodb-pv |
| PVC Name | mongodb-pvc |
| Storage Capacity | 1Gi |
| Access Mode | ReadWriteOnce |
| Storage Class | manual |
| Mount Path | /data/db |

The MongoDB StatefulSet mounts the PVC at `/data/db`, allowing database files to persist beyond individual pod restarts.

**Storage limitation:** The current implementation uses Minikube `hostPath` storage for local development and testing. It is not a production-grade shared storage solution.

## 11. Horizontal Pod Autoscaling

The Horizontal Pod Autoscaler automatically adjusts the number of Flask replicas based on CPU utilization.

Configuration:

| Parameter | Value |
|---|---|
| Minimum Replicas | 2 |
| Maximum Replicas | 5 |
| CPU Utilization Target | 70% |
| CPU Request | 200m |

The HPA uses CPU utilization relative to the configured CPU request.

### Verify HPA

```cmd
kubectl get hpa
```

### Monitor autoscaling

```cmd
kubectl get hpa -w
```

### Monitor Flask pods

```cmd
kubectl get pods -l app=flask -w
```

## 12. Load Testing and Autoscaling Results

A Python load-testing script was used to send concurrent HTTP requests to a temporary CPU-intensive testing endpoint.

The testing endpoint was used only during autoscaling verification and was removed from the final application.

### Load Testing Configuration

- Concurrent workers: 20
- Requests per batch: 20
- Test duration: Approximately 90 seconds
- Request timeout: 60 seconds

### Observed Results

| Test Stage | Flask Replicas |
|---|---:|
| Initial state | 2 |
| During increased CPU load | 4 |
| Peak scaling | 5 |
| After load stopped | 2 |

The HPA CPU utilization reached approximately 223% during the scale-up test.

The successful load-testing run recorded:

- 11 batches
- 20 requests per batch
- 220 successful HTTP responses
- 0 failed requests

After the load test completed, the HPA scaled the Flask Deployment back to its minimum of two replicas.

### Final Application State

The temporary `/load` endpoint was removed after testing. The clean application image `faralpha-flask:v2` was restored for the final deployment.

## 13. API Testing

Start or access the Flask Service:

```cmd
minikube service flask-service --url
```

Keep the terminal running if Minikube provides a tunnel URL.

Use the URL returned by the command in the following requests. Replace `SERVICE_URL` with that URL.

### Test Homepage

```cmd
curl SERVICE_URL/
```

### Insert Data

```cmd
curl -X POST SERVICE_URL/data -H "Content-Type: application/json" -d "{\"name\":\"Jaswant\",\"project\":\"FarAlpha Kubernetes\"}"
```

### Retrieve Data

```cmd
curl SERVICE_URL/data
```

### Expected Results

- Homepage returns the welcome message and current timestamp.
- POST request inserts a JSON document into MongoDB.
- GET request retrieves the stored documents.

## 14. Design Decisions

1. **Flask Deployment:** Used a Deployment to manage multiple application replicas and provide application availability.
2. **MongoDB StatefulSet:** Used a StatefulSet to manage the database pod with stable identity and persistent storage.
3. **ClusterIP Service:** Kept MongoDB internal to the Kubernetes cluster.
4. **NodePort Service:** Made the Flask application accessible for local testing.
5. **Persistent Storage:** Used PV and PVC to retain MongoDB data.
6. **Kubernetes Secrets:** Used Secrets to provide MongoDB authentication credentials to the application.
7. **HPA:** Configured CPU-based scaling to handle increased application load.
8. **Resource Management:** Set CPU and memory requests and limits to manage container resource consumption.

## 15. Screenshots and Evidence

The `screenshots/` directory contains evidence of the Kubernetes deployment and testing process.

The evidence includes:

- Minikube cluster status
- Flask and MongoDB pod status
- Kubernetes Services
- Persistent Volume and Persistent Volume Claim
- MongoDB StatefulSet
- HPA configuration and status
- Flask deployment status
- API testing results
- MongoDB logs
- Resource utilization
- HPA scale-up from 2 to 5 replicas
- HPA scale-down from 5 to 2 replicas

## 16. Security Notes

- MongoDB credentials are provided through Kubernetes Secrets.
- Do not commit real credentials or secret manifests containing actual passwords to a public repository.
- Use placeholder credentials in example configuration files.
- Add actual secret files to `.gitignore`.
- Use environment-specific credentials and rotate any credentials that have been exposed.

## 17. Conclusion

The project successfully demonstrates deploying a Flask application with MongoDB on a local Kubernetes cluster using Minikube.

The implementation includes containerization, multiple Flask replicas, MongoDB StatefulSet, persistent storage, internal Kubernetes DNS-based communication, resource requests and limits, and CPU-based Horizontal Pod Autoscaling.

The autoscaling test successfully demonstrated scaling from two to five Flask replicas under increased load and returning to two replicas after the load stopped.

The final deployment uses the clean Flask application without the temporary load-testing endpoint.