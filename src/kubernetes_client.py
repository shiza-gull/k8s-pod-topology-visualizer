from kubernetes import client, config


def connect_to_cluster():
    try:
        config.load_kube_config()

        v1 = client.CoreV1Api()
        networking_v1 = client.NetworkingV1Api()

        print("Successfully connected to Kubernetes cluster!")

        return v1, networking_v1

    except Exception as e:
        print(f"Failed to connect: {e}")
        return None, None


def get_pods(v1):
    pods = v1.list_pod_for_all_namespaces()

    for pod in pods.items:
        print(
            f"Namespace: {pod.metadata.namespace}, "
            f"Pod: {pod.metadata.name}, "
            f"Status: {pod.status.phase}"
        )


def get_services(v1):
    services = v1.list_service_for_all_namespaces()

    print("\n--- Kubernetes Services ---")

    for service in services.items:
        print(
            f"Namespace: {service.metadata.namespace}, "
            f"Service: {service.metadata.name}, "
            f"Type: {service.spec.type}, "
            f"Cluster IP: {service.spec.cluster_ip}"
        )


def get_service_pod_relationships(v1):
    services = v1.list_service_for_all_namespaces()

    print("\n--- Service to Pod Relationships ---")

    for service in services.items:
        selector = service.spec.selector

        if not selector:
            continue

        label_selector = ",".join(
            f"{key}={value}" for key, value in selector.items()
        )

        pods = v1.list_namespaced_pod(
            namespace=service.metadata.namespace,
            label_selector=label_selector
        )

        for pod in pods.items:
            print(
                f"Service: {service.metadata.name} "
                f"--> Pod: {pod.metadata.name}"
            )
def get_ingresses(networking_v1):

    ingresses = networking_v1.list_ingress_for_all_namespaces()

    print("\n--- Kubernetes Ingresses ---")

    for ingress in ingresses.items:

        print(
            f"Namespace: {ingress.metadata.namespace}, "
            f"Ingress: {ingress.metadata.name}"
        )

        if ingress.spec.rules:

            for rule in ingress.spec.rules:

                print(f"Host: {rule.host}")

                if rule.http and rule.http.paths:

                    for path in rule.http.paths:

                        print(
                            f"Path: {path.path}, "
                            f"Service: {path.backend.service.name}, "
                            f"Port: {path.backend.service.port.number}"
                        )

if __name__ == "__main__":

    api, networking_api = connect_to_cluster()

    if api and networking_api:
        get_pods(api)
        get_services(api)
        get_service_pod_relationships(api)
        get_ingresses(networking_api)