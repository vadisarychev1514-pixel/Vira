#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
static const char* words[20] = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"};
int main() {
    std::vector<const char*> parts;
    parts.reserve(200000);
    for (int i = 0; i < 200000; i++) parts.push_back(words[i % 20]);
    size_t tot = 0;
    for (const char* w : parts) tot += strlen(w) + 1;
    std::string joined;
    joined.reserve(tot);
    for (size_t i = 0; i < parts.size(); i++) {
        if (i) joined += ',';
        joined += parts[i];
    }
    std::vector<std::string> ps;
    size_t start = 0;
    while (true) {
        size_t comma = joined.find(',', start);
        if (comma == std::string::npos) { ps.push_back(joined.substr(start)); break; }
        ps.push_back(joined.substr(start, comma - start));
        start = comma + 1;
    }
    long long cnt5 = 0, sumlen = 0;
    for (const std::string& p : ps) {
        sumlen += (long long)p.size();
        if (p.size() == 5) cnt5++;
    }
    printf("%zu %lld %lld\n", ps.size(), cnt5, sumlen);
    return 0;
}
