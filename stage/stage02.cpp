#include <cstdio>
int main(){ long long n=0; if(scanf("%lld",&n)!=1) return 1; long long a=n;
    for(long long j=0;j<n;j++) a=(a*33+7)%1000003; printf("%lld\n",a); return 0; }
