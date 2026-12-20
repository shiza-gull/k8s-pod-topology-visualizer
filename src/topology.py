def build_topology(v1, networking_v1):

    topology = {
        "nodes": [],
        "edges": []
    }

    # Retrieve Pods
    pods = v1.list_pod_for_all_namespaces()

    for pod in pods.items:
        topology["nodes"].append({
            "id": pod.metadata.name,
            "type": "Pod",
            "namespace": pod.metadata.namespace,
            "status": pod.status.phase,
            "ip": pod.status.pod_ip
        })

    # Retrieve Services
    services = v1.list_service_for_all_namespaces()

    for service in services.items:

        topology["nodes"].append({
            "id": service.metadata.name,
            "type": "Service",
            "namespace": service.metadata.namespace,
            "cluster_ip": service.spec.cluster_ip
        })

        selector = service.spec.selector

        if not selector:
            continue

        label_selector = ",".join(
            f"{key}={value}" for key, value in selector.items()
        )

        matching_pods = v1.list_namespaced_pod(
            namespace=service.metadata.namespace,
            label_selector=label_selector
        )

        for pod in matching_pods.items:
            topology["edges"].append({
                "source": service.metadata.name,
                "target": pod.metadata.name,
                "relationship": "routes_to"
            })

    # Retrieve Ingresses
    ingresses = networking_v1.list_ingress_for_all_namespaces()

    for ingress in ingresses.items:

        topology["nodes"].append({
            "id": ingress.metadata.name,
            "type": "Ingress",
            "namespace": ingress.metadata.namespace
        })

        if not ingress.spec.rules:
            continue

        for rule in ingress.spec.rules:

            if not rule.http or not rule.http.paths:
                continue

            for path in rule.http.paths:

                service_name = path.backend.service.name

                topology["edges"].append({
                    "source": ingress.metadata.name,
                    "target": service_name,
                    "relationship": "routes_to"
                })

    return topology
    