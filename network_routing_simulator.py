"""
Project 2: Network Routing Simulator (OSPF-style)
Algorithm: Dijkstra with a min-heap, run once per router
Input : routers + links with costs
Output: a routing table for every router (destination, next hop, total cost, path)
"""
import heapq

# ---- Same campus graph as the lecture, treated as routers ----
ROUTERS = ["A", "B", "C", "D", "E", "F"]
LINKS = [  # undirected: (router1, router2, link cost)
    ("A", "B", 4), ("A", "C", 3), ("B", "C", 2),
    ("B", "D", 7), ("C", "D", 5), ("C", "E", 8),
    ("D", "E", 2), ("D", "F", 6), ("E", "F", 3),
]


def build_graph(routers, links):
    g = {r: [] for r in routers}
    for u, v, w in links:
        if w < 0:
            raise ValueError("Dijkstra needs non-negative costs")
        g[u].append((v, w))
        g[v].append((u, w))
    return g


def dijkstra(graph, source):
    dist = {n: float("inf") for n in graph}
    parent = {n: None for n in graph}
    dist[source] = 0
    heap = [(0, source)]
    settled = set()
    while heap:
        d, u = heapq.heappop(heap)
        if u in settled:
            continue
        settled.add(u)                      # closest unsettled node: final
        for v, w in graph[u]:
            if d + w < dist[v]:             # relax
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, parent


def path_to(parent, target):
    path = []
    while target is not None:
        path.append(target)
        target = parent[target]
    return path[::-1]


def routing_table(graph, router):
    dist, parent = dijkstra(graph, router)
    table = {}
    for dest in graph:
        if dest == router:
            continue
        path = path_to(parent, dest)
        reachable = dist[dest] != float("inf")
        table[dest] = {
            "next_hop": path[1] if reachable and len(path) > 1 else None,
            "cost": dist[dest],
            "path": " -> ".join(path) if reachable else "unreachable",
        }
    return table


def print_table(router, table):
    print(f"\nRouting table of router {router}")
    print(f"{'Dest':<6}{'Next hop':<10}{'Cost':<6}Path")
    print("-" * 36)
    for dest, row in sorted(table.items()):
        print(f"{dest:<6}{str(row['next_hop']):<10}{row['cost']:<6}{row['path']}")


def simulate_failure(routers, links, down):
    """Remove one link, rebuild the graph, and recompute (like OSPF reconverging)."""
    remaining = [l for l in links if {l[0], l[1]} != set(down)]
    return build_graph(routers, remaining)


if __name__ == "__main__":
    graph = build_graph(ROUTERS, LINKS)
    for r in ROUTERS:
        print_table(r, routing_table(graph, r))

    # Matches the lecture: distance A -> F must be 13
    assert routing_table(graph, "A")["F"]["cost"] == 13

    print("\n=== Link D-E goes DOWN ===")
    g2 = simulate_failure(ROUTERS, LINKS, ("D", "E"))
    print_table("A", routing_table(g2, "A"))
