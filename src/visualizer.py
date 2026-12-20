from graphviz import Digraph


def generate_diagram(topology):

    graph = Digraph(
        "Kubernetes_Topology",
        format="png",
        graph_attr={
            "rankdir": "TB",
            "nodesep": "0.6",
            "ranksep": "0.8",
            "fontsize": "22",
            "labelloc": "t",
            "label": "Kubernetes Pod Topology",
            "splines": "ortho"
        },
        node_attr={
            "style": "filled",
            "fontname": "Arial",
            "fontsize": "16",
            "width": "2",
            "height": "1",
            "margin": "0.2"
        },
                edge_attr={
            "fontsize": "13",
            "penwidth": "1.5"
        }
    )

    # Create nodes
    for node in topology["nodes"]:

        node_id = node["id"]
        node_type = node["type"]

        if node_type == "Ingress":
            graph.node(
                node_id,
                label=f"Ingress\n{node_id}",
                shape="diamond"
            )

        elif node_type == "Service":
            graph.node(
                node_id,
                label=f"Service\n{node_id}",
                shape="box"
            )

        elif node_type == "Pod":
            graph.node(
                node_id,
                label=f"Pod\n{node_id}\n{node['status']}",
                shape="ellipse"
            )

    # Create relationships
    for edge in topology["edges"]:

        graph.edge(
            edge["source"],
            edge["target"],
            label=edge["relationship"]
        )

    # Generate PNG
    graph.render(
        "generated_images/kubernetes_topology",
        cleanup=True
    )

    print("Topology diagram generated successfully!")