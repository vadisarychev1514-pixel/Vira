#include <cstdio>
struct P { int x, y; };
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; P a{1,2}; long long s=0;
    for(int j=0;j<n;j++){ a.x++; a.y+=2; s+=a.x+a.y; } printf("%lld\n",s); return 0; }
