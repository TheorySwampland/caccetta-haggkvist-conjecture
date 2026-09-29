// Standalone implementation of direction_partial_cycle_run.md.
// Link against the already pinned SMS 63958bd09a871e484c59270a1d0f22d482dc5770
// and adapted CaDiCaL b023aaf059babf867a7fdfc5fb342d52ffbccb25 libraries.
// No upstream source or historical executable is modified. The partial-checker
// interface and cycle-clause approach have an upstream precedent in efx.cpp.

#include "sms.hpp"

#include <cerrno>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <fstream>
#include <iomanip>
#include <limits>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unistd.h>
#include <vector>

namespace {

using Clock = std::chrono::steady_clock;
constexpr std::size_t native_reason_limit = 32U * 1024U * 1024U;

double elapsed(Clock::time_point start) {
    return std::chrono::duration<double>(Clock::now() - start).count();
}

std::string quote_json(const std::string &value) {
    std::ostringstream out;
    out << '"';
    for (unsigned char ch : value) {
        if (ch == '"' || ch == '\\') {
            out << '\\' << static_cast<char>(ch);
        } else if (ch < 32) {
            out << "\\u" << std::hex << std::setw(4) << std::setfill('0')
                << static_cast<unsigned int>(ch) << std::dec;
        } else {
            out << static_cast<char>(ch);
        }
    }
    out << '"';
    return out.str();
}

long long integer_token(const std::string &text, const std::string &field) {
    if (text.empty())
        throw std::runtime_error("Empty integer token for " + field);
    std::size_t offset = (text[0] == '-' || text[0] == '+') ? 1 : 0;
    if (offset == text.size())
        throw std::runtime_error("Invalid integer token for " + field);
    for (std::size_t i = offset; i < text.size(); ++i)
        if (text[i] < '0' || text[i] > '9')
            throw std::runtime_error("Invalid integer token for " + field);
    try {
        std::size_t consumed = 0;
        long long value = std::stoll(text, &consumed, 10);
        if (consumed != text.size())
            throw std::runtime_error("Invalid integer token for " + field);
        return value;
    } catch (const std::invalid_argument &) {
        throw std::runtime_error("Invalid integer token for " + field);
    } catch (const std::out_of_range &) {
        throw std::runtime_error("Integer out of range for " + field);
    }
}

int positive_int(const std::string &text, const std::string &field) {
    long long value = integer_token(text, field);
    if (value < 1 || value > std::numeric_limits<int>::max())
        throw std::runtime_error("Positive integer out of range for " + field);
    return static_cast<int>(value);
}

int arc_count(int n) {
    const long long count = static_cast<long long>(n) * (n - 1);
    if (n < 2 || count > std::numeric_limits<int>::max())
        throw std::runtime_error("Order must be at least two with int-sized arc indices");
    return static_cast<int>(count);
}

void validate_parameters(int n, int bound) {
    (void)arc_count(n);
    if (bound < 2)
        throw std::runtime_error("K must be at least two");
}

int arc_variable(int n, int tail, int head) {
    if (tail < 0 || tail >= n || head < 0 || head >= n || tail == head)
        throw std::runtime_error("Invalid directed arc in reason");
    return static_cast<int>(static_cast<long long>(n - 1) * tail + head + 1
                            - (head > tail ? 1 : 0));
}

class ExclusiveJsonl {
    FILE *file_ = nullptr;
    std::size_t bytes_ = 0;
    std::size_t limit_;

public:
    explicit ExclusiveJsonl(const std::string &path, std::size_t limit)
        : limit_(limit) {
        const int fd = ::open(path.c_str(), O_WRONLY | O_CREAT | O_EXCL, 0600);
        if (fd < 0)
            throw std::runtime_error("Cannot exclusively create " + path + ": "
                                     + std::strerror(errno));
        file_ = ::fdopen(fd, "w");
        if (!file_) {
            const int saved_errno = errno;
            ::close(fd);
            throw std::runtime_error("Cannot open JSONL stream: "
                                     + std::string(std::strerror(saved_errno)));
        }
    }

    ExclusiveJsonl(const ExclusiveJsonl &) = delete;
    ExclusiveJsonl &operator=(const ExclusiveJsonl &) = delete;

    ~ExclusiveJsonl() {
        if (file_)
            std::fclose(file_);
    }

    void append(const std::string &record) {
        // Refuse the reason before throwing its clause if its complete record
        // would exceed the cap. A failed write also aborts the whole invocation.
        if (record.size() >= limit_ - bytes_)
            throw std::runtime_error("JSONL byte limit reached before reason emission");
        const std::string line = record + "\n";
        if (std::fwrite(line.data(), 1, line.size(), file_) != line.size()
            || std::fflush(file_) != 0)
            throw std::runtime_error("Failed to persist complete JSONL record");
        bytes_ += line.size();
    }

    void close() {
        FILE *old = file_;
        file_ = nullptr;
        if (old && std::fclose(old) != 0)
            throw std::runtime_error("Failed to close JSONL output");
    }
};

struct Reason {
    std::vector<int> cycle;
    std::vector<int> clause;
    int closing_state;
    int assigned;
};

void integer_array(std::ostream &out, const std::vector<int> &values) {
    out << '[';
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i)
            out << ',';
        out << values[i];
    }
    out << ']';
}

std::string reason_json(const Reason &reason) {
    std::ostringstream out;
    out << "{\"cycle\":";
    integer_array(out, reason.cycle);
    out << ",\"clause\":";
    integer_array(out, reason.clause);
    out << ",\"closing_state\":" << reason.closing_state
        << ",\"assigned\":" << reason.assigned << '}';
    return out.str();
}

std::optional<Reason> find_reason(const adjacency_matrix_t &matrix, int n, int bound) {
    if (matrix.size() != static_cast<std::size_t>(n))
        throw std::runtime_error("Unexpected matrix order");

    int assigned = 0;
    std::vector<std::vector<int>> outgoing(n);
    for (int tail = 0; tail < n; ++tail) {
        if (matrix[tail].size() != static_cast<std::size_t>(n))
            throw std::runtime_error("Unexpected matrix row length");
        for (int head = 0; head < n; ++head) {
            if (tail == head)
                continue;
            const auto state = matrix[tail][head];
            if (state != truth_value_false && state != truth_value_true
                && state != truth_value_unknown)
                throw std::runtime_error("Invalid partial arc value");
            assigned += state != truth_value_unknown;
            if (state == truth_value_true)
                outgoing[tail].push_back(head);
        }
    }

    // Recompute every bounded BFS. Unknown and false arcs are both absent from
    // paths. Ascending neighbors fix shortest-path ties; there is no state cache.
    const int depth_limit = std::min(bound - 1, n - 1);
    std::vector<std::vector<int>> distance(n, std::vector<int>(n, -1));
    std::vector<std::vector<int>> parent(n, std::vector<int>(n, -1));
    for (int root = 0; root < n; ++root) {
        std::vector<int> queue;
        queue.reserve(n);
        queue.push_back(root);
        distance[root][root] = 0;
        for (std::size_t index = 0; index < queue.size(); ++index) {
            const int tail = queue[index];
            if (distance[root][tail] == depth_limit)
                continue;
            for (int head : outgoing[tail]) {
                if (distance[root][head] != -1)
                    continue;
                distance[root][head] = distance[root][tail] + 1;
                parent[root][head] = tail;
                queue.push_back(head);
            }
        }
    }

    // Conflict first, then unit. Within either kind scan closing tail then head.
    for (auto closing_state : {truth_value_true, truth_value_unknown}) {
        for (int tail = 0; tail < n; ++tail) {
            for (int head = 0; head < n; ++head) {
                if (tail == head || matrix[tail][head] != closing_state
                    || distance[head][tail] < 1)
                    continue;
                Reason reason;
                reason.closing_state = static_cast<int>(closing_state);
                reason.assigned = assigned;
                int vertex = tail;
                while (vertex != head) {
                    if (vertex < 0 || reason.cycle.size() >= static_cast<std::size_t>(n))
                        throw std::runtime_error("Invalid BFS predecessor chain");
                    reason.cycle.push_back(vertex);
                    vertex = parent[head][vertex];
                }
                reason.cycle.push_back(head);
                std::reverse(reason.cycle.begin(), reason.cycle.end());
                for (std::size_t i = 0; i < reason.cycle.size(); ++i)
                    reason.clause.push_back(-arc_variable(
                        n, reason.cycle[i], reason.cycle[(i + 1) % reason.cycle.size()]));
                return reason;
            }
        }
    }
    return std::nullopt;
}

class PartialCycleChecker final : public PartiallyDefinedGraphChecker {
    int order_;
    int bound_;
    ExclusiveJsonl &log_;
    std::uint64_t reasons_ = 0;

public:
    PartialCycleChecker(int n, int bound, ExclusiveJsonl &log)
        : PartiallyDefinedGraphChecker(1), order_(n), bound_(bound), log_(log) {
        name = "Partial directed short cycle";
        checkFinal = true;
        onlyCheckFinal = false;
    }

    std::uint64_t reason_count() const { return reasons_; }
    long long call_count() const { return calls; }

    void checkProperty(const adjacency_matrix_t &matrix) override {
        const auto reason = find_reason(matrix, order_, bound_);
        if (!reason)
            return;

        forbidden_graph_t pattern;
        for (std::size_t i = 0; i < reason->cycle.size(); ++i)
            pattern.push_back({truth_value_true,
                               {reason->cycle[i], reason->cycle[(i + 1) % reason->cycle.size()]}});
        log_.append(reason_json(*reason));
        ++reasons_;
        // For a unit reason the closing arc is unknown in the current graph.
        // This is a forbidden pattern, whose negation is still a valid clause.
        throw pattern;
    }
};

class WallTerminator final : public CaDiCaL::Terminator {
    double seconds_;
    Clock::time_point start_;

public:
    explicit WallTerminator(double seconds) : seconds_(seconds), start_(Clock::now()) {}
    void start(Clock::time_point value) { start_ = value; }
    bool terminate() override { return elapsed(start_) >= seconds_; }
};

void load_cnf(GraphSolver &solver, const std::string &path, int minimum_variables) {
    std::ifstream input(path);
    if (!input)
        throw std::runtime_error("Cannot read CNF input " + path);

    bool header_seen = false;
    bool pending_clause = false;
    long long declared_clauses = -1;
    long long completed_clauses = 0;
    int declared_variables = 0;
    std::string line;
    while (std::getline(input, line)) {
        std::istringstream tokens(line);
        std::string token;
        if (!(tokens >> token))
            continue;
        if (token == "c")
            continue;
        if (token == "p") {
            std::string format, variables, clauses, extra;
            if (header_seen || !(tokens >> format >> variables >> clauses)
                || format != "cnf" || (tokens >> extra))
                throw std::runtime_error("Malformed or repeated DIMACS header");
            declared_variables = positive_int(variables, "CNF variable count");
            declared_clauses = integer_token(clauses, "CNF clause count");
            if (declared_variables < minimum_variables || declared_clauses < 0)
                throw std::runtime_error("Invalid DIMACS declared size");
            solver.reserve(declared_variables);
            solver.numVars = declared_variables;
            header_seen = true;
            continue;
        }
        if (!header_seen)
            throw std::runtime_error("DIMACS data precedes its header");
        do {
            const long long literal = integer_token(token, "CNF literal");
            if (literal < -static_cast<long long>(declared_variables)
                || literal > declared_variables)
                throw std::runtime_error("CNF literal exceeds declared variable count");
            if (completed_clauses == declared_clauses)
                throw std::runtime_error("CNF has more clauses than declared");
            solver.add(static_cast<int>(literal));
            pending_clause = literal != 0;
            if (literal == 0)
                ++completed_clauses;
        } while (tokens >> token);
    }
    if (input.bad() || !header_seen || pending_clause || completed_clauses != declared_clauses)
        throw std::runtime_error("Incomplete or malformed DIMACS input");
}

struct RunMetrics {
    int n = 0;
    int bound = 0;
    bool partial = false;
    double load_wall = 0;
    double solve_wall = 0;
    std::uint64_t reasons = 0;
    long long calls = 0;
};

void print_result(const std::string &status, const RunMetrics &metrics,
                  const std::string &error = "") {
    std::cout << std::setprecision(17)
              << "PC_RESULT {\"n\":" << metrics.n << ",\"K\":" << metrics.bound
              << ",\"partial\":" << (metrics.partial ? "true" : "false")
              << ",\"status\":" << (status == "ERROR" ? quote_json(status) : status)
              << ",\"solve_wall\":" << metrics.solve_wall
              << ",\"load_wall\":" << metrics.load_wall
              << ",\"reasons\":" << metrics.reasons
              << ",\"calls\":" << metrics.calls;
    if (!error.empty())
        std::cout << ",\"error\":" << quote_json(error);
    std::cout << "}\n" << std::flush;
}

void pure_mode(const std::string &input_path, const std::string &output_path) {
    std::ifstream input(input_path);
    if (!input)
        throw std::runtime_error("Cannot read pure input " + input_path);
    ExclusiveJsonl output(output_path, std::numeric_limits<std::size_t>::max());
    std::string line;
    while (std::getline(input, line)) {
        std::istringstream tokens(line);
        std::string id, n_token, bound_token, digits, extra;
        if (!(tokens >> id >> n_token >> bound_token >> digits) || (tokens >> extra))
            throw std::runtime_error("Malformed pure case row");
        const int n = positive_int(n_token, "pure order");
        const int bound = positive_int(bound_token, "pure K");
        validate_parameters(n, bound);
        if (digits.size() != static_cast<std::size_t>(arc_count(n)))
            throw std::runtime_error("Wrong number of pure arc digits");
        adjacency_matrix_t matrix(n, std::vector<truth_value_t>(n, truth_value_false));
        std::size_t index = 0;
        for (int tail = 0; tail < n; ++tail)
            for (int head = 0; head < n; ++head) {
                if (tail == head)
                    continue;
                const char digit = digits[index++];
                if (digit < '0' || digit > '2')
                    throw std::runtime_error("Pure arc digit must be 0, 1 or 2");
                matrix[tail][head] = static_cast<truth_value_t>(digit - '0');
            }
        const auto reason = find_reason(matrix, n, bound);
        std::ostringstream record;
        record << "{\"id\":" << quote_json(id) << ",\"n\":" << n
               << ",\"K\":" << bound << ",\"reason\":"
               << (reason ? reason_json(*reason) : "null") << '}';
        output.append(record.str());
    }
    if (input.bad())
        throw std::runtime_error("Failed while reading pure input");
    output.close();
}

int solve_mode(int n, int bound, int partial, const std::string &cnf_path,
               const std::string &reason_path, double seconds) {
    RunMetrics metrics;
    metrics.n = n;
    metrics.bound = bound;
    metrics.partial = partial != 0;
    const auto load_start = Clock::now();
    Clock::time_point solve_start;
    bool solving = false;
    GraphSolver *solver = nullptr;
    PartialCycleChecker *checker = nullptr;
    try {
        ExclusiveJsonl reasons(reason_path, native_reason_limit);
        SolverConfig config;
        config.vertices = n;
        config.directed = true;
        config.hideGraphs = true;
        config.timeout = 0;
        minimality_config_t minimality;
        minimality.turnoffSMS = true;
        solver = new GraphSolver(config, minimality);
        if (partial) {
            checker = new PartialCycleChecker(n, bound, reasons);
            solver->addPartiallyDefinedGraphChecker(checker);
        }
        load_cnf(*solver, cnf_path, arc_count(n));
        metrics.load_wall = elapsed(load_start);

        WallTerminator terminator(seconds);
        solver->connect_terminator(&terminator);
        solve_start = Clock::now();
        terminator.start(solve_start);
        solving = true;
        const int result = solver->sms_solve();
        metrics.solve_wall = elapsed(solve_start);
        solving = false;
        solver->disconnect_terminator();
        if (checker) {
            metrics.reasons = checker->reason_count();
            metrics.calls = checker->call_count();
        }
        solver->statistics();

        std::vector<int> model;
        if (result == 10) {
            if (solver->vars() != solver->numVars)
                throw std::runtime_error("Solver variable count differs from CNF header");
            model.reserve(solver->numVars);
            for (int variable = 1; variable <= solver->numVars; ++variable) {
                const int literal = solver->val(variable);
                if (literal != variable && literal != -variable)
                    throw std::runtime_error("SAT model contains an undefined variable");
                model.push_back(literal);
            }
        } else if (result != 0 && result != 20) {
            throw std::runtime_error("Unexpected native solver result");
        }
        reasons.close();
        delete solver;
        solver = nullptr;
        checker = nullptr;
        if (result == 10) {
            std::cout << "PC_MODEL ";
            integer_array(std::cout, model);
            std::cout << '\n';
        }
        print_result(std::to_string(result), metrics);
        return result;
    } catch (const std::exception &error) {
        if (solving)
            metrics.solve_wall = elapsed(solve_start);
        else if (metrics.load_wall == 0)
            metrics.load_wall = elapsed(load_start);
        if (checker) {
            metrics.reasons = checker->reason_count();
            metrics.calls = checker->call_count();
        }
        // A callback exception can leave the native solver in SOLVING state.
        // Do not invoke its API or destructor in that state; this error path
        // immediately exits the process, which releases the native allocation.
        std::cerr << "PC_ERROR " << error.what() << '\n';
        print_result("ERROR", metrics, error.what());
        return 1;
    }
}

} // namespace

int main(int argc, char **argv) {
    try {
        if (argc == 4 && std::string(argv[1]) == "pure") {
            pure_mode(argv[2], argv[3]);
            return 0;
        }
        if (argc != 8 || std::string(argv[1]) != "solve")
            throw std::runtime_error(
                "Usage: partial-cycle pure input.txt output.jsonl OR "
                "partial-cycle solve n K partial cnf reasons.jsonl solve_seconds");
        const int n = positive_int(argv[2], "order");
        const int bound = positive_int(argv[3], "K");
        validate_parameters(n, bound);
        const long long partial = integer_token(argv[4], "partial flag");
        if (partial != 0 && partial != 1)
            throw std::runtime_error("Partial flag must be zero or one");
        std::size_t consumed = 0;
        const std::string time_token(argv[7]);
        const double seconds = std::stod(time_token, &consumed);
        if (consumed != time_token.size() || !std::isfinite(seconds) || seconds <= 0)
            throw std::runtime_error("Solve seconds must be finite and positive");
        return solve_mode(n, bound, static_cast<int>(partial), argv[5], argv[6], seconds);
    } catch (const std::exception &error) {
        std::cerr << "PC_ERROR " << error.what() << '\n';
        print_result("ERROR", RunMetrics{}, error.what());
        return 1;
    }
}
