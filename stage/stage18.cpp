#include <cstdio>
#include <cstdlib>
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; long long s=0;
    for(int j=0;j<n;j++){ int* p=(int*)malloc(sizeof(int)*4); p[0]=j; s+=p[0]; free(p); }
    printf("%lld\n",s); return 0; }
