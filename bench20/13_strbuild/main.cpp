#include <cstdio>
#include <string>
#include <vector>
static const char* words[20] = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon"};
int main() {
    std::vector<std::string> parts;
    parts.reserve(300000);
    for (int i = 0; i < 300000; i++) parts.push_back(words[i % 20]);
    std::string joined;
    joined.reserve(1600000);
    for (size_t i = 0; i < parts.size(); i++) {
        if (i) joined += ' ';
        joined += parts[i];
    }
    printf("%zu\n", joined.size());
    return 0;
}
