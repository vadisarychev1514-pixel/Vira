#include <cstdio>
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; long long s=0;
    for(int j=0;j<n;j++){ s += (j%2==0) ? j : (j+1); } printf("%lld\n",s); return 0; }
