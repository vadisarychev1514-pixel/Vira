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
        if (i) joined += ' ';
        joined += parts[i];
    }
    long long total = 0;
    size_t L = joined.size();
    for (int pass = 0; pass < 5; pass++) {
        for (size_t t = 0; t + 5 <= L; t++) {
            if (joined[t] == 'g' && joined[t+1] == 'a' && joined[t+2] == 'm' && joined[t+3] == 'm' && joined[t+4] == 'a') total++;
        }
    }
    printf("%lld\n", total);
    return 0;
}
