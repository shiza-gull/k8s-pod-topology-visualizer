from kubernetes import client, config
from topology import build_topology
from visualizer import generate_diagram
import json


config.load_kube_config()

v1 = client.CoreV1Api()
networking_v1 = client.NetworkingV1Api()

topology = build_topology(v1, networking_v1)

print(json.dumps(topology, indent=4))


generate_diagram(topology, exclude_namespaces=["kube-system", "local-path-storage"])