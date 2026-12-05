#include <cstdio>
struct C { int v; C(int a):v(a){} int get(){ return v; } void add(int d){ v+=d; } };
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; C c(0); long long s=0;
    for(int j=0;j<n;j++){ c.add(2); s+=c.get(); } printf("%lld\n",s); return 0; }
