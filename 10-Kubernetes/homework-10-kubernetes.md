# ML Zoomcamp 2026 – Homework 10: Kubernetes

**Author:** Orlando Abreu Gomes
**Module:** 10 – Kubernetes and TensorFlow Serving
**Deadline:** 14 December 2026

## Objective

Deploy the subscription-prediction model from Module 5 to a local Kubernetes cluster created with `kind`. The steps are:

1. Run the model locally in Docker and check the response.
2. Create a named `kind` cluster.
3. Load the local Docker image into the cluster.
4. Deploy the API (Deployment), expose it (Service) and configure autoscaling (HPA).
5. Test the service through port forwarding.

The API returns a JSON object with two fields:

- `conversion_probability`: a number
- `conversion`: a boolean

## Environment

| Tool | Version |
|---|---|
| OS | Ubuntu 24.04 (Acer Nitro AN515-54) |
| kind | 0.33.0 |
| kubectl (client) | v1.37.4 |
| Kustomize | v5.8.1 |

## Step-by-step

### 1. Build and test the image locally

```bash
cd cohorts/2026/homework/05-deployment
docker build -t zoomcamp-model:2026-hw10 .
docker run --rm -p 9696:9696 zoomcamp-model:2026-hw10
python q6_test.py          # in a second terminal
cd ../10-kubernetes
```

Stop the local container before testing through Kubernetes, because both use port 9696.

### 2. Create a named cluster

```bash
kind create cluster --name mlzoomcamp-2026
kubectl cluster-info --context kind-mlzoomcamp-2026
kubectl get services --context kind-mlzoomcamp-2026
```

Using a named cluster and `--context` keeps the commands from targeting another local cluster by accident.

### 3. Load the image into the cluster

`kind` nodes have their own image store and cannot see the images in the host's Docker daemon, so the image has to be loaded:

```bash
kind load docker-image zoomcamp-model:2026-hw10 --name mlzoomcamp-2026
```

If this step is skipped, the pod fails with `ErrImagePull` / `ImagePullBackOff`.

### 4. Deploy the API

```bash
kubectl apply -f deployment.yaml --context kind-mlzoomcamp-2026
kubectl get pods --context kind-mlzoomcamp-2026
```

Key parts of `deployment.yaml`:

```yaml
metadata:
  name: subscription
spec:
  selector:
    matchLabels:
      app: subscription
  template:
    metadata:
      labels:
        app: subscription
    spec:
      containers:
        - name: subscription
          image: zoomcamp-model:2026-hw10
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 9696
          readinessProbe:
            httpGet:
              path: /health
              port: 9696
```

### 5. Expose the deployment

```bash
kubectl apply -f service.yaml --context kind-mlzoomcamp-2026
kubectl get service subscription --context kind-mlzoomcamp-2026
kubectl get endpoints subscription --context kind-mlzoomcamp-2026
```

The Service uses the `ClusterIP` type (port `80` → targetPort `9696`). Its selector `app: subscription` matches the pod labels. The endpoints check confirmed it: `subscription   10.244.0.5:9696`.

### 6. Test through port forwarding

Terminal 1 (keep it open; `port-forward` runs until stopped):

```bash
kubectl port-forward service/subscription 9696:80 --context kind-mlzoomcamp-2026
```

Terminal 2:

```bash
curl http://localhost:9696/health
python ../05-deployment/q6_test.py
```

### 7. Autoscaling (HPA)

```bash
kubectl apply -f hpa.yaml --context kind-mlzoomcamp-2026
kubectl get hpa subscription-hpa --context kind-mlzoomcamp-2026
```

The supplied `hpa.yaml` sets a range of 1 to 3 replicas (`maxReplicas: 3`).

## Answers

| # | Question | Answer | How it was found |
|---|---|---|---|
| 1 | Local container schema: `conversion_probability` (3 decimals) | **0.770** | Ran the container and `q6_test.py` |
| 2 | Environment check | **kind version 0.33.0 / Client Version: v1.37.4 / Kustomize Version: v5.8.1** | `kind --version`, `kubectl version --client` |
| 3 | Smallest deployable computing unit in Kubernetes | **Pod** | Concept: a Deployment manages Pods; a Service routes to Pods |
| 4 | Type of the default `kubernetes` service | **ClusterIP** | `kubectl get services` |
| 5 | Command that loads a local image into kind | **`kind load docker-image`** | Step 3 |
| 6 | Container port of the deployment | **9696** | `containerPort` in `deployment.yaml` |
| 7 | Selector that routes traffic to the deployment | **`app: subscription`** | `service.yaml` selector, confirmed with `kubectl get endpoints` |
| 8 | `maxReplicas` in `hpa.yaml` | **3** | `hpa.yaml` |
| 9 | One practical idea from the module | See below | — |

### Question 9 – Reflection

> One practical idea I took from this module is to use Kubernetes when I need to offer a service that may have to scale to handle many requests while keeping a good response time.

### **Clean up** when finished to free memory:

```bash
kind delete cluster --name mlzoomcamp-2026
```
