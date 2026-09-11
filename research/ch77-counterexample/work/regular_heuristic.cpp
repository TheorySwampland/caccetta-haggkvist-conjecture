// Exact-outdegree proposals on 78 vertices. Only complete girth-12 proposals
// can become states; intermediate cycle-repair proposals may have short cycles.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <utility>
#include <vector>

constexpr int N = 78;
constexpr int R = 7;
using Graph = std::array<std::vector<int>, N>;
using Edge = std::pair<int, int>;
std::mt19937_64 random_engine;
uint64_t pick(uint64_t limit) { return random_engine() % limit; }
template<class T> void shuffle(std::vector<T>& values) {
    for (size_t i = values.size(); i > 1; --i) std::swap(values[i - 1], values[pick(i)]);
}
bool has(const Graph& g, int u, int v) {
    return std::find(g[u].begin(), g[u].end(), v) != g[u].end();
}
Graph seed_graph() {
    Graph g;
    for (int u = 0; u < N; ++u) for (int step = 1; step <= R; ++step) g[u].push_back((u + step) % N);
    return g;
}
void normalize(Graph& g) { for (auto& row : g) std::sort(row.begin(), row.end()); }

std::vector<Edge> short_cycle(const Graph& g, int start = 0) {
    for (int offset = 0; offset < N; ++offset) {
        int root = (start + offset) % N;
        std::array<int, N> distance, parent, queue;
        distance.fill(-1);
        distance[root] = 0;
        int first = 0, last = 0; queue[last++] = root;
        while (first < last) {
            int u = queue[first++];
            for (int v : g[u]) {
                if (v == root) {
                    std::vector<Edge> result{{u, root}};
                    while (u != root) { result.emplace_back(parent[u], u); u = parent[u]; }
                    return result;
                }
                if (distance[u] < 10 && distance[v] < 0) {
                    distance[v] = distance[u] + 1; parent[v] = u; queue[last++] = v;
                }
            }
        }
    }
    return {};
}

std::vector<int> safe_targets(const Graph& g, int tail) {
    Graph incoming;
    for (int u = 0; u < N; ++u) for (int v : g[u]) incoming[v].push_back(u);
    std::array<int, N> distance, queue;
    distance.fill(-1); distance[tail] = 0;
    int first = 0, last = 0; queue[last++] = tail;
    while (first < last) {
        int u = queue[first++];
        if (distance[u] == 10) continue;
        for (int v : incoming[u]) if (distance[v] < 0) {
            distance[v] = distance[u] + 1; queue[last++] = v;
        }
    }
    std::vector<int> result;
    for (int v = 0; v < N; ++v)
        if (v != tail && distance[v] < 0 && !has(g, tail, v)) result.push_back(v);
    return result;
}

std::array<int, N> indegrees(const Graph& g) {
    std::array<int, N> result{};
    for (const auto& row : g) for (int v : row) ++result[v];
    return result;
}
bool strict_graph(const Graph& g) {
    for (int u = 0; u < N; ++u) {
        if (g[u].size() != R) return false;
        std::array<bool, N> seen{};
        for (int v : g[u]) {
            if (u == v || v < 0 || v >= N || seen[v]) return false;
            seen[v] = true;
        }
    }
    return true;
}

bool recognized_circulant(const Graph& g) {
    Graph overlap;
    for (int u = 0; u < N; ++u) for (int v = u + 1; v < N; ++v) {
        int count = 0;
        for (int a : g[u]) count += has(g, v, a);
        if (count == R - 1) { overlap[u].push_back(v); overlap[v].push_back(u); }
    }
    for (const auto& row : overlap) if (row.size() != 2) return false;
    std::vector<int> order{0, overlap[0][0]};
    while (order.size() < N) {
        int last = order.back(), previous = order[order.size() - 2];
        int next = overlap[last][0] == previous ? overlap[last][1] : overlap[last][0];
        if (std::find(order.begin(), order.end(), next) != order.end()) return false;
        order.push_back(next);
    }
    for (int direction : {1, -1}) {
        bool okay = true;
        for (int position = 0; position < N && okay; ++position)
            for (int step = 1; step <= R; ++step)
                okay = okay && has(g, order[position], order[(position + direction * step + N) % N]);
        if (okay) return true;
    }
    return false;
}

std::vector<int> free_rows(int amount) {
    std::vector<int> rows;
    int start = pick(N);
    if (pick(2)) for (int j = 0; j < amount; ++j) rows.push_back((start + j) % N);
    else {
        while (int(rows.size()) < amount) {
            int u = pick(N);
            if (std::find(rows.begin(), rows.end(), u) == rows.end()) rows.push_back(u);
        }
    }
    shuffle(rows);
    return rows;
}

bool refill_proposal(const Graph& source, Graph& proposal) {
    static const int amount[] = {3, 7, 14, 21, 28};
    auto rows = free_rows(amount[pick(5)]);
    proposal = source;
    for (int u : rows) proposal[u].clear();
    for (int u : rows) {
        auto safe = safe_targets(proposal, u);
        if (safe.size() < R) return false;
        shuffle(safe);
        // Prefer six original neighbors, then leave one slot for a genuine
        // alternative when enough currently safe targets are available.
        if (pick(2)) std::stable_sort(safe.begin(), safe.end(), [&](int a, int b) {
            return has(source, u, a) > has(source, u, b);
        });
        for (int j = 0; j < R - 1; ++j) proposal[u].push_back(safe[j]);
        proposal[u].push_back(safe[R - 1 + pick(safe.size() - R + 1)]);
    }
    return true;
}

bool cycle_repair_proposal(const Graph& source, Graph& proposal) {
    static const int amount[] = {2, 3, 4, 7, 14, 21};
    auto rows = free_rows(amount[pick(6)]);
    proposal = source;
    std::array<std::array<bool, N>, N> tabu{};
    bool forbid_undo = pick(4) != 0;
    for (int u : rows) {
        int edits = 1 + pick(2);
        for (int count = 0; count < edits; ++count) {
            int position = pick(R), target;
            do {
                target = pick(4) ? (u + 8 + pick(7)) % N : pick(N);
            } while (target == u || has(proposal, u, target));
            tabu[u][proposal[u][position]] = true;
            proposal[u][position] = target;
        }
    }
    for (int repair = 0; repair < 48; ++repair) {
        auto cycle = short_cycle(proposal, pick(N));
        if (cycle.empty()) return true;
        shuffle(cycle);
        auto indegree = indegrees(proposal);
        bool changed = false;
        for (auto [u, v] : cycle) {
            auto safe = safe_targets(proposal, u);
            if (forbid_undo) safe.erase(std::remove_if(safe.begin(), safe.end(),
                [&](int target) { return tabu[u][target]; }), safe.end());
            if (safe.empty()) continue;
            shuffle(safe);
            if (pick(2)) std::stable_sort(safe.begin(), safe.end(), [&](int a, int b) {
                return indegree[a] > indegree[b];
            });
            auto position = std::find(proposal[u].begin(), proposal[u].end(), v);
            *position = safe[0];
            changed = true;
            break;
        }
        if (!changed) return false;
    }
    return short_cycle(proposal).empty();
}

void write_graph(std::ostream& out, const Graph& g) {
    out << "{\"n\":78,\"r\":7,\"adjacency\":[";
    for (int u = 0; u < N; ++u) {
        if (u) out << ',';
        out << '[';
        for (size_t j = 0; j < g[u].size(); ++j) { if (j) out << ','; out << g[u][j]; }
        out << ']';
    }
    out << "]}";
}

struct Transition { uint64_t iteration; int source; int target; std::string mode; };
int main(int argc, char** argv) {
    if (argc != 5) { std::cerr << "usage: regular_heuristic SEED ITERATIONS SECONDS OUTPUT.json\n"; return 2; }
    uint64_t seed = std::stoull(argv[1]), limit = std::stoull(argv[2]);
    double seconds = std::stod(argv[3]);
    random_engine.seed(seed);
    auto started = std::chrono::steady_clock::now();
    auto elapsed = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - started).count(); };
    Graph initial = seed_graph(); normalize(initial);
    if (!strict_graph(initial) || !short_cycle(initial).empty() || !recognized_circulant(initial)) return 3;
    // A global transposition is a positive control, not a search improvement.
    Graph control;
    auto relabel = [](int u) { return u == 0 ? 1 : u == 1 ? 0 : u; };
    for (int u = 0; u < N; ++u) for (int v : initial[u]) control[relabel(u)].push_back(relabel(v));
    normalize(control);
    if (!strict_graph(control) || !short_cycle(control).empty() || !recognized_circulant(control)) return 4;
    std::vector<Graph> states{initial};
    std::vector<Transition> transitions;
    uint64_t iterations = 0, refill = 0, cycle_repair = 0, completed = 0, valid = 0, recognized = 0;
    bool unequal_found = false;
    for (; iterations < limit && elapsed() < seconds; ) {
        ++iterations;
        Graph proposal;
        bool use_refill = iterations % 2 == 0;
        if (use_refill) ++refill; else ++cycle_repair;
        bool built = use_refill ? refill_proposal(states.back(), proposal) : cycle_repair_proposal(states.back(), proposal);
        if (!built) continue;
        ++completed;
        // Independently of the construction route, check the whole proposal.
        if (!strict_graph(proposal) || !short_cycle(proposal).empty()) continue;
        ++valid; normalize(proposal);
        auto degrees = indegrees(proposal);
        bool unequal = std::any_of(degrees.begin(), degrees.end(), [](int d) { return d != R; });
        if (!unequal && recognized_circulant(proposal)) { ++recognized; continue; }
        int source = int(states.size()) - 1;
        if (std::find(states.begin(), states.end(), proposal) != states.end()) continue;
        states.push_back(proposal);
        transitions.push_back({iterations, source, int(states.size()) - 1,
                               use_refill ? "row_refill" : "cycle_repair"});
        std::cout << "{\"iteration\":" << iterations << ",\"accepted_state\":" << states.size() - 1
                  << ",\"unequal_indegree\":" << (unequal ? "true" : "false") << "}\n" << std::flush;
        if (unequal) { unequal_found = true; break; }
        if (states.size() == 9) break;
    }
    std::ofstream out(argv[4]);
    out << "{\"algorithm\":\"exact_row_repair_v1\",\"seed\":" << seed << ",\"iteration_limit\":" << limit
        << ",\"seconds_limit\":" << seconds << ",\"elapsed_seconds\":" << elapsed()
        << ",\"completed_iterations\":" << iterations << ",\"row_refill_proposals\":" << refill
        << ",\"cycle_repair_proposals\":" << cycle_repair << ",\"completed_proposals\":" << completed
        << ",\"valid_proposals\":" << valid << ",\"recognized_circulant_proposals\":" << recognized
        << ",\"unequal_indegree_found\":" << (unequal_found ? "true" : "false") << ",\"state\":[";
    for (size_t index = 0; index < states.size(); ++index) { if (index) out << ','; write_graph(out, states[index]); }
    out << "],\"transition\":[";
    for (size_t index = 0; index < transitions.size(); ++index) {
        if (index) out << ',';
        const auto& t = transitions[index];
        out << "{\"iteration\":" << t.iteration << ",\"source_state\":" << t.source << ",\"target_state\":"
            << t.target << ",\"mode\":\"" << t.mode << "\",\"replacement_row\":[";
        bool first = true;
        for (int u = 0; u < N; ++u) if (states[t.source][u] != states[t.target][u]) {
            if (!first) out << ','; first = false;
            out << "{\"source\":" << u << ",\"target\":[";
            for (size_t j = 0; j < states[t.target][u].size(); ++j) { if (j) out << ','; out << states[t.target][u][j]; }
            out << "]}";
        }
        out << "]}";
    }
    out << "],\"permutation_control\":"; write_graph(out, control); out << "}\n";
    std::cout << "{\"completed_iterations\":" << iterations << ",\"valid_proposals\":" << valid
              << ",\"recognized_circulant_proposals\":" << recognized
              << ",\"accepted_novel_states\":" << states.size() - 1
              << ",\"unequal_indegree_found\":" << (unequal_found ? "true" : "false")
              << ",\"elapsed_seconds\":" << elapsed() << "}\n";
}
