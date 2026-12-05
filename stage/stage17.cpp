#include <cstdio>
#include <cstdlib>
int main(){ int n=0; if(scanf("%d",&n)!=1) return 1; long long s=0;
    for(int j=0;j<n;j++){ char* p=(char*)malloc(16); if(!p) return 1; p[0]=(char)j; s+=p[0]; free(p); }
    printf("%lld\n",s); return 0; }
