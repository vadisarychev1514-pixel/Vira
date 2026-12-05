#include <cstdio>
int f(int x){ switch(x){ case 0: return 1; case 1: return 3; case 2: return 5; default: return 7; } }
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; long long s=0;
    for(int j=0;j<n;j++) s+=f(j%4); printf("%lld\n",s); return 0; }
