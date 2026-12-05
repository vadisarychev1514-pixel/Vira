#include <cstdio>
int main(){ long long n=0; if(scanf("%lld",&n)!=1) return 1; double s=0.0;
    for(long long j=1;j<=n;j++) s+=1.0/(double)j; printf("%f\n",s); return 0; }
