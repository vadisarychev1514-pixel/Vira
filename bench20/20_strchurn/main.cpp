#include <cstdio>
#include <string>
#include <vector>
static const char* BASE = "alpha beta gamma delta epsilon zeta eta theta iota kappa";
int main() {
    long long total = 0;
    for (int i = 0; i < 30000; i++) {
        std::string s(BASE);
        std::vector<std::string> ps;
        size_t start = 0;
        while (true) {
            size_t sp = s.find(' ', start);
            if (sp == std::string::npos) { ps.push_back(s.substr(start)); break; }
            ps.push_back(s.substr(start, sp - start));
            start = sp + 1;
        }
        std::string j;
        for (size_t t = 0; t < ps.size(); t++) { if (t) j += '-'; j += ps[t]; }
        total += (long long)j.size();
    }
    printf("%lld\n", total);
    return 0;
}
