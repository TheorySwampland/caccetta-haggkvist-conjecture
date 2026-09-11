// Exercise the actual compiled acceptance functions on externally supplied
// fixtures. C++20 is used for the structured-binding lambda capture in search.
#define main regular_heuristic_search_main
#include "regular_heuristic.cpp"
#undef main
int main() {
    int count; std::cin >> count;
    for (int index = 0; index < count; ++index) {
        Graph graph;
        for (int u = 0; u < N; ++u) for (int j = 0; j < R; ++j) {
            int target; std::cin >> target; graph[u].push_back(target);
        }
        auto cycle = short_cycle(graph);
        bool strict = strict_graph(graph);
        bool recognized = strict && recognized_circulant(graph);
        std::cout << "{\"fixture\":" << index
                  << ",\"strict\":" << (strict ? "true" : "false")
                  << ",\"short_cycle\":" << (!cycle.empty() ? "true" : "false")
                  << ",\"recognized_circulant\":" << (recognized ? "true" : "false")
                  << ",\"cycle_arc\":[";
        for (size_t j = 0; j < cycle.size(); ++j) {
            if (j) std::cout << ',';
            std::cout << '[' << cycle[j].first << ',' << cycle[j].second << ']';
        }
        std::cout << "]}\n";
    }
}
