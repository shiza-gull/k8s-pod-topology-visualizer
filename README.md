# Kubernetes Pod Topology Visualizer

A Python-based Kubernetes topology visualization tool that discovers cluster resources and maps their relationships to generate a visual representation of the Kubernetes environment.

The tool connects to a Kubernetes cluster using the Kubernetes Python Client, retrieves Pods, Services, and Ingress resources, identifies their relationships, and generates a topology diagram in PNG format using Graphviz.

The visualization represents the relationship between Kubernetes resources:

```text
Ingress --> Service --> Pod
```

---

## How It Works

The application follows a three-stage workflow:

1. **Discover** - Connects to the Kubernetes cluster using the configured kubeconfig and retrieves Pods, Services, and Ingress resources.

2. **Analyze** - Identifies relationships between resources:
   - Matches Services to Pods using label selectors.
   - Maps Ingress rules to their backend Services.
   - Collects relevant resource information, including namespaces, Pod status, and IP addresses.

3. **Visualize** - Builds a structured topology representation and uses Graphviz to generate a high-resolution PNG diagram showing the discovered resources and their relationships.

---

## Features

- Connects to an existing Kubernetes cluster.
- Discovers Pods, Services, and Ingress resources across namespaces.
- Maps Service-to-Pod relationships using label selectors.
- Maps Ingress-to-Service relationships.
- Displays Pod health status with colour coding (Running, Succeeded, Pending, Failed).
- Groups resources by namespace, each in its own box.
- Left-to-right layout that stays readable as the number of Pods grows.
- High-resolution output (200 DPI by default).
- Option to hide system namespaces such as `kube-system`.
- Hides the built-in `kubernetes` API-server Service, which is not part of your applications.
- Generates structured topology data in JSON format.

---

## Prerequisites

Make sure the following tools are installed:

- Python 3.12+
- Docker
- Kubernetes cluster (Kind or another configured cluster)
- kubectl
- Graphviz

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/shiza-gull/k8s-pod-topology-visualizer.git
cd k8s-pod-topology-visualizer
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Graphviz

Graphviz is required to render the topology diagram.

```bash
sudo apt update
sudo apt install graphviz
```

Verify the installation:

```bash
dot -V
```

---

## Kubernetes Configuration

Make sure your Kubernetes cluster is running and your kubeconfig is properly configured.

Verify cluster connectivity:

```bash
kubectl get nodes
```

The application uses the current Kubernetes context configured in your kubeconfig.

---

## Deploy Sample Resources

Sample Nginx Kubernetes manifests are provided in the `manifests/nginx/` directory.

Apply the manifests:

```bash
kubectl apply -f manifests/nginx/
```

Verify the deployed resources:

```bash
kubectl get pods
kubectl get services
kubectl get ingress
```

The sample deployment creates an Nginx Deployment with two replicas, a ClusterIP Service, and an Ingress resource.

---

## Usage

Run the application from the project root directory:

```bash
python src/main.py
```

The application will:

- Connect to the Kubernetes cluster.
- Discover available Pods, Services, and Ingress resources.
- Identify relationships between the discovered resources.
- Print the topology data in JSON format.
- Generate a Kubernetes topology diagram.

### Generated Output

The topology diagram is saved at:

```text
generated_images/kubernetes_topology.png
```

Example output for the sample Nginx manifests:

![Kubernetes Topology](docs/kubernetes_topology.png)

### Customizing the Diagram

`generate_diagram()` in `src/visualizer.py` accepts these options:

| Option | Default | Description |
|--------|---------|-------------|
| `exclude_namespaces` | `None` | List of namespaces to hide, e.g. `["kube-system", "local-path-storage"]` |
| `dpi` | `200` | Output resolution. Higher values give sharper but larger images |
| `output_path` | `generated_images/kubernetes_topology` | Output file path, without the `.png` extension |

`src/main.py` hides the `kube-system` and `local-path-storage` namespaces by default:

```python
generate_diagram(topology, exclude_namespaces=["kube-system", "local-path-storage"])
```

To show every namespace, call it without the option:

```python
generate_diagram(topology)
```

---

## Project Structure

```text
k8s-pod-topology-visualizer/
│
├── manifests/
│   └── nginx/
│       ├── deployment.yaml
│       ├── service.yaml
│       └── ingress.yaml
│
├── src/
│   ├── __init__.py
│   ├── kubernetes_client.py
│   ├── main.py
│   ├── topology.py
│   └── visualizer.py
│
├── docs/
│   └── kubernetes_topology.png   # example diagram used in this README
│
├── generated_images/             # created when you run the tool (not in git)
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `kubernetes` | Interacting with the Kubernetes API |
| `graphviz` | Generating topology diagrams |

**System dependency:** Graphviz must also be installed on the operating system for diagram rendering.

---

## Security Notes

- Kubernetes access uses the local kubeconfig configuration.
- The application retrieves cluster resources through API read operations.
- It does not modify existing cluster resources during topology discovery.
- Sensitive environment files are excluded from version control through `.gitignore`.
- Generated diagrams in `generated_images/` are excluded from version control. Only the example image in `docs/` is committed.
