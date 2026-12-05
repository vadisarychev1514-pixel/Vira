#include <cstdio>
#include <vector>
template<typename T> struct Box { T val; Box(T v):val(v){} T get(){ return val; } };
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; long long s=0;
    for(int j=0;j<n;j++){ Box<int> b(j); s+=b.get(); } printf("%lld\n",s); return 0; }
