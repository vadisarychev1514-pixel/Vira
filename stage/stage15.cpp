#include <cstdio>
struct Celsius { int deg; Celsius(int d):deg(d){} operator int() const { return deg; } };
long long operator""_K(unsigned long long v){ return (long long)v*1024; }
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; long long s=0;
    for(int j=0;j<n;j++){ Celsius c(j); s += (int)c; s += 2_K; } printf("%lld\n",s); return 0; }
