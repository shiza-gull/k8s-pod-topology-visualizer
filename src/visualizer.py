from collections import defaultdict

from graphviz import Digraph


# Visual style for each resource type
NODE_STYLES = {
    "Ingress": {"shape": "hexagon", "fillcolor": "#FDE2C4", "color": "#D9822B"},
    "Service": {"shape": "box", "fillcolor": "#D6E6FB", "color": "#2F6FC7",
                "style": "filled,rounded"},
    "Pod": {"shape": "box", "fillcolor": "#DFF3E0", "color": "#3C9A48",
            "style": "filled,rounded"},
}

STATUS_COLORS = {
    "Running": "#2E7D32",
    "Succeeded": "#607D8B",
    "Pending": "#F9A825",
    "Failed": "#C62828",
    "Unknown": "#6D4C41",
}

# How many unconnected resources to place side by side in one row
# inside a namespace box. Keeps the image from becoming very wide or tall.
GRID_COLUMNS = 3


def _label(node):
    """Build an HTML-like label: type on top (small), name in bold."""
    node_type = node["type"]
    name = node["id"]
    lines = [
        f'<FONT POINT-SIZE="12" COLOR="#555555">{node_type}</FONT>',
        f"<B>{name}</B>",
    ]
    if node_type == "Pod":
        status = node.get("status") or "Unknown"
        color = STATUS_COLORS.get(status, "#333333")
        lines.append(f'<FONT POINT-SIZE="13" COLOR="{color}">● {status}</FONT>')
    return "<" + "<BR/>".join(lines) + ">"


def generate_diagram(
    topology,
    output_path="generated_images/kubernetes_topology",
    exclude_namespaces=None,
    dpi=200,
):
    """
    Render the topology as a PNG.

    output_path        – file path without extension
    exclude_namespaces – e.g. ["kube-system", "local-path-storage"] to hide
                         system resources and keep the diagram focused
    dpi                – output resolution; 200 gives sharp text on most screens
    """
    exclude = set(exclude_namespaces or [])
    nodes = [n for n in topology["nodes"] if n.get("namespace") not in exclude]
    # Hide the built-in "kubernetes" API-server service; it is not part of the app
    nodes = [n for n in nodes if not (n["type"] == "Service" and n["id"] == "kubernetes")]
    node_ids = {n["id"] for n in nodes}
    edges = [
        e for e in topology["edges"]
        if e["source"] in node_ids and e["target"] in node_ids
    ]

    graph = Digraph(
        "Kubernetes_Topology",
        format="png",
        graph_attr={
            # Left-to-right: Ingress -> Service -> Pod reads across the page,
            # and many pods stack downward instead of making one huge row.
            "rankdir": "LR",
            "dpi": str(dpi),
            "nodesep": "0.35",
            "ranksep": "1.0",
            "pad": "0.4",
            "fontname": "Helvetica",
            "fontsize": "28",
            "labelloc": "t",
            "label": "Kubernetes Pod Topology",
            "splines": "spline",
            "newrank": "true",
            "bgcolor": "white",
        },
        node_attr={
            "style": "filled",
            "fontname": "Helvetica",
            "fontsize": "16",
            "margin": "0.25,0.12",
            "penwidth": "1.6",
        },
        edge_attr={
            "fontname": "Helvetica",
            "fontsize": "12",
            "fontcolor": "#666666",
            "color": "#555555",
            "penwidth": "1.6",
            "arrowsize": "0.9",
        },
    )

    connected = {e["source"] for e in edges} | {e["target"] for e in edges}

    # Group resources into one box per namespace
    by_namespace = defaultdict(list)
    for node in nodes:
        by_namespace[node.get("namespace") or "unknown"].append(node)

    for namespace in sorted(by_namespace, reverse=True):
        with graph.subgraph(name=f"cluster_{namespace}") as ns:
            ns.attr(
                label=f"namespace: {namespace}",
                fontsize="20",
                fontname="Helvetica-Bold",
                style="rounded,dashed",
                color="#999999",
                labeljust="l",
                margin="16",
            )

            for node in by_namespace[namespace]:
                style = dict(NODE_STYLES.get(node["type"], {}))
                ns.node(node["id"], label=_label(node), **style)

            # Unconnected resources would otherwise all pile into the first
            # column. Link them with invisible edges so they wrap into a grid.
            loose = [n["id"] for n in by_namespace[namespace]
                     if n["id"] not in connected]
            for i in range(0, len(loose), GRID_COLUMNS):
                row = loose[i:i + GRID_COLUMNS]
                for a, b in zip(row, row[1:]):
                    ns.edge(a, b, style="invis")

    for edge in edges:
        graph.edge(edge["source"], edge["target"], label=edge["relationship"])

    output_file = graph.render(output_path, cleanup=True)
    print(f"Topology diagram generated successfully: {output_file}")
    return output_file