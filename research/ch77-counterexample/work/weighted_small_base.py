"""Exact finite certificates for the small weighted base lemma."""

from itertools import combinations
import json


CERTIFICATE = {
    (0, 1, 1): (0, "x"),
    (0, 1, 2): ("x", "y"),
    (0, 1, 3): ("x", "y"),
    (0, 2, 2): (1, "x"),
    (0, 2, 3): ("x", "y"),
    (0, 3, 3): (2, "x"),
    (1, 2, 2): (1, "x"),
    (1, 2, 3): (1, "y"),
    (1, 3, 3): (1, 2),
    (2, 3, 3): (1, 2),
}


def check_disjoint(adjacency, deleted, expected):
    kept = [v for v in adjacency if v not in deleted]
    assert len(kept) == expected, (deleted, kept, expected)
    for u, v in combinations(kept, 2):
        assert adjacency[u].isdisjoint(adjacency[v]), (
            u, v, adjacency[u] & adjacency[v], deleted
        )


def add_joined_interface(adjacency, a, d, e, label):
    adjacency["x"] = {"y"}
    adjacency["y"] = set()
    for i in range(a + 1):
        adjacency[label(i)].add("x")
    for j in range(a + 1, 3):
        adjacency["x"].add(label(j))
    for i in range(e - 2, d):
        adjacency[label(i)].add("y")
    for j in range(d, e + 1):
        adjacency["y"].add(label(j))


def check_symbolic_certificate():
    triples = {
        (a, d, e)
        for a in range(3)
        for d in range(a + 1, 4)
        for e in range(d, 4)
    }
    assert triples == CERTIFICATE.keys()
    for (a, d, e), deleted in CERTIFICATE.items():
        local = {i: {i + 1} for i in range(-1, 3)}
        add_joined_interface(local, a, d, e, lambda i: i)
        check_disjoint(local, deleted, 4)
    return len(triples)


def check_embedding(g):
    for (a, d, e), deleted in CERTIFICATE.items():
        adjacency = {i: {(i + 1) % g} for i in range(g)}
        add_joined_interface(adjacency, a, d, e, lambda i: i % g)
        check_disjoint(adjacency, deleted, g)


def interface_list(g):
    result = []
    for i in range(g):
        j, k = (i + 1) % g, (i + 2) % g
        for targets in ({j}, {k}, {j, k}):
            result.append(({i}, targets, None))
        result.append(({i, j}, {k}, j))
    return result


def install_interface(adjacency, name, interface):
    incoming, outgoing, cycle_deletion = interface
    adjacency[name] = set(outgoing)
    for i in incoming:
        adjacency[i].add(name)
    return name if cycle_deletion is None else cycle_deletion


def check_unjoined(g):
    interfaces = interface_list(g)
    for interface in interfaces:
        adjacency = {i: {(i + 1) % g} for i in range(g)}
        deletion = install_interface(adjacency, "x", interface)
        check_disjoint(adjacency, {deletion}, g)
    for left in interfaces:
        for right in interfaces:
            adjacency = {i: {(i + 1) % g} for i in range(g)}
            deleted = {
                install_interface(adjacency, "x", left),
                install_interface(adjacency, "y", right),
            }
            if len(deleted) == 1:
                # Both doubleton interfaces select the same cycle row.
                deleted.add("x")
            check_disjoint(adjacency, deleted, g)
    return {"g": g, "single_interface": len(interfaces),
            "unjoined_interface_pair": len(interfaces) ** 2}


def main():
    symbolic_count = check_symbolic_certificate()
    embedding_g = [7, 12, 14, 77]
    for g in embedding_g:
        check_embedding(g)
    unjoined = [check_unjoined(g) for g in (7, 12)]
    print(json.dumps({
        "status": "pass",
        "symbolic_joined_certificate": symbolic_count,
        "embedding_g": embedding_g,
        "unjoined_check": unjoined,
        "scope": "finite certificates for the proved at-most-two-outsider lemma",
    }, indent=2))


if __name__ == "__main__":
    main()
