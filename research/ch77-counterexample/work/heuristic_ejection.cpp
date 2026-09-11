// Bounded search for a 77-vertex, outdegree-7 digraph of directed girth >=12.
// The state always has girth >=12 and outdegree <=7. A proposal adds one
// outgoing arc at a deficient vertex and removes edges from short return paths.
// Failure to reach 539 arcs has no exclusion meaning beyond this search trace.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int N = 77;
constexpr int R = 7;
struct Graph {
    std::array<std::vector<int>, N> adj;
    int size = 0;
    bool has(int u, int v) const {
        return std::find(adj[u].begin(), adj[u].end(), v) != adj[u].end();
    }
    void add(int u, int v) { adj[u].push_back(v); ++size; }
    void erase(int u, int v) {
        auto it = std::find(adj[u].begin(), adj[u].end(), v);
        if (it == adj[u].end()) throw std::runtime_error("missing arc");
        adj[u].erase(it); --size;
    }
};

// Return a shortest directed s -> t path of length <=10, or an empty vector.
std::vector<std::pair<int, int>> return_path(const Graph& g, int s, int t) {
    std::array<int, N> distance, parent, queue;
    distance.fill(-1);
    int first = 0, last = 0;
    queue[last++] = s; distance[s] = 0;
    while (first < last && distance[t] < 0) {
        int u = queue[first++];
        if (distance[u] == 10) continue;
        for (int v : g.adj[u]) if (distance[v] < 0) {
            distance[v] = distance[u] + 1; parent[v] = u;
            queue[last++] = v;
        }
    }
    std::vector<std::pair<int, int>> path;
    if (distance[t] < 0) return path;
    for (int v = t; v != s; v = parent[v]) path.emplace_back(parent[v], v);
    return path;
}

Graph seed_graph() {
    // Delete vertex 77 from C_78 with forward steps 1,...,7.
    Graph g;
    for (int u = 0; u < N; ++u)
        for (int step = 1; step <= R; ++step) {
            int v = (u + step) % 78;
            if (v < N) g.add(u, v);
        }
    return g;
}

void validate(const Graph& g) {
    int size = 0;
    for (int u = 0; u < N; ++u) {
        if (g.adj[u].size() > R) throw std::runtime_error("degree overflow");
        std::array<bool, N> seen{};
        for (int v : g.adj[u]) {
            if (v == u || v < 0 || v >= N || seen[v])
                throw std::runtime_error("invalid adjacency");
            seen[v] = true; ++size;
            if (!return_path(g, v, u).empty())
                throw std::runtime_error("short directed cycle");
        }
    }
    if (size != g.size) throw std::runtime_error("size mismatch");
}

void write_graph(const Graph& g, const std::string& filename) {
    validate(g);
    int minimum_degree = R;
    for (const auto& row : g.adj) minimum_degree = std::min(minimum_degree, int(row.size()));
    std::ofstream out(filename);
    out << "{\n  \"n\": 77,\n  \"r\": " << minimum_degree
        << ",\n  \"target_r\": 7,\n  \"adjacency\": [\n";
    for (int u = 0; u < N; ++u) {
        auto row = g.adj[u]; std::sort(row.begin(), row.end());
        out << "    [";
        for (size_t j = 0; j < row.size(); ++j) {
            if (j) out << ", ";
            out << row[j];
        }
        out << "]" << (u + 1 == N ? "\n" : ",\n");
    }
    out << "  ]\n}\n";
}

int main(int argc, char** argv) {
    if (argc != 4) {
        std::cerr << "usage: heuristic_ejection SEED ITERATIONS OUTPUT.json\n";
        return 2;
    }
    const uint64_t seed = std::stoull(argv[1]);
    const uint64_t iterations = std::stoull(argv[2]);
    std::mt19937_64 random(seed);
    // Explicit modulus sampling avoids library-dependent distributions.
    auto pick = [&](uint64_t n) { return random() % n; };
    const Graph initial = seed_graph();
    Graph g = initial, best = g;
    int best_added_arcs = 0;
    validate(g); write_graph(best, argv[3]);
    uint64_t accepted = 0, neutral = 0, losses = 0, improvements = 0;
    std::cout << "{\"algorithm\":\"girth_preserving_ejection_v2\",\"seed\":"
              << seed << ",\"iterations\":" << iterations
              << ",\"initial_arcs\":" << g.size << "}\n";
    for (uint64_t iteration = 1; iteration <= iterations; ++iteration) {
        if (iteration > 1 && (iteration - 1) % 50000 == 0) {
            validate(g);
            std::cout << "{\"iteration\":" << iteration - 1
                      << ",\"current_arcs\":" << g.size
                      << ",\"best_arcs\":" << best.size
                      << ",\"best_added_arcs\":" << best_added_arcs
                      << ",\"accepted\":" << accepted << "}\n";
            std::cout.flush();
            g = best;
        }
        std::vector<int> deficient;
        for (int u = 0; u < N; ++u)
            if (g.adj[u].size() < R) deficient.push_back(u);
        if (deficient.empty()) break;
        int u = deficient[pick(deficient.size())];
        int v = pick(N);
        if (u == v || g.has(u, v)) continue;
        Graph proposal = g;
        int removed = 0;
        while (true) {
            auto path = return_path(proposal, v, u);
            if (path.empty()) break;
            auto edge = path[pick(path.size())];
            proposal.erase(edge.first, edge.second);
            if (++removed > 3) break;
        }
        if (removed > 3) continue;
        proposal.add(u, v);
        const int delta = proposal.size - g.size;
        // Cool repeatedly from T=0.4 to T=0.025; deterministic restart at the
        // best state after 50,000 proposals prevents unbounded deterioration.
        const double phase = double(iteration % 50000) / 50000.0;
        const double temperature = 0.4 * (1.0 - phase) + 0.025 * phase;
        bool accept = delta >= 0;
        if (!accept) {
            const double uniform = double(random() >> 11) * 0x1.0p-53;
            accept = uniform < std::exp(double(delta) / temperature);
        }
        if (accept) {
            g = std::move(proposal); ++accepted;
            if (delta == 0) ++neutral;
            if (delta < 0) ++losses;
            if (delta > 0) ++improvements;
            if (g.size > best.size) {
                best = g; write_graph(best, argv[3]);
                best_added_arcs = 0;
                for (int source = 0; source < N; ++source)
                    for (int target : best.adj[source])
                        best_added_arcs += !initial.has(source, target);
                std::cout << "{\"iteration\":" << iteration
                          << ",\"new_best_arcs\":" << best.size << "}\n";
                std::cout.flush();
            } else if (g.size == best.size) {
                int added_arcs = 0;
                for (int source = 0; source < N; ++source)
                    for (int target : g.adj[source])
                        added_arcs += !initial.has(source, target);
                if (added_arcs > best_added_arcs) {
                    best = g; best_added_arcs = added_arcs;
                }
            }
        }
    }
    validate(g); write_graph(best, argv[3]);
    std::cout << "{\"best_arcs\":" << best.size
              << ",\"best_added_arcs\":" << best_added_arcs
              << ",\"accepted\":" << accepted << ",\"neutral\":" << neutral
              << ",\"losses\":" << losses << ",\"improvements\":"
              << improvements << "}\n";
}
